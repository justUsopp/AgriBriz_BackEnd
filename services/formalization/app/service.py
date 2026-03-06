"""
Logique métier du microservice Formalization.
"""

from motor.motor_asyncio import AsyncIOMotorDatabase


class FormalizationService:
    """Opérations sur les canaux et étapes de formalisation."""

    def __init__(self, db: AsyncIOMotorDatabase):
        self.channels_col = db["channels"]
        self.steps_col = db["steps"]

    # ------------------------------------------------------------------
    # Canaux de formalisation
    # ------------------------------------------------------------------

    async def get_channels(self) -> list[dict]:
        """Retourner tous les canaux de formalisation."""
        cursor = self.channels_col.find().sort("name", 1)
        return await cursor.to_list(length=50)

    # ------------------------------------------------------------------
    # Étapes de formalisation
    # ------------------------------------------------------------------

    async def get_steps(self) -> list[dict]:
        """Retourner toutes les étapes de formalisation ordonnées."""
        cursor = self.steps_col.find().sort("step_number", 1)
        return await cursor.to_list(length=50)
