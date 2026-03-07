"""
Configuration de base partagée.
Chaque microservice hérite de BaseAppSettings et ajoute ses propres champs.

MongoDB Atlas Free (M0) en production, MongoDB local en développement.
  - MONGO_URI → URI MongoDB Atlas (mongodb+srv://...) ou local
"""

from pydantic_settings import BaseSettings


class BaseAppSettings(BaseSettings):
    """Paramètres communs à tous les services."""

    # ---------- MongoDB Atlas ----------
    # En production : URI Atlas  mongodb+srv://agribiz_app:<db_password>@cluster0.i9evbn9.mongodb.net/
    # En local :      mongodb://localhost:27017
    MONGO_URI: str = "mongodb://localhost:27017"

    # Préfixe des bases de données (chaque service ajoute son propre suffixe).
    # Atlas Free M0 = 512 MB partagés → on préfixe pour isoler les services.
    MONGO_DB_PREFIX: str = "agribiz"

    @property
    def mongo_connection_uri(self) -> str:
        """URI de connexion effective."""
        return self.MONGO_URI

    # ---------- JWT ----------
    JWT_SECRET: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # ---------- App ----------
    DEBUG: bool = True

    # Port du service (8000 par défaut, surchargé par chaque microservice)
    PORT: int = 8000

    # Identifiant du service (surchargé par chaque microservice)
    SERVICE_NAME: str = "agribiz"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}
