from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
DATABASE_DIR = ROOT_DIR / "database"
REPORTS_DIR = ROOT_DIR / "reports"

RAW_CSV_PATH = RAW_DIR / "brand_dirty_dataset.csv"
API_CSV_PATH = RAW_DIR / "api_google_shopping_sample.csv"
CLEAN_CSV_PATH = PROCESSED_DIR / "brand_visibility_clean.csv"
SQLITE_PATH = DATABASE_DIR / "brand_visibility.db"

PRODUCT_TABLE = "products"

KNOWN_BRANDS = [
    "Apple",
    "Samsung",
    "Sony",
    "Nike",
    "Adidas",
    "Dell",
    "HP",
    "Lenovo",
    "Bose",
    "Canon",
    "LG",
    "OnePlus",
    "Google",
    "JBL",
    "Puma",
]

PLATFORM_ALIASES = {
    "amazon": "Amazon",
    "amazn": "Amazon",
    "walmart": "Walmart",
    "wal mart": "Walmart",
    "bestbuy": "Best Buy",
    "best buy": "Best Buy",
    "target": "Target",
    "ebay": "eBay",
    "google shopping": "Google Shopping",
    "apple": "Apple",
    "samsung": "Samsung",
}
