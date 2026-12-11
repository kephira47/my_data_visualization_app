"""Gestion de la base SQL (SQLite) : une table par source de données."""
import re
import sqlite3
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "database" / "auto.db"

# Noms attendus par défaut dans data/clean/
CLEAN_CSV = {
    "dakar_auto": BASE_DIR / "data" / "clean" / "dakar_auto_senegal_clean.csv",
    "gaaraas": BASE_DIR / "data" / "clean" / "gaaraas_cars_senegal_clean.csv",
}

DAKAR_COLS = [
    "brand", "model", "year", "condition", "price", "mileage",
    "fuel_type", "transmission", "owner", "img_link", "vehicle_category",
]
GAARAAS_COLS = [
    "brand", "model", "year", "price", "mileage",
    "gearbox_type", "region_of_sale",
]
COLUMNS = {"dakar_auto": DAKAR_COLS, "gaaraas": GAARAAS_COLS}

# Alias courants de colonnes (au cas où le CSV nettoyé a des variantes)
COL_ALIASES = {
    "marque": "brand",
    "modele": "model",
    "modèle": "model",
    "annee": "year",
    "année": "year",
    "prix": "price",
    "kilometrage": "mileage",
    "kilométrage": "mileage",
    "km": "mileage",
    "carburant": "fuel_type",
    "fluel_type": "fuel_type",
    "fuel": "fuel_type",
    "boite": "transmission",
    "boîte": "transmission",
    "boite_de_vitesse": "gearbox_type",
    "etat": "condition",
    "état": "condition",
    "proprietaire": "owner",
    "propriétaire": "owner",
    "vendeur": "owner",
    "image": "img_link",
    "img": "img_link",
    "vehicule_category": "vehicle_category",
    "categorie": "vehicle_category",
    "catégorie": "vehicle_category",
    "region": "region_of_sale",
    "région": "region_of_sale",
}


def get_conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def find_clean_csv(table: str) -> Path | None:
    """Retrouve le CSV nettoyé même si le nom ou la casse diffère légèrement."""
    expected = CLEAN_CSV[table]
    if expected.exists():
        return expected

    keyword = "dakar" if table == "dakar_auto" else "gaaraas"
    search_dirs = [BASE_DIR / "data" / "clean", BASE_DIR / "data", BASE_DIR]
    for folder in search_dirs:
        if not folder.exists():
            continue
        candidates = sorted(folder.glob("*.csv")) + sorted(folder.glob("*.CSV"))
        # Priorité aux fichiers contenant le mot-clé et "clean"
        for p in candidates:
            name = p.name.lower()
            if keyword in name and "clean" in name:
                return p
        # Sinon, tout CSV contenant le mot-clé (hors dossier raw)
        if folder.name != "raw":
            for p in candidates:
                name = p.name.lower()
                if keyword in name and "raw" not in name and "brut" not in name:
                    return p
    return None


def read_csv_smart(path: Path) -> pd.DataFrame:
    """Lit un CSV en gérant l'encodage (UTF-8/Latin-1) et le séparateur (, ou ;)."""
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            df = pd.read_csv(path, encoding=enc, sep=None, engine="python")
            if df.shape[1] == 1 and ";" in str(df.columns[0]):
                df = pd.read_csv(path, encoding=enc, sep=";")
            return df
        except UnicodeDecodeError:
            continue
    return pd.read_csv(path, encoding="latin-1", sep=None, engine="python")


def _clean_num_series(s: pd.Series) -> pd.Series:
    """Convertit '5 500 000 FCFA' ou '120000.0' en numérique propre."""
    if pd.api.types.is_numeric_dtype(s):
        return pd.to_numeric(s, errors="coerce")
    cleaned = (
        s.astype(str)
        .str.replace(r"[^\d.,-]", "", regex=True)
        .str.replace(",", ".", regex=False)
    )
    return pd.to_numeric(cleaned, errors="coerce")


def normalize(df: pd.DataFrame, table: str) -> pd.DataFrame:
    """Uniformise les noms de colonnes et corrige l'inversion condition/catégorie."""
    df = df.copy()
    df.columns = [re.sub(r"\s+", "_", c.strip().lower()) for c in df.columns]
    df = df.rename(columns=COL_ALIASES)

    if table == "gaaraas" and "transmission" in df.columns and "gearbox_type" not in df.columns:
        df = df.rename(columns={"transmission": "gearbox_type"})

    if table == "dakar_auto" and {"condition", "vehicle_category"} <= set(df.columns):
        etats = {"occasion", "neuf", "neuve", "used", "new", "venant"}
        valeurs_cat = set(df["vehicle_category"].dropna().astype(str).str.lower().unique())
        if valeurs_cat & etats:
            df = df.rename(columns={
                "condition": "vehicle_category",
                "vehicle_category": "condition",
            })

    for num_col in ("year", "price", "mileage"):
        if num_col in df.columns:
            df[num_col] = _clean_num_series(df[num_col])

    cols = [c for c in COLUMNS[table] if c in df.columns]
    return df[cols]


def save_df(df: pd.DataFrame, table: str, mode: str = "append") -> int:
    """Enregistre un DataFrame dans la table (mode : 'append' ou 'replace')."""
    df = normalize(df, table)
    if df.empty or df.shape[1] == 0:
        return 0
    with get_conn() as conn:
        df.to_sql(table, conn, if_exists=mode, index=False)
    return len(df)


def count_rows(table: str) -> int:
    try:
        with get_conn() as conn:
            return conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    except sqlite3.OperationalError:
        return 0


def load_table(table: str) -> pd.DataFrame:
    try:
        with get_conn() as conn:
            return pd.read_sql(f"SELECT * FROM {table}", conn)
    except Exception:
        return pd.DataFrame(columns=COLUMNS[table])


def init_db(force_reload: bool = False) -> dict[str, str]:
    """Crée/remplit les tables à partir des CSV nettoyés si elles sont vides."""
    status = {}
    for table in CLEAN_CSV:
        if not force_reload and count_rows(table) > 0:
            status[table] = "ok"
            continue
        csv_path = find_clean_csv(table)
        if csv_path is None:
            status[table] = f"missing:{CLEAN_CSV[table]}"
            continue
        try:
            df = read_csv_smart(csv_path)
            n = save_df(df, table, mode="replace")
            status[table] = f"loaded:{n}:{csv_path.name}" if n > 0 else f"empty:{csv_path.name}"
        except Exception as exc:
            status[table] = f"error:{exc}"
    return status