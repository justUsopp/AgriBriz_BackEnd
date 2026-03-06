#!/usr/bin/env bash
# ==============================================================
# AgriBiz Sénégal — Déploiement automatique sur Clever Cloud
#
# Prérequis :
#   - clever-tools installé (brew install CleverCloud/homebrew-tap/clever-tools)
#   - Connecté via `clever login`
#   - Cluster MongoDB Atlas Free (M0) créé avec URI de connexion
#
# Usage :
#   MONGO_ATLAS_URI="mongodb+srv://user:pass@cluster.mongodb.net/..." \
#   bash scripts/deploy_clever_cloud.sh
# ==============================================================

set -e

# ---- Configuration ----
REGION="par"  # Paris
JWT_SECRET="${JWT_SECRET:-changez-moi-en-production-$(openssl rand -hex 16)}"

# URI MongoDB Atlas (obligatoire)
MONGO_ATLAS_URI="${MONGO_ATLAS_URI:?❌ Définir MONGO_ATLAS_URI (URI MongoDB Atlas)}"

# Mapping : nom → module Python
declare -A SERVICES
SERVICES=(
  ["gateway"]="gateway.app.main:app"
  ["auth"]="services.auth.app.main:app"
  ["finance"]="services.finance.app.main:app"
  ["market"]="services.market.app.main:app"
  ["sector"]="services.sector.app.main:app"
  ["formalization"]="services.formalization.app.main:app"
  ["advisory"]="services.advisory.app.main:app"
  ["stock"]="services.stock.app.main:app"
  ["contact"]="services.contact.app.main:app"
  ["weather"]="services.weather.app.main:app"
)

# ---- Stocker les URLs pour configurer le Gateway ensuite ----
declare -A SERVICE_URLS

echo "🌾 AgriBiz Sénégal — Déploiement Clever Cloud"
echo "================================================"
echo ""

# ---- Créer chaque application ----
for name in auth finance market sector formalization advisory stock contact weather gateway; do
  module="${SERVICES[$name]}"
  app_name="agribiz-${name}"

  echo "📦 [$app_name] Création..."

  # Créer l'app Python
  clever create "$app_name" --type python --region "$REGION" 2>/dev/null || \
    echo "   (app existe déjà, on continue)"

  clever link "$app_name"

  # Variables communes
  clever env set CC_PYTHON_MODULE "$module"
  clever env set CC_PYTHON_BACKEND "uvicorn"
  clever env set CC_RUN_COMMAND "./clevercloud/run.sh"
  clever env set CC_POST_BUILD_HOOK "./clevercloud/post_build.sh"
  clever env set PYTHONPATH "/home/bas"
  clever env set JWT_SECRET "$JWT_SECRET"
  clever env set JWT_ALGORITHM "HS256"
  clever env set DEBUG "false"

  # Injecter l'URI MongoDB Atlas (sauf weather)
  if [ "$name" != "weather" ]; then
    clever env set MONGO_URI "$MONGO_ATLAS_URI"
  fi

  # Récupérer le domaine
  domain=$(clever domain 2>/dev/null | head -1 || echo "${app_name}.cleverapps.io")
  SERVICE_URLS["$name"]="https://${domain}"

  echo "   ✅ $app_name → $module"
  echo "   🌐 ${SERVICE_URLS[$name]}"
  echo ""
done

# ---- Configurer le Gateway avec les URLs des services ----
echo "🔗 Configuration du Gateway avec les URLs des services..."
clever link agribiz-gateway

clever env set AUTH_SERVICE_URL "${SERVICE_URLS[auth]}"
clever env set FINANCE_SERVICE_URL "${SERVICE_URLS[finance]}"
clever env set MARKET_SERVICE_URL "${SERVICE_URLS[market]}"
clever env set SECTOR_SERVICE_URL "${SERVICE_URLS[sector]}"
clever env set FORMALIZATION_SERVICE_URL "${SERVICE_URLS[formalization]}"
clever env set ADVISORY_SERVICE_URL "${SERVICE_URLS[advisory]}"
clever env set STOCK_SERVICE_URL "${SERVICE_URLS[stock]}"
clever env set CONTACT_SERVICE_URL "${SERVICE_URLS[contact]}"
clever env set WEATHER_SERVICE_URL "${SERVICE_URLS[weather]}"

echo ""
echo "================================================"
echo "✅ Toutes les applications sont configurées !"
echo ""
echo "Pour déployer, exécutez pour chaque service :"
echo "  clever link agribiz-<service>"
echo "  clever deploy"
echo ""
echo "Ou déployer tout d'un coup :"
echo "  for app in agribiz-{gateway,auth,finance,market,sector,formalization,advisory,stock,contact,weather}; do"
echo "    clever link \$app && clever deploy"
echo "  done"
echo ""
echo "🌐 Gateway : ${SERVICE_URLS[gateway]}"
echo "📄 Swagger  : ${SERVICE_URLS[gateway]}/docs"
echo "================================================"
