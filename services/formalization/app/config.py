"""
Configuration du microservice Formalization.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from shared.config import BaseAppSettings


class FormalizationSettings(BaseAppSettings):
    """Paramètres spécifiques au service Formalization."""

    SERVICE_NAME: str = "formalization"
    PORT: int = 8005
    DB_NAME: str = "agribiz_formal"


settings = FormalizationSettings()
