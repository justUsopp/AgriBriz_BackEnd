"""
Modèles Pydantic du microservice Finance.
"""

from datetime import datetime, timezone

from pydantic import BaseModel, Field

from shared.models import PyObjectId


# ---------------------------------------------------------------------------
# Budget mensuel (sous-modèle embarqué)
# ---------------------------------------------------------------------------

class BudgetMensuel(BaseModel):
    """Ventilation des coûts mensuels."""

    alimentation: int = 0
    semences: int = 0
    main_oeuvre: int = 0
    equipement: int = 0
    autres: int = 0


# ---------------------------------------------------------------------------
# Snapshot financier (persisté en base)
# ---------------------------------------------------------------------------

class FinancialSnapshot(BaseModel):
    """Résultat d'une simulation financière enregistrée."""

    id: PyObjectId = Field(alias="_id", default=None)
    user_id: str
    capital: int
    secteurs_actifs: list[str]
    couts_mensuels: BudgetMensuel
    revenus_estimes: float
    marge_nette: float
    roi_mois: float | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    model_config = {"populate_by_name": True, "arbitrary_types_allowed": True}


# ---------------------------------------------------------------------------
# Plan d'investissement (persisté en base)
# ---------------------------------------------------------------------------

class InvestmentPlan(BaseModel):
    """Plan d'allocation du capital."""

    id: PyObjectId = Field(alias="_id", default=None)
    user_id: str
    capital: int
    postes: list[dict]  # [{"name": str, "amount": int, "priority": int}, ...]
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    model_config = {"populate_by_name": True, "arbitrary_types_allowed": True}
