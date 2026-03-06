"""
Schémas de requête / réponse du microservice Weather.
"""

from pydantic import BaseModel


class WeatherData(BaseModel):
    """Données météo actuelles."""

    temperature: float
    humidity: float
    description: str
    wind_speed: float
    rain_mm: float = 0


class ForecastDay(BaseModel):
    """Prévision météo pour un jour donné."""

    date: str
    temp_min: float
    temp_max: float
    description: str
    rain_probability: float


class WeatherResponse(BaseModel):
    """Réponse météo complète (actuel + prévisions)."""

    region: str
    current: WeatherData
    forecast: list[ForecastDay]


class WeatherRecommendation(BaseModel):
    """Recommandation agricole basée sur la météo."""

    category: str
    message: str
    priority: str


class RecommendationsResponse(BaseModel):
    """Réponse contenant les recommandations agricoles."""

    region: str
    recommendations: list[WeatherRecommendation]
