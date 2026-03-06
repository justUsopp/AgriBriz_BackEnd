"""
Connexion asynchrone à MongoDB via Motor.
Compatible MongoDB Atlas Free (M0) et MongoDB local.

Chaque microservice importe Database et appelle connect/disconnect
dans ses événements lifespan FastAPI.
"""

import logging

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

logger = logging.getLogger("agribiz.database")


class Database:
    """Singleton de connexion MongoDB partagé."""

    client: AsyncIOMotorClient | None = None

    @classmethod
    async def connect(cls, uri: str) -> None:
        """Ouvrir la connexion Motor (compatible Atlas et local).

        Atlas nécessite TLS (activé par défaut avec ``mongodb+srv://``).
        On ajoute des timeouts raisonnables pour éviter les blocages
        en cas de mauvais réseau.
        """
        cls.client = AsyncIOMotorClient(
            uri,
            # ── Timeouts ──
            serverSelectionTimeoutMS=5000,  # 5 s pour trouver un nœud
            connectTimeoutMS=10000,         # 10 s pour se connecter
            socketTimeoutMS=20000,          # 20 s par opération réseau
            # ── Pool de connexions ──
            maxPoolSize=10,                 # Atlas Free M0 = 500 max
            minPoolSize=1,
            # ── Écriture fiable ──
            retryWrites=True,
            retryReads=True,
            w="majority",
        )

        # Vérifier que la connexion fonctionne
        try:
            await cls.client.admin.command("ping")
            logger.info("✅ Connexion MongoDB établie.")
        except Exception as exc:
            logger.error("❌ Impossible de se connecter à MongoDB : %s", exc)
            raise

    @classmethod
    async def disconnect(cls) -> None:
        """Fermer la connexion Motor."""
        if cls.client:
            cls.client.close()
            logger.info("🔌 Connexion MongoDB fermée.")

    @classmethod
    def get_db(cls, db_name: str) -> AsyncIOMotorDatabase:
        """Retourner un handle vers la base *db_name*."""
        if cls.client is None:
            raise RuntimeError("Database not connected. Call Database.connect() first.")
        return cls.client[db_name]
