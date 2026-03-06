"""
Logique métier du microservice Weather.
"""

from datetime import datetime, timedelta, timezone

import httpx

from .schemas import (
    ForecastDay,
    RecommendationsResponse,
    WeatherData,
    WeatherRecommendation,
    WeatherResponse,
)


class WeatherService:
    """Proxy météo OpenWeatherMap + recommandations agricoles."""

    def __init__(self, api_key: str, region_coords: dict):
        self.api_key = api_key
        self.region_coords = region_coords

    # ------------------------------------------------------------------
    # Météo actuelle + prévisions
    # ------------------------------------------------------------------

    async def get_weather(self, region: str) -> WeatherResponse:
        """Récupérer la météo actuelle et les prévisions à 5 jours."""
        coords = self.region_coords.get(region)

        if self.api_key and coords:
            return await self._fetch_from_api(region, coords)

        # Fallback : données simulées typiques du Sénégal
        return self._mock_weather(region)

    async def _fetch_from_api(
        self, region: str, coords: tuple[float, float]
    ) -> WeatherResponse:
        """Appeler l'API OpenWeatherMap."""
        lat, lon = coords
        base = "https://api.openweathermap.org/data/2.5"

        async with httpx.AsyncClient(timeout=10) as client:
            # Météo actuelle
            current_resp = await client.get(
                f"{base}/weather",
                params={
                    "lat": lat,
                    "lon": lon,
                    "appid": self.api_key,
                    "units": "metric",
                    "lang": "fr",
                },
            )
            current_data = current_resp.json()

            # Prévisions 5 jours
            forecast_resp = await client.get(
                f"{base}/forecast",
                params={
                    "lat": lat,
                    "lon": lon,
                    "appid": self.api_key,
                    "units": "metric",
                    "lang": "fr",
                },
            )
            forecast_data = forecast_resp.json()

        # Parser la réponse actuelle
        current = WeatherData(
            temperature=current_data["main"]["temp"],
            humidity=current_data["main"]["humidity"],
            description=current_data["weather"][0]["description"],
            wind_speed=current_data["wind"]["speed"],
            rain_mm=current_data.get("rain", {}).get("1h", 0),
        )

        # Parser les prévisions (1 par jour)
        forecast: list[ForecastDay] = []
        daily: dict[str, list] = {}
        for item in forecast_data.get("list", []):
            date_str = item["dt_txt"][:10]
            daily.setdefault(date_str, []).append(item)

        for date_str, items in list(daily.items())[:5]:
            temps = [it["main"]["temp"] for it in items]
            rain_probs = [it.get("pop", 0) for it in items]
            desc = items[len(items) // 2]["weather"][0]["description"]
            forecast.append(
                ForecastDay(
                    date=date_str,
                    temp_min=round(min(temps), 1),
                    temp_max=round(max(temps), 1),
                    description=desc,
                    rain_probability=round(max(rain_probs) * 100, 0),
                )
            )

        return WeatherResponse(region=region, current=current, forecast=forecast)

    @staticmethod
    def _mock_weather(region: str) -> WeatherResponse:
        """Données simulées pour le Sénégal (fallback sans clé API)."""
        now = datetime.now(timezone.utc)
        current = WeatherData(
            temperature=30.0,
            humidity=60.0,
            description="ciel dégagé",
            wind_speed=3.5,
            rain_mm=0,
        )
        forecast = [
            ForecastDay(
                date=(now + timedelta(days=i)).strftime("%Y-%m-%d"),
                temp_min=24.0 + i * 0.5,
                temp_max=32.0 + i * 0.3,
                description="partiellement nuageux" if i % 2 == 0 else "ensoleillé",
                rain_probability=10.0 * (i % 3),
            )
            for i in range(1, 6)
        ]
        return WeatherResponse(region=region, current=current, forecast=forecast)

    # ------------------------------------------------------------------
    # Recommandations agricoles
    # ------------------------------------------------------------------

    async def get_recommendations(self, region: str) -> RecommendationsResponse:
        """Générer des recommandations agricoles basées sur la météo."""
        weather = await self.get_weather(region)
        recs: list[WeatherRecommendation] = []

        temp = weather.current.temperature
        humidity = weather.current.humidity
        rain = weather.current.rain_mm
        wind = weather.current.wind_speed

        # ── Température ───────────────────────────────────────────────
        if temp > 35:
            recs.append(
                WeatherRecommendation(
                    category="irrigation",
                    message="Température élevée : augmentez la fréquence d'irrigation. Arrosez tôt le matin ou en fin de journée.",
                    priority="haute",
                )
            )
        elif temp > 28:
            recs.append(
                WeatherRecommendation(
                    category="irrigation",
                    message="Chaleur modérée : maintenez un arrosage régulier, surtout pour les cultures maraîchères.",
                    priority="moyenne",
                )
            )

        # ── Humidité ──────────────────────────────────────────────────
        if humidity > 80:
            recs.append(
                WeatherRecommendation(
                    category="protection",
                    message="Humidité forte : risque de maladies fongiques. Espacez les plants et surveillez les feuilles.",
                    priority="haute",
                )
            )

        # ── Pluie ─────────────────────────────────────────────────────
        if rain > 10:
            recs.append(
                WeatherRecommendation(
                    category="semis",
                    message="Pluie importante : évitez de semer aujourd'hui. Protégez les récoltes en cours.",
                    priority="haute",
                )
            )
        elif rain > 0:
            recs.append(
                WeatherRecommendation(
                    category="semis",
                    message="Pluie légère : conditions favorables pour le repiquage et la transplantation.",
                    priority="basse",
                )
            )

        # ── Vent ──────────────────────────────────────────────────────
        if wind > 8:
            recs.append(
                WeatherRecommendation(
                    category="protection",
                    message="Vent fort : installez des brise-vent autour des parcelles sensibles.",
                    priority="moyenne",
                )
            )

        # ── Prévisions à venir ────────────────────────────────────────
        high_rain_days = [
            f for f in weather.forecast if f.rain_probability > 60
        ]
        if high_rain_days:
            recs.append(
                WeatherRecommendation(
                    category="planification",
                    message=f"Pluies probables dans les prochains jours ({len(high_rain_days)} jour(s)). Planifiez vos activités en conséquence.",
                    priority="moyenne",
                )
            )

        # Recommandation par défaut
        if not recs:
            recs.append(
                WeatherRecommendation(
                    category="général",
                    message="Conditions météo favorables. Bon moment pour les travaux agricoles.",
                    priority="basse",
                )
            )

        return RecommendationsResponse(region=region, recommendations=recs)
