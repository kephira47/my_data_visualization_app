"""Application Streamlit — Auto Senegal (Dakar-Auto & Gaaraas)."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

import db
import scraper

BASE_DIR = Path(__file__).parent
RAW_FILES = {
    "Dakar-Auto": BASE_DIR / "data" / "raw" / "dakar-auto-com.csv",
    "Gaaraas": BASE_DIR / "data" / "raw" / "gaaraas-com.csv",
}
KOBO_URL = "https://ee.kobotoolbox.org/x/x0CoDwBF"
GFORM_URL = (
    "https://docs.google.com/forms/d/e/1FAIpQLSfqwjpKa0Hi7CLmvYzkuYv4ziiutoXN2IKgjecE-"
    "OOjH7JYEg/viewform?usp=dialog"
)

# Palette vibrante : encre marine, émeraude Sénégal, or safran, bleu océan, corail, violet
NAVY = "#0B2A36"
TEAL = "#0F4C5C"
EMERALD = "#00853F"
OCHRE = "#E9A820"
BLUE = "#0E6BA8"
CORAL = "#E14D43"
VIOLET = "#7C3AED"
SLATE = "#4E6B7A"

PALETTE = [EMERALD, OCHRE, BLUE, CORAL, VIOLET, "#06B6D4", "#EC4899", TEAL]
px.defaults.template = "plotly_white"
px.defaults.color_discrete_sequence = PALETTE

st.set_page_config(page_title="Auto Senegal", page_icon="🚗", layout="wide")

# --------------------------------------------------------------------------- #
# Traductions (Anglais en priorité, Français en option)
# --------------------------------------------------------------------------- #
TEXTS = {
    "en": {
        "lang_label": "Language",
        "sidebar_sub": "Dakar-Auto & Gaaraas",
        "db_status": "Database status",
        "reload_csv": "Reload CSVs",
        "nav": {
            "home": "Home",
            "scraper": "Scraper",
            "raw": "Raw Data",
            "dashboard": "Dashboard",
            "evaluation": "Evaluation",
        },
        "hero_badge": "Car Market · Senegal",
        "hero_title": "The Senegalese car market, listing by listing",
        "hero_sub": (
            "Collect car listings from Dakar-Auto and Gaaraas, clean the data, "
            "and explore prices, brands, and mileage at a glance."
        ),
        "dakar_listings": "Dakar-Auto listings",
        "gaaraas_listings": "Gaaraas listings",
        "what_you_can_do": "What you can do here",
        "card_scraper_t": "Scraper",
        "card_scraper_d": "Run a live Selenium scrape and save the results to the database.",
        "card_raw_t": "Raw Data",
        "card_raw_d": "Download the raw files collected with Web Scraper, uncleaned.",
        "card_dash_t": "Dashboard",
        "card_dash_d": "Filter by brand, year, and transmission, then compare prices.",
        "card_eval_t": "Evaluation",
        "card_eval_d": "Share your feedback on the app via Kobo or Google Forms.",
        "sources_tools": "Sources & tools",
        "sources_body": (
            "Listings come from [Dakar-Auto](https://dakar-auto.com/senegal/voitures-4) and "
            "[Gaaraas](https://www.gaaraas.com/fr/users/dakar-auto). The app relies on **Selenium** "
            "for scraping, **pandas** for cleaning, **SQLite** for storage, and **Plotly** for interactive charts."
        ),
        "scraper_title": "Scraper",
        "scraper_sub": "Collect live listings with Selenium. Page count is capped to keep responses fast.",
        "source": "Source",
        "start_page": "Start page",
        "pages_to_scrape": "Pages to scrape",
        "start_scraping": "Start scraping",
        "starting_browser": "Starting browser…",
        "scrape_done": "Scraping complete",
        "scrape_empty": "No listings retrieved: the page is empty or the site is unreachable.",
        "scrape_fail": "Scraping failed: {err}",
        "raw_count": "Raw listings",
        "clean_count": "After cleaning",
        "tab_clean": "Cleaned data",
        "tab_raw": "Raw data",
        "dl_clean": "Download cleaned CSV",
        "save_db": "Save to database",
        "saved_msg": "{n} rows added to table « {table} ».",
        "raw_title": "Raw Data",
        "raw_sub": "Files collected with the Web Scraper extension, as-is, without cleaning.",
        "file_missing": "File not found: {name}. Place it inside the data/raw folder.",
        "download": "Download",
        "preview_100": "Preview first 100 rows",
        "dash_title": "Dashboard",
        "dash_sub": "Cleaned data, source by source. Filters apply to all charts.",
        "empty_detected": "Table « {table} » is empty in SQLite, but `{name}` was detected.",
        "import_now": "Import {name} now",
        "empty_missing": (
            "Table « {table} » is empty and no matching CSV was found in `data/clean/` "
            "(expected: `{expected}`)."
        ),
        "files_present": "Files found in `data/clean/`: {files}",
        "brand": "Brand",
        "year": "Year",
        "no_valid_year": "Year: no valid data",
        "transmission": "Transmission",
        "filter_count": "{shown} listings shown out of {total}",
        "no_filter_match": "No listings match these filters. Widen your selection.",
        "kpi_listings": "Listings",
        "kpi_avg_price": "Average price",
        "kpi_med_price": "Median price",
        "kpi_avg_km": "Average mileage",
        "sec_brands_prices": "Brands & prices",
        "chart_top_brands": "Top 10 most listed brands",
        "chart_price_dist": "Price distribution (99% of listings)",
        "median_label": "Median",
        "no_valid_price": "No valid prices to display.",
        "sec_trends": "Trends & breakdown",
        "chart_price_year": "Average price by year",
        "insufficient_year": "Not enough data for the yearly trend.",
        "chart_fuel": "Breakdown by fuel type",
        "chart_region": "Listings by region",
        "sec_km_cat": "Mileage & categories",
        "chart_scatter": "Price vs. mileage (sample)",
        "insufficient_scatter": "Not enough data for the scatter plot.",
        "chart_cat": "Listings by vehicle category",
        "chart_gearbox": "Breakdown by gearbox type",
        "sec_glance": "Brands at a glance",
        "col_brand": "Brand",
        "col_listings": "Listings",
        "col_med_price": "Median price (FCFA)",
        "col_avg_km": "Average mileage (km)",
        "view_filtered": "View filtered listings",
        "col_photo": "Photo",
        "col_price": "Price (FCFA)",
        "col_km": "Mileage",
        "eval_title": "Evaluation",
        "eval_sub": "Your feedback helps improve the app. Choose your preferred form.",
        "kobo_title": "Kobo Form",
        "kobo_desc": "Submit your response directly via KoboToolbox.",
        "kobo_btn": "Open Kobo Form",
        "gform_title": "Google Forms",
        "gform_desc": "Submit your response directly via Google Forms.",
        "gform_btn": "Open Google Form",
        "labels": dict(
            brand="Brand",
            price="Price (FCFA)",
            year="Year",
            mileage="Mileage (km)",
            annonces="Listings",
            categorie="Category",
            region="Region",
            fuel_type="Fuel type",
            transmission="Transmission",
            gearbox_type="Gearbox",
        ),
    },
    "fr": {
        "lang_label": "Langue",
        "sidebar_sub": "Dakar-Auto et Gaaraas",
        "db_status": "État de la base",
        "reload_csv": "Recharger les CSV",
        "nav": {
            "home": "Accueil",
            "scraper": "Scraper",
            "raw": "Données brutes",
            "dashboard": "Dashboard",
            "evaluation": "Évaluation",
        },
        "hero_badge": "Marché automobile · Sénégal",
        "hero_title": "Le marché automobile sénégalais, annonce par annonce",
        "hero_sub": (
            "Collecte les annonces de Dakar-Auto et de Gaaraas, nettoie-les "
            "et explore les prix, les marques et les kilométrages en un coup d'œil."
        ),
        "dakar_listings": "annonces Dakar-Auto",
        "gaaraas_listings": "annonces Gaaraas",
        "what_you_can_do": "Ce que tu peux faire ici",
        "card_scraper_t": "Scraper",
        "card_scraper_d": "Lance une collecte Selenium en direct et enregistre le résultat dans la base.",
        "card_raw_t": "Données brutes",
        "card_raw_d": "Télécharge les fichiers collectés avec Web Scraper, sans nettoyage.",
        "card_dash_t": "Dashboard",
        "card_dash_d": "Filtre par marque, année et transmission, puis compare les prix.",
        "card_eval_t": "Évaluation",
        "card_eval_d": "Donne ton avis sur l'application via Kobo ou Google Forms.",
        "sources_tools": "Sources et outils",
        "sources_body": (
            "Les annonces proviennent de [Dakar-Auto](https://dakar-auto.com/senegal/voitures-4) et de "
            "[Gaaraas](https://www.gaaraas.com/fr/users/dakar-auto). L'application s'appuie sur **Selenium** "
            "pour la collecte, **pandas** pour le nettoyage, **SQLite** pour le stockage et **Plotly** pour les graphiques interactifs."
        ),
        "scraper_title": "Scraper",
        "scraper_sub": "Collecte des annonces en direct avec Selenium. Le nombre de pages est limité pour garder une réponse rapide.",
        "source": "Source",
        "start_page": "Page de départ",
        "pages_to_scrape": "Nombre de pages à scraper",
        "start_scraping": "Lancer le scraping",
        "starting_browser": "Démarrage du navigateur…",
        "scrape_done": "Collecte terminée",
        "scrape_empty": "Aucune annonce récupérée : la page est vide ou le site est inaccessible.",
        "scrape_fail": "Le scraping a échoué : {err}",
        "raw_count": "Annonces brutes",
        "clean_count": "Après nettoyage",
        "tab_clean": "Données nettoyées",
        "tab_raw": "Données brutes",
        "dl_clean": "Télécharger le CSV nettoyé",
        "save_db": "Enregistrer dans la base",
        "saved_msg": "{n} lignes ajoutées à la table « {table} ».",
        "raw_title": "Données brutes",
        "raw_sub": "Fichiers collectés avec l'extension Web Scraper, tels quels, sans nettoyage.",
        "file_missing": "Fichier introuvable : {name}. Place-le dans le dossier data/raw.",
        "download": "Télécharger",
        "preview_100": "Aperçu des 100 premières lignes",
        "dash_title": "Dashboard",
        "dash_sub": "Les données nettoyées, source par source. Les filtres s'appliquent à tous les graphiques.",
        "empty_detected": "La table « {table} » est vide dans SQLite, mais le fichier `{name}` a été détecté.",
        "import_now": "Importer {name} maintenant",
        "empty_missing": (
            "La table « {table} » est vide et aucun CSV correspondant n'a été trouvé "
            "dans `data/clean/` (attendu : `{expected}`)."
        ),
        "files_present": "Fichiers présents dans `data/clean/` : {files}",
        "brand": "Marque",
        "year": "Année",
        "no_valid_year": "Année : aucune donnée valide",
        "transmission": "Transmission",
        "filter_count": "{shown} annonces affichées sur {total}",
        "no_filter_match": "Aucune annonce ne correspond à ces filtres. Élargis la sélection.",
        "kpi_listings": "Annonces",
        "kpi_avg_price": "Prix moyen",
        "kpi_med_price": "Prix médian",
        "kpi_avg_km": "Kilométrage moyen",
        "sec_brands_prices": "Marques et prix",
        "chart_top_brands": "Les 10 marques les plus présentes",
        "chart_price_dist": "Répartition des prix (99 % des annonces)",
        "median_label": "Médiane",
        "no_valid_price": "Aucun prix valide à afficher.",
        "sec_trends": "Évolution et répartition",
        "chart_price_year": "Prix moyen selon l'année",
        "insufficient_year": "Données insuffisantes pour la courbe annuelle.",
        "chart_fuel": "Répartition par carburant",
        "chart_region": "Annonces par région",
        "sec_km_cat": "Kilométrage et catégories",
        "chart_scatter": "Prix selon le kilométrage (échantillon)",
        "insufficient_scatter": "Données insuffisantes pour le nuage de points.",
        "chart_cat": "Annonces par catégorie de véhicule",
        "chart_gearbox": "Répartition par boîte de vitesse",
        "sec_glance": "Les marques en un coup d'œil",
        "col_brand": "Marque",
        "col_listings": "Annonces",
        "col_med_price": "Prix médian (FCFA)",
        "col_avg_km": "Kilométrage moyen (km)",
        "view_filtered": "Voir les annonces filtrées",
        "col_photo": "Photo",
        "col_price": "Prix (FCFA)",
        "col_km": "Kilométrage",
        "eval_title": "Évaluation",
        "eval_sub": "Ton avis sur l'application nous aide à l'améliorer. Choisis le formulaire que tu préfères.",
        "kobo_title": "Formulaire Kobo",
        "kobo_desc": "Réponds directement depuis KoboToolbox.",
        "kobo_btn": "Ouvrir le formulaire Kobo",
        "gform_title": "Formulaire Google Forms",
        "gform_desc": "Réponds directement depuis Google Forms.",
        "gform_btn": "Ouvrir le formulaire Google",
        "labels": dict(
            brand="Marque",
            price="Prix (FCFA)",
            year="Année",
            mileage="Kilométrage (km)",
            annonces="Annonces",
            categorie="Catégorie",
            region="Région",
            fuel_type="Carburant",
            transmission="Transmission",
            gearbox_type="Boîte de vitesse",
        ),
    },
}

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;700;800&family=Public+Sans:wght@400;500;600;700&display=swap');

.stApp {{
  font-family: 'Public Sans', sans-serif;
  background: linear-gradient(160deg, #ECF7F5 0%, #F7FAFC 48%, #FFF8EB 100%);
  color: {NAVY};
}}
.block-container {{
  padding-top: 3.2rem !important;
  padding-bottom: 3rem;
  max-width: 1200px;
}}

/* Sidebar sombre et colorée */
[data-testid="stSidebar"] {{
  background: linear-gradient(180deg, {NAVY} 0%, #0E4152 60%, #0B3844 100%);
  border-right: 3px solid {OCHRE};
}}
[data-testid="stSidebar"] * {{
  color: #EAF4F7;
}}
[data-testid="stSidebar"] .stRadio > div {{
  gap: .35rem;
}}
[data-testid="stSidebar"] .stRadio label {{
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 10px;
  padding: .45rem .75rem;
  transition: all .15s ease;
}}
[data-testid="stSidebar"] .stRadio label:hover {{
  background: rgba(233, 168, 32, 0.18);
  border-color: rgba(233, 168, 32, 0.45);
}}
[data-testid="stSidebar"] .stButton > button {{
  background: linear-gradient(90deg, {OCHRE} 0%, #F59E0B 100%);
  color: {NAVY} !important;
  border: none;
  font-weight: 700;
}}
[data-testid="stSidebar"] .stButton > button * {{
  color: {NAVY} !important;
}}
.brand-wrap {{
  padding: .3rem 0 .9rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.14);
  margin-bottom: .85rem;
}}
.brand-stripe {{
  height: 5px;
  width: 58px;
  border-radius: 99px;
  background: linear-gradient(90deg, {EMERALD} 0%, {OCHRE} 50%, {CORAL} 100%);
  margin-bottom: .6rem;
}}
.brand-name {{
  font-family: 'Bricolage Grotesque', sans-serif;
  font-weight: 800;
  font-size: 1.5rem;
  color: #FFFFFF !important;
  letter-spacing: -0.02em;
  line-height: 1.1;
}}
.brand-sub {{
  color: #A7C7D1 !important;
  font-size: .82rem;
  margin-top: .2rem;
}}
.sidebar-status {{
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.16);
  border-radius: 12px;
  padding: .85rem .95rem;
  margin-top: 1.1rem;
  margin-bottom: .75rem;
  font-size: .84rem;
}}
.sidebar-status-row {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: .22rem 0;
}}
.dot {{
  display: inline-block;
  width: 9px;
  height: 9px;
  border-radius: 50%;
  margin-right: 7px;
}}
.dot-ok {{ background: #22C55E; box-shadow: 0 0 8px #22C55E; }}
.dot-empty {{ background: {CORAL}; box-shadow: 0 0 8px {CORAL}; }}

/* Hero vibrant */
.hero {{
  background: linear-gradient(135deg, {NAVY} 0%, {TEAL} 52%, {EMERALD} 100%);
  border-radius: 22px;
  padding: 2.5rem 2.7rem;
  display: flex;
  flex-wrap: wrap;
  gap: 2rem;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 1.8rem;
  box-shadow: 0 18px 38px rgba(11, 42, 54, 0.2);
  border-bottom: 4px solid {OCHRE};
}}
.hero-badge {{
  display: inline-block;
  background: rgba(233, 168, 32, 0.22);
  color: #FDE047;
  border: 1px solid rgba(253, 224, 71, 0.45);
  border-radius: 999px;
  padding: .3rem .85rem;
  font-size: .75rem;
  font-weight: 700;
  letter-spacing: .06em;
  text-transform: uppercase;
  margin-bottom: .9rem;
}}
.hero-title {{
  font-family: 'Bricolage Grotesque', sans-serif;
  font-weight: 800;
  color: #FFFFFF;
  font-size: 2.45rem;
  line-height: 1.08;
  letter-spacing: -0.025em;
  max-width: 19ch;
  margin-bottom: .85rem;
}}
.hero-sub {{
  color: #DDF0EE;
  line-height: 1.6;
  max-width: 45ch;
  font-size: .98rem;
}}
.plates {{
  display: flex;
  flex-direction: column;
  gap: .9rem;
}}
.plate {{
  background: linear-gradient(180deg, #FBBF24 0%, {OCHRE} 100%);
  border-radius: 12px;
  padding: 1rem 1.8rem;
  min-width: 15.5rem;
  outline: 2px solid {NAVY};
  outline-offset: -8px;
  text-align: center;
  box-shadow: 0 10px 22px rgba(0, 0, 0, 0.22);
}}
.plate-n {{
  font-family: 'Bricolage Grotesque', sans-serif;
  font-weight: 800;
  font-size: 2.2rem;
  color: {NAVY};
  line-height: 1.1;
}}
.plate-l {{
  color: {NAVY};
  font-weight: 700;
  font-size: .84rem;
  margin-top: .15rem;
}}

/* Typography & Sections */
.page-title {{
  font-family: 'Bricolage Grotesque', sans-serif;
  font-weight: 800;
  font-size: 2.1rem;
  color: {NAVY};
  background: linear-gradient(90deg, {NAVY} 0%, {BLUE} 55%, {EMERALD} 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  letter-spacing: -0.02em;
  line-height: 1.38;
  padding-top: .25rem;
  padding-bottom: .1rem;
  display: inline-block;
}}
.page-sub {{
  color: {SLATE};
  margin: .35rem 0 1.4rem;
  font-size: .97rem;
}}
.section-title {{
  font-family: 'Bricolage Grotesque', sans-serif;
  font-weight: 700;
  font-size: 1.25rem;
  color: {NAVY};
  margin: 1.7rem 0 .75rem;
  padding-left: .75rem;
  border-left: 5px solid {EMERALD};
}}

/* Containers & KPIs multicolores */
[data-testid="stVerticalBlockBorderWrapper"] {{
  background: rgba(255, 255, 255, 0.92);
  border-radius: 16px !important;
  border-color: #D7E6E8 !important;
  box-shadow: 0 4px 16px rgba(11, 42, 54, 0.05);
}}
[data-testid="stHorizontalBlock"] > div:nth-child(1) [data-testid="stMetric"] {{
  border-top: 4px solid {BLUE};
  background: linear-gradient(180deg, #F0F9FF 0%, #FFFFFF 55%);
}}
[data-testid="stHorizontalBlock"] > div:nth-child(2) [data-testid="stMetric"] {{
  border-top: 4px solid {EMERALD};
  background: linear-gradient(180deg, #ECFDF5 0%, #FFFFFF 55%);
}}
[data-testid="stHorizontalBlock"] > div:nth-child(3) [data-testid="stMetric"] {{
  border-top: 4px solid {OCHRE};
  background: linear-gradient(180deg, #FFFBEB 0%, #FFFFFF 55%);
}}
[data-testid="stHorizontalBlock"] > div:nth-child(4) [data-testid="stMetric"] {{
  border-top: 4px solid {CORAL};
  background: linear-gradient(180deg, #FEF2F2 0%, #FFFFFF 55%);
}}
[data-testid="stMetric"] {{
  border: 1px solid #DCE5E8;
  border-radius: 14px;
  padding: 1rem 1.15rem;
  box-shadow: 0 4px 14px rgba(11, 42, 54, 0.05);
}}
[data-testid="stMetricValue"] {{
  font-family: 'Bricolage Grotesque', sans-serif;
  font-weight: 800;
  color: {NAVY};
  font-size: 1.65rem;
}}
[data-testid="stMetricLabel"] p {{
  color: {SLATE};
  font-weight: 700;
  font-size: .85rem;
}}

/* Buttons & Tabs */
.stButton > button[kind="primary"],
.stDownloadButton > button[kind="primary"],
.stLinkButton > a {{
  background: linear-gradient(90deg, {EMERALD} 0%, {TEAL} 100%) !important;
  color: #FFFFFF !important;
  border: none !important;
  border-radius: 10px;
  font-weight: 700;
  box-shadow: 0 4px 12px rgba(0, 133, 63, 0.25);
}}
.stButton > button, .stDownloadButton > button, .stLinkButton > a {{
  border-radius: 10px;
  font-weight: 600;
  transition: transform .12s ease, box-shadow .12s ease;
}}
.stButton > button:hover, .stDownloadButton > button:hover, .stLinkButton > a:hover {{
  transform: translateY(-1px);
}}
.stTabs [data-baseweb="tab-list"] {{
  gap: .5rem;
  border-bottom: 2px solid #D7E6E8;
}}
.stTabs [data-baseweb="tab"] {{
  font-family: 'Bricolage Grotesque', sans-serif;
  font-weight: 700;
  padding: .65rem 1.3rem;
  border-radius: 10px 10px 0 0;
  color: {SLATE};
}}
.stTabs [aria-selected="true"] {{
  background: #FFFFFF !important;
  color: {EMERALD} !important;
  border-bottom: 3px solid {OCHRE} !important;
}}

/* Feature cards colorées */
.feature-card-bar {{
  height: 4px;
  border-radius: 99px;
  margin-bottom: .8rem;
}}
.feature-icon {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  border-radius: 12px;
  font-size: 1.2rem;
  margin-bottom: .55rem;
}}
.feature-title {{
  font-family: 'Bricolage Grotesque', sans-serif;
  font-weight: 700;
  font-size: 1.08rem;
  color: {NAVY};
  margin-bottom: .25rem;
}}
.help-card {{
  color: {SLATE};
  line-height: 1.5;
  font-size: .9rem;
  margin-bottom: .4rem;
}}
.filter-badge {{
  display: inline-block;
  background: linear-gradient(90deg, #DCFCE7 0%, #E0F2FE 100%);
  color: {NAVY};
  border: 1px solid #BAE6FD;
  font-weight: 700;
  font-size: .83rem;
  padding: .32rem .85rem;
  border-radius: 999px;
  margin-top: .45rem;
}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)
DB_STATUS = db.init_db()


# --------------------------------------------------------------------------- #
# Outils d'affichage
# --------------------------------------------------------------------------- #
def fmt(n) -> str:
    if pd.isna(n):
        return "—"
    return f"{n:,.0f}".replace(",", " ")


def page_header(title: str, subtitle: str):
    st.markdown(
        f'<div class="page-title">{title}</div>'
        f'<div class="page-sub">{subtitle}</div>',
        unsafe_allow_html=True,
    )


def section(title: str):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)


def show(fig, container=st):
    fig.update_layout(
        margin=dict(l=12, r=12, t=54, b=12),
        title_font=dict(family="Bricolage Grotesque, sans-serif", size=16, color=NAVY),
        font=dict(family="Public Sans, sans-serif", color=NAVY),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend_title_text="",
        hoverlabel=dict(bgcolor="#FFFFFF", font_color=NAVY, bordercolor="#DCE5E8"),
    )
    fig.update_xaxes(showgrid=False, linecolor="#DCE5E8")
    fig.update_yaxes(gridcolor="#E9F0F2", zeroline=False)
    container.plotly_chart(fig, use_container_width=True)


@st.cache_data(show_spinner=False)
def get_table(table: str, nb_rows: int) -> pd.DataFrame:
    return db.load_table(table)


# --------------------------------------------------------------------------- #
# Pages
# --------------------------------------------------------------------------- #
def page_accueil(t: dict):
    n_dakar, n_gaaraas = db.count_rows("dakar_auto"), db.count_rows("gaaraas")
    st.markdown(f"""
