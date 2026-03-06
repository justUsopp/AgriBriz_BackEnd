"""
Configuration du microservice Sector.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from shared.config import BaseAppSettings


class SectorSettings(BaseAppSettings):
    """Paramètres spécifiques au service Sector."""

    SERVICE_NAME: str = "sector"
    PORT: int = 8004
    DB_NAME: str = "agribiz_sector"


settings = SectorSettings()
