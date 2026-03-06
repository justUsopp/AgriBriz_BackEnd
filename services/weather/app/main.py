"""
Point d'entrée du microservice Weather — AgriBiz Sénégal.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from .config import settings
from .routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Pas de base de données — simple lifecycle."""
    yield


app = FastAPI(
    title="AgriBiz — Weather Service",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(router)


@app.get("/health", tags=["Infra"])
async def health():
    """Vérification de santé du service."""
    return {"status": "ok", "service": settings.SERVICE_NAME}
