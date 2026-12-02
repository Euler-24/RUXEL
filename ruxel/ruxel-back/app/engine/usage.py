"""Usage et usure sur la période."""
from .core import clamp
from . import reglages as R


def simuler(client: dict, qualite: float, duree_mois: int) -> dict:
    q = qualite / 100
    semaines = round(duree_mois * R.SEMAINES_PAR_MOIS)
    usure = clamp(client["usage_semaine"] * semaines * 0.0015 * (1.3 - q), 0, 1)
    satisfaction = clamp(100 * (0.55 + (q - client["exigence"] / 100) * 0.8 - usure * 0.25), 0, 100)
    return {"semaines": semaines, "usage_semaine": client["usage_semaine"], "usure_finale": round(usure, 2),
            "satisfaction": round(satisfaction), "rachat": round(satisfaction / 100 * 0.2, 3)}
