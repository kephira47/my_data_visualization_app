"""Scraping avec Selenium uniquement (pas de BeautifulSoup) + nettoyage."""
import os
import re
import shutil
import time
from pathlib import Path

import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

DAKAR_URL = "https://dakar-auto.com/senegal/voitures-4?&page={}"
GAARAAS_URL = "https://www.gaaraas.com/fr/users/dakar-auto?page={}"


# --------------------------------------------------------------------------- #
# Outils
# --------------------------------------------------------------------------- #
def _find_chrome_binary() -> str | None:
    """Cherche Chrome ou Chromium sur Linux, macOS et Windows."""
    for cmd in ("chromium", "chromium-browser", "google-chrome", "google-chrome-stable", "chrome"):
        found = shutil.which(cmd)
        if found:
            return found

    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        str(Path(os.environ.get("LOCALAPPDATA", "")) / "Google" / "Chrome" / "Application" / "chrome.exe"),
        r"C:\Program Files\Chromium\Application\chrome.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
        "/usr/bin/google-chrome",
    ]
    for path in candidates:
        if path and Path(path).is_file():
            return path
    return None


def _find_chromedriver() -> str | None:
    """Cherche chromedriver dans le PATH ou dans le dossier du projet."""
    for name in ("chromedriver", "chromedriver.exe"):
        found = shutil.which(name)
        if found:
            return found
        local = Path(__file__).parent / name
        if local.is_file():
            return str(local)
        local_drv = Path(__file__).parent / "drivers" / name
        if local_drv.is_file():
            return str(local_drv)
    return None


def get_driver():
    """Lance Chrome/Chromium headless (ou Edge en secours sur Windows)."""
    opts = ChromeOptions()
    opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--window-size=1366,768")

    chrome_bin = _find_chrome_binary()
    if chrome_bin:
        opts.binary_location = chrome_bin

    chromedriver = _find_chromedriver()
    errors = []

    # 1. ChromeDriver local / PATH / Selenium Manager
    try:
        service = ChromeService(chromedriver) if chromedriver else ChromeService()
        return webdriver.Chrome(service=service, options=opts)
    except Exception as exc:
        errors.append(f"Chrome: {exc}")

    # 2. Fallback webdriver-manager (si installé)
    try:
        from webdriver_manager.chrome import ChromeDriverManager
        service = ChromeService(ChromeDriverManager().install())
        return webdriver.Chrome(service=service, options=opts)
    except Exception as exc:
        errors.append(f"webdriver-manager: {exc}")

    # 3. Fallback Microsoft Edge (préinstallé sur Windows)
    try:
        edge_opts = webdriver.EdgeOptions()
        edge_opts.add_argument("--headless=new")
        edge_opts.add_argument("--no-sandbox")
        edge_opts.add_argument("--disable-dev-shm-usage")
        edge_opts.add_argument("--window-size=1366,768")
        return webdriver.Edge(options=edge_opts)
    except Exception as exc:
        errors.append(f"Edge: {exc}")

    raise RuntimeError(
        "Impossible de démarrer Chrome ou Edge pour Selenium. "
        "Vérifie que Google Chrome est installé (ou place chromedriver.exe dans le dossier du projet ; "
        "sur Streamlit Cloud, ajoute 'chromium' et 'chromium-driver' dans packages.txt).\n"
        f"Détails : {' | '.join(errors)}"
    )


def digits(text):
    """'5 500 000 F CFA' -> '5500000' ; '' -> None"""
    d = re.sub(r"\D", "", text or "")
    return d if d else None


def load_page(driver, url, selector, timeout=15):
    """Ouvre la page et attend les annonces ; renvoie la liste des conteneurs."""
    driver.get(url)
    try:
        WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
    except Exception:
        return []
    return driver.find_elements(By.CSS_SELECTOR, selector)


# --------------------------------------------------------------------------- #
# Source 1 : Dakar-Auto
# --------------------------------------------------------------------------- #
def parse_dakar_card(card):
    title = card.find_element(By.CSS_SELECTOR, "h2 a").get_attribute("title").split()
    cond = card.find_element(
        By.CSS_SELECTOR, "div.listing-card__header__content h4").text.strip().split(" ")
    price = card.find_element(
        By.CSS_SELECTOR, "div.listing-card__header__content h3").text
    owner = card.find_element(
        By.CSS_SELECTOR, "div.author-meta a").text.replace("Par ", "").strip()
    img_link = card.find_element(
        By.CSS_SELECTOR, "div.listing-card__aside img").get_attribute("src")

    mileage = fuel_type = transmission = None
    items = card.find_elements(
        By.CSS_SELECTOR, "ul.listing-card__attribute-list.list-inline.mb-0 li")
    for li in items:
        icons = li.find_elements(By.CSS_SELECTOR, "i")
        texte = li.text.strip()
        if not icons or not texte:
            continue
        classes = icons[0].get_attribute("class") or ""
        if "icon-road-perspective" in classes:
            mileage = digits(texte)
        elif "icon-gear-icon" in classes:
            transmission = texte
        elif "icon-fuel" in classes:
            fuel_type = texte

    # l'année est le mot de 4 chiffres du titre (sinon : vide)
    year = next((w for w in title if re.fullmatch(r"(19|20)\d{2}", w)), None)
    model_words = [w for w in title[1:] if w != year]
    return {
        "brand": title[0],
        "model": " ".join(model_words),
        "year": year,
        "condition": cond[-1],                      # Occasion / Neuf ...
        "price": digits(price),
        "mileage": mileage,
        "fuel_type": fuel_type,
        "transmission": transmission,
        "owner": owner,
        "img_link": img_link,
        "vehicle_category": " ".join(cond[:-1]),    # 4x4s & SUV, Berlines ...
    }


