"""
Routes HTTP du microservice Weather.
"""

from fastapi import APIRouter, Query

from shared.models import APIResponse

from .config import settings
from .schemas import RecommendationsResponse, WeatherResponse
from .service import WeatherService

router = APIRouter(prefix="", tags=["Weather"])


# ---------------------------------------------------------------------------
# Dépendances
# ---------------------------------------------------------------------------

def get_weather_service() -> WeatherService:
    """Instancier le service Weather avec la configuration."""
    return WeatherService(
        api_key=settings.OPENWEATHER_API_KEY,
        region_coords=settings.REGION_COORDS,
    )


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.get("/current", response_model=APIResponse)
async def get_current_weather(
    region: str = Query("Dakar", description="Région du Sénégal"),
):
    """Retourner la météo actuelle et les prévisions pour une région."""
    svc = get_weather_service()
    weather = await svc.get_weather(region)
    return APIResponse(data=weather.model_dump())


@router.get("/recommendations", response_model=APIResponse)
async def get_recommendations(
    region: str = Query("Dakar", description="Région du Sénégal"),
):
    """Retourner des recommandations agricoles basées sur la météo."""
    svc = get_weather_service()
    recs = await svc.get_recommendations(region)
    return APIResponse(data=recs.model_dump())
