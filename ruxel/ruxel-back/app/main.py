from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from .api import routes_analyse, routes_investisseur, routes_population, routes_profiles, routes_simulation
from .config import config
from .errors import AppError, corps
from .services import profile_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    profile_service.charger_tous()   # profil invalide = pas de démarrage
    yield


app = FastAPI(title="Ruxel API", version="0.1.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=[config.front_url], allow_methods=["*"], allow_headers=["*"])
for r in (routes_profiles.router, routes_analyse.router, routes_population.router, routes_investisseur.router, routes_simulation.router):
    app.include_router(r)


@app.get("/api/health")
def health():
    return {"statut": "ok", "mode_secours": config.mode_secours}


@app.exception_handler(AppError)
async def _app_error(_: Request, e: AppError):
    return JSONResponse(corps(e.code, e.message), status_code=e.status)


@app.exception_handler(RequestValidationError)
async def _validation(_: Request, e: RequestValidationError):
    for err in e.errors():
        loc = err.get("loc", ())
        if "description" in loc and err["type"] in ("string_too_short", "missing"):
            return JSONResponse(corps("DESCRIPTION_TROP_COURTE", "Décrivez votre idée en 20 caractères au moins."), status_code=422)
        if "description" in loc and err["type"] == "string_too_long":
            return JSONResponse(corps("DESCRIPTION_TROP_LONGUE", "Description limitée à 2000 caractères."), status_code=422)
        if "contenu" in loc and err["type"] == "string_too_long":
            return JSONResponse(corps("FICHIER_TROP_GRAND", "Fichier trop volumineux (2 Mo maximum)."), status_code=413)
        if "budget" in loc:
            return JSONResponse(corps("BUDGET_INVALIDE", "Le budget doit être un nombre positif."), status_code=422)
    return JSONResponse(corps("DONNEES_INVALIDES", "Les données envoyées sont invalides."), status_code=422)


@app.exception_handler(Exception)
async def _inconnue(_: Request, e: Exception):
    return JSONResponse(corps("ERREUR_SERVEUR", "Une erreur est survenue. Réessayez."), status_code=500)
