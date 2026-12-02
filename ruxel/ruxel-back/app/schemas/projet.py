from typing import Literal
from pydantic import BaseModel, Field, model_validator

Confiance = Literal["haute", "moyenne", "basse"]


class AnalyzeRequest(BaseModel):
    description: str = Field(min_length=20, max_length=2000)
    pays: str = Field(min_length=1, max_length=80)
    budget: int = Field(ge=0)


class AnalyzeIA(BaseModel):          # ce que Claude doit renvoyer
    domaine: str
    confiance_domaine: Confiance
    categorie: str
    cible_probable: list[str]
    contexte: str


class AnalyzeResponse(AnalyzeIA):
    projet_id: str


class ProjetRef(BaseModel):
    projet_id: str


class Solution(BaseModel):
    nom: str
    note: str = ""


class FonctionnaliteIA(BaseModel):
    nom: str
    statut: Literal["nouvelle", "existante"]
    importance: Literal["importante", "moins_importante", "pas_importante"] | None = None
    niveau: float = Field(default=0.5, ge=0, le=1)   # position dans la bande de points

    @model_validator(mode="after")
    def coherent(self):
        if self.statut == "existante":
            self.importance = None
        elif self.importance is None:
            self.importance = "moins_importante"
        return self


class OriginaliteIA(BaseModel):      # ce que Claude doit renvoyer : des constats, pas de score
    solutions: list[Solution] = Field(max_length=8)
    fonctionnalites: list[FonctionnaliteIA] = Field(min_length=1, max_length=6)
    conseil: str


class Fonctionnalite(FonctionnaliteIA):
    points: int


class SolutionsIdentiques(BaseModel):
    nombre: int
    points: int
    max: int
    liste: list[Solution]


class Differenciation(BaseModel):
    points: int
    max: int
    fonctionnalites: list[Fonctionnalite]


class OriginaliteResponse(BaseModel):
    score_nouveaute: int = Field(ge=0, le=100)
    solutions_identiques: SolutionsIdentiques
    differenciation: Differenciation
    conseil: str
