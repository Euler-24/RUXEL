from pydantic import BaseModel, Field


class PreuvesRequest(BaseModel):
    projet_id: str
    nom_fichier: str = Field(default="terrain.csv", max_length=120)
    contenu: str = Field(max_length=2_000_000)
    exemple: bool = False        # vrai = données d'exemple fictives (bandeau d'alerte sur la page investisseur)
