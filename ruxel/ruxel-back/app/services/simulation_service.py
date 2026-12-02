"""Orchestre : charge le profil, la variante, le projet et la population, lance le moteur, suit la progression."""
import time
from .. import engine
from ..config import config
from ..errors import AppError
from . import profile_service, store

ETAPES = ["Clients types créés", "Demande calculée", "Ventes simulées", "Coûts et point mort", "Usage et usure", "Score et verdict"]


def _contexte(req) -> dict:
    profil = profile_service.get(req.domaine)
    pid, variante = store.trouver_variante(req.variante_id, req.projet_id)
    if variante is None:
        raise AppError("VARIANTE_INTROUVABLE", "Variante introuvable. Choisissez une variante à l'étape précédente.", 404)
    projet = store.get_projet(pid)
    o = projet.get("originalite")
    if o:   # la vérité vient du serveur, pas du navigateur
        ctx = {"score_nouveaute": o["score_nouveaute"], "nb_solutions": o["solutions_identiques"]["nombre"]}
    else:
        ci = req.contexte_idee or {}
        ctx = {"score_nouveaute": max(0, min(100, int(ci.get("score_nouveaute", 50)))), "nb_solutions": max(0, int(ci.get("nb_solutions", 0)))}
    ctx["budget"] = projet["budget"] if projet.get("budget") is not None else float("inf")
    pop = projet.get("population")
    pop = pop if pop and req.population_id and pop["id"] == req.population_id else None
    return {"profil": profil, "variante": variante, "ctx": ctx, "pop": pop,
            "types": pop["clients_types"] if pop else profil["clients_types"], "client_id": req.client_type.get("id")}


def apercu(req) -> dict:
    c = _contexte(req)
    return engine.apercu(c["profil"], req.parametres, c["types"], c["client_id"], c["variante"]["cout_conception"], c["variante"]["cout_unitaire"], c["ctx"])


def resultat_complet(req) -> dict:
    c = _contexte(req)
    v = c["variante"]
    return engine.simuler(c["profil"], req.parametres, c["types"], c["client_id"], v["cout_conception"], v["cout_unitaire"], c["ctx"],
                          v["composants"][0] if v["composants"] else "—", v["id"], c["pop"])


def creer(req) -> str:
    _contexte(req)  # vérifie tout de suite : erreur 404 immédiate
    return store.creer_simulation(statut="en_cours", progression=0, etapes_faites=0, requete=req.model_dump(), resultat=None, stats=None)


def executer(sim_id: str):
    """Tâche d'arrière-plan : le moteur calcule, la progression est révélée étape par étape."""
    try:
        from ..schemas.simulation import SimulateRequest
        res = resultat_complet(SimulateRequest(**store.get_simulation(sim_id)["requete"]))
        stats = res.pop("_stats")
        n = len(ETAPES)
        for i in range(n):
            time.sleep(config.delai_etape)
            store.maj_simulation(sim_id, etapes_faites=i + 1, progression=round((i + 1) / n * 100), stats=stats,
                                 **({"statut": "termine", "resultat": res} if i == n - 1 else {}))
    except Exception:
        store.maj_simulation(sim_id, statut="erreur")


def etat(sim_id: str) -> dict:
    s = store.get_simulation(sim_id)
    p = s["progression"] / 100
    st = s.get("stats") or {"clients_simules": 0, "achats": 0}
    return {"statut": s["statut"], "progression": s["progression"],
            "clients_simules": round(st["clients_simules"] * p), "achats": round(st["achats"] * p),
            "etapes": [{"nom": n, "fait": i < s["etapes_faites"]} for i, n in enumerate(ETAPES)]}


def resultat(sim_id: str) -> dict:
    s = store.get_simulation(sim_id)
    if s["statut"] == "erreur":
        raise AppError("SIMULATION_ECHOUEE", "La simulation a échoué. Relancez-la depuis les paramètres.", 500)
    if s["statut"] != "termine":
        raise AppError("SIMULATION_EN_COURS", "La simulation n'est pas terminée.", 409)
    return s["resultat"]