<div class="hero">
  <div>
    <div class="hero-badge">{t["hero_badge"]}</div>
    <div class="hero-title">{t["hero_title"]}</div>
    <div class="hero-sub">{t["hero_sub"]}</div>
  </div>
  <div class="plates">
    <div class="plate">
      <div class="plate-n">{fmt(n_dakar)}</div>
      <div class="plate-l">{t["dakar_listings"]}</div>
    </div>
    <div class="plate">
      <div class="plate-n">{fmt(n_gaaraas)}</div>
      <div class="plate-l">{t["gaaraas_listings"]}</div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

    section(t["what_you_can_do"])
    c1, c2, c3, c4 = st.columns(4)
    cards = [
        (c1, "🔍", t["card_scraper_t"], t["card_scraper_d"], BLUE, "#E0F2FE"),
        (c2, "📁", t["card_raw_t"], t["card_raw_d"], EMERALD, "#DCFCE7"),
        (c3, "📊", t["card_dash_t"], t["card_dash_d"], OCHRE, "#FEF3C7"),
        (c4, "📝", t["card_eval_t"], t["card_eval_d"], CORAL, "#FEE2E2"),
    ]
    for col, icone, titre, texte, accent, bg in cards:
        with col.container(border=True):
            st.markdown(
                f'<div class="feature-card-bar" style="background:{accent};"></div>'
                f'<div class="feature-icon" style="background:{bg};">{icone}</div>'
                f'<div class="feature-title">{titre}</div>'
                f'<div class="help-card">{texte}</div>',
                unsafe_allow_html=True,
            )

    section(t["sources_tools"])
    with st.container(border=True):
        st.markdown(t["sources_body"])


