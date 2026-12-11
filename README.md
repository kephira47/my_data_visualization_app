# Auto Senegal — Car Market Data Collection & Analytics

Bilingual (**English / Français**) Streamlit web application for collecting, cleaning, storing, and analyzing used and new car listings in Senegal from **Dakar-Auto** and **Gaaraas**.

---

## English Version

### Application Overview

**Auto Senegal** is an end-to-end data collection and visualization platform built with **Streamlit**, **Selenium**, **pandas**, **SQLite**, and **Plotly**. It combines live web scraping, pre-collected raw datasets, automated data cleaning, persistent local storage, and an interactive analytics dashboard with an integrated **English / French** language switcher (English by default).

### Key Features

- **Home**: Overview of the Senegalese car market with live listing counters from the SQLite database (`dakar_auto` and `gaaraas` tables) and quick navigation cards.
- **Live Scraper**: Real-time multi-page scraping with **Selenium** (Dakar-Auto & Gaaraas), progress bar tracking, automatic data cleaning (numeric parsing, outlier filtering, median imputation, deduplication), preview tabs (*Cleaned data* vs. *Raw data*), CSV export, and one-click saving to SQLite.
- **Raw Data**: Direct access to uncleaned CSV files collected via the **Web Scraper** browser extension (`data/raw/`), with a 100-row preview and one-click download.
- **Interactive Dashboard**: Source-by-source analytics (`Dakar-Auto` and `Gaaraas`) featuring:
  - Dynamic filters by **brand**, **year range**, and **transmission / gearbox**.
  - Key metrics: total listings, average price, median price, and average mileage (FCFA / km).
  - Interactive **Plotly** charts: Top 10 brands, price distribution with median line, average price trend by year, fuel type / region breakdown, price vs. mileage scatter plot, and vehicle category / gearbox distribution.
  - Top-brands summary table and expandable filtered listings table (with car photo thumbnails for Dakar-Auto).
- **Evaluation**: Embedded links to **KoboToolbox** and **Google Forms** user feedback surveys.
- **Database Auto-Initialization**: Automatically populates `database/auto.db` from cleaned CSVs in `data/clean/` on startup (with smart filename, encoding, and separator detection) and includes a **Reload CSVs** button in the sidebar.

### Project Structure

| File / Folder | Description |
| :--- | :--- |
| `app.py` | Main Streamlit application (Home, Scraper, Raw Data, Dashboard, Evaluation, EN/FR switcher) |
| `scraper.py` | Selenium scraping pipelines and data cleaning functions for Dakar-Auto & Gaaraas |
| `db.py` | SQLite database manager (`database/auto.db`), column normalization, and smart CSV auto-loader |
| `data/raw/` | Raw CSV files collected with Web Scraper (`dakar-auto-com.csv`, `gaaraas-com.csv`) |
| `data/clean/` | Cleaned CSV datasets used to initialize the SQLite tables |
| `database/auto.db` | SQLite database storing the `dakar_auto` and `gaaraas` tables |
| `requirements.txt` | Python dependencies (`streamlit`, `pandas`, `plotly`, `selenium`, etc.) |
| `packages.txt` | System packages required for Streamlit Cloud (`chromium`, `chromium-driver`) |

### Run Locally (All Methods)

Before starting, make sure **Google Chrome** is installed on your machine (required for the live Selenium scraper).

#### Method 1: Anaconda PowerShell Prompt (Recommended on Windows)

1. Open **Anaconda PowerShell Prompt** from the Windows Start menu.
2. Navigate to the project folder:
   ```powershell
   cd "C:\path\to\your\project"
   ```
3. Create and activate a dedicated Conda environment:
   ```powershell
   conda create -n auto-senegal python=3.11 -y
   conda activate auto-senegal
   ```
4. Install the Python dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
5. *(Optional, if Selenium cannot auto-download the Chrome driver)* Install `webdriver-manager` or place `chromedriver.exe` matching your Chrome version in the project root:
   ```powershell
   pip install webdriver-manager
   ```
6. Launch the Streamlit app:
   ```powershell
   streamlit run app.py
   ```
7. Your browser opens automatically at `http://localhost:8501`.

#### Method 2: Standard Python `venv` (Windows PowerShell)

```powershell
cd "C:\path\to\your\project"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

*(If PowerShell blocks script execution, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` first.)*

#### Method 3: Standard Python `venv` (macOS / Linux)

