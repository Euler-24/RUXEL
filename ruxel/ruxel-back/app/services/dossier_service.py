"""Dossier investisseur : simulation, innovation, preuves terrain et écarts entre les deux."""
from datetime import date
from ..engine import core
from . import profile_service, simulation_service, store


def _ligne(nom, unite, sim, obs):
    if sim is None or obs is None:
        return {"indicateur": nom, "unite": unite, "simule": sim, "observe": obs, "ecart_pct": None, "lecture": "Pas de donnée terrain"}
    ecart = round((obs - sim) / sim * 100, 1) if sim else None
    a = abs(ecart) if ecart is not None else 999
    return {"indicateur": nom, "unite": unite, "simule": sim, "observe": obs, "ecart_pct": ecart,
            "lecture": "Cohérent" if a <= 15 else "Écart modéré" if a <= 30 else "Écart important"}


def comparaison(res: dict, t: dict | None) -> list[dict]:
    sim_prix = round(res["chiffre_affaires"] / res["ventes"]) if res["ventes"] else None
    return [_ligne("Satisfaction", "/100", res["scene"]["utilisation"]["satisfaction"], t and t["satisfaction_moy"]),
            _ligne("Intention d'achat", "%", round(res["scene"]["marche"]["proba_achat"] * 100, 1), t and t["enquete"]["intention_pct"]),
            _ligne("Prix moyen payé", "F", sim_prix, t and t["prix_moyen"])]


def construire(projet_id: str, simulation_id: str) -> dict:
    projet = store.get_projet(projet_id)
    res = simulation_service.resultat(simulation_id)      # 409 si la simulation n'est pas terminée
    req = store.get_simulation(simulation_id)["requete"]
    profil = profile_service.get(req["domaine"])
    _, v = store.trouver_variante(req["variante_id"], projet_id)
    pop = projet.get("population") if projet.get("population") and projet["population"]["id"] == req.get("population_id") else None
    t = projet.get("preuves")
    avert = ["Les résultats simulés sont des estimations issues d'hypothèses : ils ne garantissent aucun résultat réel."]
    avert.append("Les clients sont simulés (base fictive) : confiance basse." if not pop else f"Clients issus des données fournies ({pop['n']} clients), confiance {pop['confiance']}.")
    if t is None: avert.append("Aucune preuve terrain n'a été importée : cette page ne contient que des simulations.")
    else:
        if t["exemple"]: avert.insert(0, "DONNÉES D'EXEMPLE FICTIVES : ne pas les présenter comme des preuves réelles.")
        avert += t["avertissements"]
    return {"genere_le": date.today().isoformat(),
            "projet": {"id": projet_id, "description": projet["description"], "pays": projet["pays"], "budget": projet["budget"], "domaine": projet["domaine"]},
            "variante": v, "parametres": core.fusion(profil, req["parametres"], v["cout_unitaire"]),
            "simulation": res, "innovation": projet.get("originalite"),
            "population": {"source": "fournie" if pop else "fictive", "n": pop["n"] if pop else profil["population_fictive"]["n"], "confiance": pop["confiance"] if pop else "basse"},
            "terrain": t, "comparaison": comparaison(res, t), "avertissements": avert}
