"""
Données de seed pour le microservice Sector.
"""

from datetime import datetime, timezone

from motor.motor_asyncio import AsyncIOMotorDatabase

# ---------------------------------------------------------------------------
# Opportunités de référence par filière
# ---------------------------------------------------------------------------

SEED_OPPORTUNITIES: list[dict] = [
    # ── Volailles ──────────────────────────────────────────────────────
    {
        "sector": "Volailles",
        "title": "Aviculture intensive périurbaine",
        "description": "Cycles courts de 45 jours, rotation rapide du capital.",
        "region": "Dakar",
        "tags": ["aviculture", "périurbain", "cycle court"],
    },
    {
        "sector": "Volailles",
        "title": "Embouche bovine avant Tabaski",
        "description": "Marges de 30 à 50 % sur la revente avant les fêtes.",
        "region": None,
        "tags": ["embouche", "Tabaski", "marge"],
    },
    {
        "sector": "Volailles",
        "title": "Valorisation sous-produits",
        "description": "Fumier, plumes, peaux — revenus complémentaires significatifs.",
        "region": None,
        "tags": ["sous-produits", "fumier", "plumes", "peaux"],
    },
    {
        "sector": "Volailles",
        "title": "Contrats hôtels et restaurants",
        "description": "Fourniture régulière à la restauration collective et touristique.",
        "region": "Dakar",
        "tags": ["contrat", "hôtel", "restaurant", "fourniture"],
    },
    # ── Bétail ─────────────────────────────────────────────────────────
    {
        "sector": "Bétail",
        "title": "Embouche bovine saisonnière",
        "description": "Achat maigre en saison des pluies, revente engraissé avant fêtes.",
        "region": None,
        "tags": ["embouche", "bovin", "saisonnier"],
    },
    {
        "sector": "Bétail",
        "title": "Production laitière périurbaine",
        "description": "Demande croissante en lait frais local dans les grandes villes.",
        "region": "Dakar",
        "tags": ["lait", "périurbain", "demande"],
    },
    {
        "sector": "Bétail",
        "title": "Programmes gouvernementaux",
        "description": "Accès aux financements PNDL, PADAER pour le développement pastoral.",
        "region": None,
        "tags": ["PNDL", "PADAER", "financement", "gouvernement"],
    },
    # ── Maraîchage ─────────────────────────────────────────────────────
    {
        "sector": "Maraîchage",
        "title": "Zone des Niayes",
        "description": "Conditions climatiques idéales pour la production maraîchère toute l'année.",
        "region": "Niayes",
        "tags": ["Niayes", "climat", "maraîchage"],
    },
    {
        "sector": "Maraîchage",
        "title": "Irrigation goutte-à-goutte",
        "description": "Meilleur rendement et économie d'eau grâce à l'irrigation localisée.",
        "region": None,
        "tags": ["irrigation", "goutte-à-goutte", "rendement"],
    },
    {
        "sector": "Maraîchage",
        "title": "Circuits courts vente directe",
        "description": "Marchés de proximité, paniers hebdomadaires, meilleures marges.",
        "region": None,
        "tags": ["circuit court", "vente directe", "panier"],
    },
    {
        "sector": "Maraîchage",
        "title": "Export sous-régional",
        "description": "Exportation vers la Gambie, la Mauritanie et le Mali.",
        "region": None,
        "tags": ["export", "Gambie", "Mauritanie", "Mali"],
    },
    {
        "sector": "Maraîchage",
        "title": "Financements verts",
        "description": "Accès aux financements FONGIP, DER/FJ pour l'agriculture durable.",
        "region": None,
        "tags": ["FONGIP", "DER/FJ", "financement", "vert"],
    },
]


# ---------------------------------------------------------------------------
# Fonction de seed
# ---------------------------------------------------------------------------

async def seed_opportunities(db: AsyncIOMotorDatabase) -> None:
    """Insérer les opportunités de référence si la collection est vide."""
    collection = db["opportunities"]
    count = await collection.count_documents({})
    if count > 0:
        return

    now = datetime.now(timezone.utc)
    documents: list[dict] = []

    for opp in SEED_OPPORTUNITIES:
        documents.append({**opp, "created_at": now})

    await collection.insert_many(documents)
