"""Charge et vérifie les profils. Un profil invalide empêche le démarrage."""
import json
from ..config import BASE
from ..engine import population
from ..engine.core import ROLES
from ..errors import AppError

DOSSIER = BASE / "app" / "profiles"
CHAMPS = {"curseur", "niveaux", "prix_marge"}
_profils: dict[str, dict] = {}


def verifier(profil: dict, nom_fichier: str = "?"):
    for k in ("domaine", "nom", "parametres", "population", "scene", "base_adoption", "prix_reference", "taille_marche_defaut"):
        if k not in profil:
            raise ValueError(f"{nom_fichier}: champ « {k} » manquant")
    roles = set()
    for p in profil["parametres"]:
        if not {"id", "nom", "champ", "defaut"} <= p.keys() or p["champ"] not in CHAMPS:
            raise ValueError(f"{nom_fichier}: paramètre incomplet ou champ inconnu ({p.get('id')})")
        if p.get("role") not in ROLES:
            raise ValueError(f"{nom_fichier}: rôle inconnu « {p.get('role')} » pour {p['id']}")
        if p["champ"] == "curseur":
            if not {"min", "max"} <= p.keys() or not p["min"] < p["max"]:
                raise ValueError(f"{nom_fichier}: min/max invalides pour {p['id']}")
            if not p["min"] <= p["defaut"] <= p["max"]:
                raise ValueError(f"{nom_fichier}: défaut hors bornes pour {p['id']}")
        if p["champ"] == "niveaux" and not 0 <= p["defaut"] <= 100:
            raise ValueError(f"{nom_fichier}: qualité par défaut hors 0-100")
        if p["champ"] == "prix_marge" and "marge_defaut" not in p:
            raise ValueError(f"{nom_fichier}: marge_defaut manquante pour {p['id']}")
        roles.add(p["role"])
    for r in ("prix", "quantite"):
        if r not in roles:
            raise ValueError(f"{nom_fichier}: rôle obligatoire « {r} » absent")
    segs = profil["population"].get("segments") or []
    if not segs:
        raise ValueError(f"{nom_fichier}: aucun segment dans « population »")
    for s in segs:
        if not {"id", "nom", "n", "pouvoir", "usage", "exigence"} <= s.keys():
            raise ValueError(f"{nom_fichier}: segment incomplet ({s.get('id')})")
        if s["n"] < 1 or s["usage"] <= 0 or s["pouvoir"][0] <= 0 or s["pouvoir"][1] <= 0 or min(s["exigence"]) <= 0:
            raise ValueError(f"{nom_fichier}: valeurs invalides dans le segment {s['id']}")


def charger_tous():
    _profils.clear()
    for f in sorted(DOSSIER.glob("*.json")):
        p = json.loads(f.read_text(encoding="utf-8"))
        verifier(p, f.name)
        pop = population.fictive(p)                 # la base fictive est générée, pas écrite à la main
        p["clients_types"], p["population_fictive"] = pop["clients_types"], pop
        _profils[p["domaine"]] = p
    if not _profils:
        raise ValueError("Aucun profil trouvé")


def lister() -> list[dict]:
    return [{"domaine": d, "nom": p["nom"]} for d, p in _profils.items()]


def get(domaine: str) -> dict:
    if domaine not in _profils:
        raise AppError("DOMAINE_INCONNU", f"Domaine inconnu : {domaine}.", 404)
    return _profils[domaine]


def domaines() -> list[str]:
    return list(_profils)
