"""
Logique métier du service Auth.
"""

from datetime import datetime, timezone

import bcrypt
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

from shared.auth import create_access_token, create_refresh_token
from shared.exceptions import ConflictError, NotFoundError, UnauthorizedError

from .schemas import RegisterRequest, UpdateProfileRequest


class AuthService:
    """Opérations d'authentification et de gestion utilisateur."""

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self.collection = db["users"]

    # ------------------------------------------------------------------
    # Inscription
    # ------------------------------------------------------------------
    async def register(self, data: RegisterRequest) -> dict:
        """Créer un nouvel utilisateur après vérification d'unicité de l'email."""
        existing = await self.collection.find_one({"email": data.email})
        if existing:
            raise ConflictError(detail="Un compte avec cet email existe déjà")

        password_hash = bcrypt.hashpw(
            data.password.encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8")

        now = datetime.now(timezone.utc)
        user_doc = {
            "email": data.email,
            "phone": data.phone,
            "password_hash": password_hash,
            "full_name": data.full_name,
            "role": "exploitant",
            "region": data.region,
            "created_at": now,
            "updated_at": now,
        }

        result = await self.collection.insert_one(user_doc)
        user_doc["_id"] = str(result.inserted_id)
        return user_doc

    # ------------------------------------------------------------------
    # Connexion
    # ------------------------------------------------------------------
    async def authenticate(self, email: str, password: str) -> dict:
        """Vérifier les identifiants et renvoyer le document utilisateur."""
        user = await self.collection.find_one({"email": email})
        if not user:
            raise UnauthorizedError(detail="Email ou mot de passe incorrect")

        if not bcrypt.checkpw(
            password.encode("utf-8"),
            user["password_hash"].encode("utf-8"),
        ):
            raise UnauthorizedError(detail="Email ou mot de passe incorrect")

        user["_id"] = str(user["_id"])
        return user

    # ------------------------------------------------------------------
    # Lecture profil
    # ------------------------------------------------------------------
    async def get_user_by_id(self, user_id: str) -> dict:
        """Récupérer un utilisateur par son _id."""
        user = await self.collection.find_one({"_id": ObjectId(user_id)})
        if not user:
            raise NotFoundError(detail="Utilisateur introuvable")
        user["_id"] = str(user["_id"])
        return user

    # ------------------------------------------------------------------
    # Mise à jour profil
    # ------------------------------------------------------------------
    async def update_profile(self, user_id: str, data: UpdateProfileRequest) -> dict:
        """Mettre à jour les champs modifiables du profil."""
        update_fields = {k: v for k, v in data.model_dump().items() if v is not None}
        update_fields["updated_at"] = datetime.now(timezone.utc)

        await self.collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": update_fields},
        )

        return await self.get_user_by_id(user_id)
