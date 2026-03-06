#!/usr/bin/env bash
# ==============================================================
# Lancer tous les microservices en mode développement local.
# Nécessite MongoDB en local sur le port 27017.
# Usage : bash scripts/run_all.sh
# ==============================================================

set -e

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
export PYTHONPATH="$ROOT_DIR"
export MONGO_URI="${MONGO_URI:-mongodb://localhost:27017}"

echo "🌾 AgriBiz Sénégal — Démarrage de tous les services"
echo "   PYTHONPATH=$PYTHONPATH"
echo "   MONGO_URI=$MONGO_URI"
echo ""

# Lancer chaque service en arrière-plan
uvicorn services.auth.app.main:app         --host 0.0.0.0 --port 8001 --reload &
uvicorn services.finance.app.main:app      --host 0.0.0.0 --port 8002 --reload &
uvicorn services.market.app.main:app       --host 0.0.0.0 --port 8003 --reload &
uvicorn services.sector.app.main:app       --host 0.0.0.0 --port 8004 --reload &
uvicorn services.formalization.app.main:app --host 0.0.0.0 --port 8005 --reload &
uvicorn services.advisory.app.main:app     --host 0.0.0.0 --port 8006 --reload &
uvicorn services.stock.app.main:app        --host 0.0.0.0 --port 8007 --reload &
uvicorn services.contact.app.main:app      --host 0.0.0.0 --port 8008 --reload &
uvicorn services.weather.app.main:app      --host 0.0.0.0 --port 8009 --reload &

# Gateway en dernier (attend que les services soient prêts)
sleep 2
uvicorn gateway.app.main:app               --host 0.0.0.0 --port 8000 --reload &

echo ""
echo "✅ Tous les services sont démarrés !"
echo "   Gateway : http://localhost:8000"
echo "   Swagger  : http://localhost:8000/docs"
echo ""
echo "Appuyer sur Ctrl+C pour tout arrêter."

# Attendre un signal pour tuer tous les processus enfants
wait
