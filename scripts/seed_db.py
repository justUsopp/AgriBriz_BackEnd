"""
Script de peuplement initial de la base MongoDB.
Exécuter avec : python scripts/seed_db.py

Charge les données de référence pour :
- Prix du marché (market_prices)
- Opportunités sectorielles (opportunities)
- Canaux de formalisation (formalization_channels / steps)
- Règles de conseils (advice_rules)
"""

import asyncio
import os
import sys

# Ajouter la racine du projet au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from shared.database import Database


async def main():
    mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    print(f"Connexion à MongoDB : {mongo_uri}")
    await Database.connect(mongo_uri)

    # --- Market ---
    from services.market.app.seed import seed_market_prices
    await seed_market_prices(Database.get_db("agribiz_market"))
    print("✅ Prix du marché chargés")

    # --- Sector ---
    from services.sector.app.seed import seed_opportunities
    await seed_opportunities(Database.get_db("agribiz_sector"))
    print("✅ Opportunités sectorielles chargées")

    # --- Formalization ---
    from services.formalization.app.seed import seed_formalization
    await seed_formalization(Database.get_db("agribiz_formal"))
    print("✅ Données de formalisation chargées")

    # --- Advisory ---
    from services.advisory.app.seed import seed_advice_rules
    await seed_advice_rules(Database.get_db("agribiz_advisory"))
    print("✅ Règles de conseils chargées")

    await Database.disconnect()
    print("\n🎉 Seed terminé avec succès !")


if __name__ == "__main__":
    asyncio.run(main())
