"""
Schémas de requête / réponse du microservice Market.
"""

from datetime import datetime

from pydantic import BaseModel


class PriceResponse(BaseModel):
    """Réponse contenant le prix d'un produit."""

    product: str
    region: str
    price: int
    unit: str
    recorded_at: datetime


class PriceCreateRequest(BaseModel):
    """Requête de création / mise à jour d'un prix."""

    product: str
    region: str
    price: int
    unit: str = "kg"


class PriceHistoryQuery(BaseModel):
    """Paramètres de requête pour l'historique des prix."""

    product: str
    region: str
    limit: int = 30


class ProductListResponse(BaseModel):
    """Liste des produits disponibles."""

    products: list[str]
