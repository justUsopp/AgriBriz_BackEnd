"""
Schémas de requête / réponse du microservice Sector.
"""

from typing import Optional

from pydantic import BaseModel


class OpportunityResponse(BaseModel):
    """Réponse contenant une opportunité."""

    sector: str
    title: str
    description: str
    region: Optional[str] = None
    tags: list[str] = []


class OpportunityCreateRequest(BaseModel):
    """Requête de création d'une opportunité."""

    sector: str
    title: str
    description: str
    region: Optional[str] = None
    tags: list[str] = []


class SectorOpportunitiesResponse(BaseModel):
    """Opportunités regroupées par filière."""

    sector: str
    opportunities: list[OpportunityResponse]
