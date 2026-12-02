"""Stockage en mémoire, sauvegardé dans un fichier JSON. Remplaçable par PostgreSQL sans toucher aux routes."""
import json
import threading
import uuid
from ..config import config
from ..errors import AppError

_lock = threading.RLock()
_data: dict = {"projets": {}, "simulations": {}}
_loaded_from = None


def _charger():
    global _data, _loaded_from
    path = config.store_path
    if _loaded_from == path:
        return
    _loaded_from = path
    try:
        _data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        _data = {"projets": {}, "simulations": {}}


def _sauver():
    try:
        config.store_path.parent.mkdir(parents=True, exist_ok=True)
        config.store_path.write_text(json.dumps(_data, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass  # le prototype continue en mémoire


def reinitialiser():
    global _data
    with _lock:
        _data = {"projets": {}, "simulations": {}}
        _sauver()


def creer_projet(**champs) -> str:
    with _lock:
        _charger()
        pid = "p_" + uuid.uuid4().hex[:8]
        _data["projets"][pid] = {"projet_id": pid, "variantes": [], "originalite": None, **champs}
        _sauver()
        return pid


def get_projet(pid: str) -> dict:
    with _lock:
        _charger()
        if pid not in _data["projets"]:
            raise AppError("PROJET_INTROUVABLE", "Projet introuvable. Recommencez depuis la description de l'idée.", 404)
        return _data["projets"][pid]


def maj_projet(pid: str, **champs) -> dict:
    with _lock:
        p = get_projet(pid)
        p.update(champs)
        _sauver()
        return p


def dernier_projet_id() -> str | None:
    with _lock:
        _charger()
        return list(_data["projets"])[-1] if _data["projets"] else None


def trouver_variante(variante_id: str, projet_id: str | None = None) -> tuple[str | None, dict | None]:
    """Sans projet_id (aperçu, PATCH), on cherche dans le projet le plus récent."""
    with _lock:
        _charger()
        pid = projet_id or dernier_projet_id()
        if not pid or pid not in _data["projets"]:
            return pid, None
        v = next((x for x in _data["projets"][pid]["variantes"] if x["id"] == variante_id), None)
        return pid, v


def creer_simulation(**champs) -> str:
    with _lock:
        _charger()
        sid = "s_" + uuid.uuid4().hex[:8]
        _data["simulations"][sid] = {"simulation_id": sid, **champs}
        _sauver()
        return sid


def get_simulation(sid: str) -> dict:
    with _lock:
        _charger()
        if sid not in _data["simulations"]:
            raise AppError("SIMULATION_INTROUVABLE", "Simulation introuvable.", 404)
        return _data["simulations"][sid]


def maj_simulation(sid: str, **champs):
    with _lock:
        get_simulation(sid).update(champs)
        _sauver()
