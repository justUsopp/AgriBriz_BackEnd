"""
Routes HTTP du microservice Market.
"""

from fastapi import APIRouter, Depends, Query

from shared.database import Database
from shared.models import APIResponse

from .config import settings
from .schemas import PriceCreateRequest, PriceResponse, ProductListResponse
from .service import MarketService

router = APIRouter(prefix="", tags=["Market"])


# ---------------------------------------------------------------------------
# Dépendances
# ---------------------------------------------------------------------------

def get_db():
    """Retourner le handle de la base market."""
    return Database.get_db(settings.DB_NAME)


def get_market_service(db=Depends(get_db)) -> MarketService:
    """Instancier le service Market avec la base injectée."""
    return MarketService(db)


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.get("/prices", response_model=APIResponse)
async def get_prices_by_region(
    region: str = Query("Dakar", description="Région du marché"),
    svc: MarketService = Depends(get_market_service),
):
    """Retourner les derniers prix par produit pour une région."""
    prices = await svc.get_prices_by_region(region)
    data = [
        PriceResponse(
            product=p["product"],
            region=p["region"],
            price=p["price"],
            unit=p["unit"],
            recorded_at=p["recorded_at"],
        ).model_dump()
        for p in prices
    ]
    return APIResponse(data=data)


@router.get("/prices/history", response_model=APIResponse)
async def get_price_history(
    product: str = Query(..., description="Nom du produit"),
    region: str = Query(..., description="Région du marché"),
    limit: int = Query(30, description="Nombre max de résultats"),
    svc: MarketService = Depends(get_market_service),
):
    """Retourner l'historique des prix d'un produit dans une région."""
    history = await svc.get_price_history(product, region, limit)
    data = [
        PriceResponse(
            product=p["product"],
            region=p["region"],
            price=p["price"],
            unit=p["unit"],
            recorded_at=p["recorded_at"],
        ).model_dump()
        for p in history
    ]
    return APIResponse(data=data)


@router.post("/prices", response_model=APIResponse)
async def create_or_update_price(
    data: PriceCreateRequest,
    svc: MarketService = Depends(get_market_service),
    # TODO: admin only — ajouter get_current_user + vérification rôle
):
    """Créer un nouveau relevé de prix (admin uniquement — futur)."""
    price_id = await svc.create_or_update_price(data)
    return APIResponse(data={"id": price_id}, message="Prix enregistré")


@router.get("/products", response_model=APIResponse)
async def get_products(
    svc: MarketService = Depends(get_market_service),
):
    """Retourner la liste des produits disponibles."""
    products = await svc.get_products()
    data = ProductListResponse(products=products).model_dump()
    return APIResponse(data=data)
