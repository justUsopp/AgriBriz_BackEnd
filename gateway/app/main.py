"""
API Gateway — Application FastAPI principale.
Point d'entrée unique : toutes les requêtes passent par ici.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    yield
    # Shutdown


app = FastAPI(
    title="AgriBiz Sénégal — API Gateway",
    description="Point d'entrée unique vers les microservices AgriBiz.",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — autoriser le front-end
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restreindre en production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "ok", "service": settings.SERVICE_NAME}
