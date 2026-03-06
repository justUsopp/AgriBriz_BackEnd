"""
Modèles de données du microservice Sector.
"""

from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, Field

from shared.models import PyObjectId


class Opportunity(BaseModel):
    """Opportunité d'investissement dans une filière agricole."""

    id: PyObjectId = Field(alias="_id", default=None)
    sector: str
    title: str
    description: str
    region: Optional[str] = None
    tags: list[str] = []
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    model_config = {"populate_by_name": True, "arbitrary_types_allowed": True}
