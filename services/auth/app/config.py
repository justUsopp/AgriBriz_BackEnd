"""
Configuration du microservice Auth.
"""

import os
import sys

# Ajouter la racine du projet au PYTHONPATH pour importer shared.*
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from shared.config import BaseAppSettings


class AuthSettings(BaseAppSettings):
    """Paramètres spécifiques au service Auth."""

    SERVICE_NAME: str = "auth"
    PORT: int = 8001
    DB_NAME: str = "agribiz_auth"


settings = AuthSettings()