```bash
cd /path/to/your/project
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

### Deploy to Streamlit Community Cloud

1. Push the project (including `app.py`, `db.py`, `scraper.py`, `requirements.txt`, `packages.txt`, and `data/clean/*.csv`) to a **GitHub** repository.
2. Ensure `packages.txt` contains:
   ```text
   chromium
   chromium-driver
   ```
3. Go to [share.streamlit.io](https://www.google.com/search?q=https%3A%2F%2Fshare.streamlit.io%2F), connect your GitHub repository, select `app.py` as the main file, and click **Deploy**.

---

## Version Française

### Description de l'application

**Auto Sénégal** est une application web complète de collecte, de nettoyage et d'analyse des annonces automobiles au Sénégal (issues de **Dakar-Auto** et **Gaaraas**). Développée avec **Streamlit**, **Selenium**, **pandas**, **SQLite** et **Plotly**, elle intègre un sélecteur de langue **Anglais / Français** directement dans la barre latérale (anglais activé par défaut).

### Fonctionnalités principales

- **Accueil** : Présentation du marché automobile sénégalais avec compteurs en direct des annonces stockées dans SQLite (`dakar_auto` et `gaaraas`) et accès rapide aux modules.
- **Scraper** : Collecte en direct sur plusieurs pages avec **Selenium** (Dakar-Auto et Gaaraas), barre de progression, nettoyage automatique (extraction numérique, filtrage des valeurs aberrantes, imputation par la médiane, suppression des doublons), aperçu comparatif (*Données nettoyées* / *Données brutes*), export CSV et insertion directe dans la base SQLite.
- **Données brutes** : Accès aux fichiers CSV bruts collectés via l'extension **Web Scraper** (`data/raw/`), avec aperçu des 100 premières lignes et téléchargement direct.
- **Dashboard** : Tableau de bord interactif par source (`Dakar-Auto` et `Gaaraas`) comprenant :
  - Des filtres dynamiques par **marque**, **plage d'années** et **transmission / boîte de vitesse**.
  - Des indicateurs clés : nombre d'annonces, prix moyen, prix médian et kilométrage moyen (FCFA / km).
  - Des graphiques interactifs **Plotly** : top 10 des marques, distribution des prix avec ligne médiane, évolution du prix moyen par année, répartition par carburant ou par région, nuage de points prix/kilométrage et catégories de véhicules.
  - Un tableau récapitulatif des marques et la liste complète des annonces filtrées (avec aperçu photo pour Dakar-Auto).
- **Évaluation** : Liens directs vers les formulaires d'avis utilisateurs **KoboToolbox** et **Google Forms**.
- **Initialisation automatique de la base** : Remplissage automatique de `database/auto.db` depuis les fichiers CSV de `data/clean/` au démarrage (avec détection automatique du nom de fichier, de l'encodage et du séparateur `,` ou `;`) et bouton **Recharger les CSV** dans la barre latérale.

### Structure du projet

| Fichier / Dossier | Rôle |
| :--- | :--- |
| `app.py` | Application Streamlit principale (Accueil, Scraper, Données brutes, Dashboard, Évaluation, traduction EN/FR) |
| `scraper.py` | Fonctions de scraping Selenium et de nettoyage des données (Dakar-Auto et Gaaraas) |
| `db.py` | Gestion de la base SQLite (`database/auto.db`), normalisation des colonnes et import intelligent des CSV |
| `data/raw/` | Fichiers CSV bruts collectés avec Web Scraper (`dakar-auto-com.csv`, `gaaraas-com.csv`) |
| `data/clean/` | Fichiers CSV nettoyés servant à initialiser les tables SQLite |
| `database/auto.db` | Base de données SQLite contenant les tables `dakar_auto` et `gaaraas` |
| `requirements.txt` | Dépendances Python (`streamlit`, `pandas`, `plotly`, `selenium`, etc.) |
| `packages.txt` | Paquets système pour Streamlit Cloud (`chromium`, `chromium-driver`) |

### Lancer l'application en local (toutes les méthodes)

Avant de commencer, assure-toi que **Google Chrome** est installé sur ton ordinateur (indispensable pour le scraping Selenium en direct).

#### Méthode 1 : Anaconda PowerShell Prompt (Recommandée sous Windows)

1. Ouvre **Anaconda PowerShell Prompt** depuis le menu Démarrer de Windows.
2. Place-toi dans le dossier du projet :
   ```powershell
   cd "C:\chemin\vers\ton\projet"
   ```
3. Crée et active un environnement Conda dédié :
   ```powershell
   conda create -n auto-senegal python=3.11 -y
   conda activate auto-senegal
   ```
4. Installe les dépendances Python :
   ```powershell
   pip install -r requirements.txt
   ```
5. *(Optionnel, si Selenium ne parvient pas à télécharger le pilote Chrome automatiquement)* Installe `webdriver-manager` ou place `chromedriver.exe` (correspondant à ta version de Chrome) à la racine du projet :
   ```powershell
   pip install webdriver-manager
   ```
6. Lance l'application Streamlit :
   ```powershell
   streamlit run app.py
   ```
7. L'application s'ouvre automatiquement dans ton navigateur à l'adresse `http://localhost:8501`.

#### Méthode 2 : Environnement virtuel Python `venv` (Windows PowerShell)

```powershell
cd "C:\chemin\vers\ton\projet"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

*(Si PowerShell bloque l'activation du script, exécute d'abord `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`.)*

#### Méthode 3 : Environnement virtuel Python `venv` (macOS / Linux)

```bash
cd /chemin/vers/ton/projet
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

### Déploiement sur Streamlit Community Cloud

1. Pousse l'ensemble du projet (`app.py`, `db.py`, `scraper.py`, `requirements.txt`, `packages.txt` et les fichiers `data/clean/*.csv`) sur un dépôt **GitHub**.
2. Vérifie que `packages.txt` contient bien :
   ```text
   chromium
   chromium-driver
   ```
3. Connecte-toi sur [share.streamlit.io](https://www.google.com/search?q=https%3A%2F%2Fshare.streamlit.io%2F), sélectionne ton dépôt GitHub, indique `app.py` comme fichier principal puis clique sur **Deploy**.
