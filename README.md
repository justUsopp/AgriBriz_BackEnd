# 🌾 AgriBiz Sénégal — Back‑End

> Plateforme de gestion pour agro‑entrepreneurs sénégalais
> (volailles, bétail, maraîchage).

## Architecture

Architecture **microservices** — 10 services indépendants orchestrés par
Docker Compose, avec **FastAPI** (Python) et **MongoDB** (NoSQL).

| Service | Port | Description |
|---|---|---|
| Gateway | 8000 | Point d'entrée unique, proxy, CORS |
| Auth | 8001 | Inscription, connexion, JWT |
| Finance | 8002 | Dashboard financier, ROI, plans |
| Market | 8003 | Prix du marché par région |
| Sector | 8004 | Opportunités sectorielles |
| Formalization | 8005 | Formalisation administrative |
| Advisory | 8006 | Conseils personnalisés |
| Stock | 8007 | Gestion de stock |
| Contact | 8008 | Carnet fournisseurs / acheteurs |
| Weather | 8009 | Météo agricole |

## Démarrage rapide

```bash
# 1. Copier les variables d'environnement
cp .env.example .env

# 2. Lancer avec Docker Compose
docker compose up -d

# 3. Ouvrir le Swagger
open http://localhost:8000/docs
```

## Développement local (sans Docker)

```bash
# Installer les dépendances
pip install -r requirements-dev.txt

# Lancer MongoDB en local (ou via Docker)
docker run -d -p 27017:27017 mongo:7

# Peupler la base
python scripts/seed_db.py

# Lancer tous les services
bash scripts/run_all.sh
```

## Documentation

- [FEATURES.md](FEATURES.md) — Spécification des fonctionnalités
- [ARCHITECTURE.md](ARCHITECTURE.md) — Architecture technique détaillée
- [DEPLOYMENT.md](DEPLOYMENT.md) — Guide de déploiement Clever Cloud

## Déploiement Production (Clever Cloud + MongoDB Atlas)

```bash
# 1. Créer un cluster MongoDB Atlas Free (M0) sur https://mongodb.com/atlas
#    → Récupérer l'URI : mongodb+srv://user:pass@cluster.mongodb.net/...

# 2. Installer le CLI Clever Cloud
brew install CleverCloud/homebrew-tap/clever-tools

# 3. Se connecter
clever login

# 4. Créer une app (exemple : gateway)
clever create agribiz-gateway --type python --region par
clever env set CC_PYTHON_MODULE "gateway.app.main:app"
clever env set CC_RUN_COMMAND "./clevercloud/run.sh"
clever env set PYTHONPATH "/home/bas"
clever env set JWT_SECRET "votre-secret-production"
clever env set MONGO_URI "mongodb+srv://user:pass@cluster.mongodb.net/?retryWrites=true&w=majority"
clever deploy

# 5. Répéter pour chaque service (voir DEPLOYMENT.md)
```

> 📖 Guide complet : [DEPLOYMENT.md](DEPLOYMENT.md)

## Stack technique

- **Python 3.11+** / FastAPI / Pydantic v2
- **MongoDB 7** / Motor (async)
- **JWT** (PyJWT) + bcrypt
- **Docker** + Docker Compose
- **pytest** + httpx (tests)
