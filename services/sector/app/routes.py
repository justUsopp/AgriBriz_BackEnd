"""
Routes HTTP du microservice Sector.
"""

from itertools import groupby
from operator import itemgetter

from fastapi import APIRouter, Depends

from shared.database import Database
from shared.models import APIResponse

from .config import settings
from .schemas import (
    OpportunityCreateRequest,
    OpportunityResponse,
    SectorOpportunitiesResponse,
)
from .service import SectorService

router = APIRouter(prefix="", tags=["Sector"])


# ---------------------------------------------------------------------------
# Dépendances
# ---------------------------------------------------------------------------

def get_db():
    """Retourner le handle de la base sector."""
    return Database.get_db(settings.DB_NAME)


def get_sector_service(db=Depends(get_db)) -> SectorService:
    """Instancier le service Sector avec la base injectée."""
    return SectorService(db)


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.get("/opportunities", response_model=APIResponse)
async def get_all_opportunities(
    svc: SectorService = Depends(get_sector_service),
):
    """Retourner toutes les opportunités regroupées par filière."""
    opportunities = await svc.get_all_opportunities()

    # Grouper par secteur
    grouped: list[dict] = []
    sorted_opps = sorted(opportunities, key=itemgetter("sector"))
    for sector, items in groupby(sorted_opps, key=itemgetter("sector")):
        opps = [
            OpportunityResponse(
                sector=o["sector"],
                title=o["title"],
                description=o["description"],
                region=o.get("region"),
                tags=o.get("tags", []),
            ).model_dump()
            for o in items
        ]
        grouped.append(
            SectorOpportunitiesResponse(
                sector=sector, opportunities=opps
            ).model_dump()
        )

    return APIResponse(data=grouped)


@router.get("/opportunities/{sector}", response_model=APIResponse)
async def get_opportunities_by_sector(
    sector: str,
    svc: SectorService = Depends(get_sector_service),
):
    """Retourner les opportunités d'une filière donnée."""
    opportunities = await svc.get_by_sector(sector)
    data = [
        OpportunityResponse(
            sector=o["sector"],
            title=o["title"],
            description=o["description"],
            region=o.get("region"),
            tags=o.get("tags", []),
        ).model_dump()
        for o in opportunities
    ]
    return APIResponse(data=data)


@router.post("/opportunities", response_model=APIResponse)
async def create_opportunity(
    data: OpportunityCreateRequest,
    svc: SectorService = Depends(get_sector_service),
    # TODO: admin only — ajouter get_current_user + vérification rôle
):
    """Créer une nouvelle opportunité (admin uniquement — futur)."""
    opp_id = await svc.create_opportunity(data)
    return APIResponse(data={"id": opp_id}, message="Opportunité créée")
