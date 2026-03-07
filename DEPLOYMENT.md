# 🚀 AgriBiz Sénégal — Guide de Déploiement Oracle Cloud

> Guide pas-à-pas pour déployer les 10 microservices sur **Oracle Cloud
> Always Free** (VM ARM) avec **Docker Compose**, **Nginx** et
> **MongoDB Atlas Free (M0)**.

---

## Table des matières

1. [Concept de déploiement](#1-concept-de-déploiement)
2. [Prérequis](#2-prérequis)
3. [Étape 1 — Créer la VM Oracle Cloud](#3-étape-1--créer-la-vm-oracle-cloud)
4. [Étape 2 — Configurer la VM](#4-étape-2--configurer-la-vm)
5. [Étape 3 — Installer Docker & Docker Compose](#5-étape-3--installer-docker--docker-compose)
6. [Étape 4 — Configurer MongoDB Atlas](#6-étape-4--configurer-mongodb-atlas)
7. [Étape 5 — Déployer l'application](#7-étape-5--déployer-lapplication)
8. [Étape 6 — Configurer Nginx & SSL](#8-étape-6--configurer-nginx--ssl)
9. [Étape 7 — Domaine personnalisé](#9-étape-7--domaine-personnalisé)
10. [Monitoring & Maintenance](#10-monitoring--maintenance)
11. [Coûts estimés](#11-coûts-estimés)

---

## 1. Concept de déploiement

Avec Oracle Cloud, on déploie **tout sur une seule VM ARM** gratuite.
Docker Compose orchestre les 10 microservices + Nginx (reverse proxy).
MongoDB est hébergé sur **Atlas Free (M0)**.

```
                        ┌─────────── Oracle Cloud VM ──────────────┐
                        │            (ARM, 24 Go RAM)              │
                        │                                          │
  ┌─────────────────┐   │  ┌──────────────────────────────────┐   │
  │   Front-End     │───┼─►│  Nginx (reverse proxy + SSL)     │   │
  │  (React /       │   │  │  :80 / :443                      │   │
  │   Mobile)       │   │  └──────────┬───────────────────────┘   │
  └─────────────────┘   │             │                            │
                        │             ▼                            │
                        │  ┌──────────────────┐                   │
                        │  │  Gateway (:8000)  │                   │
                        │  └──────┬───────────┘                   │
                        │         │ HTTP interne                   │
           ┌────────────┼─────────┼────────────────────┤          │
           │            │         ▼                     │          │
           │  ┌─────────┴──┐  ┌───────────┐           │          │
           │  │ Auth       │  │ Finance   │  ...×9    │          │
           │  │ :8001      │  │ :8002     │ services  │          │
           │  └────────────┘  └───────────┘           │          │
           └──────────────────────────────────────────┘          │
                        │                                          │
                        └──────────────────────────────────────────┘
                                         │
                                         ▼
                        ┌─────────────────────────────┐
                        │   MongoDB Atlas Free (M0)   │
                        │   mongodb+srv://...         │
                        │   512 MB gratuit            │
                        └─────────────────────────────┘
```

### Avantages Oracle Cloud Always Free

| Ressource | Gratuit à vie |
|---|---|
| **VM ARM (Ampere)** | Jusqu'à 4 OCPU + 24 Go RAM |
| **Stockage** | 200 Go (Boot Volume) |
| **Réseau** | 10 TB/mois sortant |
| **IP publique** | 1 IP réservée gratuite |
| **Load Balancer** | 1 flexible LB (optionnel) |

---

## 2. Prérequis

- Compte [Oracle Cloud](https://cloud.oracle.com/) (Always Free)
- Compte [MongoDB Atlas](https://www.mongodb.com/atlas) (M0 Free)
- Clé SSH locale :
  ```bash
  ssh-keygen -t ed25519 -C "agribiz-oracle" -f ~/.ssh/agribiz_oracle
  ```
- Nom de domaine (optionnel pour le MVP, nécessaire pour SSL)
- Git installé

---

## 3. Étape 1 — Créer la VM Oracle Cloud

### 3.1 Créer un compte Oracle Cloud

1. Aller sur [https://cloud.oracle.com/](https://cloud.oracle.com/)
2. Cliquer **Sign Up** → choisir **Always Free**
3. Renseigner les infos (carte bancaire requise, mais **jamais débitée** sur le free tier)
4. Sélectionner la région **eu-paris-1** (Paris) ou **eu-frankfurt-1**

### 3.2 Créer l'instance VM ARM

1. Aller dans **Compute** → **Instances** → **Create Instance**
2. Configuration :

| Paramètre | Valeur |
|---|---|
| **Nom** | `agribiz-server` |
| **Image** | Ubuntu 22.04 (ou 24.04) — ARM (Ampere) |
| **Shape** | `VM.Standard.A1.Flex` |
| **OCPU** | 4 (max gratuit) |
| **RAM** | 24 Go (max gratuit) |
| **Boot Volume** | 100 Go (extensible à 200 Go) |
| **Réseau** | VCN par défaut, sous-réseau public |
| **IP publique** | Oui — éphémère ou réservée |
| **Clé SSH** | Coller `~/.ssh/agribiz_oracle.pub` |

3. Cliquer **Create** → attendre 2-3 minutes

### 3.3 Récupérer l'IP publique

```bash
# L'IP apparaît dans la console Oracle Cloud
# Votre IP publique Oracle Cloud :
export OCI_IP="89.168.17.178"
```

### 3.4 Se connecter en SSH

```bash
ssh -i ~/.ssh/agribiz_oracle ubuntu@$OCI_IP
```

---

## 4. Étape 2 — Configurer la VM

### 4.1 Ouvrir les ports dans le firewall Oracle Cloud

**Important** : Oracle Cloud a **2 niveaux de firewall** :
1. **Security List** (console web) — pare-feu réseau
2. **iptables** (OS) — pare-feu local

#### Niveau 1 : Security List (console Oracle)

1. **Networking** → **Virtual Cloud Networks** → cliquer sur le VCN
2. **Subnets** → cliquer sur le sous-réseau public
3. **Security Lists** → **Default Security List**
4. **Add Ingress Rules** :

| Source CIDR | Protocol | Port | Description |
|---|---|---|---|
| `0.0.0.0/0` | TCP | 80 | HTTP |
| `0.0.0.0/0` | TCP | 443 | HTTPS |

#### Niveau 2 : iptables (sur la VM)

```bash
# Se connecter en SSH puis :
sudo iptables -I INPUT 6 -m state --state NEW -p tcp --dport 80 -j ACCEPT
sudo iptables -I INPUT 6 -m state --state NEW -p tcp --dport 443 -j ACCEPT

# Sauvegarder les règles
sudo netfilter-persistent save
```

### 4.2 Mettre à jour le système

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y git curl wget nano
```

---

## 5. Étape 3 — Installer Docker & Docker Compose

```bash
# Installer Docker (méthode officielle)
curl -fsSL https://get.docker.com | sudo sh

# Ajouter l'utilisateur au groupe docker
sudo usermod -aG docker $USER

# Se reconnecter pour appliquer le groupe
exit
ssh -i ~/.ssh/agribiz_oracle ubuntu@$OCI_IP

# Vérifier Docker
docker --version
docker compose version
```

---

## 6. Étape 4 — Configurer MongoDB Atlas

### 6.1 Créer le cluster M0 (si pas déjà fait)

1. Aller sur [https://www.mongodb.com/atlas](https://www.mongodb.com/atlas)
2. Créer un cluster **M0 FREE** → région `eu-west-3` (Paris)
3. Nom : `Cluster0`

### 6.2 Utilisateur de base de données

1. **Database Access** → **Add New Database User**
2. Username : `agribiz_app`
3. Password : générer un mot de passe fort
4. Rôle : `readWriteAnyDatabase`

### 6.3 Accès réseau

1. **Network Access** → **Add IP Address**
2. Ajouter l'IP publique de la VM Oracle : `$OCI_IP/32`
3. (Optionnel MVP) : `0.0.0.0/0` pour autoriser toutes les IPs

### 6.4 URI de connexion

```
mongodb+srv://agribiz_app:<db_password>@cluster0.i9evbn9.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0
```

---

## 7. Étape 5 — Déployer l'application

### 7.1 Cloner le projet

```bash
cd ~
git clone https://github.com/<votre-user>/AgriBriz_BackEnd.git
cd AgriBriz_BackEnd
```

### 7.2 Configurer le `.env.prod`

```bash
cp .env.example .env.prod
nano .env.prod
```

Contenu du `.env.prod` :

```dotenv
# MongoDB Atlas
MONGO_URI=mongodb+srv://agribiz_app:<db_password>@cluster0.i9evbn9.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0

# JWT (générer un vrai secret)
JWT_SECRET=<générer avec : openssl rand -hex 32>
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Mode
DEBUG=false

# Services internes (réseau Docker, identique en local et prod)
AUTH_SERVICE_URL=http://auth:8001
FINANCE_SERVICE_URL=http://finance:8002
MARKET_SERVICE_URL=http://market:8003
SECTOR_SERVICE_URL=http://sector:8004
FORMALIZATION_SERVICE_URL=http://formalization:8005
ADVISORY_SERVICE_URL=http://advisory:8006
STOCK_SERVICE_URL=http://stock:8007
CONTACT_SERVICE_URL=http://contact:8008
WEATHER_SERVICE_URL=http://weather:8009

# Météo
OPENWEATHER_API_KEY=<votre-clé>
```

### 7.3 Lancer avec Docker Compose production

```bash
# Build et lancement
docker compose -f docker-compose.prod.yml up -d --build

# Vérifier que tout tourne
docker compose -f docker-compose.prod.yml ps

# Voir les logs
docker compose -f docker-compose.prod.yml logs -f
```

### 7.4 Vérifier

```bash
# Depuis la VM
curl http://localhost:8000/health

# Depuis l'extérieur
curl http://$OCI_IP/health
curl http://$OCI_IP/docs
```

---

## 8. Étape 6 — Configurer SSL avec Let's Encrypt

### 8.1 Nginx (déjà inclus dans docker-compose.prod.yml)

Le service `nginx` est automatiquement configuré via `nginx/nginx.conf`.
Il sert de reverse proxy devant le gateway.

### 8.2 Obtenir un certificat SSL

Pré-requis : un nom de domaine pointant vers l'IP Oracle Cloud.

```bash
# Installer certbot sur la VM
sudo apt install -y certbot

# Arrêter Nginx temporairement
docker compose -f docker-compose.prod.yml stop nginx

# Obtenir le certificat
sudo certbot certonly --standalone -d api.agribiz.sn

# Les certificats sont dans :
#   /etc/letsencrypt/live/api.agribiz.sn/fullchain.pem
#   /etc/letsencrypt/live/api.agribiz.sn/privkey.pem

# Relancer Nginx
docker compose -f docker-compose.prod.yml up -d nginx
```

> 💡 Décommenter le bloc `server :443` dans `nginx/nginx.conf` et
> les volumes SSL dans `docker-compose.prod.yml`.

### 8.3 Renouvellement automatique

```bash
# Ajouter au crontab
sudo crontab -e

# Ajouter cette ligne (renouvellement tous les lundis à 3h)
0 3 * * 1 certbot renew --pre-hook "docker compose -f /home/ubuntu/AgriBriz_BackEnd/docker-compose.prod.yml stop nginx" --post-hook "docker compose -f /home/ubuntu/AgriBriz_BackEnd/docker-compose.prod.yml up -d nginx"
```

---

## 9. Étape 7 — Domaine personnalisé

### 9.1 DNS

Chez votre registrar, créer un enregistrement :

```
A  api.agribiz.sn  →  89.168.17.178  (IP publique Oracle)
```

### 9.2 Vérifier

```bash
dig api.agribiz.sn
# → doit retourner l'IP Oracle Cloud

curl https://api.agribiz.sn/health
# → {"status": "ok", "service": "gateway"}
```

---

## 10. Monitoring & Maintenance

### Commandes utiles

```bash
# ---- État des services ----
docker compose -f docker-compose.prod.yml ps
docker stats  # CPU, RAM en temps réel

# ---- Logs ----
docker compose -f docker-compose.prod.yml logs -f gateway
docker compose -f docker-compose.prod.yml logs -f auth
docker compose -f docker-compose.prod.yml logs --tail=100

# ---- Redémarrer un service ----
docker compose -f docker-compose.prod.yml restart auth

# ---- Mise à jour (CI/CD manuel) ----
cd ~/AgriBriz_BackEnd
git pull
docker compose -f docker-compose.prod.yml up -d --build

# ---- Nettoyage Docker ----
docker system prune -af
```

### Health Checks

```bash
# Vérifier que tous les services répondent
for port in 8000 8001 8002 8003 8004 8005 8006 8007 8008 8009; do
  status=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:$port/health)
  echo "Port $port : $status"
done
```

### Monitoring Oracle Cloud

- **Console Oracle** → **Compute** → **Metrics** : CPU, réseau, disque
- **MongoDB Atlas** → **Monitoring** : opérations, connexions, stockage

---

## 11. Coûts estimés

### Plan Always Free (MVP)

| Ressource | Plan | Coût |
|---|---|---|
| VM ARM (4 OCPU, 24 Go) | Always Free | **Gratuit** |
| Stockage 200 Go | Always Free | **Gratuit** |
| IP publique | Always Free | **Gratuit** |
| MongoDB Atlas M0 | Free (512 MB) | **Gratuit** |
| SSL Let's Encrypt | Open source | **Gratuit** |
| **Total MVP** | | **0 FCFA/mois** |

### Plan production (évolution)

| Ressource | Plan | Coût approx. |
|---|---|---|
| VM ARM (4 OCPU, 24 Go) | Always Free | Gratuit |
| MongoDB Atlas M2 (2 Go) | Payant | ~9$/mois |
| Domaine .sn | Registrar | ~15 000 FCFA/an |
| **Total** | | **~6 000 FCFA/mois** |

---

## Checklist de déploiement

- [ ] Compte Oracle Cloud créé (Always Free)
- [ ] VM ARM créée (4 OCPU, 24 Go RAM, Ubuntu)
- [ ] Security List : ports 80 et 443 ouverts
- [ ] iptables : ports 80 et 443 autorisés
- [ ] Docker & Docker Compose installés
- [ ] Cluster MongoDB Atlas M0 créé
- [ ] IP de la VM ajoutée dans Atlas Network Access
- [ ] Repo cloné sur la VM
- [ ] `.env.prod` configuré (MONGO_URI, JWT_SECRET)
- [ ] `docker compose -f docker-compose.prod.yml up -d --build` réussi
- [ ] `/health` accessible via IP publique
- [ ] Domaine DNS configuré (optionnel)
- [ ] SSL Let's Encrypt actif (optionnel)
- [ ] Crontab renouvellement SSL (optionnel)
