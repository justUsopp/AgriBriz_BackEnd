# 🌾 AgriBiz Sénégal — Spécification des Fonctionnalités

> Application web destinée aux agro‑entrepreneurs sénégalais pour la gestion
> intégrée de leurs activités de **volailles**, **bétail** et **maraîchage**.

---

## Table des matières

1. [F1 – Authentification & Gestion des utilisateurs](#f1--authentification--gestion-des-utilisateurs)
2. [F2 – Tableau de bord financier](#f2--tableau-de-bord-financier)
3. [F3 – Configuration du profil exploitant](#f3--configuration-du-profil-exploitant)
4. [F4 – Prix du marché en temps réel](#f4--prix-du-marché-en-temps-réel)
5. [F5 – Référentiel budget 1 million FCFA](#f5--référentiel-budget-1-million-fcfa)
6. [F6 – Opportunités sectorielles](#f6--opportunités-sectorielles)
7. [F7 – Formalisation de l'entreprise](#f7--formalisation-de-lentreprise)
8. [F8 – Plan d'investissement](#f8--plan-dinvestissement)
9. [F9 – Conseils personnalisés](#f9--conseils-personnalisés)
10. [F10 – Alertes & Notifications](#f10--alertes--notifications) *(nouveau)*
11. [F11 – Historique & Rapports](#f11--historique--rapports) *(nouveau)*
12. [F12 – Gestion de stock](#f12--gestion-de-stock) *(nouveau)*
13. [F13 – Carnet de contacts fournisseurs / acheteurs](#f13--carnet-de-contacts-fournisseurs--acheteurs) *(nouveau)*
14. [F14 – Météo agricole](#f14--météo-agricole) *(nouveau)*
15. [Modèle de données (NoSQL)](#modèle-de-données-nosql)

---

## F1 – Authentification & Gestion des utilisateurs

| Élément | Détail |
|---|---|
| **Objectif** | Sécuriser l'accès et permettre la multi‑exploitation |
| **Inscription** | Email / téléphone + mot de passe ; vérification OTP par SMS (Twilio ou Orange API) |
| **Connexion** | JWT (access token 30 min + refresh token 7 jours) |
| **Rôles** | `admin`, `exploitant`, `consultant` (lecture seule) |
| **Profil** | Nom, prénom, téléphone, région, photo (optionnel) |

### Endpoints principaux

| Méthode | Route | Description |
|---|---|---|
| `POST` | `/auth/register` | Inscription |
| `POST` | `/auth/login` | Connexion → JWT |
| `POST` | `/auth/refresh` | Renouveler le token |
| `GET` | `/auth/me` | Profil courant |
| `PUT` | `/auth/me` | Mise à jour profil |
| `POST` | `/auth/forgot-password` | Réinitialisation |

### Collection MongoDB : `users`

```json
{
  "_id": "ObjectId",
  "email": "string",
  "phone": "+221XXXXXXXXX",
  "password_hash": "string",
  "full_name": "string",
  "role": "exploitant",
  "region": "Dakar",
  "created_at": "ISODate",
  "updated_at": "ISODate"
}
```

---

## F2 – Tableau de bord financier

| Élément | Détail |
|---|---|
| **Objectif** | Vue synthétique de la santé financière de l'exploitation |
| **Capital initial** | Saisi par l'utilisateur (FCFA) |
| **Revenus calculés** | Proportionnels au capital × taux secteur |
| **Taux de rendement** | Volailles 40 %, Bétail 35 %, Maraîchage 45 % |
| **Indicateurs** | Capital, coûts mensuels, revenus estimés, marge nette, ROI (mois) |

### Logique de calcul

```
revenus_estimés = Σ (capital × taux_secteur)  pour chaque secteur actif
marge_nette     = revenus_estimés − coûts_mensuels
ROI (mois)      = capital / marge_nette  (si marge > 0)
```

### Endpoints

| Méthode | Route | Description |
|---|---|---|
| `GET` | `/finance/dashboard` | Indicateurs du tableau de bord |
| `POST` | `/finance/simulation` | Simulation avec paramètres custom |
| `GET` | `/finance/history` | Historique des snapshots mensuels |

### Collection MongoDB : `financial_snapshots`

```json
{
  "_id": "ObjectId",
  "user_id": "ObjectId",
  "capital": 1000000,
  "secteurs_actifs": ["Volailles", "Maraîchage"],
  "couts_mensuels": {
    "alimentation": 150000,
    "semences": 50000,
    "main_oeuvre": 120000,
    "equipement": 80000,
    "autres": 40000
  },
  "revenus_estimes": 850000,
  "marge_nette": 410000,
  "roi_mois": 2.4,
  "created_at": "ISODate"
}
```

---

## F3 – Configuration du profil exploitant

| Élément | Détail |
|---|---|
| **Objectif** | Personnaliser le contexte de chaque exploitant |
| **Capital initial** | Champ numérique (slider côté front) |
| **Région** | Dakar, Thiès, Touba, Saint‑Louis, Ziguinchor, Autre |
| **Secteurs actifs** | Volailles, Bétail, Maraîchage (multi‑sélection) |
| **Budget mensuel** | Alimentation animale, semences, main d'œuvre, équipement, autres |

### Collection MongoDB : `exploitant_profiles`

```json
{
  "_id": "ObjectId",
  "user_id": "ObjectId",
  "capital_initial": 1000000,
  "region": "Dakar",
  "secteurs_actifs": ["Volailles", "Bétail"],
  "budget_mensuel": {
    "alimentation": 150000,
    "semences": 50000,
    "main_oeuvre": 120000,
    "equipement": 80000,
    "autres": 40000
  },
  "updated_at": "ISODate"
}
```

---

## F4 – Prix du marché en temps réel

| Élément | Détail |
|---|---|
| **Objectif** | Fournir les prix de référence selon la zone géographique |
| **Produits suivis** | Poulet de chair, Bœuf (kg), Tomates (kg), Oignons (kg) |
| **Régions** | Dakar, Thiès, Touba, Saint‑Louis, Ziguinchor, Autre |
| **Source** | Saisie admin au départ ; futur : scraping ARM (Agence de Régulation des Marchés) |
| **Historique** | Conservation des prix pour analyse tendancielle |

### Grille de prix par défaut (FCFA)

| Produit | Dakar | Thiès | Touba | Saint‑Louis | Ziguinchor | Autre |
|---|---|---|---|---|---|---|
| Poulet de chair (unité) | 3 500 | 3 200 | 3 000 | 3 100 | 2 800 | 2 900 |
| Bœuf (kg) | 5 500 | 5 200 | 5 000 | 5 100 | 4 700 | 4 800 |
| Tomates (kg) | 1 200 | 1 000 | 950 | 1 050 | 850 | 900 |
| Oignons (kg) | 1 000 | 900 | 850 | 950 | 750 | 800 |

### Endpoints

| Méthode | Route | Description |
|---|---|---|
| `GET` | `/market/prices?region=Dakar` | Prix courants par région |
| `GET` | `/market/prices/history?product=Tomates&region=Dakar` | Historique d'un produit |
| `POST` | `/market/prices` | Ajouter / mettre à jour un prix (admin) |
| `GET` | `/market/products` | Liste des produits suivis |

### Collection MongoDB : `market_prices`

```json
{
  "_id": "ObjectId",
  "product": "Poulet de chair",
  "region": "Dakar",
  "price": 3500,
  "unit": "unité",
  "source": "admin",
  "recorded_at": "ISODate"
}
```

---

## F5 – Référentiel budget 1 million FCFA

| Élément | Détail |
|---|---|
| **Objectif** | Montrer ce qu'on peut faire avec 1 000 000 FCFA dans chaque secteur |
| **Format** | Tableau comparatif + graphique barres groupées |
| **Colonnes** | Secteur, investissement, coût mensuel, revenu mensuel, marge nette |

### Données de référence

| Secteur | Investissement | Coût mensuel | Revenu mensuel | Marge nette |
|---|---|---|---|---|
| Volailles | 1 000 000 | 250 000 | 400 000 | 150 000 |
| Bétail | 1 000 000 | 250 000 | 350 000 | 100 000 |
| Maraîchage | 1 000 000 | 250 000 | 450 000 | 200 000 |

### Endpoint

| Méthode | Route | Description |
|---|---|---|
| `GET` | `/finance/referentiel` | Retourne le référentiel comparatif |

---

## F6 – Opportunités sectorielles

| Élément | Détail |
|---|---|
| **Objectif** | Aider l'exploitant à identifier les meilleures pistes |
| **Format** | Deux groupes : Volailles & Bétail / Maraîchage |

### Volailles & Bétail

- Demande locale stable pour la viande blanche et rouge.
- Cycles courts (45 jours poulets de chair) → rotation rapide du capital.
- Valorisation des sous‑produits : fumier comme engrais, plumes, peaux.
- Marchés hebdomadaires (loumo) et contrats de fourniture hôtels/restaurants.
- Programmes gouvernementaux d'appui à l'élevage (PNDL, PADAER).
- **Aviculture intensive** en zone périurbaine (Dakar, Thiès).
- **Embouche bovine** avant Tabaski → marges de 30‑50 %.

### Maraîchage

- Forte demande urbaine en produits frais (tomate, oignon, piment, aubergine).
- Production échelonnée pour lisser les revenus toute l'année.
- Irrigation goutte‑à‑goutte et cultures sous serre → meilleur rendement.
- Circuits courts : vente directe, marchés, paniers hebdomadaires.
- Exportation vers sous‑région (Gambie, Mauritanie, Mali).
- **Zone des Niayes** : conditions climatiques idéales.
- Accès à des financements verts (FONGIP, DER/FJ).

### Endpoint

| Méthode | Route | Description |
|---|---|---|
| `GET` | `/sectors/opportunities` | Liste des opportunités par secteur |

### Collection MongoDB : `opportunities`

```json
{
  "_id": "ObjectId",
  "sector": "Volailles",
  "title": "Embouche bovine avant Tabaski",
  "description": "Marges de 30‑50 % sur l'embouche ...",
  "region": "Touba",
  "tags": ["élevage", "tabaski", "embouche"],
  "created_at": "ISODate"
}
```

---

## F7 – Formalisation de l'entreprise

| Élément | Détail |
|---|---|
| **Objectif** | Guider l'exploitant dans la formalisation administrative |

### Canaux de formalisation

| Canal | Coût (FCFA) | Délai | Contact |
|---|---|---|---|
| Registre du Commerce (RCCM) | 50 000 – 100 000 | 7 – 15 jours | Greffe du tribunal de commerce |
| Statut de Société (SARL / SAS) | 100 000 – 250 000 | 10 – 20 jours | Notaire / Guichet unique APIX |
| Agrément Ministère de l'Agriculture | 30 000 – 80 000 | 15 – 30 jours | Direction de l'Agriculture |
| Carte Agro‑Entrepreneur | 10 000 – 25 000 | 3 – 7 jours | Chambre nationale d'Agriculture |

### 6 étapes clés

1. **Définir le statut juridique** — Entreprise individuelle, GIE, SARL, SAS.
2. **Rassembler les pièces** — CNI, extrait de naissance, plan de localisation, statuts.
3. **Immatriculer l'entreprise** — Dépôt au greffe (RCCM) ou guichet unique APIX.
4. **Obtenir les autorisations sectorielles** — Agrément sanitaire (élevage), autorisation d'exploitation (maraîchage).
5. **Ouvrir un compte bancaire professionnel** — Banques : CBAO, BOA, Banque Atlantique, CMS, PAMECAS.
6. **Mettre en place la comptabilité** — Cahier simplifié ou logiciel (OHADA).

### Endpoint

| Méthode | Route | Description |
|---|---|---|
| `GET` | `/formalization/channels` | Canaux de formalisation |
| `GET` | `/formalization/steps` | Étapes clés |

---

## F8 – Plan d'investissement

| Élément | Détail |
|---|---|
| **Objectif** | Répartir le capital entre les différents postes |
| **Postes** | Volailles, Bétail, Maraîchage, Infrastructure, Formation |

### Répartition par défaut (capital = 1 000 000 FCFA)

| Poste | Montant (FCFA) | % | Priorité |
|---|---|---|---|
| Volailles | 350 000 | 35 % | 🔴 Élevée |
| Bétail | 300 000 | 30 % | 🔴 Élevée |
| Maraîchage | 200 000 | 20 % | 🟡 Moyenne |
| Infrastructure | 100 000 | 10 % | 🟡 Moyenne |
| Formation | 50 000 | 5 % | 🟢 Faible |

Le plan s'adapte dynamiquement au capital saisi et aux secteurs actifs.

### Endpoints

| Méthode | Route | Description |
|---|---|---|
| `GET` | `/finance/investment-plan` | Plan par défaut |
| `POST` | `/finance/investment-plan` | Plan personnalisé |

### Collection MongoDB : `investment_plans`

```json
{
  "_id": "ObjectId",
  "user_id": "ObjectId",
  "capital": 1000000,
  "postes": [
    { "name": "Volailles", "amount": 350000, "priority": "high" },
    { "name": "Bétail", "amount": 300000, "priority": "high" }
  ],
  "created_at": "ISODate"
}
```

---

## F9 – Conseils personnalisés

| Élément | Détail |
|---|---|
| **Objectif** | Adapter les recommandations au profil financier de l'exploitant |

### Règles métier

| Condition | Type | Message |
|---|---|---|
| Capital < 500 000 FCFA | ⚠️ Warning | Commencez par un seul secteur (maraîchage recommandé). Limitez les charges fixes. |
| 500 000 ≤ Capital ≤ 2 000 000 | ✅ Succès | Diversification possible. Combinez 2 secteurs complémentaires (ex : volailles + maraîchage). |
| Capital > 2 000 000 | ℹ️ Info | Envisagez la structuration : embauche, mécanisation, transformation agroalimentaire. |
| Marge nette < 0 | ❌ Erreur | Réduisez les charges ou augmentez le capital. Priorisez le secteur le plus rentable. |
| Marge nette > 0 | ✅ Succès | Rentable ! Retour sur investissement estimé : X mois. |

### Conseils avancés (par secteur et par région)

- **Région Dakar** — Favoriser les circuits courts et la vente directe.
- **Région Thiès / Niayes** — Exploiter le maraîchage intensif.
- **Région Touba** — Cibler l'embouche bovine avant les fêtes religieuses.
- **Saison sèche** — Prévoir l'irrigation et le stockage de fourrage.
- **Saison des pluies** — Privilégier les cultures pluviales et la vaccination du bétail.

### Endpoint

| Méthode | Route | Description |
|---|---|---|
| `GET` | `/advisory/advice?capital=X&region=Y` | Conseils personnalisés |

### Collection MongoDB : `advice_rules`

```json
{
  "_id": "ObjectId",
  "condition_type": "capital_range",
  "min_value": 500000,
  "max_value": 2000000,
  "severity": "success",
  "message_fr": "Diversification possible ...",
  "sector": null,
  "region": null,
  "season": null,
  "active": true
}
```

---

## F10 – Alertes & Notifications *(nouveau)*

| Élément | Détail |
|---|---|
| **Objectif** | Prévenir l'exploitant en cas d'événement important |
| **Types d'alertes** | Variation de prix > 15 %, budget dépassé, vaccinations à planifier, échéances admin |
| **Canaux** | In‑app (notifications), SMS (optionnel), email |

### Endpoints

| Méthode | Route | Description |
|---|---|---|
| `GET` | `/alerts` | Alertes de l'utilisateur |
| `PUT` | `/alerts/:id/read` | Marquer comme lue |
| `POST` | `/alerts/preferences` | Configurer les préférences |

### Collection MongoDB : `alerts`

```json
{
  "_id": "ObjectId",
  "user_id": "ObjectId",
  "type": "price_change",
  "title": "Hausse du prix du poulet à Dakar",
  "message": "Le prix du poulet de chair a augmenté de 18 % ...",
  "severity": "warning",
  "read": false,
  "created_at": "ISODate"
}
```

---

## F11 – Historique & Rapports *(nouveau)*

| Élément | Détail |
|---|---|
| **Objectif** | Suivre l'évolution de l'exploitation dans le temps |
| **Fonctionnalités** | Snapshots mensuels automatiques, export PDF/CSV, graphiques d'évolution |

### Endpoints

| Méthode | Route | Description |
|---|---|---|
| `GET` | `/finance/reports` | Liste des rapports |
| `GET` | `/finance/reports/:id` | Détail d'un rapport |
| `GET` | `/finance/reports/export?format=pdf` | Export PDF ou CSV |

### Collection MongoDB : `reports`

```json
{
  "_id": "ObjectId",
  "user_id": "ObjectId",
  "period": "2026-02",
  "summary": {
    "capital": 1000000,
    "revenus": 850000,
    "charges": 440000,
    "marge": 410000
  },
  "generated_at": "ISODate"
}
```

---

## F12 – Gestion de stock *(nouveau)*

| Élément | Détail |
|---|---|
| **Objectif** | Suivre les entrées/sorties de marchandises et d'intrants |
| **Catégories** | Aliments bétail, poussins, semences, récoltes, médicaments vétérinaires |
| **Alerte** | Seuil minimum → notification de réapprovisionnement |

### Endpoints

| Méthode | Route | Description |
|---|---|---|
| `GET` | `/stock` | Inventaire courant |
| `POST` | `/stock/entry` | Entrée de stock |
| `POST` | `/stock/exit` | Sortie de stock |
| `GET` | `/stock/history` | Historique des mouvements |

### Collection MongoDB : `stock`

```json
{
  "_id": "ObjectId",
  "user_id": "ObjectId",
  "item": "Aliment poulet",
  "category": "alimentation",
  "quantity": 50,
  "unit": "kg",
  "min_threshold": 10,
  "updated_at": "ISODate"
}
```

---

## F13 – Carnet de contacts fournisseurs / acheteurs *(nouveau)*

| Élément | Détail |
|---|---|
| **Objectif** | Centraliser les contacts commerciaux de l'exploitant |
| **Types** | Fournisseur, acheteur, partenaire, institution |
| **Infos** | Nom, téléphone, région, produits, notes |

### Endpoints

| Méthode | Route | Description |
|---|---|---|
| `GET` | `/contacts` | Liste des contacts |
| `POST` | `/contacts` | Ajouter un contact |
| `PUT` | `/contacts/:id` | Modifier |
| `DELETE` | `/contacts/:id` | Supprimer |

### Collection MongoDB : `contacts`

```json
{
  "_id": "ObjectId",
  "user_id": "ObjectId",
  "name": "Moussa Diop",
  "phone": "+221771234567",
  "type": "fournisseur",
  "region": "Thiès",
  "products": ["Aliment poulet", "Poussins"],
  "notes": "Livraison gratuite à partir de 50 kg",
  "created_at": "ISODate"
}
```

---

## F14 – Météo agricole *(nouveau)*

| Élément | Détail |
|---|---|
| **Objectif** | Aider l'exploitant à planifier en fonction de la météo |
| **Source** | API OpenWeatherMap ou WeatherAPI (gratuit) |
| **Données** | Température, pluie, humidité, prévisions 7 jours |
| **Conseils** | Associer météo ↔ recommandations agricoles |

### Endpoints

| Méthode | Route | Description |
|---|---|---|
| `GET` | `/weather?region=Dakar` | Météo actuelle + prévisions |
| `GET` | `/weather/recommendations?region=Dakar` | Recommandations agricoles liées |

---

## Modèle de données (NoSQL)

### Résumé des collections MongoDB

| Collection | Description | Clé principale |
|---|---|---|
| `users` | Comptes utilisateurs | `email` |
| `exploitant_profiles` | Config du profil exploitant | `user_id` |
| `financial_snapshots` | Snapshots du tableau de bord | `user_id` + `created_at` |
| `market_prices` | Prix du marché par région | `product` + `region` + `recorded_at` |
| `opportunities` | Opportunités par secteur | `sector` |
| `investment_plans` | Plans d'investissement | `user_id` |
| `advice_rules` | Règles de conseils | `condition_type` |
| `alerts` | Alertes utilisateur | `user_id` |
| `reports` | Rapports mensuels | `user_id` + `period` |
| `stock` | Inventaire | `user_id` + `item` |
| `contacts` | Carnet de contacts | `user_id` |

### Index recommandés

```javascript
db.users.createIndex({ "email": 1 }, { unique: true })
db.users.createIndex({ "phone": 1 }, { unique: true })
db.market_prices.createIndex({ "product": 1, "region": 1, "recorded_at": -1 })
db.financial_snapshots.createIndex({ "user_id": 1, "created_at": -1 })
db.alerts.createIndex({ "user_id": 1, "read": 1, "created_at": -1 })
db.stock.createIndex({ "user_id": 1, "category": 1 })
db.contacts.createIndex({ "user_id": 1, "type": 1 })
db.reports.createIndex({ "user_id": 1, "period": -1 })
```
