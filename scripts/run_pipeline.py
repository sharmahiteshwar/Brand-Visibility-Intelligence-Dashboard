from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.database import write_products
from src.settings import CLEAN_CSV_PATH, PROCESSED_DIR, RAW_CSV_PATH, REPORTS_DIR
from src.transform import clean_products, data_quality_summary


def main() -> None:
    if not RAW_CSV_PATH.exists():
        raise FileNotFoundError(
            f"{RAW_CSV_PATH} does not exist. Run scripts/generate_sample_data.py first."
        )

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    raw = pd.read_csv(RAW_CSV_PATH)
    clean = clean_products([raw])
    clean.to_csv(CLEAN_CSV_PATH, index=False)
    write_products(clean)

    quality = data_quality_summary(raw, clean)
    quality.to_csv(REPORTS_DIR / "data_quality_summary.csv", index=False)

    print(f"Raw rows: {len(raw)}")
    print(f"Clean rows: {len(clean)}")
    print(f"Clean CSV: {CLEAN_CSV_PATH}")
    print("SQLite DB: database/brand_visibility.db")


if __name__ == "__main__":
    main()
