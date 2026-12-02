from fastapi import APIRouter
from ..schemas.population import PopulationRequest, PopulationResponse
from ..services import population_service, profile_service, store

router = APIRouter(prefix="/api")


@router.post("/population", response_model=PopulationResponse)
def importer(req: PopulationRequest):
    projet = store.get_projet(req.projet_id)
    return population_service.importer(req.projet_id, req.nom_fichier, req.contenu, profile_service.get(projet["domaine"]))
