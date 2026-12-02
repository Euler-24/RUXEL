from pydantic import BaseModel, Field
from .projet import Confiance


class Variante(BaseModel):
    id: str
    nom: str
    cout_conception: int = Field(ge=0)
    cout_unitaire: int = Field(ge=0)
    confiance: Confiance
    composants: list[str]


class VariantesResponse(BaseModel):
    variantes: list[Variante] = Field(min_length=1, max_length=4)


class VariantePatch(BaseModel):
    cout_conception: int | None = Field(default=None, ge=0)
    cout_unitaire: int | None = Field(default=None, ge=0)
    composants: list[str] | None = None
