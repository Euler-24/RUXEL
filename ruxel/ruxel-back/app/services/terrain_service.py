"""Preuves du prototype sur le terrain : lecture d'un fichier d'observations, puis statistiques.
Colonnes : date (AAAA-MM-JJ ou JJ/MM/AAAA), type (essai | enquete | precommande | vente) ; optionnelles : segment, lieu,
reussite (oui/non, pour un essai), satisfaction (0-100), intention_achat (oui/non, pour une enquête), quantite, montant_F."""
from datetime import datetime
from ..errors import AppError
from . import store
from .fichiers import lire_lignes, num

CODE = "PREUVES_INVALIDES"
ALIAS = {"essais": "essai", "enquetes": "enquete", "precommandes": "precommande", "pre_commande": "precommande", "ventes": "vente"}
TYPES = {"essai", "enquete", "precommande", "vente"}
OUI, NON = {"1", "oui", "vrai", "true", "o", "yes", "y"}, {"0", "non", "faux", "false", "n", "no"}


def _bool(v):
    s = str(v).strip().lower()
    return True if s in OUI else False if s in NON else None


def _date(v):
    for f in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(str(v).strip(), f).date()
        except ValueError:
            pass
    return None


def _mean(xs):
    return round(sum(xs) / len(xs), 1) if xs else None


def _pct(oui, n):
    return round(100 * oui / n, 1) if n else None


def lire(contenu: str, nom: str) -> list[dict]:
    from .fichiers import norm
    rows, propres, erreurs = lire_lignes(contenu, nom, CODE, 50_000), [], []
    if not {"date", "type"} <= set(rows[0]):
        raise AppError(CODE, "Colonnes obligatoires : « date » et « type ».", 422)
    for i, r in enumerate(rows, start=2):
        t = norm(r.get("type", ""))
        t = ALIAS.get(t, t)
        d = _date(r.get("date", ""))
        sat = num(r.get("satisfaction")) if str(r.get("satisfaction", "")).strip() else None
        montant = num(r.get("montant_f", r.get("montant"))) if str(r.get("montant_f", r.get("montant", ""))).strip() else None
        qte = num(r.get("quantite")) if str(r.get("quantite", "")).strip() else None
        if t not in TYPES: erreurs.append(f"ligne {i} : type « {r.get('type')} » inconnu")
        elif d is None: erreurs.append(f"ligne {i} : date illisible")
        elif sat is not None and not 0 <= sat <= 100: erreurs.append(f"ligne {i} : satisfaction hors 0-100")
        elif any(x is not None and x < 0 for x in (montant, qte)): erreurs.append(f"ligne {i} : quantité ou montant négatif")
        else:
            propres.append({"date": d, "type": t, "segment": str(r.get("segment") or "Non précisé").strip() or "Non précisé",
                            "reussite": _bool(r.get("reussite")), "satisfaction": sat, "intention": _bool(r.get("intention_achat")),
                            "quantite": qte, "montant": montant})
    if erreurs:
        raise AppError(CODE, "Fichier refusé. " + " ; ".join(erreurs[:3]) + (f" (et {len(erreurs) - 3} autres)" if len(erreurs) > 3 else ""), 422)
    return propres


def agreger(rows: list[dict], nom: str, exemple: bool) -> dict:
    de = lambda t: [r for r in rows if r["type"] == t]
    essais, enq, pre, ven = de("essai"), de("enquete"), de("precommande"), de("vente")
    ess_ok = [r["reussite"] for r in essais if r["reussite"] is not None]
    sats = [r["satisfaction"] for r in essais + enq if r["satisfaction"] is not None]
    ints = [r["intention"] for r in enq if r["intention"] is not None]
    somme = lambda L, k: sum(r[k] or 0 for r in L)
    mois = sorted({r["date"].strftime("%Y-%m") for r in rows})
    par_mois, cumul = [], 0
    for m in mois:
        sel = [r for r in rows if r["date"].strftime("%Y-%m") == m]
        p = [r for r in sel if r["type"] == "precommande"]
        cumul += len(p)
        par_mois.append({"mois": m, "essais": sum(r["type"] == "essai" for r in sel), "enquetes": sum(r["type"] == "enquete" for r in sel),
                         "precommandes": len(p), "ventes": sum(r["type"] == "vente" for r in sel), "precommandes_cumul": cumul})
    par_seg = []
    for s in sorted({r["segment"] for r in rows}):
        sel = [r for r in rows if r["segment"] == s]
        e = [r["reussite"] for r in sel if r["type"] == "essai" and r["reussite"] is not None]
        i = [r["intention"] for r in sel if r["type"] == "enquete" and r["intention"] is not None]
        par_seg.append({"segment": s, "n": len(sel), "essais": sum(r["type"] == "essai" for r in sel), "reussite_pct": _pct(sum(e), len(e)),
                        "satisfaction_moy": _mean([r["satisfaction"] for r in sel if r["satisfaction"] is not None]),
                        "enquetes": sum(r["type"] == "enquete" for r in sel), "intention_pct": _pct(sum(i), len(i)),
                        "precommandes": sum(r["type"] == "precommande" for r in sel)})
    n = len(rows)
    avert = []
    if n < 30: avert.append("Moins de 30 observations : ces preuves sont peu significatives.")
    if len(mois) < 2: avert.append("Observations sur moins de deux mois : l'évolution n'est pas mesurable.")
    if not essais: avert.append("Aucun essai du prototype dans le fichier.")
    qte_p = somme(pre + ven, "quantite")
    return {"source": "exemple" if exemple else "fournie", "exemple": exemple, "nom": nom, "n": n,
            "periode": {"debut": min(r["date"] for r in rows).isoformat(), "fin": max(r["date"] for r in rows).isoformat()},
            "essais": {"n": len(essais), "reussis": sum(ess_ok), "reussite_pct": _pct(sum(ess_ok), len(ess_ok))},
            "satisfaction_moy": _mean(sats), "satisfaction_n": len(sats),
            "enquete": {"n": len(enq), "intention_oui": sum(ints), "intention_pct": _pct(sum(ints), len(ints))},
            "precommandes": {"n": len(pre), "quantite": round(somme(pre, "quantite")), "montant_total": round(somme(pre, "montant"))},
            "ventes": {"n": len(ven), "quantite": round(somme(ven, "quantite")), "montant_total": round(somme(ven, "montant"))},
            "prix_moyen": round((somme(pre + ven, "montant")) / qte_p) if qte_p else None,
            "par_mois": par_mois, "par_segment": par_seg,
            "confiance": "basse" if n < 30 else "moyenne" if n < 100 else "haute", "avertissements": avert}


def importer(projet_id: str, nom: str, contenu: str, exemple: bool = False) -> dict:
    store.get_projet(projet_id)
    t = agreger(lire(contenu, nom), nom, exemple)
    store.maj_projet(projet_id, preuves=t)
    return t
