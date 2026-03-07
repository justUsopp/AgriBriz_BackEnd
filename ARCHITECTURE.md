# 🏗️ AgriBiz Sénégal — Architecture Back‑End

> Architecture **microservices** avec **FastAPI** (Python), **MongoDB** (NoSQL)
> et **Docker Compose** pour l'orchestration locale.

---

## Table des matières

1. [Vue d'ensemble](#vue-densemble)
2. [Choix techniques](#choix-techniques)
3. [Structure du projet](#structure-du-projet)
4. [Découpage en microservices](#découpage-en-microservices)
5. [Communication inter‑services](#communication-inter-services)
6. [Base de données — MongoDB](#base-de-données--mongodb)
7. [Authentification & Sécurité](#authentification--sécurité)
8. [Docker & Déploiement](#docker--déploiement)
9. [Conventions de code](#conventions-de-code)
10. [Évolutions futures](#évolutions-futures)

---

## 1. Vue d'ensemble

```
┌──────────────────────────────────────────────────────────┐
│                     CLIENT (Front‑End)                   │
│               Streamlit / React / Mobile                 │
└────────────────────────┬─────────────────────────────────┘
                         │  HTTPS / REST
                         ▼
              ┌─────────────────────┐
              │    API  GATEWAY     │   ← FastAPI (port 8000)
              │  routage, auth JWT  │
              │  rate limiting      │
              │  CORS, logging      │
              └──┬──┬──┬──┬──┬──┬──┘
                 │  │  │  │  │  │
   ┌─────────┐  │  │  │  │  │  │  ┌─────────────┐
   │  AUTH    │◄─┘  │  │  │  │  └►│  WEATHER     │
   │ Service  │     │  │  │  │    │  Service     │
   └─────────┘     │  │  │  │    └─────────────┘
                   │  │  │  │
   ┌─────────┐    │  │  │  │    ┌─────────────┐
   │ FINANCE  │◄──┘  │  │  └──►│  STOCK       │
   │ Service  │      │  │      │  Service     │
   └─────────┘      │  │      └─────────────┘
                    │  │
   ┌─────────┐     │  │      ┌─────────────┐
   │ MARKET   │◄───┘  └────►│  CONTACT     │
   │ Service  │             │  Service     │
   └─────────┘             └─────────────┘
                 │
   ┌─────────┐  │    ┌──────────────┐
   │ SECTOR   │◄┘    │ FORMALIZATION │
   │ Service  │      │ Service       │
   └─────────┘      └──────────────┘
        │                    │
        │  ┌──────────────┐  │
        └►│  ADVISORY     │◄┘
          │  Service      │
          └──────────────┘

              ┌─────────────────────┐
              │  MongoDB Atlas M0   │
              │   (512 MB gratuit,  │
              │   bases séparées    │
              │   par service)      │
              └─────────────────────┘
```

### Principes directeurs

| Principe | Application |
|---|---|
| **Responsabilité unique** | Chaque service gère un seul domaine métier |
| **Couplage faible** | Les services communiquent uniquement par HTTP REST |
| **Base par service** | Chaque microservice possède sa propre base MongoDB (ou collection dédiée) |
| **Stateless** | Aucun état en mémoire côté serveur ; tout passe par la DB ou le JWT |
| **Configuration externe** | Variables d'environnement via `.env` + Docker |

---

## 2. Choix techniques

| Composant | Technologie | Justification |
|---|---|---|
| **Langage** | Python 3.11+ | Écosystème riche, facile à recruter au Sénégal |
| **Framework API** | FastAPI | Async natif, validation Pydantic, doc OpenAPI auto |
| **Base de données** | MongoDB 7+ | Schéma flexible, documents JSON, scale horizontal |
| **Driver MongoDB** | Motor (async) | Compatible FastAPI async/await |
| **Auth** | JWT (PyJWT) + bcrypt | Standard, léger, sans état |
| **Validation** | Pydantic v2 | Modèles typés, sérialisation auto |
| **Containerisation** | Docker + Docker Compose | Environnement reproductible, déploiement simplifié |
| **Tests** | pytest + httpx | Tests async pour FastAPI |
| **Linting** | ruff | Rapide, remplace flake8 + isort + black |
| **Documentation** | Swagger UI (auto) | Chaque service expose `/docs` |

---

## 3. Structure du projet

```
AgriBriz_BackEnd/
│
├── FEATURES.md                    # Spécification fonctionnelle
├── ARCHITECTURE.md                # Ce document
├── docker-compose.yml             # Orchestration de tous les services
├── .env.example                   # Variables d'environnement modèle
├── Makefile                       # Commandes utilitaires
│
├── shared/                        # Code partagé entre services
│   ├── __init__.py
│   ├── database.py                # Connexion Motor async
│   ├── auth.py                    # Décryptage JWT, dépendance FastAPI
│   ├── models.py                  # Modèles Pydantic communs (PyObjectId…)
│   ├── config.py                  # BaseSettings (pydantic-settings)
│   └── exceptions.py              # Exceptions HTTP communes
│
├── gateway/                       # API Gateway — point d'entrée unique
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                # FastAPI app, montage des routes proxy
│   │   ├── config.py
│   │   └── routes.py              # Proxy vers les services internes
│   └── tests/
│       └── test_gateway.py
│
├── services/
│   │
│   ├── auth/                      # Service Authentification
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   ├── app/
│   │   │   ├── __init__.py
│   │   │   ├── main.py
│   │   │   ├── config.py
│   │   │   ├── routes.py
│   │   │   ├── models.py          # User, Token
│   │   │   ├── schemas.py         # RegisterRequest, LoginRequest…
│   │   │   └── service.py         # Logique métier auth
│   │   └── tests/
│   │       └── test_auth.py
│   │
│   ├── finance/                   # Service Finance
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   ├── app/
│   │   │   ├── __init__.py
│   │   │   ├── main.py
│   │   │   ├── config.py
│   │   │   ├── routes.py
│   │   │   ├── models.py          # FinancialSnapshot, InvestmentPlan
│   │   │   ├── schemas.py
│   │   │   └── service.py         # Calculs financiers, ROI
│   │   └── tests/
│   │       └── test_finance.py
│   │
│   ├── market/                    # Service Prix du Marché
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   ├── app/
│   │   │   ├── __init__.py
│   │   │   ├── main.py
│   │   │   ├── config.py
│   │   │   ├── routes.py
│   │   │   ├── models.py          # MarketPrice
│   │   │   ├── schemas.py
│   │   │   ├── service.py
│   │   │   └── seed.py            # Données initiales prix
│   │   └── tests/
│   │       └── test_market.py
│   │
│   ├── sector/                    # Service Opportunités Sectorielles
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   ├── app/
│   │   │   ├── __init__.py
│   │   │   ├── main.py
│   │   │   ├── config.py
│   │   │   ├── routes.py
│   │   │   ├── models.py          # Opportunity
│   │   │   ├── schemas.py
│   │   │   ├── service.py
│   │   │   └── seed.py
│   │   └── tests/
│   │       └── test_sector.py
│   │
│   ├── formalization/             # Service Formalisation
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   ├── app/
│   │   │   ├── __init__.py
│   │   │   ├── main.py
│   │   │   ├── config.py
│   │   │   ├── routes.py
│   │   │   ├── models.py
│   │   │   ├── schemas.py
│   │   │   ├── service.py
│   │   │   └── seed.py
│   │   └── tests/
│   │       └── test_formalization.py
│   │
│   ├── advisory/                  # Service Conseils Personnalisés
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   ├── app/
│   │   │   ├── __init__.py
│   │   │   ├── main.py
│   │   │   ├── config.py
│   │   │   ├── routes.py
│   │   │   ├── models.py          # AdviceRule
│   │   │   ├── schemas.py
│   │   │   └── service.py         # Moteur de règles
│   │   └── tests/
│   │       └── test_advisory.py
│   │
│   ├── stock/                     # Service Gestion de Stock
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   ├── app/
│   │   │   ├── __init__.py
│   │   │   ├── main.py
│   │   │   ├── config.py
│   │   │   ├── routes.py
│   │   │   ├── models.py
│   │   │   ├── schemas.py
│   │   │   └── service.py
│   │   └── tests/
│   │       └── test_stock.py
│   │
│   ├── contact/                   # Service Carnet de Contacts
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   ├── app/
│   │   │   ├── __init__.py
│   │   │   ├── main.py
│   │   │   ├── config.py
│   │   │   ├── routes.py
│   │   │   ├── models.py
│   │   │   ├── schemas.py
│   │   │   └── service.py
│   │   └── tests/
│   │       └── test_contact.py
│   │
│   └── weather/                   # Service Météo Agricole
│       ├── Dockerfile
│       ├── requirements.txt
│       ├── app/
│       │   ├── __init__.py
│       │   ├── main.py
│       │   ├── config.py
│       │   ├── routes.py
│       │   ├── schemas.py
│       │   └── service.py         # Appel API externe météo
│       └── tests/
│           └── test_weather.py
│
└── scripts/
    ├── seed_db.py                 # Peuplement initial de la DB
    └── run_all.sh                 # Lancer tous les services en dev
```

---

## 4. Découpage en microservices

| Service | Port | Base / Collections | Responsabilité |
|---|---|---|---|
| **Gateway** | 8000 | — | Routage, CORS, rate limiting, validation JWT |
| **Auth** | 8001 | `agribiz_auth` → `users` | Inscription, connexion, JWT, profil |
| **Finance** | 8002 | `agribiz_finance` → `financial_snapshots`, `investment_plans`, `reports`, `exploitant_profiles` | Dashboard, simulation, référentiel, plan investissement, rapports |
| **Market** | 8003 | `agribiz_market` → `market_prices` | Prix régionaux, historique, CRUD admin |
| **Sector** | 8004 | `agribiz_sector` → `opportunities` | Opportunités par filière |
| **Formalization** | 8005 | `agribiz_formal` → `formalization_channels`, `formalization_steps` | Canaux de formalisation, étapes |
| **Advisory** | 8006 | `agribiz_advisory` → `advice_rules` | Moteur de conseils personnalisés |
| **Stock** | 8007 | `agribiz_stock` → `stock_items`, `stock_movements` | Inventaire, entrées/sorties |
| **Contact** | 8008 | `agribiz_contact` → `contacts` | Carnet fournisseurs / acheteurs |
| **Weather** | 8009 | — (cache optionnel) | Proxy API météo + recommandations |

---

## 5. Communication inter‑services

### Pattern adopté : **Synchrone HTTP REST**

- Le **Gateway** reçoit toutes les requêtes du client.
- Il valide le JWT, puis **forward** la requête au service interne via `httpx.AsyncClient`.
- Chaque service interne est accessible **uniquement** sur le réseau Docker interne.
- Le client ne connaît que le Gateway.

```
Client  ──►  Gateway (:8000)  ──►  Auth (:8001)
                              ──►  Finance (:8002)
                              ──►  Market (:8003)
                              ...
```

### Évolution future : **Événements asynchrones**

Pour les alertes (F10) et les notifications, on pourra ajouter :
- **Redis Pub/Sub** ou **RabbitMQ** pour la communication événementielle.
- Exemple : le service Market publie un événement `price_changed`, le service Advisory écoute et génère une alerte.

---

## 6. Base de données — MongoDB

### Pourquoi MongoDB ?

| Avantage | Détail |
|---|---|
| **Schéma flexible** | Les structures évoluent sans migration SQL |
| **Documents JSON** | Mapping naturel avec Pydantic / FastAPI |
| **Embedded documents** | `budget_mensuel` directement dans le profil |
| **Scale horizontal** | Sharding natif si besoin de monter en charge |
| **Atlas gratuit** | Hébergement cloud gratuit (512 MB) pour le MVP |

### Stratégie de base

- **En développement** : une seule instance MongoDB locale (Docker), **une base par service** (isolation logique).
- **En production** : **MongoDB Atlas Free (M0)**, cluster partagé, bases séparées par service (préfixe `agribiz_`).

### Connexion (Motor async)

```python
# shared/database.py
from motor.motor_asyncio import AsyncIOMotorClient

class Database:
    client: AsyncIOMotorClient = None

    @classmethod
    async def connect(cls, uri: str):
        cls.client = AsyncIOMotorClient(
            uri,
            serverSelectionTimeoutMS=5000,
            retryWrites=True,
            w="majority",
        )
        # Vérifier la connexion
        await cls.client.admin.command("ping")

    @classmethod
    async def disconnect(cls):
        cls.client.close()

    @classmethod
    def get_db(cls, db_name: str):
        return cls.client[db_name]
```

---

## 7. Authentification & Sécurité

### Flux JWT

```
1. POST /auth/login  { email, password }
2. Auth Service → vérifie bcrypt → génère JWT
3. Retourne { access_token (30 min), refresh_token (7 j) }
4. Client envoie : Authorization: Bearer <access_token>
5. Gateway décode le JWT → extrait user_id, role
6. Forward la requête au service cible avec header X-User-Id
```

### Sécurité

| Mesure | Implémentation |
|---|---|
| **Hashing mot de passe** | bcrypt (12 rounds) |
| **JWT** | HS256, secret dans `.env`, expiration courte |
| **CORS** | Configuré dans le Gateway (origines autorisées) |
| **Rate limiting** | slowapi dans le Gateway (100 req/min par IP) |
| **Validation entrée** | Pydantic strict sur chaque endpoint |
| **HTTPS** | Terminaison TLS au niveau reverse proxy (Nginx/Caddy) |

---

## 8. Docker & Déploiement

### Docker Compose (développement)

Chaque service a son propre `Dockerfile` et est orchestré par `docker-compose.yml` :

```yaml
services:
  mongodb:       # MongoDB unique
  gateway:       # Port 8000 exposé
  auth:          # Port 8001 interne
  finance:       # Port 8002 interne
  market:        # Port 8003 interne
  sector:        # Port 8004 interne
  formalization: # Port 8005 interne
  advisory:      # Port 8006 interne
  stock:         # Port 8007 interne
  contact:       # Port 8008 interne
  weather:       # Port 8009 interne
```

### Réseau Docker

- Réseau interne `agribiz-network` (bridge).
- Seul le Gateway est exposé sur le host.
- MongoDB est accessible uniquement depuis le réseau interne.

### Production — Oracle Cloud + MongoDB Atlas (choix retenu) ☁️

Le déploiement cible **Oracle Cloud Always Free** (VM ARM Ampere).
Tous les microservices tournent sur **une seule VM** orchestrés par
**Docker Compose** avec **Nginx** en reverse proxy.
La base de données est hébergée sur **MongoDB Atlas Free (M0)**.

```
┌─────────────── Oracle Cloud VM (ARM) ────────────────────┐
│                  4 OCPU · 24 Go RAM                      │
│                                                          │
│  ┌──────────────────────────────────────┐               │
│  │  Nginx (:80 / :443)                 │ ← public      │
│  │  reverse proxy + SSL Let's Encrypt  │               │
│  └──────────────┬───────────────────────┘               │
│                 │                                        │
│                 ▼                                        │
│  ┌──────────────────────┐                               │
│  │  Gateway (:8000)     │                               │
│  └──────┬───────────────┘                               │
│         │                                                │
│  ┌──────┴──────┐  ┌────────────┐  ┌──────────────┐     │
│  │ Auth :8001  │  │ Finance    │  │ ...×9        │     │
│  └─────────────┘  │ :8002      │  │ services     │     │
│                   └────────────┘  └──────────────┘     │
│                                                          │
└──────────────────────────────────────────────────────────┘
                         │
                         ▼
          ┌─────────────────────────────┐
          │   MongoDB Atlas Free (M0)   │
          │   mongodb+srv://...         │
          │   512 MB gratuit            │
          └─────────────────────────────┘
```

| Aspect | Détail |
|---|---|
| **Plateforme** | Oracle Cloud Always Free (VM ARM, Paris) |
| **VM** | `VM.Standard.A1.Flex` — 4 OCPU, 24 Go RAM, 200 Go |
| **Orchestration** | Docker Compose (1 VM, tous les services) |
| **Reverse proxy** | Nginx (rate limiting, gzip, SSL) |
| **MongoDB** | Atlas Free M0 (512 MB, cluster partagé, `mongodb+srv://`) |
| **SSL** | Let's Encrypt via Certbot |
| **CI/CD** | `git pull` + `docker compose up -d --build` (ou GitHub Actions) |
| **Coût** | **0 FCFA/mois** (Always Free) |

> 📖 Voir [DEPLOYMENT.md](DEPLOYMENT.md) pour le guide pas-à-pas complet.

---

## 9. Conventions de code

| Règle | Détail |
|---|---|
| **Nommage** | snake_case partout (Python), kebab‑case pour les routes |
| **Modèles** | Pydantic v2, noms en PascalCase |
| **Routes** | Préfixe par service (`/auth/`, `/finance/`, `/market/`…) |
| **Réponses** | Enveloppe standard `{ "status": "ok", "data": ... }` |
| **Erreurs** | HTTPException avec codes standard (400, 401, 403, 404, 500) |
| **Logging** | `loguru` ou `logging` standard, JSON en production |
| **Tests** | Minimum 1 test par route, fixtures pytest |
| **Docstrings** | Sur chaque route et fonction service |

### Format de réponse standard

```json
{
  "status": "success",
  "data": { ... },
  "message": "Opération réussie"
}
```

```json
{
  "status": "error",
  "detail": "Capital doit être supérieur à 0",
  "code": 400
}
```

---

## 10. Évolutions futures

| Phase | Fonctionnalité | Priorité |
|---|---|---|
| **v1.1** | File d'attente événementielle (Redis Pub/Sub) pour les alertes | Moyenne |
| **v1.2** | Notification SMS via Orange API / Twilio | Moyenne |
| **v1.3** | Export PDF des rapports (WeasyPrint) | Moyenne |
| **v2.0** | Application mobile (Flutter / React Native) | Haute |
| **v2.1** | Module IA : prédiction des prix (Prophet / scikit‑learn) | Haute |
| **v2.2** | Marketplace : mise en relation acheteurs‑vendeurs | Haute |
| **v3.0** | Multi‑tenant : gestion de coopératives / GIE | Future |
| **v3.1** | Intégration paiement mobile (Wave, Orange Money) | Future |
