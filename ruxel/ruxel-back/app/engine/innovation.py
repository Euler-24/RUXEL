"""Barème du score d'innovation (cahier Ruxel). À garder identique à ruxel-front/src/config/baremes.js.
Total /100 = solutions identiques (40 max) + différenciation (60 max)."""
MAX_SOLUTIONS, MAX_DIFF = 40, 60
POINTS_SOLUTIONS = [40, 25, 15, 5]          # 0, 1, 2, 3 solutions ; 4 et plus = 0
BANDES = {                                  # (min, max) de points par type de fonctionnalité
    "existante": (0, 7),
    "nouvelle_importante": (40, 60),
    "nouvelle_moyenne": (20, 40),           # besoin moins important
    "nouvelle_faible": (0, 10),             # besoin pas important (chiffre raturé dans le cahier : à confirmer)
}


def points_solutions(n: int) -> int:
    return 0 if n >= 4 else POINTS_SOLUTIONS[max(0, n)]


def cle_fonctionnalite(f: dict) -> str:
    if f["statut"] == "existante":
        return "existante"
    return {"importante": "nouvelle_importante", "moins_importante": "nouvelle_moyenne"}.get(f.get("importance"), "nouvelle_faible")


def points_fonctionnalite(f: dict) -> int:
    lo, hi = BANDES[cle_fonctionnalite(f)]
    return round(lo + f.get("niveau", 0.5) * (hi - lo))   # position dans la bande : "niveau" de 0 à 1


def points_differenciation(fonctionnalites: list[dict]) -> int:
    """Hypothèse : on retient la meilleure fonctionnalité (plafond 60)."""
    return min(MAX_DIFF, max([points_fonctionnalite(f) for f in fonctionnalites] or [0]))


def construire(solutions: list[dict], fonctionnalites: list[dict], conseil: str) -> dict:
    fs = [{**f, "points": points_fonctionnalite(f)} for f in fonctionnalites]
    ps, pd = points_solutions(len(solutions)), points_differenciation(fonctionnalites)
    return {"score_nouveaute": ps + pd,
            "solutions_identiques": {"nombre": len(solutions), "points": ps, "max": MAX_SOLUTIONS, "liste": solutions},
            "differenciation": {"points": pd, "max": MAX_DIFF, "fonctionnalites": fs}, "conseil": conseil}