def page_scraper(t: dict):
    page_header(t["scraper_title"], t["scraper_sub"])
    with st.container(border=True):
        c0, c1, c2 = st.columns([1.2, 1, 2])
        source = c0.selectbox(t["source"], ["Dakar-Auto", "Gaaraas"])
        start = c1.number_input(t["start_page"], min_value=1, value=1, step=1)
        nb = c2.slider(t["pages_to_scrape"], 1, 10, 2)
        lancer = st.button(t["start_scraping"], type="primary")

    if lancer:
        bar = st.progress(0.0, text=t["starting_browser"])
        try:
            end = int(start) + nb - 1
            fn = scraper.scrape_dakar_auto if source == "Dakar-Auto" else scraper.scrape_gaaraas
            raw = fn(int(start), end, progress=lambda p, msg: bar.progress(p, text=msg))
            if raw.empty:
                st.warning(t["scrape_empty"])
            else:
                clean = (
                    scraper.clean_dakar_auto(raw) if source == "Dakar-Auto"
                    else scraper.clean_gaaraas(raw)
                )
                st.session_state["scraped"] = (source, raw, clean)
                bar.progress(1.0, text=t["scrape_done"])
        except Exception as e:
            st.error(t["scrape_fail"].format(err=e))

    if "scraped" in st.session_state:
        src, raw, clean = st.session_state["scraped"]
        table = "dakar_auto" if src == "Dakar-Auto" else "gaaraas"
        c1, c2, c3 = st.columns(3)
        c1.metric(t["source"], src)
        c2.metric(t["raw_count"], fmt(len(raw)))
        c3.metric(t["clean_count"], fmt(len(clean)))
        t1, t2 = st.tabs([t["tab_clean"], t["tab_raw"]])
        t1.dataframe(clean, use_container_width=True)
        t2.dataframe(raw, use_container_width=True)
        b1, b2, _ = st.columns([1, 1, 2])
        b1.download_button(
            t["dl_clean"],
            clean.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"{table}_scrape.csv",
            mime="text/csv",
        )
        if b2.button(t["save_db"], type="primary"):
            n = db.save_df(clean, table, mode="append")
            get_table.clear()
            st.success(t["saved_msg"].format(n=n, table=table))


