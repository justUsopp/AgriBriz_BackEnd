"""
Modèles de données du microservice Market.
"""

from datetime import datetime, timezone

from pydantic import BaseModel, Field

from shared.models import PyObjectId


class MarketPrice(BaseModel):
    """Prix d'un produit sur le marché."""

    id: PyObjectId = Field(alias="_id", default=None)
    product: str
    region: str
    price: int
    unit: str
    source: str = "admin"
    recorded_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    model_config = {"populate_by_name": True, "arbitrary_types_allowed": True}
