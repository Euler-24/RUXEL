"""Score sur 100, verdict, raisons et risques."""
from .core import clamp
from . import reglages as R


def verdict_de(score: int) -> str:
    return "go" if score >= R.SEUIL_GO else "pivot" if score >= R.SEUIL_PIVOT else "stop"


def noter(m: dict, ctx: dict, usage: dict, qualite: float, exigence: float) -> dict:
    depasse = m["cout"] > ctx["budget"]
    tard = m["point_mort"] is None or m["point_mort"] > 0.7 * m["duree"]
    invendus = m["invendus"] > 0.3 * m["produits"] if m["produits"] else False
    rupture = m["demande"] > 1.15 * m["ventes"] and m["ventes"] > 0
    risques = []
    if ctx["nb_solutions"] >= 2: risques.append("Plusieurs solutions déjà vendues")
    if qualite < exigence: risques.append("Qualité inférieure aux attentes du client type")
    if m["ca"] and m["benefice"] / m["ca"] < 0.2: risques.append("Marge faible")
    if depasse: risques.append("Coût supérieur au budget")
    if tard: risques.append("Point mort tardif ou jamais atteint")
    if invendus: risques.append("Beaucoup de produits resteraient invendus")
    if rupture: risques.append("Des ventes seraient perdues faute de production")
    risques.append("Coûts estimés à confirmer avec des devis réels")

    parts = {
        "rentabilite": clamp(40 + m["roi"] * 60, 0, 100),
        "demande": clamp(m["p_achat"] * 250, 0, 100),
        "budget": 100 if not depasse else clamp(100 * ctx["budget"] / max(m["cout"], 1), 0, 100),
        "innovation": ctx["score_nouveaute"],
        "risques": clamp(100 - 20 * (len(risques) - 1), 0, 100),
        "satisfaction": usage["satisfaction"],
    }
    score = round(sum(parts[k] * w for k, w in R.POIDS.items()))
    if depasse:
        score = min(score, R.PLAFOND_BUDGET)       # jamais Go si le budget est dépassé
    score = int(clamp(score, 0, 100))
    v = verdict_de(score)

    raisons = []
    if depasse: raisons.append("Le coût total dépasse le budget")
    if m["roi"] < 0: raisons.append("Les revenus ne couvrent pas les coûts")
    if invendus: raisons.append("Beaucoup de produits resteraient invendus")
    if rupture: raisons.append("La production ne suit pas la demande")
    if m["p_achat"] < 0.15: raisons.append("Demande trop faible à ce prix")
    if v == "go":
        raisons += [f"Projet rentable (retour de {round(m['roi'] * 100)} %)", "Demande solide à ce prix"]
    elif tard and m["roi"] >= 0:
        raisons.append("Point mort tardif")
    return {"score": score, "verdict": v, "raisons": raisons[:3] or ["Résultat intermédiaire : plusieurs indicateurs à améliorer"],
            "risques": risques, "composantes": {k: round(x) for k, x in parts.items()}}
