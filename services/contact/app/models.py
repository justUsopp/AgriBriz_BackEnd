"""
Modèles de données du microservice Contact.
"""

from datetime import datetime, timezone

from pydantic import BaseModel, Field

from shared.models import PyObjectId


class Contact(BaseModel):
    """Contact du carnet (fournisseur, client, partenaire, etc.)."""

    id: PyObjectId = Field(alias="_id", default=None)
    user_id: str
    name: str
    phone: str
    type: str
    region: str
    products: list[str] = []
    notes: str = ""
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    model_config = {"populate_by_name": True, "arbitrary_types_allowed": True}
