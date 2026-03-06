"""
Schémas de requête / réponse du microservice Advisory.
"""

from typing import Optional

from pydantic import BaseModel


class AdviceRequest(BaseModel):
    """Paramètres pour obtenir des conseils personnalisés."""

    capital: int
    marge_nette: float
    region: str = "Dakar"
    secteurs_actifs: list[str] = []
    season: Optional[str] = None


class AdviceItem(BaseModel):
    """Élément de conseil unique."""

    severity: str
    message: str


class AdviceResponse(BaseModel):
    """Réponse contenant la liste des conseils."""

    advices: list[AdviceItem]