def page_brut(t: dict):
    page_header(t["raw_title"], t["raw_sub"])
    for label, path in RAW_FILES.items():
        with st.container(border=True):
            if not path.exists():
                st.warning(t["file_missing"].format(name=path.name))
                continue
            c1, c2 = st.columns([3, 1])
            c1.markdown(f"**{label}**")
            c1.caption(f"{path.name} · {path.stat().st_size / 1_000_000:.1f} MB")
            c2.download_button(
                t["download"],
                path.read_bytes(),
                file_name=path.name,
                mime="text/csv",
                key=path.name,
                type="primary",
            )
            with st.expander(t["preview_100"]):
                st.dataframe(db.read_csv_smart(path).head(100), use_container_width=True)


def sanitize(df: pd.DataFrame) -> pd.DataFrame:
    """Valeurs aberrantes (année 0, prix = 1, km négatif...) -> manquantes (NaN)."""
    df = df.copy()
    for c in ["year", "price", "mileage"]:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    if "year" in df.columns:
        df.loc[~df["year"].between(1980, 2027), "year"] = pd.NA
    if "price" in df.columns:
        df.loc[~df["price"].between(100_000, 300_000_000), "price"] = pd.NA
    if "mileage" in df.columns:
        df.loc[~df["mileage"].between(0, 1_000_000), "mileage"] = pd.NA
    return df


