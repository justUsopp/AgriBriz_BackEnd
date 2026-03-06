# 🚀 AgriBiz Sénégal — Guide de Déploiement Clever Cloud

> Guide pas-à-pas pour déployer les 10 microservices sur **Clever Cloud**
> avec **MongoDB Atlas Free (M0)** en production.

---

## Table des matières

1. [Concept de déploiement](#1-concept-de-déploiement)
2. [Prérequis](#2-prérequis)
3. [Étape 1 — Créer le cluster MongoDB Atlas Free](#3-étape-1--créer-le-cluster-mongodb-atlas-free)
4. [Étape 2 — Créer le compte Clever Cloud](#4-étape-2--créer-le-compte-clever-cloud)
5. [Étape 3 — Déployer les 10 applications](#5-étape-3--déployer-les-10-applications)
6. [Étape 4 — Configurer le Gateway](#6-étape-4--configurer-le-gateway)
7. [Étape 5 — Domaine personnalisé](#7-étape-5--domaine-personnalisé)
8. [Variables d'environnement par service](#8-variables-denvironnement-par-service)
9. [Commandes Clever Cloud CLI](#9-commandes-clever-cloud-cli)
10. [Monitoring & Logs](#10-monitoring--logs)
11. [Coûts estimés](#11-coûts-estimés)

---

## 1. Concept de déploiement

Clever Cloud fonctionne **1 application = 1 process**. Il n'y a pas de
`docker-compose` en production. On déploie chaque microservice comme une
**application Python séparée**, toutes connectées au **même repo Git**
mais avec des variables d'environnement différentes.

```
                        ┌────────────────────────┐
                        │    clever cloud         │
                        │                        │
  ┌─────────────────┐   │  ┌──────────────────┐  │
  │   Front-End     │───┼─►│  agribiz-gateway  │  │
  │  (Streamlit /   │   │  │  CC_PYTHON_MODULE │  │
  │   React)        │   │  │  = gateway.app.   │  │
  └─────────────────┘   │  │    main:app       │  │
                        │  └──────┬───────────┘  │
                        │         │ HTTPS         │
           ┌────────────┼─────────┼───────────────┤
           │            │         ▼               │
           │  ┌─────────┴──┐  ┌───────────┐      │
           │  │ agribiz-   │  │ agribiz-  │      │
           │  │ auth       │  │ finance   │ ...  │
           │  └─────┬──────┘  └────┬──────┘      │
           │        │              │              │
           │        ▼              ▼              │
           │  ┌─────────────────────────────┐    │
           │  │   MongoDB Atlas Free (M0)   │    │
           │  │   MONGO_URI=mongodb+srv://  │    │
           │  └─────────────────────────────┘    │
           └─────────────────────────────────────┘
```

### Principe clé : un seul repo, N applications

Chaque app Clever Cloud pointe vers le **même repo Git**. La variable
`CC_PYTHON_MODULE` indique quel service démarrer :

| Application Clever Cloud | `CC_PYTHON_MODULE` |
|---|---|
| agribiz-gateway | `gateway.app.main:app` |
| agribiz-auth | `services.auth.app.main:app` |
| agribiz-finance | `services.finance.app.main:app` |
| agribiz-market | `services.market.app.main:app` |
| agribiz-sector | `services.sector.app.main:app` |
| agribiz-formalization | `services.formalization.app.main:app` |
| agribiz-advisory | `services.advisory.app.main:app` |
| agribiz-stock | `services.stock.app.main:app` |
| agribiz-contact | `services.contact.app.main:app` |
| agribiz-weather | `services.weather.app.main:app` |

---

## 2. Prérequis

- Compte [MongoDB Atlas](https://www.mongodb.com/atlas) (gratuit, cluster M0)
- Compte [Clever Cloud](https://www.clever-cloud.com/) (gratuit pour commencer)
- [Clever Cloud CLI](https://www.clever-cloud.com/doc/cli/) installé :
  ```bash
  npm install -g clever-tools
  # ou via brew :
  brew install CleverCloud/homebrew-tap/clever-tools
  ```
- Repo Git initialisé et poussé sur GitHub/GitLab

---

## 3. Étape 1 — Créer le cluster MongoDB Atlas Free

### 3.1 Créer un compte Atlas

1. Aller sur [https://www.mongodb.com/atlas](https://www.mongodb.com/atlas)
2. Cliquer **Try Free** → créer un compte (ou se connecter avec Google/GitHub)
3. Choisir **M0 FREE** (gratuit, 512 MB de stockage)

### 3.2 Créer le cluster

1. **Cloud Provider** : AWS (recommandé) ou Google Cloud
2. **Région** : `eu-west-3` (Paris) ou `eu-west-1` (Irlande) — le plus proche du Sénégal
3. **Nom du cluster** : `agribiz-cluster`
4. Cliquer **Create Deployment**

### 3.3 Créer un utilisateur de base de données

1. Aller dans **Database Access** (menu latéral)
2. Cliquer **Add New Database User**
3. Authentication : **Password**
   - Username : `agribiz_app`
   - Password : générer un mot de passe fort (le noter !)
4. Rôle : **Read and Write to Any Database** (`readWriteAnyDatabase`)
5. Cliquer **Add User**

### 3.4 Configurer l'accès réseau (Network Access)

1. Aller dans **Network Access** (menu latéral)
2. Cliquer **Add IP Address**
3. Pour le MVP, autoriser toutes les IPs :
   ```
   0.0.0.0/0
   ```
   > ⚠️ En production, restreindre aux IPs de Clever Cloud.
   > Voir : [IPs sortantes Clever Cloud](https://www.clever-cloud.com/doc/administrate/ip-ranges/)
4. Cliquer **Confirm**

### 3.5 Récupérer la chaîne de connexion

1. Aller dans **Database** → cliquer **Connect** sur le cluster
2. Choisir **Drivers** → **Python** → **pymongo 4.x+**
3. Copier l'URI de connexion :
   ```
   mongodb+srv://agribiz_app:<PASSWORD>@agribiz-cluster.xxxxx.mongodb.net/?retryWrites=true&w=majority&appName=AgriBiz
   ```
4. Remplacer `<PASSWORD>` par le mot de passe créé à l'étape 3.3

### 3.6 Limites du plan M0 gratuit

| Ressource | Limite |
|---|---|
| **Stockage** | 512 MB |
| **RAM** | Partagée |
| **Connexions** | 500 simultanées max |
| **Clusters** | 1 par projet |
| **Opérations** | 100 ops/seconde |
| **Backup** | Pas de snapshots (restauration ponctuelle uniquement) |
| **Monitoring** | Atlas UI (métriques de base) |

> 💡 Largement suffisant pour un MVP. Passer au plan **M2** (~9$/mois)
> ou **M10** (~57$/mois) quand le trafic augmente.

---

## 4. Étape 2 — Créer le compte Clever Cloud

```bash
# Se connecter
clever login

# Créer une organisation (optionnel, recommandé)
clever orga create "AgriBiz Sénégal"
```

---

## 4. Étape 2 — Créer le compte Clever Cloud

```bash
# Se connecter
clever login

# Créer une organisation (optionnel, recommandé)
clever orga create "AgriBiz Sénégal"
```

---

## 5. Étape 3 — Déployer les 10 applications

### Script de création automatique

```bash
#!/usr/bin/env bash
# deploy_all.sh — Créer et configurer les 10 apps Clever Cloud

SERVICES=(
  "gateway:gateway.app.main:app"
  "auth:services.auth.app.main:app"
  "finance:services.finance.app.main:app"
  "market:services.market.app.main:app"
  "sector:services.sector.app.main:app"
  "formalization:services.formalization.app.main:app"
  "advisory:services.advisory.app.main:app"
  "stock:services.stock.app.main:app"
  "contact:services.contact.app.main:app"
  "weather:services.weather.app.main:app"
)

for entry in "${SERVICES[@]}"; do
  IFS=":" read -r name module <<< "$entry"
  APP_NAME="agribiz-${name}"
  
  echo "📦 Création de $APP_NAME..."
  
  # Créer l'application Python
  clever create "$APP_NAME" --type python --region par
  
  # Configurer les variables d'environnement
  clever env set CC_PYTHON_MODULE "$module"
  clever env set CC_PYTHON_BACKEND "uvicorn"
  clever env set CC_POST_BUILD_HOOK "./clevercloud/post_build.sh"
  clever env set CC_RUN_COMMAND "./clevercloud/run.sh"
  clever env set PYTHONPATH "/home/bas"
  clever env set JWT_SECRET "votre-secret-production-ici"
  clever env set DEBUG "false"
  
  # Injecter l'URI MongoDB Atlas (sauf weather)
  if [ "$name" != "weather" ]; then
    clever env set MONGO_URI "mongodb+srv://agribiz_app:<PASSWORD>@agribiz-cluster.xxxxx.mongodb.net/?retryWrites=true&w=majority&appName=AgriBiz"
  fi
  
  echo "✅ $APP_NAME créé"
  echo ""
done
```

### Déployer manuellement un service

```bash
# Se placer dans le projet
cd AgriBriz_BackEnd

# Lier l'app
clever link agribiz-auth

# Définir les variables
clever env set CC_PYTHON_MODULE "services.auth.app.main:app"
clever env set CC_PYTHON_BACKEND "uvicorn"
clever env set CC_RUN_COMMAND "./clevercloud/run.sh"
clever env set PYTHONPATH "/home/bas"
clever env set JWT_SECRET "votre-secret-ici"

# Déployer
clever deploy
```

---

## 6. Étape 4 — Configurer le Gateway

Le Gateway a besoin des URLs de **tous les autres services**. Après avoir
créé chaque app, récupérer son domaine :

```bash
# Pour chaque service, récupérer le domaine
clever domain    # → app-XXXX.cleverapps.io

# Puis dans le Gateway, définir :
clever link agribiz-gateway
clever env set AUTH_SERVICE_URL "https://agribiz-auth.cleverapps.io"
clever env set FINANCE_SERVICE_URL "https://agribiz-finance.cleverapps.io"
clever env set MARKET_SERVICE_URL "https://agribiz-market.cleverapps.io"
clever env set SECTOR_SERVICE_URL "https://agribiz-sector.cleverapps.io"
clever env set FORMALIZATION_SERVICE_URL "https://agribiz-formalization.cleverapps.io"
clever env set ADVISORY_SERVICE_URL "https://agribiz-advisory.cleverapps.io"
clever env set STOCK_SERVICE_URL "https://agribiz-stock.cleverapps.io"
clever env set CONTACT_SERVICE_URL "https://agribiz-contact.cleverapps.io"
clever env set WEATHER_SERVICE_URL "https://agribiz-weather.cleverapps.io"
```

---

## 7. Étape 5 — Domaine personnalisé

```bash
# Ajouter un domaine personnalisé au Gateway
clever link agribiz-gateway
clever domain add api.agribiz.sn

# Clever Cloud gère le SSL automatiquement (Let's Encrypt)
```

Puis configurer le DNS chez votre registrar :
```
CNAME  api.agribiz.sn  →  domain.cleverapps.io
```

---

## 8. Variables d'environnement par service

### Variables communes (tous les services)

| Variable | Valeur | Source |
|---|---|---|
| `CC_PYTHON_BACKEND` | `uvicorn` | Manuel |
| `CC_RUN_COMMAND` | `./clevercloud/run.sh` | Manuel |
| `PYTHONPATH` | `/home/bas` | Manuel |
| `JWT_SECRET` | `<secret-prod>` | Manuel |
| `JWT_ALGORITHM` | `HS256` | Manuel |
| `DEBUG` | `false` | Manuel |
| `PORT` | `8080` | **Auto** (Clever Cloud) |
| `MONGO_URI` | `mongodb+srv://...` | Manuel (URI Atlas) |

### Variables spécifiques au Gateway

| Variable | Valeur |
|---|---|
| `CC_PYTHON_MODULE` | `gateway.app.main:app` |
| `AUTH_SERVICE_URL` | `https://agribiz-auth.cleverapps.io` |
| `FINANCE_SERVICE_URL` | `https://agribiz-finance.cleverapps.io` |
| `MARKET_SERVICE_URL` | `https://agribiz-market.cleverapps.io` |
| ... | ... (tous les services) |

### Variable spécifique à Weather

| Variable | Valeur |
|---|---|
| `OPENWEATHER_API_KEY` | `<votre-clé>` |

---

## 9. Commandes Clever Cloud CLI

```bash
# ---- Gestion des apps ----
clever apps                        # Lister les apps
clever link <app-name>             # Se lier à une app
clever deploy                      # Déployer

# ---- Logs ----
clever logs                        # Voir les logs en temps réel
clever logs --before 1h            # Logs de la dernière heure

# ---- Variables ----
clever env                         # Lister les variables
clever env set KEY "value"         # Définir une variable
clever env rm KEY                  # Supprimer

# ---- Scaling ----
clever scale --instances 1         # Nombre d'instances
clever scale --flavor nano         # Taille (nano = gratuit)

# ---- Redémarrer ----
clever restart                     # Redémarrer l'app
clever stop                        # Arrêter
clever open                        # Ouvrir dans le navigateur
```

---

## 10. Monitoring & Logs

### Via CLI
```bash
clever link agribiz-gateway
clever logs -f    # Logs en temps réel (comme tail -f)
```

### Via Console Web
- Aller sur [console.clever-cloud.com](https://console.clever-cloud.com)
- Sélectionner l'application
- Onglet **Logs** pour les logs en temps réel
- Onglet **Metrics** pour CPU, RAM, réseau

### Health Checks
Chaque service expose `GET /health` :
```bash
curl https://agribiz-gateway.cleverapps.io/health
# → {"status": "ok", "service": "gateway"}

curl https://agribiz-auth.cleverapps.io/health
# → {"status": "ok", "service": "auth"}
```

---

## 11. Coûts estimés

### Plan gratuit / minimal

| Ressource | Plan | Coût |
|---|---|---|
| 10 × Python apps | **Nano** (1 instance) | Gratuit (avec crédits) |
| MongoDB Atlas | **M0 Free** (512 MB) | Gratuit |
| Domaine SSL | Let's Encrypt | Gratuit |
| **Total MVP** | | **~0 FCFA/mois** |

### Plan production recommandé

| Ressource | Plan | Coût approx. |
|---|---|---|
| 10 × Python apps | **XS** (1 vCPU, 512 MB) | ~20€/mois total |
| MongoDB Atlas | **M2** (2 GB) ou **M10** (10 GB) | ~9-57$/mois |
| Domaine | .sn chez registrar | ~15 000 FCFA/an |
| **Total** | | **~20 000 FCFA/mois** |

> 💡 **Astuce** : Commencer avec le plan **Nano gratuit** pour le MVP,
> puis passer à **XS** quand le trafic augmente.

---

## Checklist de déploiement

- [ ] Cluster MongoDB Atlas Free M0 créé
- [ ] Utilisateur DB `agribiz_app` créé (Atlas → Database Access)
- [ ] Accès réseau configuré (Atlas → Network Access → `0.0.0.0/0`)
- [ ] URI de connexion Atlas récupérée et testée
- [ ] Compte Clever Cloud créé
- [ ] CLI `clever-tools` installé
- [ ] Repo Git poussé sur GitHub
- [ ] 10 applications Python créées sur Clever Cloud
- [ ] `CC_PYTHON_MODULE` défini pour chaque app
- [ ] `CC_RUN_COMMAND` défini (`./clevercloud/run.sh`)
- [ ] `MONGO_URI` défini avec l'URI Atlas (pour chaque app sauf weather)
- [ ] `JWT_SECRET` défini (identique pour toutes les apps)
- [ ] URLs des services configurées dans le Gateway
- [ ] `clever deploy` réussi pour chaque app
- [ ] `/health` accessible sur chaque service
- [ ] Domaine personnalisé configuré (optionnel)
