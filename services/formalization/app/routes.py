"""
Routes HTTP du microservice Formalization.
"""

from fastapi import APIRouter, Depends

from shared.database import Database
from shared.models import APIResponse

from .config import settings
from .schemas import ChannelResponse, StepResponse
from .service import FormalizationService

router = APIRouter(prefix="", tags=["Formalization"])


# ---------------------------------------------------------------------------
# Dépendances
# ---------------------------------------------------------------------------

def get_db():
    """Retourner le handle de la base formalization."""
    return Database.get_db(settings.DB_NAME)


def get_formalization_service(db=Depends(get_db)) -> FormalizationService:
    """Instancier le service Formalization avec la base injectée."""
    return FormalizationService(db)


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.get("/channels", response_model=APIResponse)
async def get_channels(
    svc: FormalizationService = Depends(get_formalization_service),
):
    """Retourner tous les canaux de formalisation."""
    channels = await svc.get_channels()
    data = [
        ChannelResponse(
            name=ch["name"],
            cost_range=ch["cost_range"],
            delay=ch["delay"],
            contact=ch["contact"],
        ).model_dump()
        for ch in channels
    ]
    return APIResponse(data=data)


@router.get("/steps", response_model=APIResponse)
async def get_steps(
    svc: FormalizationService = Depends(get_formalization_service),
):
    """Retourner toutes les étapes de formalisation."""
    steps = await svc.get_steps()
    data = [
        StepResponse(
            step_number=st["step_number"],
            title=st["title"],
            description=st["description"],
        ).model_dump()
        for st in steps
    ]
    return APIResponse(data=data)
