"""
Configuration du microservice Finance.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from shared.config import BaseAppSettings


class FinanceSettings(BaseAppSettings):
    """Paramètres spécifiques au service Finance."""

    SERVICE_NAME: str = "finance"
    PORT: int = 8002
    DB_NAME: str = "agribiz_finance"

    # Taux de revenus estimés par secteur (ratio du capital investi)
    TAUX_REVENUS: dict = {
        "Volailles": 0.40,
        "Bétail": 0.35,
        "Maraîchage": 0.45,
    }


settings = FinanceSettings()
