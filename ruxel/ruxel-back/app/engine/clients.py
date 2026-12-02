"""Clients types : ceux du profil (base fictive) ou les segments d'une population fournie."""
def trouver(types: list[dict], client_id: str | None) -> dict:
    return next((c for c in types if c["id"] == client_id), types[0])
