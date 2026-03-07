#!/usr/bin/env bash
# ==============================================================
# AgriBiz Sénégal — Déploiement sur Oracle Cloud (VM ARM)
#
# Prérequis :
#   - VM Oracle Cloud créée avec Docker installé
#   - Clé SSH configurée (~/.ssh/agribiz_oracle)
#   - Repo Git accessible depuis la VM
#
# Usage :
#   OCI_IP="89.168.17.178" bash scripts/deploy_oracle.sh
#
# Ou avec SSH_KEY personnalisée :
#   OCI_IP="89.168.17.178" SSH_KEY="~/.ssh/id_rsa" bash scripts/deploy_oracle.sh
# ==============================================================

set -e

# ---- Configuration ----
OCI_IP="${OCI_IP:?❌ Définir OCI_IP (IP publique de la VM Oracle Cloud)}"
SSH_KEY="${SSH_KEY:-$HOME/.ssh/agribiz_oracle}"
SSH_USER="${SSH_USER:-ubuntu}"
REMOTE_DIR="/home/${SSH_USER}/AgriBriz_BackEnd"
COMPOSE_FILE="docker-compose.prod.yml"

SSH_CMD="ssh -i $SSH_KEY -o StrictHostKeyChecking=no ${SSH_USER}@${OCI_IP}"

echo "🌾 AgriBiz Sénégal — Déploiement Oracle Cloud"
echo "================================================"
echo "   VM : ${SSH_USER}@${OCI_IP}"
echo "   Dir : ${REMOTE_DIR}"
echo ""

# ---- 1. Vérifier la connexion SSH ----
echo "🔑 Test de connexion SSH..."
$SSH_CMD "echo '✅ Connexion SSH OK'" || {
    echo "❌ Impossible de se connecter à ${OCI_IP}"
    exit 1
}

# ---- 2. Vérifier Docker ----
echo "🐳 Vérification Docker..."
$SSH_CMD "docker --version && docker compose version" || {
    echo "❌ Docker n'est pas installé. Voir DEPLOYMENT.md étape 3."
    exit 1
}

# ---- 3. Cloner ou mettre à jour le repo ----
echo "📦 Mise à jour du code..."
$SSH_CMD "
    if [ -d ${REMOTE_DIR} ]; then
        cd ${REMOTE_DIR} && git pull
    else
        git clone https://github.com/\$(git config user.name)/AgriBriz_BackEnd.git ${REMOTE_DIR}
    fi
"

# ---- 4. Vérifier le .env.prod ----
echo "🔧 Vérification .env.prod..."
$SSH_CMD "
    if [ ! -f ${REMOTE_DIR}/.env.prod ]; then
        echo '⚠️  .env.prod manquant ! Création depuis .env.example...'
        cp ${REMOTE_DIR}/.env.example ${REMOTE_DIR}/.env.prod
        echo ''
        echo '❌ IMPORTANT : Éditez .env.prod sur la VM avant de relancer :'
        echo '   ssh -i ${SSH_KEY} ${SSH_USER}@${OCI_IP}'
        echo '   nano ${REMOTE_DIR}/.env.prod'
        echo ''
        echo '   → Définir MONGO_URI, JWT_SECRET, OPENWEATHER_API_KEY'
        exit 1
    fi
    echo '✅ .env.prod trouvé'
"

# ---- 5. Build & Deploy ----
echo "🚀 Build et déploiement..."
$SSH_CMD "
    cd ${REMOTE_DIR}
    docker compose -f ${COMPOSE_FILE} pull 2>/dev/null || true
    docker compose -f ${COMPOSE_FILE} up -d --build
"

# ---- 6. Vérifier les services ----
echo ""
echo "🔍 Vérification des services..."
sleep 5
$SSH_CMD "
    cd ${REMOTE_DIR}
    docker compose -f ${COMPOSE_FILE} ps
    echo ''
    echo '--- Health Checks ---'
    for port in 8000 8001 8002 8003 8004 8005 8006 8007 8008 8009; do
        status=\$(curl -s -o /dev/null -w '%{http_code}' --max-time 5 http://localhost:\$port/health 2>/dev/null || echo 'ERR')
        echo \"Port \$port : \$status\"
    done
"

# ---- 7. Nettoyage ----
echo ""
echo "🧹 Nettoyage des anciennes images..."
$SSH_CMD "docker image prune -f"

echo ""
echo "================================================"
echo "✅ Déploiement terminé !"
echo ""
echo "🌐 API : http://${OCI_IP}"
echo "📄 Docs : http://${OCI_IP}/docs"
echo "================================================"
