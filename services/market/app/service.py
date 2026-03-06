"""
Logique métier du microservice Market.
"""

from motor.motor_asyncio import AsyncIOMotorDatabase

from .schemas import PriceCreateRequest


class MarketService:
    """Opérations sur les prix du marché."""

    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db["market_prices"]

    # ------------------------------------------------------------------
    # Prix par région (dernier prix par produit)
    # ------------------------------------------------------------------

    async def get_prices_by_region(self, region: str) -> list[dict]:
        """Retourner le dernier prix de chaque produit pour une région."""
        pipeline = [
            {"$match": {"region": region}},
            {"$sort": {"recorded_at": -1}},
            {
                "$group": {
                    "_id": "$product",
                    "product": {"$first": "$product"},
                    "region": {"$first": "$region"},
                    "price": {"$first": "$price"},
                    "unit": {"$first": "$unit"},
                    "recorded_at": {"$first": "$recorded_at"},
                }
            },
        ]
        cursor = self.collection.aggregate(pipeline)
        return await cursor.to_list(length=100)

    # ------------------------------------------------------------------
    # Historique des prix
    # ------------------------------------------------------------------

    async def get_price_history(
        self, product: str, region: str, limit: int = 30
    ) -> list[dict]:
        """Retourner l'historique des prix d'un produit dans une région."""
        cursor = (
            self.collection.find({"product": product, "region": region})
            .sort("recorded_at", -1)
            .limit(limit)
        )
        return await cursor.to_list(length=limit)

    # ------------------------------------------------------------------
    # Création d'un prix
    # ------------------------------------------------------------------

    async def create_or_update_price(self, data: PriceCreateRequest) -> str:
        """Insérer un nouveau relevé de prix et retourner son id."""
        from datetime import datetime, timezone

        doc = {
            **data.model_dump(),
            "source": "admin",
            "recorded_at": datetime.now(timezone.utc),
        }
        result = await self.collection.insert_one(doc)
        return str(result.inserted_id)

    # ------------------------------------------------------------------
    # Liste des produits distincts
    # ------------------------------------------------------------------

    async def get_products(self) -> list[str]:
        """Retourner la liste des produits distincts."""
        return await self.collection.distinct("product")
