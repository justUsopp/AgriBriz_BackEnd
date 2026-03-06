"""
Routes HTTP du microservice Stock.
"""

from fastapi import APIRouter, Depends, Query

from shared.auth import get_current_user
from shared.database import Database
from shared.models import APIResponse

from .config import settings
from .schemas import (
    StockEntryRequest,
    StockExitRequest,
    StockItemResponse,
    StockMovementResponse,
)
from .service import StockService

router = APIRouter(prefix="", tags=["Stock"])


# ---------------------------------------------------------------------------
# Dépendances
# ---------------------------------------------------------------------------

def get_db():
    """Retourner le handle de la base stock."""
    return Database.get_db(settings.DB_NAME)


def get_stock_service(db=Depends(get_db)) -> StockService:
    """Instancier le service Stock avec la base injectée."""
    return StockService(db)


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.get("/inventory", response_model=APIResponse)
async def get_inventory(
    current_user: dict = Depends(get_current_user),
    svc: StockService = Depends(get_stock_service),
):
    """Retourner l'inventaire complet de l'utilisateur."""
    items = await svc.get_inventory(current_user["sub"])
    data = [
        StockItemResponse(
            item=it["item"],
            category=it["category"],
            quantity=it["quantity"],
            unit=it["unit"],
            min_threshold=it.get("min_threshold", 0),
        ).model_dump()
        for it in items
    ]
    return APIResponse(data=data)


@router.post("/entry", response_model=APIResponse)
async def add_entry(
    data: StockEntryRequest,
    current_user: dict = Depends(get_current_user),
    svc: StockService = Depends(get_stock_service),
):
    """Enregistrer une entrée en stock."""
    movement = await svc.add_entry(current_user["sub"], data)
    return APIResponse(data={"item": movement["item"], "quantity": movement["quantity"]}, message="Entrée enregistrée")


@router.post("/exit", response_model=APIResponse)
async def add_exit(
    data: StockExitRequest,
    current_user: dict = Depends(get_current_user),
    svc: StockService = Depends(get_stock_service),
):
    """Enregistrer une sortie de stock."""
    movement = await svc.add_exit(current_user["sub"], data)
    return APIResponse(data={"item": movement["item"], "quantity": movement["quantity"]}, message="Sortie enregistrée")


@router.get("/history", response_model=APIResponse)
async def get_history(
    limit: int = Query(50, ge=1, le=200, description="Nombre max de mouvements"),
    current_user: dict = Depends(get_current_user),
    svc: StockService = Depends(get_stock_service),
):
    """Retourner l'historique des mouvements de stock."""
    movements = await svc.get_movements(current_user["sub"], limit)
    data = [
        StockMovementResponse(
            item=m["item"],
            movement_type=m["movement_type"],
            quantity=m["quantity"],
            note=m.get("note", ""),
            created_at=m["created_at"],
        ).model_dump()
        for m in movements
    ]
    return APIResponse(data=data)
