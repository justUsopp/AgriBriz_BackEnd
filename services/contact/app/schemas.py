"""
Schémas de requête / réponse du microservice Contact.
"""

from typing import Optional

from pydantic import BaseModel


class ContactResponse(BaseModel):
    """Réponse contenant un contact."""

    id: str
    name: str
    phone: str
    type: str
    region: str
    products: list[str]
    notes: str


class ContactCreateRequest(BaseModel):
    """Requête de création d'un contact."""

    name: str
    phone: str
    type: str = "fournisseur"
    region: str
    products: list[str] = []
    notes: str = ""


class ContactUpdateRequest(BaseModel):
    """Requête de mise à jour d'un contact (champs optionnels)."""

    name: Optional[str] = None
    phone: Optional[str] = None
    type: Optional[str] = None
    region: Optional[str] = None
    products: Optional[list[str]] = None
    notes: Optional[str] = None
