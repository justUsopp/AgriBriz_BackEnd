"""
Logique métier du microservice Stock.
"""

from datetime import datetime, timezone

from motor.motor_asyncio import AsyncIOMotorDatabase

from shared.exceptions import BadRequestError

from .schemas import StockEntryRequest, StockExitRequest


class StockService:
    """Opérations sur les stocks agricoles."""

    def __init__(self, db: AsyncIOMotorDatabase):
        self.items_col = db["stock_items"]
        self.movements_col = db["stock_movements"]

    # ------------------------------------------------------------------
    # Inventaire
    # ------------------------------------------------------------------

    async def get_inventory(self, user_id: str) -> list[dict]:
        """Retourner tous les articles en stock de l'utilisateur."""
        cursor = self.items_col.find({"user_id": user_id}).sort("item", 1)
        return await cursor.to_list(length=500)

    # ------------------------------------------------------------------
    # Entrée en stock
    # ------------------------------------------------------------------

    async def add_entry(self, user_id: str, data: StockEntryRequest) -> dict:
        """Créer ou mettre à jour un article + créer un mouvement d'entrée."""
        now = datetime.now(timezone.utc)

        # Upsert de l'article
        await self.items_col.update_one(
            {"user_id": user_id, "item": data.item},
            {
                "$inc": {"quantity": data.quantity},
                "$set": {
                    "category": data.category,
                    "unit": data.unit,
                    "updated_at": now,
                },
                "$setOnInsert": {
                    "user_id": user_id,
                    "item": data.item,
                    "min_threshold": 0,
                },
            },
            upsert=True,
        )

        # Mouvement
        movement = {
            "user_id": user_id,
            "item": data.item,
            "movement_type": "entry",
            "quantity": data.quantity,
            "note": data.note,
            "created_at": now,
        }
        await self.movements_col.insert_one(movement)

        return movement

    # ------------------------------------------------------------------
    # Sortie de stock
    # ------------------------------------------------------------------

    async def add_exit(self, user_id: str, data: StockExitRequest) -> dict:
        """Diminuer la quantité + créer un mouvement de sortie."""
        now = datetime.now(timezone.utc)

        # Vérifier le stock disponible
        existing = await self.items_col.find_one(
            {"user_id": user_id, "item": data.item}
        )
        if not existing or existing.get("quantity", 0) < data.quantity:
            raise BadRequestError(
                detail=f"Stock insuffisant pour « {data.item} »."
            )

        # Décrémenter
        await self.items_col.update_one(
            {"user_id": user_id, "item": data.item},
            {
                "$inc": {"quantity": -data.quantity},
                "$set": {"updated_at": now},
            },
        )

        # Mouvement
        movement = {
            "user_id": user_id,
            "item": data.item,
            "movement_type": "exit",
            "quantity": data.quantity,
            "note": data.note,
            "created_at": now,
        }
        await self.movements_col.insert_one(movement)

        return movement

    # ------------------------------------------------------------------
    # Historique des mouvements
    # ------------------------------------------------------------------

    async def get_movements(self, user_id: str, limit: int = 50) -> list[dict]:
        """Retourner les mouvements récents de l'utilisateur."""
        cursor = (
            self.movements_col.find({"user_id": user_id})
            .sort("created_at", -1)
            .limit(limit)
        )
        return await cursor.to_list(length=limit)
