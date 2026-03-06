"""
Logique métier du microservice Finance.
"""

from motor.motor_asyncio import AsyncIOMotorDatabase

from .config import settings
from .models import BudgetMensuel
from .schemas import DashboardResponse, ReferentielItem


class FinanceService:
    """Opérations financières : simulations, référentiel, plans d'investissement."""

    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.snapshots = db["financial_snapshots"]
        self.plans = db["investment_plans"]

    # ------------------------------------------------------------------
    # Dashboard / simulation
    # ------------------------------------------------------------------

    async def compute_dashboard(
        self,
        capital: int,
        secteurs_actifs: list[str],
        budget: BudgetMensuel,
    ) -> DashboardResponse:
        """Calculer les indicateurs financiers à partir du capital et du budget."""
        total_couts = (
            budget.alimentation
            + budget.semences
            + budget.main_oeuvre
            + budget.equipement
            + budget.autres
        )
        revenus = sum(
            capital * settings.TAUX_REVENUS[s]
            for s in secteurs_actifs
            if s in settings.TAUX_REVENUS
        )
        marge = revenus - total_couts
        roi = round(capital / marge, 2) if marge > 0 else None

        return DashboardResponse(
            capital=capital,
            couts_mensuels=total_couts,
            revenus_estimes=round(revenus, 2),
            marge_nette=round(marge, 2),
            roi_mois=roi,
            secteurs_actifs=secteurs_actifs,
        )

    # ------------------------------------------------------------------
    # Persistance snapshot
    # ------------------------------------------------------------------

    async def save_snapshot(self, user_id: str, dashboard_data: dict) -> str:
        """Enregistrer un snapshot financier en base et retourner son id."""
        doc = {
            "user_id": user_id,
            **dashboard_data,
        }
        result = await self.snapshots.insert_one(doc)
        return str(result.inserted_id)

    # ------------------------------------------------------------------
    # Référentiel sectoriel
    # ------------------------------------------------------------------

    async def get_referentiel(self) -> list[ReferentielItem]:
        """Retourner les indicateurs de référence par secteur."""
        base = 1_000_000
        cout = 250_000
        items: list[ReferentielItem] = []

        for secteur, taux in settings.TAUX_REVENUS.items():
            revenu = base * taux
            marge = revenu - cout
            items.append(
                ReferentielItem(
                    secteur=secteur,
                    investissement=base,
                    cout_mensuel=cout,
                    revenu_mensuel=round(revenu, 2),
                    marge_nette=round(marge, 2),
                )
            )
        return items

    # ------------------------------------------------------------------
    # Plan d'investissement
    # ------------------------------------------------------------------

    async def compute_investment_plan(
        self,
        capital: int,
        secteurs_actifs: list[str],
    ) -> list[dict]:
        """Générer un plan d'allocation du capital par poste."""
        # Pourcentages d'allocation par défaut
        default_allocations = {
            "Volailles": 0.35,
            "Bétail": 0.30,
            "Maraîchage": 0.20,
            "Infrastructure": 0.10,
            "Formation": 0.05,
        }

        # Filtrer les secteurs actifs + toujours inclure Infra & Formation
        always_include = {"Infrastructure", "Formation"}
        active_keys = [
            k for k in default_allocations
            if k in secteurs_actifs or k in always_include
        ]

        # Recalculer les parts proportionnellement
        raw_total = sum(default_allocations[k] for k in active_keys)
        postes: list[dict] = []
        for priority, key in enumerate(active_keys, start=1):
            share = default_allocations[key] / raw_total
            postes.append(
                {
                    "name": key,
                    "amount": round(capital * share),
                    "priority": priority,
                }
            )
        return postes

    async def save_investment_plan(
        self, user_id: str, capital: int, postes: list[dict]
    ) -> str:
        """Persister un plan d'investissement."""
        doc = {"user_id": user_id, "capital": capital, "postes": postes}
        result = await self.plans.insert_one(doc)
        return str(result.inserted_id)

    # ------------------------------------------------------------------
    # Historique
    # ------------------------------------------------------------------

    async def get_history(self, user_id: str, limit: int = 12) -> list[dict]:
        """Récupérer les derniers snapshots d'un utilisateur."""
        cursor = (
            self.snapshots.find({"user_id": user_id})
            .sort("created_at", -1)
            .limit(limit)
        )
        results = []
        async for doc in cursor:
            doc["_id"] = str(doc["_id"])
            results.append(doc)
        return results
