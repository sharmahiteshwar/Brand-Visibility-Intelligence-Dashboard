import re

import numpy as np
import pandas as pd

from src.settings import KNOWN_BRANDS, PLATFORM_ALIASES


STANDARD_COLUMNS = [
    "keyword",
    "title",
    "price",
    "raw_price",
    "rating",
    "reviews",
    "platform",
    "position",
    "delivery",
    "link",
    "thumbnail",
    "data_source",
]


def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = df.copy()
    cleaned.columns = (
        cleaned.columns.str.strip()
        .str.lower()
        .str.replace(r"[^a-z0-9]+", "_", regex=True)
        .str.strip("_")
    )
    cleaned = cleaned.rename(columns={"reviews_count": "reviews", "source": "platform"})
    for col in STANDARD_COLUMNS:
        if col not in cleaned.columns:
            cleaned[col] = np.nan
    return cleaned[STANDARD_COLUMNS]


def parse_money(value) -> float:
    if pd.isna(value):
        return np.nan
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip().lower()
    if text in {"", "na", "n/a", "none", "null", "not available", "many"}:
        return np.nan
    match = re.search(r"-?\d+(?:,\d{3})*(?:\.\d+)?", text)
    if not match:
        return np.nan
    return float(match.group(0).replace(",", ""))


def parse_number(value) -> float:
    if pd.isna(value):
        return np.nan
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip().lower().replace(",", "")
    if text in {"", "na", "n/a", "none", "null", "not available", "many"}:
        return np.nan
    multiplier = 1
    if text.endswith("k"):
        multiplier = 1_000
        text = text[:-1]
    elif text.endswith("m"):
        multiplier = 1_000_000
        text = text[:-1]
    match = re.search(r"-?\d+(?:\.\d+)?", text)
    if not match:
        return np.nan
    return float(match.group(0)) * multiplier


def clean_title(value) -> str:
    if pd.isna(value):
        return "Unknown Product"
    text = re.sub(r"[!]{2,}", "!", str(value))
    text = re.sub(r"\s+", " ", text)
    return text.strip().title()


def normalize_platform(value) -> str:
    if pd.isna(value) or str(value).strip() == "":
        return "Unknown"
    key = re.sub(r"\s+", " ", str(value).strip().lower())
    return PLATFORM_ALIASES.get(key, key.title())


def extract_brand(title: str) -> str:
    title_text = str(title).lower()
    for brand in KNOWN_BRANDS:
        if re.search(rf"\b{re.escape(brand.lower())}\b", title_text):
            return brand
    first_word = re.sub(r"[^a-zA-Z0-9 ]", "", str(title)).split()
    return first_word[0].title() if first_word else "Unknown"


def assign_price_range(price: float) -> str:
    if pd.isna(price):
        return "Unknown"
    if price < 50:
        return "Budget"
    if price < 150:
        return "Value"
    if price < 500:
        return "Mid Range"
    if price < 1000:
        return "Premium"
    return "Luxury"


def clean_products(raw_frames: list[pd.DataFrame]) -> pd.DataFrame:
    frames = [standardize_columns(frame) for frame in raw_frames if not frame.empty]
    if not frames:
        return pd.DataFrame(columns=STANDARD_COLUMNS)

    df = pd.concat(frames, ignore_index=True)
    df["keyword"] = df["keyword"].fillna("Unknown").astype(str).str.strip().str.title()
    df["title"] = df["title"].apply(clean_title)
    df["platform"] = df["platform"].apply(normalize_platform)
    df["delivery"] = df["delivery"].fillna("Unknown").replace("", "Unknown")
    df["data_source"] = df["data_source"].fillna("csv")

    for col in ["price", "raw_price"]:
        df[col] = df[col].apply(parse_money)
    for col in ["rating", "reviews", "position"]:
        df[col] = df[col].apply(parse_number)

    df.loc[(df["price"] <= 0) | (df["price"] > 10000), "price"] = np.nan
    df.loc[(df["raw_price"] <= 0) | (df["raw_price"] > 15000), "raw_price"] = np.nan
    df.loc[(df["rating"] < 0) | (df["rating"] > 5), "rating"] = np.nan
    df.loc[df["reviews"] < 0, "reviews"] = np.nan
    df.loc[(df["position"] <= 0) | (df["position"] > 100), "position"] = np.nan

    df["raw_price"] = df["raw_price"].fillna(df["price"])
    price_medians = df.groupby(["keyword", "platform"])["price"].transform("median")
    df["price"] = df["price"].fillna(price_medians)
    df["price"] = df["price"].fillna(df["price"].median())
    df["rating"] = df["rating"].fillna(df["rating"].median()).clip(0, 5)
    df["reviews"] = df["reviews"].fillna(0).round().astype(int)
    df["position"] = df["position"].fillna(
        df.groupby("keyword")["position"].transform("median")
    )
    df["position"] = df["position"].fillna(df["position"].median()).round().astype(int)

    q_low, q_high = df["price"].quantile([0.01, 0.99])
    df["price"] = df["price"].clip(lower=max(q_low, 1), upper=q_high)
    df["raw_price"] = df["raw_price"].fillna(df["price"]).clip(lower=df["price"])

    df = df.drop_duplicates(subset=["keyword", "title", "platform", "price"])

    df["brand"] = df["title"].apply(extract_brand)
    df["discount_pct"] = np.where(
        df["raw_price"] > df["price"],
        ((df["raw_price"] - df["price"]) / df["raw_price"]) * 100,
        0,
    ).round(2)
    max_position = max(float(df["position"].max()), 1.0)
    df["visibility_score"] = ((max_position - df["position"] + 1) / max_position * 100).round(2)
    df["price_range"] = df["price"].apply(assign_price_range)
    df["top_10_flag"] = df["position"] <= 10

    ordered = [
        "keyword",
        "title",
        "brand",
        "price",
        "raw_price",
        "discount_pct",
        "price_range",
        "rating",
        "reviews",
        "platform",
        "position",
        "visibility_score",
        "top_10_flag",
        "delivery",
        "link",
        "thumbnail",
        "data_source",
    ]
    return df[ordered].sort_values(["keyword", "position", "brand"]).reset_index(drop=True)


def data_quality_summary(raw: pd.DataFrame, clean: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "metric": [
                "raw_rows",
                "raw_columns",
                "clean_rows",
                "clean_columns",
                "duplicate_rows_removed",
                "remaining_missing_values",
            ],
            "value": [
                len(raw),
                raw.shape[1],
                len(clean),
                clean.shape[1],
                max(len(raw) - len(clean), 0),
                int(clean.isna().sum().sum()),
            ],
        }
    )
