from pydantic import BaseModel


class Erreur(BaseModel):
    code: str
    message: str


class ErreurResponse(BaseModel):
    erreur: Erreur
