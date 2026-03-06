"""
Configuration du microservice Advisory.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from shared.config import BaseAppSettings


class AdvisorySettings(BaseAppSettings):
    """Paramètres spécifiques au service Advisory."""

    SERVICE_NAME: str = "advisory"
    PORT: int = 8006
    DB_NAME: str = "agribiz_advisory"


settings = AdvisorySettings()
