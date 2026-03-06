"""
Données de seed pour le microservice Formalization.
"""

from datetime import datetime, timezone

from motor.motor_asyncio import AsyncIOMotorDatabase

# ---------------------------------------------------------------------------
# Canaux de formalisation de référence
# ---------------------------------------------------------------------------

SEED_CHANNELS: list[dict] = [
    {
        "name": "Registre du Commerce (RCCM)",
        "cost_range": "50 000 – 100 000 FCFA",
        "delay": "7 – 15 jours",
        "contact": "Greffe du tribunal de commerce",
    },
    {
        "name": "Statut de Société (SARL / SAS)",
        "cost_range": "100 000 – 250 000 FCFA",
        "delay": "10 – 20 jours",
        "contact": "Notaire / Guichet unique APIX",
    },
    {
        "name": "Agrément Ministère de l'Agriculture",
        "cost_range": "30 000 – 80 000 FCFA",
        "delay": "15 – 30 jours",
        "contact": "Direction de l'Agriculture",
    },
    {
        "name": "Carte Agro-Entrepreneur",
        "cost_range": "10 000 – 25 000 FCFA",
        "delay": "3 – 7 jours",
        "contact": "Chambre nationale d'Agriculture",
    },
]

# ---------------------------------------------------------------------------
# Étapes de formalisation
# ---------------------------------------------------------------------------

SEED_STEPS: list[dict] = [
    {
        "step_number": 1,
        "title": "Définir le statut juridique",
        "description": "Entreprise individuelle, GIE, SARL, SAS",
    },
    {
        "step_number": 2,
        "title": "Rassembler les pièces",
        "description": "CNI, extrait de naissance, plan de localisation, statuts",
    },
    {
        "step_number": 3,
        "title": "Immatriculer l'entreprise",
        "description": "Dépôt au greffe (RCCM) ou guichet unique APIX",
    },
    {
        "step_number": 4,
        "title": "Obtenir les autorisations sectorielles",
        "description": "Agrément sanitaire, autorisation d'exploitation",
    },
    {
        "step_number": 5,
        "title": "Ouvrir un compte bancaire professionnel",
        "description": "CBAO, BOA, Banque Atlantique, CMS, PAMECAS",
    },
    {
        "step_number": 6,
        "title": "Mettre en place la comptabilité",
        "description": "Cahier simplifié ou logiciel (OHADA)",
    },
]


# ---------------------------------------------------------------------------
# Fonction de seed
# ---------------------------------------------------------------------------

async def seed_formalization(db: AsyncIOMotorDatabase) -> None:
    """Insérer les canaux et étapes de référence si les collections sont vides."""
    now = datetime.now(timezone.utc)

    # Channels
    channels_col = db["channels"]
    if await channels_col.count_documents({}) == 0:
        docs = [{**ch, "created_at": now} for ch in SEED_CHANNELS]
        await channels_col.insert_many(docs)

    # Steps
    steps_col = db["steps"]
    if await steps_col.count_documents({}) == 0:
        docs = [{**st, "created_at": now} for st in SEED_STEPS]
        await steps_col.insert_many(docs)
