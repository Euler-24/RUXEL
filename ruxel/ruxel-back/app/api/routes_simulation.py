from fastapi import APIRouter, BackgroundTasks
from ..schemas.simulation import PreviewRequest, PreviewResponse, ResultatSimulation, SimulateRequest
from ..services import simulation_service as svc

router = APIRouter(prefix="/api")


@router.post("/preview", response_model=PreviewResponse)
def apercu(req: PreviewRequest):
    return svc.apercu(req)


@router.post("/simulate")
def simuler(req: SimulateRequest, taches: BackgroundTasks):
    sid = svc.creer(req)
    taches.add_task(svc.executer, sid)
    return {"simulation_id": sid}


@router.get("/simulations/{sim_id}")
def etat(sim_id: str):
    return svc.etat(sim_id)


@router.get("/simulations/{sim_id}/resultat", response_model=ResultatSimulation)
def resultat(sim_id: str):
    return svc.resultat(sim_id)
