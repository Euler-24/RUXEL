from fastapi import APIRouter, Depends
from ..errors import AppError
from ..engine import innovation
from ..schemas.projet import AnalyzeIA, AnalyzeRequest, AnalyzeResponse, OriginaliteIA, OriginaliteResponse, ProjetRef
from ..schemas.variantes import Variante, VariantePatch, VariantesResponse
from ..services import fallback, claude_service, profile_service, store
from .limite import limite_ia

router = APIRouter(prefix="/api")


@router.post("/analyze", response_model=AnalyzeResponse, dependencies=[Depends(limite_ia)])
def analyser(req: AnalyzeRequest):
    domaines = profile_service.domaines()

    def verifier(o):  # Claude choisit parmi les profils existants
        if o["domaine"] not in domaines:
            raise ValueError("domaine hors liste")
        return o

    res = claude_service.generer("analyze", {"DOMAINES": ", ".join(domaines), "DESCRIPTION": req.description, "PAYS": req.pays},
                                 AnalyzeIA, lambda: fallback.analyze(req.description, req.pays), verifier)
    if res["domaine"] not in domaines:
        res["domaine"] = "general"
    pid = store.creer_projet(description=req.description, pays=req.pays, budget=req.budget, domaine=res["domaine"])
    return {"projet_id": pid, **res}


@router.post("/originality", response_model=OriginaliteResponse, dependencies=[Depends(limite_ia)])
def originalite(req: ProjetRef):
    p = store.get_projet(req.projet_id)
    ia = claude_service.generer("originality", {"DESCRIPTION": p["description"], "PAYS": p["pays"]}, OriginaliteIA,
                                lambda: fallback.originality(p["description"]))
    # l'IA constate (solutions, fonctionnalités) ; le score est calculé ici avec le barème fixe
    res = OriginaliteResponse(**innovation.construire(ia["solutions"], ia["fonctionnalites"], ia["conseil"])).model_dump()
    store.maj_projet(req.projet_id, originalite=res)
    return res


@router.post("/variants", response_model=VariantesResponse, dependencies=[Depends(limite_ia)])
def variantes(req: ProjetRef):
    p = store.get_projet(req.projet_id)
    res = claude_service.generer("variants", {"DOMAINE": p["domaine"], "DESCRIPTION": p["description"], "PAYS": p["pays"], "BUDGET": p["budget"]},
                                 VariantesResponse, lambda: fallback.variants(p["description"]))
    store.maj_projet(req.projet_id, variantes=res["variantes"])
    return res


@router.patch("/variants/{variante_id}", response_model=Variante)
def corriger(variante_id: str, patch: VariantePatch, projet_id: str | None = None):
    pid, v = store.trouver_variante(variante_id, projet_id)
    if v is None:
        raise AppError("VARIANTE_INTROUVABLE", "Variante introuvable.", 404)
    v.update({k: x for k, x in patch.model_dump().items() if x is not None})
    store.maj_projet(pid, variantes=store.get_projet(pid)["variantes"])
    return v
