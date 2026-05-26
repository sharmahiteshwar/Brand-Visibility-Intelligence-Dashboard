import sqlite3
from pathlib import Path

import pandas as pd

from src.settings import PRODUCT_TABLE, SQLITE_PATH


def get_connection(db_path: Path = SQLITE_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(db_path)


def write_products(df: pd.DataFrame, db_path: Path = SQLITE_PATH) -> None:
    with get_connection(db_path) as conn:
        df.to_sql(PRODUCT_TABLE, conn, if_exists="replace", index=False)
        conn.execute(f"CREATE INDEX IF NOT EXISTS idx_products_brand ON {PRODUCT_TABLE}(brand)")
        conn.execute(f"CREATE INDEX IF NOT EXISTS idx_products_platform ON {PRODUCT_TABLE}(platform)")
        conn.execute(f"CREATE INDEX IF NOT EXISTS idx_products_keyword ON {PRODUCT_TABLE}(keyword)")


def read_products(query: str = "SELECT * FROM products", params: tuple = (), db_path: Path = SQLITE_PATH) -> pd.DataFrame:
    with get_connection(db_path) as conn:
        return pd.read_sql_query(query, conn, params=params)


def build_filtered_query(filters: dict) -> tuple[str, tuple]:
    clauses = []
    params: list = []

    for column in ["brand", "platform", "keyword", "price_range"]:
        values = filters.get(column) or []
        if values:
            placeholders = ",".join("?" for _ in values)
            clauses.append(f"{column} IN ({placeholders})")
            params.extend(values)

    rating_min, rating_max = filters.get("rating_range", (0.0, 5.0))
    price_min, price_max = filters.get("price_bounds", (0.0, 10_000.0))
    position_min, position_max = filters.get("position_range", (1, 100))
    clauses.extend(
        [
            "rating BETWEEN ? AND ?",
            "price BETWEEN ? AND ?",
            "position BETWEEN ? AND ?",
        ]
    )
    params.extend([rating_min, rating_max, price_min, price_max, position_min, position_max])

    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    return f"SELECT * FROM {PRODUCT_TABLE} {where}", tuple(params)
