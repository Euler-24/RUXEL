"""Section "scene" lue telle quelle par la 3D du front."""
def construire(profil: dict, m: dict, usage: dict, composant: str, ctx: dict) -> dict:
    return {
        "marche": {"proba_achat": round(m["p_achat"], 2), "clients": 30, "concurrents": min(4, ctx["nb_solutions"]), "mois": m["duree"]},
        "prototype": {"forme": profil.get("scene", {}).get("forme", "generique"), "composant": composant, "couleur": "#D93A2E"},
        "utilisation": {"semaines": usage["semaines"], "usage_semaine": usage["usage_semaine"],
                        "usure_finale": usage["usure_finale"], "satisfaction": usage["satisfaction"]},
    }
