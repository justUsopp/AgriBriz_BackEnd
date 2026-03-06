"""
Routes HTTP du microservice Finance.
"""

from fastapi import APIRouter, Depends, Query

from shared.auth import get_current_user
from shared.database import Database
from shared.models import APIResponse

from .config import settings
from .schemas import (
    DashboardResponse,
    InvestmentPlanRequest,
    InvestmentPlanResponse,
    ReferentielResponse,
    SimulationRequest,
)
from .models import BudgetMensuel
from .service import FinanceService

router = APIRouter(prefix="", tags=["Finance"])


# ---------------------------------------------------------------------------
# Dépendances
# ---------------------------------------------------------------------------

def get_db():
    """Retourner le handle de la base finance."""
    return Database.get_db(settings.DB_NAME)


def get_finance_service(db=Depends(get_db)) -> FinanceService:
    """Instancier le service Finance avec la base injectée."""
    return FinanceService(db)


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.get("/dashboard", response_model=APIResponse)
async def dashboard(
    capital: int = Query(..., description="Capital initial en FCFA"),
    secteurs: str = Query(..., description="Secteurs actifs séparés par des virgules"),
    alimentation: int = Query(0),
    semences: int = Query(0),
    main_oeuvre: int = Query(0),
    equipement: int = Query(0),
    autres: int = Query(0),
    svc: FinanceService = Depends(get_finance_service),
):
    """Tableau de bord financier rapide (GET)."""
    secteurs_actifs = [s.strip() for s in secteurs.split(",") if s.strip()]
    budget = BudgetMensuel(
        alimentation=alimentation,
        semences=semences,
        main_oeuvre=main_oeuvre,
        equipement=equipement,
        autres=autres,
    )
    result = await svc.compute_dashboard(capital, secteurs_actifs, budget)
    return APIResponse(data=result.model_dump())


@router.post("/simulation", response_model=APIResponse)
async def simulation(
    data: SimulationRequest,
    svc: FinanceService = Depends(get_finance_service),
    current_user: dict = Depends(get_current_user),
):
    """Lancer une simulation complète et sauvegarder le snapshot."""
    result = await svc.compute_dashboard(data.capital, data.secteurs_actifs, data.budget)
    snapshot_id = await svc.save_snapshot(current_user["sub"], result.model_dump())
    return APIResponse(
        data={**result.model_dump(), "snapshot_id": snapshot_id},
        message="Simulation enregistrée",
    )


@router.get("/referentiel", response_model=APIResponse)
async def referentiel(svc: FinanceService = Depends(get_finance_service)):
    """Référentiel des indicateurs financiers par secteur."""
    items = await svc.get_referentiel()
    return APIResponse(data=ReferentielResponse(items=items).model_dump())


@router.get("/investment-plan", response_model=APIResponse)
async def investment_plan_get(
    capital: int = Query(..., description="Capital initial en FCFA"),
    secteurs: str = Query(..., description="Secteurs actifs séparés par des virgules"),
    svc: FinanceService = Depends(get_finance_service),
):
    """Générer un plan d'investissement (GET)."""
    secteurs_actifs = [s.strip() for s in secteurs.split(",") if s.strip()]
    postes = await svc.compute_investment_plan(capital, secteurs_actifs)
    return APIResponse(
        data=InvestmentPlanResponse(capital=capital, postes=postes).model_dump(),
    )


@router.post("/investment-plan", response_model=APIResponse)
async def investment_plan_post(
    data: InvestmentPlanRequest,
    svc: FinanceService = Depends(get_finance_service),
    current_user: dict = Depends(get_current_user),
):
    """Générer et sauvegarder un plan d'investissement (POST)."""
    postes = await svc.compute_investment_plan(data.capital, data.secteurs_actifs)
    plan_id = await svc.save_investment_plan(
        current_user["sub"], data.capital, postes
    )
    return APIResponse(
        data={
            **InvestmentPlanResponse(capital=data.capital, postes=postes).model_dump(),
            "plan_id": plan_id,
        },
        message="Plan d'investissement enregistré",
    )


@router.get("/history", response_model=APIResponse)
async def history(
    current_user: dict = Depends(get_current_user),
    svc: FinanceService = Depends(get_finance_service),
    limit: int = Query(12, ge=1, le=100),
):
    """Historique des simulations de l'utilisateur connecté."""
    snapshots = await svc.get_history(current_user["sub"], limit=limit)
    return APIResponse(data=snapshots)
