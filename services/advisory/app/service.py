"""
Logique métier du microservice Advisory.
"""

from motor.motor_asyncio import AsyncIOMotorDatabase

from .schemas import AdviceItem, AdviceRequest


class AdvisoryService:
    """Moteur de conseils personnalisés pour agri-entrepreneurs."""

    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db["advice_rules"]

    # ------------------------------------------------------------------
    # Moteur de conseils
    # ------------------------------------------------------------------

    async def get_advice(self, data: AdviceRequest) -> list[AdviceItem]:
        """Générer des conseils en fonction du profil financier et régional."""
        advices: list[AdviceItem] = []

        # ── Analyse du capital ────────────────────────────────────────
        if data.capital < 500_000:
            advices.append(
                AdviceItem(
                    severity="warning",
                    message="Commencez par un seul secteur (maraîchage recommandé). Limitez les charges fixes.",
                )
            )
        elif data.capital <= 2_000_000:
            advices.append(
                AdviceItem(
                    severity="success",
                    message="Diversification possible. Combinez 2 secteurs complémentaires.",
                )
            )
        else:
            advices.append(
                AdviceItem(
                    severity="info",
                    message="Envisagez la structuration : embauche, mécanisation, transformation.",
                )
            )

        # ── Analyse de la marge nette ─────────────────────────────────
        if data.marge_nette < 0:
            advices.append(
                AdviceItem(
                    severity="error",
                    message="Marge nette négative. Réduisez les charges ou augmentez le capital.",
                )
            )
        elif data.marge_nette > 0:
            roi = round(data.marge_nette / data.capital * 100, 1) if data.capital > 0 else 0
            advices.append(
                AdviceItem(
                    severity="success",
                    message=f"ROI estimé : {roi} %. Continuez à optimiser vos charges.",
                )
            )

        # ── Conseils régionaux ────────────────────────────────────────
        region_advices = {
            "Dakar": AdviceItem(
                severity="info",
                message="Région Dakar : privilégiez les circuits courts et la vente directe.",
            ),
            "Thiès": AdviceItem(
                severity="info",
                message="Région Thiès : conditions idéales pour le maraîchage intensif.",
            ),
            "Touba": AdviceItem(
                severity="info",
                message="Région Touba : forte demande en embouche bovine.",
            ),
        }
        if data.region in region_advices:
            advices.append(region_advices[data.region])

        # ── Règles dynamiques depuis la base ──────────────────────────
        db_rules = await self.collection.find({"active": True}).to_list(length=200)
        for rule in db_rules:
            if self._rule_matches(rule, data):
                advices.append(
                    AdviceItem(
                        severity=rule["severity"],
                        message=rule["message_fr"],
                    )
                )

        return advices

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _rule_matches(rule: dict, data: AdviceRequest) -> bool:
        """Vérifier si une règle s'applique au profil donné."""
        if rule.get("region") and rule["region"] != data.region:
            return False
        if rule.get("season") and rule["season"] != data.season:
            return False
        if rule.get("sector") and rule["sector"] not in data.secteurs_actifs:
            return False

        ctype = rule.get("condition_type", "")
        if ctype == "capital":
            val = data.capital
        elif ctype == "marge":
            val = data.marge_nette
        else:
            return True  # Règle sans condition numérique

        min_v = rule.get("min_value")
        max_v = rule.get("max_value")
        if min_v is not None and val < min_v:
            return False
        if max_v is not None and val > max_v:
            return False
        return True
