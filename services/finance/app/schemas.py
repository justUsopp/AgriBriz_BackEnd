"""
Schémas de requêtes / réponses du microservice Finance.
"""

from pydantic import BaseModel

from .models import BudgetMensuel


# ---------------------------------------------------------------------------
# Requêtes
# ---------------------------------------------------------------------------

class SimulationRequest(BaseModel):
    """Corps de la requête POST /simulation."""

    capital: int
    secteurs_actifs: list[str]
    budget: BudgetMensuel


class InvestmentPlanRequest(BaseModel):
    """Corps de la requête POST /investment-plan."""

    capital: int
    secteurs_actifs: list[str]


# ---------------------------------------------------------------------------
# Réponses
# ---------------------------------------------------------------------------

class DashboardResponse(BaseModel):
    """Réponse du tableau de bord financier."""

    capital: int
    couts_mensuels: int
    revenus_estimes: float
    marge_nette: float
    roi_mois: float | None = None
    secteurs_actifs: list[str]


class ReferentielItem(BaseModel):
    """Indicateurs financiers pour un secteur donné."""

    secteur: str
    investissement: int
    cout_mensuel: int
    revenu_mensuel: float
    marge_nette: float


class ReferentielResponse(BaseModel):
    """Liste complète du référentiel sectoriel."""

    items: list[ReferentielItem]


class InvestmentPlanResponse(BaseModel):
    """Réponse d'un plan d'investissement."""

    capital: int
    postes: list[dict]
