#!/usr/bin/env bash
# ==============================================================
# Clever Cloud — Script de démarrage (run hook)
# Détecte le service à lancer via CC_PYTHON_MODULE ou SERVICE_NAME.
#
# Variables d'environnement attendues (définies par app Clever Cloud) :
#   CC_PYTHON_MODULE  ex: services.auth.app.main:app
#   PORT              ex: 8080  (injecté automatiquement par Clever Cloud)
# ==============================================================

set -e

export PYTHONPATH="${APP_HOME:-/home/bas}:${PYTHONPATH:-}"

MODULE="${CC_PYTHON_MODULE:-gateway.app.main:app}"
PORT="${PORT:-8000}"

echo "🌾 AgriBiz — Démarrage"
echo "   Module : $MODULE"
echo "   Port   : $PORT"
echo ""

exec uvicorn "$MODULE" --host 0.0.0.0 --port "$PORT" --workers 1
