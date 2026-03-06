"""
API Gateway — Configuration.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from shared.config import BaseAppSettings


class GatewaySettings(BaseAppSettings):
    SERVICE_NAME: str = "gateway"
    PORT: int = 8000

    # URLs des services internes
    AUTH_SERVICE_URL: str = "http://localhost:8001"
    FINANCE_SERVICE_URL: str = "http://localhost:8002"
    MARKET_SERVICE_URL: str = "http://localhost:8003"
    SECTOR_SERVICE_URL: str = "http://localhost:8004"
    FORMALIZATION_SERVICE_URL: str = "http://localhost:8005"
    ADVISORY_SERVICE_URL: str = "http://localhost:8006"
    STOCK_SERVICE_URL: str = "http://localhost:8007"
    CONTACT_SERVICE_URL: str = "http://localhost:8008"
    WEATHER_SERVICE_URL: str = "http://localhost:8009"


settings = GatewaySettings()
