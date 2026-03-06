"""
Modèles de données du microservice Formalization.
"""

from datetime import datetime, timezone

from pydantic import BaseModel, Field

from shared.models import PyObjectId


class FormalizationChannel(BaseModel):
    """Canal de formalisation (ex. RCCM, APIX, etc.)."""

    id: PyObjectId = Field(alias="_id", default=None)
    name: str
    cost_range: str
    delay: str
    contact: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    model_config = {"populate_by_name": True, "arbitrary_types_allowed": True}


class FormalizationStep(BaseModel):
    """Étape de formalisation d'une entreprise agricole."""

    id: PyObjectId = Field(alias="_id", default=None)
    step_number: int
    title: str
    description: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    model_config = {"populate_by_name": True, "arbitrary_types_allowed": True}
