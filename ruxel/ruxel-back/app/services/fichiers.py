"""Lecture commune des fichiers importés (JSON ou CSV) : population des clients et preuves terrain."""
import csv
import io
import json
import re
import unicodedata
from ..errors import AppError


def norm(k) -> str:
    s = unicodedata.normalize("NFKD", str(k)).encode("ascii", "ignore").decode().lower().strip()
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


def num(v):
    try:
        return float(str(v).replace(",", ".").replace(" ", ""))
    except ValueError:
        return None


def lire_lignes(contenu: str, nom: str, code: str, max_lignes: int = 100_000) -> list[dict]:
    erreur = lambda m: AppError(code, m, 422)
    txt = contenu.lstrip("\ufeff").strip()
    if not txt:
        raise erreur("Le fichier est vide.")
    try:
        if nom.lower().endswith(".json") or txt[0] in "[{":
            data = json.loads(txt)
            rows = data if isinstance(data, list) else (next((data[k] for k in ("clients", "population", "lignes", "observations") if k in data), None) if isinstance(data, dict) else None)
        else:
            sep = ";" if ";" in txt.splitlines()[0] else ","
            rows = list(csv.DictReader(io.StringIO(txt), delimiter=sep))
    except (json.JSONDecodeError, csv.Error):
        raise erreur("Fichier illisible : envoyez un JSON (liste de lignes) ou un CSV avec une ligne d'en-tête.")
    if not isinstance(rows, list) or not rows or not all(isinstance(r, dict) for r in rows):
        raise erreur("Aucune ligne trouvée dans le fichier.")
    if len(rows) > max_lignes:
        raise erreur(f"Trop de lignes (maximum {max_lignes}).")
    return [{norm(k): v for k, v in r.items()} for r in rows]
