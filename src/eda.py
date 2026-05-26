import pandas as pd


def kpi_summary(df: pd.DataFrame) -> dict:
    if df.empty:
        return {
            "total_products": 0,
            "avg_price": 0,
            "avg_rating": 0,
            "total_reviews": 0,
            "avg_visibility": 0,
            "avg_position": 0,
            "top_10_share": 0,
        }
    return {
        "total_products": len(df),
        "avg_price": df["price"].mean(),
        "avg_rating": df["rating"].mean(),
        "total_reviews": int(df["reviews"].sum()),
        "avg_visibility": df["visibility_score"].mean(),
        "avg_position": df["position"].mean(),
        "top_10_share": df["top_10_flag"].mean() * 100,
    }


def top_value(df: pd.DataFrame, column: str, metric: str = "count") -> str:
    if df.empty or column not in df:
        return "N/A"
    if metric == "count":
        values = df[column].value_counts()
        return str(values.index[0]) if not values.empty else "N/A"
    grouped = df.groupby(column, as_index=False)[metric].mean().sort_values(metric, ascending=False)
    return str(grouped.iloc[0][column]) if not grouped.empty else "N/A"


def brand_metrics(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()
    return (
        df.groupby("brand", as_index=False)
        .agg(
            product_count=("title", "count"),
            avg_rating=("rating", "mean"),
            avg_visibility=("visibility_score", "mean"),
            avg_position=("position", "mean"),
            avg_discount=("discount_pct", "mean"),
            top_10_products=("top_10_flag", "sum"),
        )
        .sort_values("product_count", ascending=False)
    )


def platform_metrics(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()
    return (
        df.groupby("platform", as_index=False)
        .agg(
            product_count=("title", "count"),
            avg_price=("price", "mean"),
            avg_rating=("rating", "mean"),
            avg_position=("position", "mean"),
            avg_discount=("discount_pct", "mean"),
        )
        .sort_values("product_count", ascending=False)
    )


def product_counts(df: pd.DataFrame, column: str) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=[column, "product_count"])
    return df[column].value_counts().rename_axis(column).reset_index(name="product_count")
