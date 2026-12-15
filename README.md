# Flandres-Immo

Tableau de bord d’analyse du marché immobilier français à partir des données DVF : ventes de maisons et d’appartements, prix, surfaces et évolutions par commune. Le projet croise également les ventes avec des données de loyers, de revenus et de taux de crédit.

Un rapport de synthèse se trouve ici : [Rapport de Synthèse](https://docs.google.com/document/d/1sDPxBsIlJB5wSDmgLF1dURtf4nTuQR8wv-4lubLcaIo/edit?tab=t.0)

![Dashboard_accueil](Images/dashboard_accueil.png)

## Présentation

Flandres-Immo prépare et analyse les données immobilières puis les présente dans une application Streamlit. Les données DVF couvrent plusieurs départements français (Nord, Pas-de-Calais, Haute Garonne, Gironde, Hérault, Bouches du Rhône, Paris, Rhône, Ile-et-Vilaine, Loire-Atlantique, Alpes maritimes). Le tableau de bord permet d’explorer les 10 grandes villes françaises, de comparer les ventes de maisons, d'appartements, les analyses comprennent les volumes de ventes, les prix moyens et médians, les prix au mètre carré, les surfaces ainsi que leurs évolutions mensuelles. D’autres pages du tableau de bord présentent des indicateurs de loyers, de revenus et de crédit.

## Fonctionnalités

- Nettoyage et préparation des fichiers bruts.
- Stockage et calculs analytiques avec DuckDB.
- Création de vues SQL à partir des scripts du dossier `Analyse/`.
- Exploration interactive des indicateurs dans Streamlit.
- Connexion facultative à Snowflake pour servir les données de l’application déployée.

## Sources des données

Les fichiers à utiliser sont disponibles dans les sources suivantes :

- [DVF – Demandes de valeurs foncières](https://www.data.gouv.fr/datasets/statistiques-dvf) : transactions immobilières.
- [Explorer les données DVF](https://explore.data.gouv.fr/fr/immobilier?onglet=carte&filtre=tous).
- [Loyers, prix et rendement locatif brut par commune – millésime 2026](https://www.data.gouv.fr/datasets/loyers-prix-et-rendement-locatif-brut-par-commune-millesime-2026?utm_source=chatgpt.com&resource_id=776bd0d6-23b0-4e93-a7af-02677374e713).
- [Carte des loyers par commune](https://www.data.gouv.fr/datasets/carte-des-loyers-indicateurs-de-loyers-dannonce-par-commune-en-2025).
- [Revenus à la commune en France](https://www.data.gouv.fr/datasets/revenus-a-la-commune-en-france?utm_source=chatgpt.com&resource_id=d4d11259-964b-4c39-b81a-73bb735582e6).
- [Historique des taux de crédit immobilier](https://www.magnolia.fr/pret-immobilier/taux/historique).

Les fichiers fournis pour le projet (donneés brutes) sont également regroupés sur le [Google Drive du projet](https://drive.google.com/drive/folders/1v3lk3WeW6DYH5Ws5RH9IZJtzijcrBrjb?usp=drive_link).

## Prérequis

- Python 3.12 recommandé.
- Les fichiers de données nécessaires, à récupérer auprès des sources ci-dessus ou sur le Google Drive.

## Installation et utilisation

Exécuter les commandes depuis la racine du dépôt : plusieurs scripts utilisent des chemins relatifs.

### 1. Cloner le projet

```bash
git clone https://github.com/Flandres-Immo/Flandres-Immo.git
```
```
Flandres-Immo/
│
├── Data/
│   ├── Bronze/
│   │   ├── dvf Alpes Maritimes.csv 
│   │   ⋮
│   │ 
│   ├── Silver/
│   │   ├── dvf Alpes Maritimes.csv 
│   │   ⋮
│
├── Database/
│   ├── scriptCreationDB.py
|   └── dashboard.duckdb
|
├── Docs/
│   ├── guide-dutilisation-des-donnees.pdf
│   └── note-methodologique.pdf
│
├── Nettoyage/
│   ├── script.py
│   └── agregation.py
│
├── Analyse/
│   ├── volumetrie.py
│   └── statistiques.py
│
├── Images/
│   └── Dashboard.png
│
├── vues/
│   ├── 1_page.py
│   ├── 2_page.py
│   │   ⋮
│
├── app.py
├── requirements.txt
└── README.md
```

### 3. Ajouter les données brutes

Placer les fichiers bruts dans `Data/Bronze/`. Créer le dossier s’il n’existe pas après le Git Clone.

### 4. Nettoyer les données

```bash
python Nettoyage/script_nettoyage_final.py
```

Les fichiers préparés sont écrits dans `Data/Silver/`, créé si nécessaire.

### 5. Créer et remplir la base DuckDB

```bash
python Database/construction_DB.py
```

Ce script crée `Database/dashboard.duckdb` et le remplit à partir des fichiers de `Data/Silver/`. **Il supprime et recrée la base existante** : sauvegarder toute base locale à conserver avant de le relancer.

### 6. Créer les vues d’analyse

```bash
python Analyse/script_analyses.py
```

Le script exécute les fichiers SQL présents dans `Analyse/` et crée les vues utilisées par le tableau de bord.

### 7. Lancer l’application

```bash
streamlit run app.py
```

L’application locale est ensuite disponible à l’adresse [http://localhost:8501](http://localhost:8501).

L’application utilise l’authentification Google configurée avec Streamlit. Pour les obtenir les paramètres d’authentification, contacter le responsable du projet.

### Choisir la source des données

Par défaut, l’application utilise Snowflake si la connexion `[connections.snowflake]` est configurée. Sinon, elle utilise `Database/dashboard.duckdb`. Pour forcer l’utilisation de DuckDB :

Sous Windows PowerShell :

```powershell
$env:FLANDRES_SOURCE = "duckdb"
streamlit run app.py
```

La version déployée est accessible à l’adresse [https://flandres-immo.streamlit.app/](https://flandres-immo.streamlit.app/).

## Snowflake

DuckDB reste l’outil de calcul local, Snowflake peut servir les tables et vues à l’application déployée.

- **Configuration initiale** : exécuter `Database/snowflake_setup.sql` dans Snowsight avec le rôle `ACCOUNTADMIN` (déjà effectué pour l’environnement actuel).
- **Synchroniser les données** : reconstruire la base DuckDB et ses vues, puis lancer depuis la racine :

  ```bash
  python Database/sync_snowflake.py
  ```

  Pour ne synchroniser que certaines tables :

  ```bash
  python Database/sync_snowflake.py ventes revenus
  ```

- **Secrets** : les connexions sont configurées dans `.streamlit/secrets.toml`, fichier qui ne doit jamais être commité. La section `[connections.snowflake]` sert à la lecture par l’application (`FLANDRES_APP_USER`) et `[connections.snowflake_equipe]` au chargement des données (`FLANDRES_LOADER_USER`). Demander les paramètres au responsable du projet.

## Structure du projet

```text
Flandres-Immo/
├── Analyse/                         # Scripts d'analyses et vues SQL
├── Data/
│   ├── Bronze/                      # Données sources brutes (à fournir)
│   └── Silver/                      # Données nettoyées, générées automatiquement
├── Database/
│   ├── database.sql                 # Schéma des tables
│   ├── construction_DB.py           # Création et chargement de DuckDB
│   ├── dashboard.duckdb             # Base de données générée automatiquement
│   └── sync_snowflake.py            # Synchronisation de la base de données vers Snowflake
├── Nettoyage/
│   └── script_nettoyage_final.py    # Nettoyage des données brutes
├── vues/                            # Affichages Streamlit
├── app.py                           # Point d’entrée de l’application Streamlit
├── requirements.txt                 # Librairies Python
└── README.md
```