def kpis(df: pd.DataFrame, t: dict):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(t["kpi_listings"], fmt(len(df)))
    p_mean = df["price"].mean() if "price" in df else pd.NA
    p_med = df["price"].median() if "price" in df else pd.NA
    km_mean = df["mileage"].mean() if "mileage" in df else pd.NA
    c2.metric(t["kpi_avg_price"], f"{fmt(p_mean)} FCFA" if pd.notna(p_mean) else "—")
    c3.metric(t["kpi_med_price"], f"{fmt(p_med)} FCFA" if pd.notna(p_med) else "—")
    c4.metric(t["kpi_avg_km"], f"{fmt(km_mean)} km" if pd.notna(km_mean) else "—")


def dashboard(df: pd.DataFrame, source: str, t: dict):
    labels = t["labels"]
    total_rows = len(df)
    df = sanitize(df)
    tcol = "transmission" if source == "dakar_auto" else "gearbox_type"

    with st.container(border=True):
        f1, f2, f3 = st.columns(3)
        brands = f1.multiselect(
            t["brand"],
            sorted(df["brand"].dropna().astype(str).unique()) if "brand" in df else [],
            key=f"brand_{source}",
        )
        years = df["year"].dropna() if "year" in df else pd.Series(dtype="float64")
        if not years.empty:
            ymin, ymax = int(years.min()), int(years.max())
            yr = (
                f2.slider(t["year"], ymin, ymax, (ymin, ymax), key=f"year_{source}")
                if ymin < ymax
                else (ymin, ymax)
            )
        else:
            yr = None
            f2.caption(t["no_valid_year"])

        trans_opts = sorted(df[tcol].dropna().astype(str).unique()) if tcol in df else []
        trans = f3.multiselect(t["transmission"], trans_opts, key=f"trans_{source}")

    if brands:
        df = df[df["brand"].isin(brands)]
    if trans and tcol in df:
        df = df[df[tcol].isin(trans)]
    if yr is not None:
        df = df[df["year"].between(*yr) | df["year"].isna()]

    st.markdown(
        f'<div class="filter-badge">'
        f'{t["filter_count"].format(shown=fmt(len(df)), total=fmt(total_rows))}'
        f'</div>',
        unsafe_allow_html=True,
    )

    if df.empty:
        st.info(t["no_filter_match"])
        return

    st.write("")
    kpis(df, t)

    valid_prices = df["price"].dropna() if "price" in df else pd.Series(dtype="float64")
    if not valid_prices.empty:
        cap = valid_prices.quantile(0.99)
        dfp = df[df["price"] <= cap]
    else:
        dfp = df.iloc[0:0]

    section(t["sec_brands_prices"])
    g1, g2 = st.columns(2)
    with g1.container(border=True):
        top = df["brand"].value_counts().head(10).reset_index()
        top.columns = ["brand", "annonces"]
        fig_top = px.bar(
            top, x="brand", y="annonces", color="brand", labels=labels,
            title=t["chart_top_brands"],
            color_discrete_sequence=PALETTE,
        )
        fig_top.update_layout(showlegend=False)
        show(fig_top)
    with g2.container(border=True):
        if not dfp.empty:
            fig_hist = px.histogram(
                dfp, x="price", nbins=40, labels=labels,
                title=t["chart_price_dist"],
                color_discrete_sequence=[BLUE],
            )
            fig_hist.add_vline(
                x=dfp["price"].median(), line_dash="dash", line_color=CORAL,
                annotation_text=t["median_label"], annotation_position="top right",
            )
            show(fig_hist)
        else:
            st.info(t["no_valid_price"])

    section(t["sec_trends"])
    g3, g4 = st.columns(2)
    with g3.container(border=True):
        par_an = df.dropna(subset=["year", "price"]).groupby("year", as_index=False)["price"].mean()
        if not par_an.empty:
            fig_line = px.line(
                par_an, x="year", y="price", markers=True, labels=labels,
                title=t["chart_price_year"],
                color_discrete_sequence=[EMERALD],
            )
            fig_line.update_traces(
                line=dict(width=3),
                marker=dict(size=8, color=OCHRE, line=dict(width=2, color=EMERALD)),
                fill="tozeroy",
                fillcolor="rgba(0, 133, 63, 0.10)",
            )
            show(fig_line)
        else:
            st.info(t["insufficient_year"])
    with g4.container(border=True):
        if source == "dakar_auto" and "fuel_type" in df:
            show(
                px.pie(
                    df.dropna(subset=["fuel_type"]), names="fuel_type",
                    labels=labels, hole=0.48,
                    title=t["chart_fuel"],
                    color_discrete_sequence=PALETTE,
                )
            )
        elif "region_of_sale" in df:
            reg = df["region_of_sale"].value_counts().reset_index()
            reg.columns = ["region", "annonces"]
            fig_reg = px.bar(
                reg, x="region", y="annonces", color="region", labels=labels,
                title=t["chart_region"],
                color_discrete_sequence=PALETTE,
            )
            fig_reg.update_layout(showlegend=False)
            show(fig_reg)

    section(t["sec_km_cat"])
    g5, g6 = st.columns(2)
    with g5.container(border=True):
        df_scatter = dfp.dropna(subset=["mileage", "price"])
        if not df_scatter.empty:
            sample = df_scatter.sample(min(3000, len(df_scatter)), random_state=1)
            show(
                px.scatter(
                    sample, x="mileage", y="price",
                    color=tcol if tcol in sample else None,
                    opacity=0.7, labels=labels,
                    title=t["chart_scatter"],
                    color_discrete_sequence=PALETTE,
                )
            )
        else:
            st.info(t["insufficient_scatter"])
    with g6.container(border=True):
        if source == "dakar_auto" and "vehicle_category" in df:
            cat = df["vehicle_category"].value_counts().reset_index()
            cat.columns = ["categorie", "annonces"]
            fig_cat = px.bar(
                cat, x="annonces", y="categorie", orientation="h",
                color="categorie", labels=labels,
                title=t["chart_cat"],
                color_discrete_sequence=PALETTE,
            )
            fig_cat.update_layout(showlegend=False)
            show(fig_cat)
        elif tcol in df:
            show(
                px.pie(
                    df.dropna(subset=[tcol]), names=tcol,
                    labels=labels, hole=0.48,
                    title=t["chart_gearbox"],
                    color_discrete_sequence=PALETTE,
                )
            )

    section(t["sec_glance"])
    synth = (
        df.groupby("brand")
        .agg(
            annonces=("brand", "size"),
            prix_median=("price", "median"),
            km_moyen=("mileage", "mean"),
        )
        .sort_values("annonces", ascending=False)
        .head(10)
        .reset_index()
    )
    if not synth.empty:
        st.dataframe(
            synth,
            hide_index=True,
            use_container_width=True,
            column_config={
                "brand": t["col_brand"],
                "annonces": st.column_config.ProgressColumn(
                    t["col_listings"],
                    format="%d",
                    min_value=0,
                    max_value=max(1, int(synth["annonces"].max())),
                ),
                "prix_median": st.column_config.NumberColumn(t["col_med_price"], format="%d"),
                "km_moyen": st.column_config.NumberColumn(t["col_avg_km"], format="%d"),
            },
        )

    with st.expander(t["view_filtered"]):
        col_cfg = {}
        if "img_link" in df.columns:
            col_cfg["img_link"] = st.column_config.ImageColumn(t["col_photo"], width="small")
        if "price" in df.columns:
            col_cfg["price"] = st.column_config.NumberColumn(t["col_price"], format="%d")
        if "mileage" in df.columns:
            col_cfg["mileage"] = st.column_config.NumberColumn(t["col_km"], format="%d km")
        st.dataframe(df, hide_index=True, use_container_width=True, column_config=col_cfg)


