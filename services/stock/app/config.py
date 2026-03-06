"""
Configuration du microservice Stock.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from shared.config import BaseAppSettings


class StockSettings(BaseAppSettings):
    """Paramètres spécifiques au service Stock."""

    SERVICE_NAME: str = "stock"
    PORT: int = 8007
    DB_NAME: str = "agribiz_stock"


settings = StockSettings()
