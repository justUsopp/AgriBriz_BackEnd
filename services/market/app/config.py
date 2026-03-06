"""
Configuration du microservice Market.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from shared.config import BaseAppSettings


class MarketSettings(BaseAppSettings):
    """Paramètres spécifiques au service Market."""

    SERVICE_NAME: str = "market"
    PORT: int = 8003
    DB_NAME: str = "agribiz_market"


settings = MarketSettings()
