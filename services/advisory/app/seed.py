"""
Données de seed pour le microservice Advisory.
"""

from datetime import datetime, timezone

from motor.motor_asyncio import AsyncIOMotorDatabase

# ---------------------------------------------------------------------------
# Règles de conseil de référence
# ---------------------------------------------------------------------------

SEED_ADVICE_RULES: list[dict] = [
    {
        "condition_type": "capital",
        "min_value": None,
        "max_value": 500_000,
        "severity": "warning",
        "message_fr": "Commencez par un seul secteur (maraîchage recommandé). Limitez les charges fixes.",
        "sector": None,
        "region": None,
        "season": None,
        "active": True,
    },
    {
        "condition_type": "capital",
        "min_value": 500_000,
        "max_value": 2_000_000,
        "severity": "success",
        "message_fr": "Diversification possible. Combinez 2 secteurs complémentaires.",
        "sector": None,
        "region": None,
        "season": None,
        "active": True,
    },
    {
        "condition_type": "capital",
        "min_value": 2_000_000,
        "max_value": None,
        "severity": "info",
        "message_fr": "Envisagez la structuration : embauche, mécanisation, transformation.",
        "sector": None,
        "region": None,
        "season": None,
        "active": True,
    },
    {
        "condition_type": "marge",
        "min_value": None,
        "max_value": 0,
        "severity": "error",
        "message_fr": "Marge nette négative. Réduisez les charges ou augmentez le capital.",
        "sector": None,
        "region": None,
        "season": None,
        "active": True,
    },
    {
        "condition_type": "region",
        "min_value": None,
        "max_value": None,
        "severity": "info",
        "message_fr": "Région Dakar : privilégiez les circuits courts et la vente directe.",
        "sector": None,
        "region": "Dakar",
        "season": None,
        "active": True,
    },
    {
        "condition_type": "region",
        "min_value": None,
        "max_value": None,
        "severity": "info",
        "message_fr": "Région Thiès : conditions idéales pour le maraîchage intensif.",
        "sector": None,
        "region": "Thiès",
        "season": None,
        "active": True,
    },
    {
        "condition_type": "region",
        "min_value": None,
        "max_value": None,
        "severity": "info",
        "message_fr": "Région Touba : forte demande en embouche bovine.",
        "sector": None,
        "region": "Touba",
        "season": None,
        "active": True,
    },
]


# ---------------------------------------------------------------------------
# Fonction de seed
# ---------------------------------------------------------------------------

async def seed_advice_rules(db: AsyncIOMotorDatabase) -> None:
    """Insérer les règles de conseil de référence si la collection est vide."""
    collection = db["advice_rules"]
    count = await collection.count_documents({})
    if count > 0:
        return

    now = datetime.now(timezone.utc)
    documents = [{**rule, "created_at": now} for rule in SEED_ADVICE_RULES]
    await collection.insert_many(documents)
