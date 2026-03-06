"""
Schémas de requête / réponse du microservice Stock.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class StockItemResponse(BaseModel):
    """Réponse contenant un article en stock."""

    item: str
    category: str
    quantity: float
    unit: str
    min_threshold: float


class StockEntryRequest(BaseModel):
    """Requête d'entrée en stock."""

    item: str
    category: str
    quantity: float
    unit: str
    note: str = ""


class StockExitRequest(BaseModel):
    """Requête de sortie de stock."""

    item: str
    quantity: float
    note: str = ""


class StockMovementResponse(BaseModel):
    """Réponse contenant un mouvement de stock."""

    item: str
    movement_type: str
    quantity: float
    note: str
    created_at: datetime
