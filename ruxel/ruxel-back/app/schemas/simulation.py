from typing import Literal
from pydantic import BaseModel


class PreviewRequest(BaseModel):
    domaine: str
    variante_id: str
    parametres: dict[str, float | str] = {}
    client_type: dict = {}
    projet_id: str | None = None
    population_id: str | None = None
    contexte_idee: dict | None = None      # repli si le projet n'a pas de score d'innovation enregistré


class SimulateRequest(PreviewRequest):
    projet_id: str


class PreviewResponse(BaseModel):
    score: int
    verdict: Literal["go", "pivot", "stop"]
    benefice: int


class ResultatSimulation(BaseModel):
    score: int
    verdict: Literal["go", "pivot", "stop"]
    raisons: list[str]
    demande: int
    produits: int
    ventes: int
    chiffre_affaires: int
    cout_total: int
    point_mort_mois: int | None
    roi: float
    par_client_type: list[dict]
    risques: list[str]
    hypotheses: list[dict]
    pistes: list[dict]
    innovation: int
    confiance_population: str
    scene: dict
