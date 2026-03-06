"""
Modèles de données du microservice Stock.
"""

from datetime import datetime, timezone

from pydantic import BaseModel, Field

from shared.models import PyObjectId


class StockItem(BaseModel):
    """Article en stock."""

    id: PyObjectId = Field(alias="_id", default=None)
    user_id: str
    item: str
    category: str
    quantity: float
    unit: str
    min_threshold: float = 0
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    model_config = {"populate_by_name": True, "arbitrary_types_allowed": True}


class StockMovement(BaseModel):
    """Mouvement de stock (entrée ou sortie)."""

    id: PyObjectId = Field(alias="_id", default=None)
    user_id: str
    item: str
    movement_type: str  # "entry" | "exit"
    quantity: float
    note: str = ""
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    model_config = {"populate_by_name": True, "arbitrary_types_allowed": True}
