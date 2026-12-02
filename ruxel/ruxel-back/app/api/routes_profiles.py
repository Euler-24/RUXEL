from fastapi import APIRouter, Response
from ..engine import population
from ..services import profile_service

router = APIRouter(prefix="/api")


@router.get("/profiles")
def liste():
    return {"profils": profile_service.lister()}


@router.get("/profiles/{domaine}")
def detail(domaine: str):
    return profile_service.get(domaine)


@router.get("/profiles/{domaine}/population")
def population_fictive(domaine: str):
    """Résumé de la population fictive générée (clients types et statistiques par segment)."""
    return profile_service.get(domaine)["population_fictive"]


@router.get("/profiles/{domaine}/population.csv")
def population_csv(domaine: str):
    """La base fictive complète, une ligne par client (graine fixe)."""
    return Response(population.csv_texte(profile_service.get(domaine)), media_type="text/csv",
                    headers={"Content-Disposition": f"attachment; filename=population-{domaine}.csv"})
