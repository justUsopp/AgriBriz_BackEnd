"""
Modèles de données internes pour le service Auth.
"""

from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, Field

from shared.models import PyObjectId


class UserInDB(BaseModel):
    """Représentation d'un utilisateur stocké en base MongoDB."""

    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    email: str
    phone: str
    password_hash: str
    full_name: str
    role: str = "exploitant"
    region: str = "Dakar"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    model_config = {"populate_by_name": True, "arbitrary_types_allowed": True}
