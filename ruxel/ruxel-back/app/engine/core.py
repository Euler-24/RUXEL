"""Formules générales : aucune notion de domaine, tout passe par les rôles du profil."""
import math
import random
from . import reglages as R

ROLES = {"prix", "quantite", "marketing", "qualite", "cout_fixe", "duree"}


def clamp(v, a, b):
    return max(a, min(b, v))


def fusion(profil: dict, params: dict, cout_unitaire: float = 0) -> dict:
    """Valeurs par défaut + paramètres reçus. Le prix par défaut = coût unitaire + bénéfice par défaut."""
    out = {}
    for p in profil["parametres"]:
        defaut = cout_unitaire + p.get("marge_defaut", 0) if p["champ"] == "prix_marge" else p["defaut"]
        v = params.get(p["id"], defaut)
        try:
            v = float(v)
        except (TypeError, ValueError):
            v = defaut
        if p["champ"] == "curseur":
            v = clamp(v, p["min"], p["max"])
        elif p["champ"] == "niveaux":
            v = clamp(v, 0, 100)
        else:
            v = max(0.0, v)          # prix_marge
        out[p["id"]] = v
    return out


def par_role(profil: dict, vals: dict) -> dict:
    roles = {}
    for p in profil["parametres"]:
        r = p.get("role")
        if not r:
            continue
        if r == "cout_fixe":
            roles[r] = roles.get(r, 0) + vals[p["id"]]
        else:
            roles.setdefault(r, vals[p["id"]])
    return roles


def spec_role(profil: dict, role: str):
    return next((p for p in profil["parametres"] if p.get("role") == role), None)


def proba_achat(profil: dict, roles: dict, client: dict, ctx: dict) -> float:
    k = 0.5 + client["sensibilite_prix"] / 50
    f_prix = math.exp(-k * (roles["prix"] / profil["prix_reference"] - 1))
    q = roles.get("qualite", 50) / 100
    f_qual = 1 / (1 + math.exp(-6 * (q - client["exigence"] / 100 + 0.15)))
    f_innov = R.INNOV_BASE + R.INNOV_PENTE * ctx["score_nouveaute"] / 100
    f_conc = 1 - R.CONC_PAR_SOLUTION * min(4, ctx["nb_solutions"])
    sm = spec_role(profil, "marketing")
    t = (roles["marketing"] - sm["min"]) / (sm["max"] - sm["min"]) if sm else 0
    f_mkt = 0.8 + 0.6 * math.sqrt(clamp(t, 0, 1))
    return clamp(profil["base_adoption"] * f_prix * f_qual * f_innov * f_conc * f_mkt, 0.0, 0.95)


def taille_de(profil: dict, client: dict) -> int:
    """Clients potentiels : effectif du segment si les données sont fournies, sinon valeur du profil."""
    return int(client.get("n") or profil["taille_marche_defaut"])


def calculer(profil: dict, vals: dict, client: dict, cout_unitaire: float, conception: float, ctx: dict,
             rachat: float = 0.0, graine: int = R.GRAINE) -> dict:
    roles = par_role(profil, vals)
    prix, quantite, marketing = roles["prix"], roles["quantite"], roles.get("marketing", 0)
    duree = int(profil.get("duree_mois", 12))
    taille = taille_de(profil, client)
    p = proba_achat(profil, roles, client, ctx)
    acquis_total = taille * p * client.get("unites", 1)     # unités achetées par client (ex. bacs par mairie)
    rng = random.Random(graine)               # graine fixe : démo reproductible
    poids = [(1 - math.exp(-(m + 1) / R.RAMPE_MOIS)) * rng.uniform(0.95, 1.05) for m in range(duree)]
    s = sum(poids)
    acquis = [acquis_total * w / s for w in poids]
    fixes_m = roles.get("cout_fixe", 0)

    demande_m, ventes_m = [], []
    if profil.get("modele") == "recurrent":
        # quantité = capacité mensuelle ; le coût unitaire n'est payé que sur les ventes
        actifs, ret = 0.0, profil.get("retention", 0.85)
        for a in acquis:
            actifs = actifs * ret + a
            d = actifs * client["usage_semaine"] * R.SEMAINES_PAR_MOIS
            demande_m.append(d); ventes_m.append(min(d, quantite))
        cout_prod = sum(ventes_m) * cout_unitaire
        cumul = -(conception + marketing)
        flux = lambda v: v * (prix - cout_unitaire) - fixes_m
    else:
        # quantité = produits réalisés : tout le stock est payé, les ventes sont plafonnées par le stock
        stock = quantite
        for a in acquis:
            d = a * (1 + rachat * 0.5)
            v = min(d, stock); stock -= v
            demande_m.append(d); ventes_m.append(v)
        cout_prod = quantite * cout_unitaire
        cumul = -(conception + marketing + cout_prod)
        flux = lambda v: v * prix - fixes_m

    point_mort = None
    for i, v in enumerate(ventes_m):
        cumul += flux(v)
        if cumul >= 0 and point_mort is None:
            point_mort = i + 1
    ventes, demande = sum(ventes_m), sum(demande_m)
    ca = ventes * prix
    cout = conception + marketing + cout_prod + fixes_m * duree
    benefice = ca - cout
    return {"p_achat": p, "demande": round(demande), "ventes": round(ventes), "produits": round(quantite * (duree if profil.get("modele") == "recurrent" else 1)),   # capacité totale sur la période
            "invendus": max(0, round(quantite - ventes)) if profil.get("modele") != "recurrent" else 0,
            "ca": round(ca), "cout": round(cout), "benefice": round(benefice), "roi": benefice / cout if cout else 0.0,
            "point_mort": point_mort, "duree": duree, "taille": taille, "clients_acquis": round(acquis_total), "roles": roles}
