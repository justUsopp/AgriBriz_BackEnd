#!/usr/bin/env bash
# ==============================================================
# Clever Cloud — Post-build hook
# Exécuté après l'installation des dépendances Python.
# ==============================================================

set -e

echo "🔧 AgriBiz — Post-build hook"

# PYTHONPATH pour résoudre les imports shared.*
export PYTHONPATH="${APP_HOME:-/home/bas}:${PYTHONPATH:-}"

echo "   PYTHONPATH = $PYTHONPATH"
echo "   CC_PYTHON_MODULE = ${CC_PYTHON_MODULE:-non défini}"
echo "✅ Post-build terminé"
