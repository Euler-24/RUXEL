from fastapi import APIRouter
from ..schemas.preuves import PreuvesRequest
from ..services import dossier_service, store, terrain_service

router = APIRouter(prefix="/api")


@router.post("/preuves")
def importer_preuves(req: PreuvesRequest):
    return terrain_service.importer(req.projet_id, req.nom_fichier, req.contenu, req.exemple)


@router.delete("/projets/{projet_id}/preuves")
def retirer_preuves(projet_id: str):
    store.maj_projet(projet_id, preuves=None)
    return {"ok": True}


@router.get("/projets/{projet_id}/dossier")
def dossier(projet_id: str, simulation_id: str):
    return dossier_service.construire(projet_id, simulation_id)
