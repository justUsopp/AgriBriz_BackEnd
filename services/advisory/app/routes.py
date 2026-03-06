"""
Routes HTTP du microservice Advisory.
"""

from typing import Optional

from fastapi import APIRouter, Depends, Query

from shared.database import Database
from shared.models import APIResponse

from .config import settings
from .schemas import AdviceItem, AdviceRequest, AdviceResponse
from .service import AdvisoryService

router = APIRouter(prefix="", tags=["Advisory"])


# ---------------------------------------------------------------------------
# Dépendances
# ---------------------------------------------------------------------------

def get_db():
    """Retourner le handle de la base advisory."""
    return Database.get_db(settings.DB_NAME)


def get_advisory_service(db=Depends(get_db)) -> AdvisoryService:
    """Instancier le service Advisory avec la base injectée."""
    return AdvisoryService(db)


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.get("/advice", response_model=APIResponse)
async def get_advice(
    capital: int = Query(..., description="Capital initial en FCFA"),
    marge_nette: float = Query(..., description="Marge nette en FCFA"),
    region: str = Query("Dakar", description="Région d'activité"),
    secteurs: str = Query("", description="Secteurs actifs séparés par des virgules"),
    season: Optional[str] = Query(None, description="Saison (hivernage, sèche, etc.)"),
    svc: AdvisoryService = Depends(get_advisory_service),
):
    """Retourner des conseils personnalisés selon le profil financier."""
    secteurs_actifs = [s.strip() for s in secteurs.split(",") if s.strip()]
    request = AdviceRequest(
        capital=capital,
        marge_nette=marge_nette,
        region=region,
        secteurs_actifs=secteurs_actifs,
        season=season,
    )
    advices = await svc.get_advice(request)
    data = AdviceResponse(advices=advices).model_dump()
    return APIResponse(data=data)
