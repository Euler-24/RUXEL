"""Plafond simple de requêtes par minute sur les routes Claude (protège les quotas)."""
import time
from collections import defaultdict, deque
from fastapi import Request
from ..config import config
from ..errors import AppError

_hits: dict[str, deque] = defaultdict(deque)


def limite_ia(request: Request):
    ip = request.client.host if request.client else "?"
    q, now = _hits[ip], time.time()
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= config.limite_ia:
        raise AppError("TROP_DE_REQUETES", "Trop de requêtes. Patientez une minute.", 429)
    q.append(now)
