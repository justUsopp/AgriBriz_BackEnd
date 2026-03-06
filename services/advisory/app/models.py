"""
Modèles de données du microservice Advisory.
"""

from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, Field

from shared.models import PyObjectId


class AdviceRule(BaseModel):
    """Règle de conseil stockée en base."""

    id: PyObjectId = Field(alias="_id", default=None)
    condition_type: str
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    severity: str
    message_fr: str
    sector: Optional[str] = None
    region: Optional[str] = None
    season: Optional[str] = None
    active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    model_config = {"populate_by_name": True, "arbitrary_types_allowed": True}