def page_dashboard(t: dict):
    page_header(t["dash_title"], t["dash_sub"])
    tab1, tab2 = st.tabs(["Dakar-Auto", "Gaaraas"])
    for tab, table in [(tab1, "dakar_auto"), (tab2, "gaaraas")]:
        with tab:
            n = db.count_rows(table)
            if n == 0:
                found = db.find_clean_csv(table)
                if found:
                    st.warning(t["empty_detected"].format(table=table, name=found.name))
                    if st.button(t["import_now"].format(name=found.name), key=f"imp_{table}", type="primary"):
                        db.init_db(force_reload=True)
                        get_table.clear()
                        st.rerun()
                else:
                    clean_dir = BASE_DIR / "data" / "clean"
                    csvs = [p.name for p in clean_dir.glob("*.csv")] if clean_dir.exists() else []
                    st.warning(t["empty_missing"].format(table=table, expected=db.CLEAN_CSV[table].name))
                    if csvs:
                        st.caption(t["files_present"].format(files=", ".join(csvs)))
            else:
                dashboard(get_table(table, n), table, t)


def page_evaluation(t: dict):
    page_header(t["eval_title"], t["eval_sub"])
    c1, c2 = st.columns(2)
    with c1.container(border=True):
        st.markdown(f'<div class="feature-card-bar" style="background:{EMERALD};"></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="feature-title">{t["kobo_title"]}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="help-card">{t["kobo_desc"]}</div>', unsafe_allow_html=True)
        st.link_button(t["kobo_btn"], KOBO_URL, type="primary")
    with c2.container(border=True):
        st.markdown(f'<div class="feature-card-bar" style="background:{BLUE};"></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="feature-title">{t["gform_title"]}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="help-card">{t["gform_desc"]}</div>', unsafe_allow_html=True)
        st.link_button(t["gform_btn"], GFORM_URL, type="primary")


