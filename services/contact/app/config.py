"""
Configuration du microservice Contact.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from shared.config import BaseAppSettings


class ContactSettings(BaseAppSettings):
    """Paramètres spécifiques au service Contact."""

    SERVICE_NAME: str = "contact"
    PORT: int = 8008
    DB_NAME: str = "agribiz_contact"


settings = ContactSettings()
