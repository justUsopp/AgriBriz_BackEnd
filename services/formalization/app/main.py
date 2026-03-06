"""
Point d'entrée du microservice Formalization — AgriBiz Sénégal.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from shared.database import Database

from .config import settings
from .routes import router
from .seed import seed_formalization


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Connexion / déconnexion MongoDB au démarrage / arrêt."""
    await Database.connect(settings.mongo_connection_uri)
    db = Database.get_db(settings.DB_NAME)
    await seed_formalization(db)
    yield
    await Database.disconnect()


app = FastAPI(
    title="AgriBiz — Formalization Service",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(router)


@app.get("/health", tags=["Infra"])
async def health():
    """Vérification de santé du service."""
    return {"status": "ok", "service": settings.SERVICE_NAME}
