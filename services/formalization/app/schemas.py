"""
Schémas de requête / réponse du microservice Formalization.
"""

from pydantic import BaseModel


class ChannelResponse(BaseModel):
    """Réponse contenant un canal de formalisation."""

    name: str
    cost_range: str
    delay: str
    contact: str


class StepResponse(BaseModel):
    """Réponse contenant une étape de formalisation."""

    step_number: int
    title: str
    description: str
