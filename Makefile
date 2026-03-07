# ==============================================================
# AgriBiz Sénégal — Makefile
# ==============================================================

.PHONY: help up down build logs restart seed test lint clean

help: ## Afficher l'aide
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

# ---- Docker Compose ----

up: ## Démarrer tous les services
	docker compose up -d

down: ## Arrêter tous les services
	docker compose down

build: ## Reconstruire les images
	docker compose build --no-cache

logs: ## Voir les logs (tous les services)
	docker compose logs -f

restart: ## Redémarrer tous les services
	docker compose restart

# ---- Logs par service ----

logs-gateway: ## Logs du gateway
	docker compose logs -f gateway

logs-auth: ## Logs du service auth
	docker compose logs -f auth

logs-finance: ## Logs du service finance
	docker compose logs -f finance

logs-market: ## Logs du service market
	docker compose logs -f market

# ---- Développement local (sans Docker) ----

dev-gateway: ## Lancer le gateway en local
	cd gateway && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

dev-auth: ## Lancer le service auth en local
	cd services/auth && uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload

dev-finance: ## Lancer le service finance en local
	cd services/finance && uvicorn app.main:app --host 0.0.0.0 --port 8002 --reload

dev-market: ## Lancer le service market en local
	cd services/market && uvicorn app.main:app --host 0.0.0.0 --port 8003 --reload

dev-sector: ## Lancer le service sector en local
	cd services/sector && uvicorn app.main:app --host 0.0.0.0 --port 8004 --reload

dev-formalization: ## Lancer le service formalization en local
	cd services/formalization && uvicorn app.main:app --host 0.0.0.0 --port 8005 --reload

dev-advisory: ## Lancer le service advisory en local
	cd services/advisory && uvicorn app.main:app --host 0.0.0.0 --port 8006 --reload

dev-stock: ## Lancer le service stock en local
	cd services/stock && uvicorn app.main:app --host 0.0.0.0 --port 8007 --reload

dev-contact: ## Lancer le service contact en local
	cd services/contact && uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload

dev-weather: ## Lancer le service weather en local
	cd services/weather && uvicorn app.main:app --host 0.0.0.0 --port 8009 --reload

# ---- Tests ----

test: ## Lancer tous les tests
	python -m pytest -v

test-auth: ## Tests du service auth
	python -m pytest services/auth/tests/ -v

test-finance: ## Tests du service finance
	python -m pytest services/finance/tests/ -v

# ---- Qualité ----

lint: ## Vérifier le code avec ruff
	ruff check .

format: ## Formatter le code avec ruff
	ruff format .

# ---- Nettoyage ----

clean: ## Supprimer les fichiers temporaires
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true

# ---- Base de données (MongoDB Atlas) ----

atlas-ping: ## Tester la connexion MongoDB Atlas
	python -c "import asyncio; from motor.motor_asyncio import AsyncIOMotorClient; \
		client = AsyncIOMotorClient('$(MONGO_URI)'); \
		asyncio.run(client.admin.command('ping')); \
		print('✅ Connexion MongoDB Atlas OK')"

# ---- Production (Oracle Cloud) ----

prod-deploy: ## Déployer sur Oracle Cloud via SSH
	bash scripts/deploy_oracle.sh

prod-up: ## Lancer les services en production
	docker compose -f docker-compose.prod.yml up -d --build

prod-down: ## Arrêter les services en production
	docker compose -f docker-compose.prod.yml down

prod-logs: ## Voir les logs en production
	docker compose -f docker-compose.prod.yml logs -f

prod-ps: ## État des services en production
	docker compose -f docker-compose.prod.yml ps

prod-restart: ## Redémarrer les services en production
	docker compose -f docker-compose.prod.yml restart

prod-ssh: ## Se connecter en SSH à la VM Oracle
	ssh -i $${SSH_KEY:-~/.ssh/agribiz_oracle} $${SSH_USER:-ubuntu}@$${OCI_IP}
