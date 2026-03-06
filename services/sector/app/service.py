"""
Logique métier du microservice Sector.
"""

from motor.motor_asyncio import AsyncIOMotorDatabase

from .schemas import OpportunityCreateRequest


class SectorService:
    """Opérations sur les opportunités par filière."""

    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db["opportunities"]

    # ------------------------------------------------------------------
    # Toutes les opportunités
    # ------------------------------------------------------------------

    async def get_all_opportunities(self) -> list[dict]:
        """Retourner toutes les opportunités."""
        cursor = self.collection.find().sort("sector", 1)
        return await cursor.to_list(length=200)

    # ------------------------------------------------------------------
    # Opportunités par filière
    # ------------------------------------------------------------------

    async def get_by_sector(self, sector: str) -> list[dict]:
        """Retourner les opportunités d'une filière donnée."""
        cursor = self.collection.find({"sector": sector}).sort("title", 1)
        return await cursor.to_list(length=100)

    # ------------------------------------------------------------------
    # Création d'une opportunité
    # ------------------------------------------------------------------

    async def create_opportunity(self, data: OpportunityCreateRequest) -> str:
        """Insérer une nouvelle opportunité et retourner son id."""
        from datetime import datetime, timezone

        doc = {
            **data.model_dump(),
            "created_at": datetime.now(timezone.utc),
        }
        result = await self.collection.insert_one(doc)
        return str(result.inserted_id)
