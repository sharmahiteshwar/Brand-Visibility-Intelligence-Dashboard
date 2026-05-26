import os
from typing import Iterable

import pandas as pd
import requests


SERPAPI_ENDPOINT = "https://serpapi.com/search.json"


def normalize_api_item(item: dict, keyword: str) -> dict:
    price = item.get("extracted_price") or item.get("price")
    raw_price = item.get("extracted_old_price") or item.get("old_price") or price
    reviews = item.get("reviews") or item.get("number_of_reviews")

    return {
        "keyword": keyword,
        "title": item.get("title"),
        "price": price,
        "raw_price": raw_price,
        "rating": item.get("rating"),
        "reviews": reviews,
        "platform": item.get("source") or item.get("seller"),
        "position": item.get("position"),
        "delivery": item.get("delivery"),
        "link": item.get("link") or item.get("product_link"),
        "thumbnail": item.get("thumbnail"),
        "data_source": "serpapi",
    }


def fetch_google_shopping_results(
    keywords: Iterable[str],
    api_key: str | None = None,
    location: str = "United States",
    gl: str = "us",
    hl: str = "en",
) -> pd.DataFrame:
    """Fetch Google Shopping results from SerpAPI.

    The function is ready for live use but is not called by default because the
    project should run without requiring a paid API key.
    """
    key = api_key or os.getenv("SERPAPI_KEY")
    if not key:
        raise ValueError("SERPAPI_KEY is required for live API extraction.")

    rows: list[dict] = []
    for keyword in keywords:
        response = requests.get(
            SERPAPI_ENDPOINT,
            params={
                "engine": "google_shopping",
                "q": keyword,
                "location": location,
                "gl": gl,
                "hl": hl,
                "api_key": key,
            },
            timeout=30,
        )
        response.raise_for_status()
        payload = response.json()
        for item in payload.get("shopping_results", []):
            rows.append(normalize_api_item(item, keyword))

    return pd.DataFrame(rows)
