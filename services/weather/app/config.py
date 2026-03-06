"""
Configuration du microservice Weather.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from shared.config import BaseAppSettings


class WeatherSettings(BaseAppSettings):
    """Paramètres spécifiques au service Weather."""

    SERVICE_NAME: str = "weather"
    PORT: int = 8009
    OPENWEATHER_API_KEY: str = ""

    # Coordonnées GPS des principales régions du Sénégal
    REGION_COORDS: dict = {
        "Dakar": (14.6928, -17.4467),
        "Thiès": (14.7886, -16.9260),
        "Touba": (14.8500, -15.8833),
        "Saint-Louis": (16.0326, -16.4818),
        "Ziguinchor": (12.5681, -16.2719),
    }


settings = WeatherSettings()
