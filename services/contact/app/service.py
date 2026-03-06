"""
Logique métier du microservice Contact.
"""

from datetime import datetime, timezone

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

from shared.exceptions import NotFoundError

from .schemas import ContactCreateRequest, ContactUpdateRequest


class ContactService:
    """Opérations CRUD sur le carnet de contacts."""

    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db["contacts"]

    # ------------------------------------------------------------------
    # Liste des contacts
    # ------------------------------------------------------------------

    async def list_contacts(self, user_id: str) -> list[dict]:
        """Retourner tous les contacts de l'utilisateur."""
        cursor = self.collection.find({"user_id": user_id}).sort("name", 1)
        return await cursor.to_list(length=500)

    # ------------------------------------------------------------------
    # Création
    # ------------------------------------------------------------------

    async def create_contact(self, user_id: str, data: ContactCreateRequest) -> dict:
        """Créer un nouveau contact."""
        now = datetime.now(timezone.utc)
        doc = {
            "user_id": user_id,
            **data.model_dump(),
            "created_at": now,
        }
        result = await self.collection.insert_one(doc)
        doc["_id"] = result.inserted_id
        return doc

    # ------------------------------------------------------------------
    # Mise à jour
    # ------------------------------------------------------------------

    async def update_contact(
        self, user_id: str, contact_id: str, data: ContactUpdateRequest
    ) -> dict:
        """Mettre à jour un contact existant."""
        update_data = {k: v for k, v in data.model_dump().items() if v is not None}
        if not update_data:
            raise NotFoundError("Aucun champ à mettre à jour.")

        result = await self.collection.find_one_and_update(
            {"_id": ObjectId(contact_id), "user_id": user_id},
            {"$set": update_data},
            return_document=True,
        )
        if not result:
            raise NotFoundError("Contact introuvable.")
        return result

    # ------------------------------------------------------------------
    # Suppression
    # ------------------------------------------------------------------

    async def delete_contact(self, user_id: str, contact_id: str) -> bool:
        """Supprimer un contact."""
        result = await self.collection.delete_one(
            {"_id": ObjectId(contact_id), "user_id": user_id}
        )
        if result.deleted_count == 0:
            raise NotFoundError("Contact introuvable.")
        return True