# --------------------------------------------------------------------------- #
# Navigation & Langue (Anglais par défaut)
# --------------------------------------------------------------------------- #
lang_choice = st.sidebar.radio(
    "Language / Langue",
    ["English", "Français"],
    index=0,
    horizontal=True,
)
LANG = "en" if lang_choice == "English" else "fr"
T = TEXTS[LANG]

PAGE_HANDLERS = {
    "home": page_accueil,
    "scraper": page_scraper,
    "raw": page_brut,
    "dashboard": page_dashboard,
    "evaluation": page_evaluation,
}

st.sidebar.markdown(
    '<div class="brand-wrap">'
    '<div class="brand-stripe"></div>'
    '<div class="brand-name">Auto Sénégal</div>'
    f'<div class="brand-sub">{T["sidebar_sub"]}</div>'
    '</div>',
    unsafe_allow_html=True,
)

nav_keys = list(PAGE_HANDLERS.keys())
selected_key = st.sidebar.radio(
    "Navigation",
    nav_keys,
    format_func=lambda k: T["nav"][k],
    label_visibility="collapsed",
)

n_dak = db.count_rows("dakar_auto")
n_gaa = db.count_rows("gaaraas")
st.sidebar.markdown(
    f"""
<div class="sidebar-status">
  <div style="font-weight:700; margin-bottom:.35rem;">{T["db_status"]}</div>
  <div class="sidebar-status-row">
    <span><span class="dot {'dot-ok' if n_dak > 0 else 'dot-empty'}"></span>Dakar-Auto</span>
    <strong>{fmt(n_dak)}</strong>
  </div>
  <div class="sidebar-status-row">
    <span><span class="dot {'dot-ok' if n_gaa > 0 else 'dot-empty'}"></span>Gaaraas</span>
    <strong>{fmt(n_gaa)}</strong>
  </div>
</div>
""",
    unsafe_allow_html=True,
)
if st.sidebar.button(T["reload_csv"], use_container_width=True):
    db.init_db(force_reload=True)
    get_table.clear()
    st.rerun()

PAGE_HANDLERS[selected_key](T)