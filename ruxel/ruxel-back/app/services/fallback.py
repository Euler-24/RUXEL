"""Réponses de secours (mode sans réseau). Choisit le cas par mots-clés."""
import json
import re
from ..config import BASE

DOSSIER = BASE / "app" / "fallback_data"
CAS = [("poubelle", r"poubelle|d[ée]chet|ordure|collecte"), ("livraison", r"livr|commande|restaurant|coursier")]


def cas_de(description: str) -> str:
    for nom, motif in CAS:
        if re.search(motif, description, re.I):
            return nom
    return "general"


def _charge(description: str) -> dict:
    return json.loads((DOSSIER / f"{cas_de(description)}.json").read_text(encoding="utf-8"))


def analyze(description: str, pays: str) -> dict:
    d = _charge(description)["analyze"]
    return {**d, "contexte": d["contexte"].replace("__PAYS__", pays)}


def originality(description: str) -> dict:
    return _charge(description)["originality"]


def variants(description: str) -> dict:
    return _charge(description)["variants"]
