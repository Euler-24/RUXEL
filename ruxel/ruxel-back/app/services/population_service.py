"""Import des données clients du porteur d'idée (JSON ou CSV) : validation puis résumé par segment."""
import uuid
from ..errors import AppError
from . import store
from .fichiers import lire_lignes, norm as _norm, num as _num

COLS = ("sensibilite_prix", "exigence", "usage_semaine")
SEUIL_FIABLE = 30        # clients par segment pour passer de confiance « basse » à « moyenne »
MAX_LIGNES, MAX_SEGMENTS = 100_000, 12


def _erreur(msg):
    return AppError("POPULATION_INVALIDE", msg, 422)


def importer(projet_id: str, nom_fichier: str, contenu: str, profil: dict) -> dict:
    store.get_projet(projet_id)                      # 404 si le projet n'existe pas
    rows = lire_lignes(contenu, nom_fichier, "POPULATION_INVALIDE", MAX_LIGNES)
    colonnes = list(rows[0].keys())
    groupes: dict[str, list[dict]] = {}
    for r in rows:
        groupes.setdefault(str(r.get("segment") or "Tous les clients").strip() or "Tous les clients", []).append(r)
    if len(groupes) > MAX_SEGMENTS:
        raise _erreur(f"Trop de segments ({len(groupes)}, maximum {MAX_SEGMENTS}).")

    defauts = {c: sum(t[c] for t in profil["clients_types"]) / len(profil["clients_types"]) for c in COLS}
    avert, types, ids = [], [], set()
    if "segment" not in colonnes:
        avert.append("Colonne « segment » absente : tous les clients forment un seul segment.")
    manquantes = []
    for c in COLS:
        vals = [_num(r.get(c)) for r in rows]
        if not any(v is not None for v in vals):
            manquantes.append(c)
        else:
            hors = [v for v in vals if v is not None and (v < 0 or (c != "usage_semaine" and v > 100))]
            if hors:
                raise _erreur(f"Colonne « {c} » : valeurs hors limites ({'0 à 100' if c != 'usage_semaine' else 'positives'}).")
    for c in manquantes:
        avert.append(f"Colonne « {c} » absente ou vide : valeur par défaut du profil utilisée ({defauts[c]:.0f}).")

    for i, (seg, lignes) in enumerate(groupes.items()):
        t = {"id": _norm(seg) or f"segment_{i + 1}", "nom": seg, "n": len(lignes)}
        if t["id"] in ids:
            t["id"] += f"_{i + 1}"
        ids.add(t["id"])
        for c in COLS:
            vs = [v for v in (_num(r.get(c)) for r in lignes) if v is not None]
            t[c] = round(sum(vs) / len(vs), 1) if vs else round(defauts[c], 1)
        types.append(t)
    petit = [t["nom"] for t in types if t["n"] < SEUIL_FIABLE]
    if petit:
        avert.append(f"Moins de {SEUIL_FIABLE} clients dans : {', '.join(petit)}. Les moyennes sont peu fiables.")
    pop = {"id": "pop_" + uuid.uuid4().hex[:8], "source": "fournie", "nom": nom_fichier, "n": len(rows), "colonnes": colonnes,
           "segments": len(types), "confiance": "basse" if petit else "moyenne", "avertissements": avert, "clients_types": types}
    store.maj_projet(projet_id, population=pop)
    return pop
