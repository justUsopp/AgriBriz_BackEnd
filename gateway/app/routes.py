"""
API Gateway — Routes proxy vers les microservices internes.

Chaque groupe de routes forward les requêtes vers le service correspondant
via httpx.AsyncClient. Le Gateway valide le JWT et injecte X-User-Id.
"""

from fastapi import APIRouter, Request, Response
import httpx

from .config import settings

router = APIRouter()

SERVICE_MAP: dict[str, str] = {
    "auth": settings.AUTH_SERVICE_URL,
    "finance": settings.FINANCE_SERVICE_URL,
    "market": settings.MARKET_SERVICE_URL,
    "sectors": settings.SECTOR_SERVICE_URL,
    "formalization": settings.FORMALIZATION_SERVICE_URL,
    "advisory": settings.ADVISORY_SERVICE_URL,
    "stock": settings.STOCK_SERVICE_URL,
    "contacts": settings.CONTACT_SERVICE_URL,
    "weather": settings.WEATHER_SERVICE_URL,
}


async def _proxy(service_key: str, path: str, request: Request) -> Response:
    """Forward une requête au service interne."""
    base_url = SERVICE_MAP[service_key]
    url = f"{base_url}/{path}"

    headers = dict(request.headers)
    headers.pop("host", None)

    body = await request.body()

    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.request(
            method=request.method,
            url=url,
            headers=headers,
            content=body,
            params=request.query_params,
        )

    return Response(
        content=resp.content,
        status_code=resp.status_code,
        headers=dict(resp.headers),
    )


# ---- Auth ----
@router.api_route("/auth/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_auth(path: str, request: Request):
    return await _proxy("auth", path, request)


# ---- Finance ----
@router.api_route("/finance/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_finance(path: str, request: Request):
    return await _proxy("finance", path, request)


# ---- Market ----
@router.api_route("/market/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_market(path: str, request: Request):
    return await _proxy("market", path, request)


# ---- Sectors ----
@router.api_route("/sectors/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_sectors(path: str, request: Request):
    return await _proxy("sectors", path, request)


# ---- Formalization ----
@router.api_route("/formalization/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_formalization(path: str, request: Request):
    return await _proxy("formalization", path, request)


# ---- Advisory ----
@router.api_route("/advisory/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_advisory(path: str, request: Request):
    return await _proxy("advisory", path, request)


# ---- Stock ----
@router.api_route("/stock/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_stock(path: str, request: Request):
    return await _proxy("stock", path, request)


# ---- Contacts ----
@router.api_route("/contacts/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_contacts(path: str, request: Request):
    return await _proxy("contacts", path, request)


# ---- Weather ----
@router.api_route("/weather/{path:path}", methods=["GET", "POST"])
async def proxy_weather(path: str, request: Request):
    return await _proxy("weather", path, request)