def scrape_dakar_auto(start_page=1, end_page=1, progress=None, pause=1.0):
    """Scrape les pages [start_page, end_page] et renvoie un DataFrame brut."""
    driver = get_driver()
    rows = []
    total = end_page - start_page + 1
    try:
        for i, page in enumerate(range(start_page, end_page + 1), start=1):
            cards = load_page(driver, DAKAR_URL.format(page), "div.listing-card")
            for card in cards:
                try:
                    rows.append(parse_dakar_card(card))
                except Exception:
                    continue
            if progress:
                progress(i / total, f"Dakar-Auto : page {page} ({len(rows)} annonces)")
            time.sleep(pause)
    finally:
        driver.quit()
    return pd.DataFrame(rows)


def clean_dakar_auto(df):
    df = df.copy()
    for c in ["year", "price", "mileage"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    for c in ["brand", "model", "condition", "fuel_type", "transmission",
              "owner", "vehicle_category"]:
        df[c] = df[c].replace(["", "na", "NA", "nan", "None"], pd.NA).astype("string")
    # valeurs aberrantes -> manquantes
    df.loc[~df["year"].between(1980, 2027), "year"] = pd.NA
    df.loc[~df["price"].between(100_000, 300_000_000), "price"] = pd.NA
    df.loc[~df["mileage"].between(0, 1_000_000), "mileage"] = pd.NA
    df = df.drop_duplicates().reset_index(drop=True)
    for c in ["price", "mileage"]:            # valeurs manquantes -> médiane
        if df[c].notna().any():
            df[c] = df[c].fillna(df[c].median())
    for c in ["year", "price", "mileage"]:
        df[c] = df[c].round().astype("Int64")
    return df


# --------------------------------------------------------------------------- #
# Source 2 : Gaaraas
# --------------------------------------------------------------------------- #
def parse_gaaraas_card(card):
    title = card.find_element(
        By.CSS_SELECTOR, "div.specification-section h4").text.split()
    brand = model = year = None
    if len(title) >= 3:
        year, brand, model = title[0], " ".join(title[1:-1]), title[-1]
    elif len(title) == 2:
        model, brand = title[0], title[1]
    region = card.find_element(By.CSS_SELECTOR, "div.location").text.strip()
    spans = card.find_elements(By.CSS_SELECTOR, "div.value span")
    price = digits(spans[1].text)
    mileage = digits(card.find_element(
        By.CSS_SELECTOR, "div.ad-vehicle-mileage div.value").text)
    gearbox = card.find_element(By.CSS_SELECTOR, "div.transmission span").text.strip()
    return {"brand": brand, "model": model, "year": year, "price": price,
            "mileage": mileage, "gearbox_type": gearbox, "region_of_sale": region}


def scrape_gaaraas(start_page=1, end_page=1, progress=None, pause=1.0):
    driver = get_driver()
    rows = []
    total = end_page - start_page + 1
    try:
        for i, page in enumerate(range(start_page, end_page + 1), start=1):
            cards = load_page(driver, GAARAAS_URL.format(page), "div.ad-specification")
            for card in cards:
                try:
                    rows.append(parse_gaaraas_card(card))
                except Exception:
                    continue
            if progress:
                progress(i / total, f"Gaaraas : page {page} ({len(rows)} annonces)")
            time.sleep(pause)
    finally:
        driver.quit()
    return pd.DataFrame(rows)


def clean_gaaraas(df):
    df = df.copy()
    for c in ["year", "price", "mileage"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    for c in ["brand", "model", "gearbox_type", "region_of_sale"]:
        df[c] = df[c].replace(["", "na", "NA", "nan", "None"], pd.NA).astype("string")
    df = df.drop_duplicates().reset_index(drop=True)
    if df["year"].notna().any():              # année manquante -> médiane
        df["year"] = df["year"].fillna(df["year"].median())
    df["year"] = df["year"].round().astype("Int64")
    return df