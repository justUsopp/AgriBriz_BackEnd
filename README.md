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
- [DEPLOYMENT.md](DEPLOYMENT.md) — Guide de déploiement Oracle Cloud

## Déploiement Production (Oracle Cloud + MongoDB Atlas)

```bash
# 1. Créer une VM ARM sur Oracle Cloud Always Free
#    → 4 OCPU, 24 Go RAM, Ubuntu 22.04

# 2. Installer Docker sur la VM
ssh ubuntu@<OCI_IP>
curl -fsSL https://get.docker.com | sudo sh

# 3. Cloner le projet et configurer
git clone https://github.com/<user>/AgriBriz_BackEnd.git
cd AgriBriz_BackEnd
cp .env.example .env.prod
nano .env.prod  # → Configurer MONGO_URI, JWT_SECRET

# 4. Lancer en production
docker compose -f docker-compose.prod.yml up -d --build

# 5. Vérifier
curl http://<OCI_IP>/health
```

Ou depuis votre machine locale :
```bash
OCI_IP="89.168.17.178" make prod-deploy
```

> 📖 Guide complet : [DEPLOYMENT.md](DEPLOYMENT.md)

## Stack technique

- **Python 3.11+** / FastAPI / Pydantic v2
- **MongoDB 7** / Motor (async)
- **JWT** (PyJWT) + bcrypt
- **Docker** + Docker Compose
- **pytest** + httpx (tests)
