"""
Point d'entrée du microservice Advisory — AgriBiz Sénégal.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from shared.database import Database

from .config import settings
from .routes import router
from .seed import seed_advice_rules


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Connexion / déconnexion MongoDB au démarrage / arrêt."""
    await Database.connect(settings.mongo_connection_uri)
    db = Database.get_db(settings.DB_NAME)
    await seed_advice_rules(db)
    yield
    await Database.disconnect()


app = FastAPI(
    title="AgriBiz — Advisory Service",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(router)


@app.get("/health", tags=["Infra"])
async def health():
    """Vérification de santé du service."""
    return {"status": "ok", "service": settings.SERVICE_NAME}
