"""Population fictive : copule gaussienne + lois marginales (méthode du document « population cible synthétique »).
Une ligne = un client. Un segment est résumé en client type (sensibilité au prix, exigence, usage) pour le moteur."""
import csv
import io
import numpy as np
from scipy.stats import beta, norm
from . import reglages as R

# Ordre : pouvoir d'achat, besoin, satisfaction actuelle, ouverture au changement, aisance techno, exigence, fréquence d'usage
CORR = np.array([
    [1.0, 0.2, 0.1, 0.3, 0.3, 0.4, 0.3],
    [0.2, 1.0, -0.5, 0.2, 0.1, 0.2, 0.5],
    [0.1, -0.5, 1.0, -0.3, 0.0, 0.1, -0.1],
    [0.3, 0.2, -0.3, 1.0, 0.5, 0.0, 0.2],
    [0.3, 0.1, 0.0, 0.5, 1.0, 0.1, 0.2],
    [0.4, 0.2, 0.1, 0.0, 0.1, 1.0, 0.0],
    [0.3, 0.5, -0.1, 0.2, 0.2, 0.0, 1.0]])
LOIS = {"besoin": (4, 2.5), "satisf": (3, 3), "ouverture": (2.5, 3), "techno": (3, 2.5)}   # Beta(a, b)
SIGMA_USAGE = 0.35
ECHANTILLON = 4000      # tirage servant à estimer les paramètres d'un segment (évite l'instabilité des petits segments)
_L = np.linalg.cholesky(CORR)   # lève une erreur si la matrice n'est pas valide


def _tirer(profil: dict, seg: dict, n: int, rng) -> dict:
    z = rng.standard_normal((n, 7)) @ _L.T          # 1) normales corrélées
    u = norm.cdf(z)                                  # 2) probabilités corrélées
    pm, ps = seg["pouvoir"]
    besoin = beta.ppf(u[:, 1], *LOIS["besoin"]) * 100   # 3) lois cibles
    satisf = beta.ppf(u[:, 2], *LOIS["satisf"]) * 100
    freq = np.maximum(0.1, seg["usage"] / np.exp(SIGMA_USAGE ** 2 / 2) * np.exp(SIGMA_USAGE * z[:, 6]))
    cap = (profil["prix_reference"] * seg.get("wtp0", 1.0)
           * np.exp(seg.get("heterogeneite", 1.0) * (0.35 * (z[:, 1] - z[:, 2]) + 0.25 * z[:, 0]) + seg.get("bruit", 0.15) * rng.standard_normal(n))
           * (0.6 + 0.8 * besoin / 100))
    return {"pouvoir": pm * np.exp(ps * z[:, 0]), "besoin": besoin, "satisf": satisf,
            "ouverture": beta.ppf(u[:, 3], *LOIS["ouverture"]) * 100, "techno": beta.ppf(u[:, 4], *LOIS["techno"]) * 100,
            "exigence": beta.ppf(u[:, 5], *seg["exigence"]) * 100, "frequence": freq, "cap": cap}


def type_client(profil: dict, seg: dict, rng) -> dict:
    d = _tirer(profil, seg, ECHANTILLON, rng)
    sigma = float(np.std(np.log(d["cap"])))
    # plus les valeurs sont proches entre clients (heterogeneite faible), plus la demande réagit fort au prix
    elasticite = -0.7979 / sigma        # élasticité d'une demande log-normale à la médiane : −φ(0) / (0,5 σ)
    return {"id": seg["id"], "nom": seg["nom"], "n": int(seg["n"]), "unites": seg.get("unites_par_client", 1),
            "sensibilite_prix": round(min(100.0, 100 * abs(elasticite) / 2.5), 1),
            "exigence": round(float(d["exigence"].mean()), 1), "usage_semaine": round(float(d["frequence"].mean()), 1),
            "stats": {"elasticite": round(elasticite, 2), "consentement_median": int(np.median(d["cap"])),
                      "besoin_moy": round(float(d["besoin"].mean())), "satisfaction_moy": round(float(d["satisf"].mean())),
                      "ouverture_moy": round(float(d["ouverture"].mean())), "techno_moy": round(float(d["techno"].mean()))}}


def fictive(profil: dict, graine: int = R.GRAINE) -> dict:
    types = [type_client(profil, s, np.random.default_rng(graine + i)) for i, s in enumerate(profil["population"]["segments"])]
    return {"source": "fictive", "n": sum(t["n"] for t in types), "segments": len(types), "confiance": "basse", "clients_types": types}


def lignes(profil: dict, graine: int = R.GRAINE) -> list[dict]:
    """La base complète (une ligne par client, effectifs réels des segments) pour export CSV."""
    out = []
    for i, s in enumerate(profil["population"]["segments"]):
        d = _tirer(profil, s, int(s["n"]), np.random.default_rng(graine + 100 + i))
        for k in range(int(s["n"])):
            out.append({"segment": s["nom"], "pouvoir_achat": round(float(d["pouvoir"][k]), -2), "besoin": round(float(d["besoin"][k])),
                        "satisfaction_actuelle": round(float(d["satisf"][k])), "ouverture": round(float(d["ouverture"][k])),
                        "techno": round(float(d["techno"][k])), "exigence": round(float(d["exigence"][k])),
                        "usage_semaine": round(float(d["frequence"][k]), 1), "consentement_F": round(float(d["cap"][k]), -2)})
    return out


def csv_texte(profil: dict, graine: int = R.GRAINE) -> str:
    rows = lignes(profil, graine)
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
    return buf.getvalue()
