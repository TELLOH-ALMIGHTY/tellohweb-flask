# TellohWeb — Boutique E-commerce (Flask + SQLite)

Application web e-commerce développée avec **Python (Flask)** et **SQLite**, pensée pour la vente locale avec **paiement à la réception (Cash)**, **MTN Mobile Money**, **Orange Money** ou autre mode convenu.

## Structure du projet

```text
tellohweb-flask/
├── app.py                   # Application Flask, routes boutique & admin protégé
├── requirements.txt         # Dépendances Python (UTF-8 propre)
├── .env.example             # Exemple de configuration (admin caché & numéros MoMo/OM)
├── static/
│   ├── css/style.css        # Design TellohWeb (#2563eb, #f8fafc, #ffffff) + responsive
│   ├── js/app.js            # Menu mobile, tri, paiement dynamique, modales admin
│   └── uploads/             # Images des produits ajoutées par l'admin
└── templates/
    ├── base.html            # Gabarit principal (sans aucun lien admin public)
    ├── index.html           # Catalogue, recherche, filtres et tri
    ├── product.html         # Fiche produit détaillée
    ├── cart.html            # Panier
    ├── checkout.html        # Commande (Cash à la réception / MoMo / OM / Autre)
    ├── order_success.html   # Confirmation de commande
    ├── admin_login.html     # Connexion administrateur (route cachée)
    └── admin.html           # Tableau de bord admin (produits + images + commandes)
```

## Installation et lancement en local

```bash
python -m venv .venv
# Windows PowerShell :
.venv\Scripts\Activate.ps1
# Linux / macOS :
source .venv/bin/activate

pip install -r requirements.txt
python app.py
```

Ouvre ensuite `http://localhost:5000` dans ton navigateur.

## Accès administrateur (caché du public)

Aucun lien vers l’administration n’apparaît sur la boutique publique.
- **URL de connexion par défaut** : `http://localhost:5000/gestion-telloh/connexion`
- **Identifiant par défaut** : `telloh`
- **Mot de passe par défaut** : `Telloh2026!`

*(Pense à changer `ADMIN_USER`, `ADMIN_PASSWORD`, `ADMIN_LOGIN_PATH` et `SESSION_SECRET` dans tes variables d’environnement avant de mettre le site en ligne.)*

## Fonctionnalités incluses

- Boutique responsive aux couleurs de **TellohWeb** (`#2563eb`, `#1d4ed8`, `#eff6ff`, `#f8fafc`).
- Recherche, filtrage par catégorie, tri par nouveautés ou par prix, fiches produits et panier persistant.
- Commande complète enregistrée en base SQLite avec 4 modes de paiement :
  - Paiement en **Cash à la réception**
  - **MTN Mobile Money (MoMo)**
  - **Orange Money (OM)**
  - **Autre mode**
- Espace **Admin protégé par mot de passe haché** : ajout rapide de produits (upload d’image locale ou lien URL), modification, suppression et suivi des commandes clients (mise à jour du statut).
- Zéro API externe inutile : fonctionne proprement même avec une connexion limitée.
