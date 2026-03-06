"""
Données de seed pour le microservice Market.
"""

from datetime import datetime, timezone

from motor.motor_asyncio import AsyncIOMotorDatabase

# ---------------------------------------------------------------------------
# Prix de référence par région et produit
# ---------------------------------------------------------------------------

SEED_PRICES: dict[str, list[dict]] = {
    "Dakar": [
        {"product": "Poulet de chair", "price": 3500, "unit": "unité"},
        {"product": "Boeuf", "price": 5500, "unit": "kg"},
        {"product": "Tomates", "price": 1200, "unit": "kg"},
        {"product": "Oignons", "price": 1000, "unit": "kg"},
    ],
    "Thiès": [
        {"product": "Poulet de chair", "price": 3200, "unit": "unité"},
        {"product": "Boeuf", "price": 5200, "unit": "kg"},
        {"product": "Tomates", "price": 1000, "unit": "kg"},
        {"product": "Oignons", "price": 900, "unit": "kg"},
    ],
    "Touba": [
        {"product": "Poulet de chair", "price": 3000, "unit": "unité"},
        {"product": "Boeuf", "price": 5000, "unit": "kg"},
        {"product": "Tomates", "price": 950, "unit": "kg"},
        {"product": "Oignons", "price": 850, "unit": "kg"},
    ],
    "Saint-Louis": [
        {"product": "Poulet de chair", "price": 3100, "unit": "unité"},
        {"product": "Boeuf", "price": 5100, "unit": "kg"},
        {"product": "Tomates", "price": 1050, "unit": "kg"},
        {"product": "Oignons", "price": 950, "unit": "kg"},
    ],
    "Ziguinchor": [
        {"product": "Poulet de chair", "price": 2800, "unit": "unité"},
        {"product": "Boeuf", "price": 4700, "unit": "kg"},
        {"product": "Tomates", "price": 850, "unit": "kg"},
        {"product": "Oignons", "price": 750, "unit": "kg"},
    ],
    "Autre": [
        {"product": "Poulet de chair", "price": 2900, "unit": "unité"},
        {"product": "Boeuf", "price": 4800, "unit": "kg"},
        {"product": "Tomates", "price": 900, "unit": "kg"},
        {"product": "Oignons", "price": 800, "unit": "kg"},
    ],
}


# ---------------------------------------------------------------------------
# Fonction de seed
# ---------------------------------------------------------------------------

async def seed_market_prices(db: AsyncIOMotorDatabase) -> None:
    """Insérer les prix de référence si la collection est vide."""
    collection = db["market_prices"]
    count = await collection.count_documents({})
    if count > 0:
        return

    now = datetime.now(timezone.utc)
    documents: list[dict] = []

    for region, products in SEED_PRICES.items():
        for item in products:
            documents.append(
                {
                    "product": item["product"],
                    "region": region,
                    "price": item["price"],
                    "unit": item["unit"],
                    "source": "seed",
                    "recorded_at": now,
                }
            )

    await collection.insert_many(documents)
