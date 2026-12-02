from pydantic import BaseModel, Field


class PopulationRequest(BaseModel):
    projet_id: str
    nom_fichier: str = Field(default="donnees.csv", max_length=120)
    contenu: str = Field(max_length=2_000_000)   # texte du fichier (JSON ou CSV)


class PopulationResponse(BaseModel):
    id: str
    source: str
    nom: str
    n: int
    colonnes: list[str]
    segments: int
    confiance: str
    avertissements: list[str]
    clients_types: list[dict]
