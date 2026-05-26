from pathlib import Path
import sys

import altair as alt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.database import build_filtered_query, read_products
from src.eda import brand_metrics, kpi_summary, platform_metrics, product_counts, top_value
from src.settings import SQLITE_PATH


st.set_page_config(
    page_title="Brand Visibility Intelligence Dashboard",
    page_icon="bar_chart",
    layout="wide",
)


@st.cache_data(show_spinner=False)
def load_all_products() -> pd.DataFrame:
    if not SQLITE_PATH.exists():
        return pd.DataFrame()
    return read_products()


@st.cache_data(show_spinner=False)
def load_filtered_products(filters: dict) -> pd.DataFrame:
    query, params = build_filtered_query(filters)
    return read_products(query, params)


def metric_card(label: str, value, prefix: str = "", suffix: str = "") -> None:
    if isinstance(value, float):
        rendered = f"{prefix}{value:,.2f}{suffix}"
    elif isinstance(value, int):
        rendered = f"{prefix}{value:,}{suffix}"
    else:
        rendered = f"{prefix}{value}{suffix}"
    st.metric(label, rendered)


def bar_chart(df: pd.DataFrame, x: str, y: str, title: str, sort="-y") -> alt.Chart:
    return (
        alt.Chart(df)
        .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
        .encode(
            x=alt.X(x, sort=sort, title=None),
            y=alt.Y(y, title=None),
            tooltip=list(df.columns),
            color=alt.Color(x, legend=None),
        )
        .properties(title=title, height=330)
    )


def histogram(df: pd.DataFrame, field: str, title: str, bins: int = 24) -> alt.Chart:
    return (
        alt.Chart(df)
        .mark_bar()
        .encode(
            x=alt.X(field, bin=alt.Bin(maxbins=bins), title=field.replace("_", " ").title()),
            y=alt.Y("count()", title="Products"),
            tooltip=["count()"],
        )
        .properties(title=title, height=330)
    )


def scatter(df: pd.DataFrame, x: str, y: str, title: str, size: str | None = None) -> alt.Chart:
    size_encoding = alt.Size(size, scale=alt.Scale(range=[40, 650]), legend=None) if size else alt.value(90)
    return (
        alt.Chart(df)
        .mark_circle(opacity=0.72)
        .encode(
            x=alt.X(x, title=x.replace("_", " ").title()),
            y=alt.Y(y, title=y.replace("_", " ").title(), sort="descending" if y == "position" else None),
            color=alt.Color("brand:N", title="Brand"),
            size=size_encoding,
            tooltip=["title", "brand", "platform", "keyword", "price", "rating", "reviews", "position", "visibility_score"],
        )
        .properties(title=title, height=360)
    )


def line_separator() -> None:
    st.markdown("<hr style='margin: 0.5rem 0 1rem;'>", unsafe_allow_html=True)


st.title("Brand Visibility Intelligence Dashboard")
st.caption("Search ranking, pricing, brand, platform, and product intelligence from cleaned shopping-result data.")

all_df = load_all_products()

if all_df.empty:
    st.warning("No SQLite database found. Run `python scripts/generate_sample_data.py` and `python scripts/run_pipeline.py` first.")
    st.stop()

with st.sidebar:
    st.header("Filters")
    selected_brands = st.multiselect("Brand", sorted(all_df["brand"].dropna().unique()))
    selected_platforms = st.multiselect("Platform", sorted(all_df["platform"].dropna().unique()))
    selected_price_ranges = st.multiselect("Price Range", sorted(all_df["price_range"].dropna().unique()))
    selected_keywords = st.multiselect("Keyword", sorted(all_df["keyword"].dropna().unique()))

    min_price, max_price = float(all_df["price"].min()), float(all_df["price"].max())
    price_bounds = st.slider("Price", min_price, max_price, (min_price, max_price))
    rating_range = st.slider("Rating", 0.0, 5.0, (0.0, 5.0), 0.1)
    min_pos, max_pos = int(all_df["position"].min()), int(all_df["position"].max())
    position_range = st.slider("Position", min_pos, max_pos, (min_pos, max_pos))

filters = {
    "brand": selected_brands,
    "platform": selected_platforms,
    "price_range": selected_price_ranges,
    "keyword": selected_keywords,
    "price_bounds": price_bounds,
    "rating_range": rating_range,
    "position_range": position_range,
}
df = load_filtered_products(filters)
summary = kpi_summary(df)

overview, brand_tab, pricing_tab, platform_tab, visibility_tab, explorer_tab = st.tabs(
    [
        "Overview",
        "Brand Insights",
        "Pricing Analysis",
        "Platform Analysis",
        "Visibility & Ranking",
        "Product Explorer",
    ]
)

with overview:
    cols = st.columns(5)
    with cols[0]:
        metric_card("Total Products", summary["total_products"])
    with cols[1]:
        metric_card("Avg Price", summary["avg_price"], "$")
    with cols[2]:
        metric_card("Avg Rating", summary["avg_rating"])
    with cols[3]:
        metric_card("Total Reviews", summary["total_reviews"])
    with cols[4]:
        metric_card("Avg Visibility", summary["avg_visibility"], suffix="%")
    line_separator()

    left, middle, right = st.columns([1.2, 1, 1])
    with left:
        st.altair_chart(histogram(df, "price", "Price Distribution"), use_container_width=True)
    with middle:
        keyword_counts = product_counts(df, "keyword")
        st.altair_chart(bar_chart(keyword_counts, "keyword:N", "product_count:Q", "Products per Keyword"), use_container_width=True)
    with right:
        platform_counts = product_counts(df, "platform")
        pie = (
            alt.Chart(platform_counts)
            .mark_arc(innerRadius=55)
            .encode(
                theta="product_count:Q",
                color=alt.Color("platform:N", title="Platform"),
                tooltip=["platform", "product_count"],
            )
            .properties(title="Platform Share", height=330)
        )
        st.altair_chart(pie, use_container_width=True)

with brand_tab:
    bm = brand_metrics(df)
    cols = st.columns(4)
    with cols[0]:
        metric_card("Total Brands", int(df["brand"].nunique()) if not df.empty else 0)
    with cols[1]:
        metric_card("Top Brand", top_value(df, "brand"))
    with cols[2]:
        metric_card("Highest Rated Brand", top_value(df, "brand", "rating"))
    with cols[3]:
        metric_card("Best Visibility Brand", top_value(df, "brand", "visibility_score"))
    line_separator()

    c1, c2 = st.columns(2)
    with c1:
        st.altair_chart(bar_chart(bm.head(12), "brand:N", "product_count:Q", "Brand vs Product Count"), use_container_width=True)
        st.altair_chart(bar_chart(bm.sort_values("top_10_products", ascending=False).head(12), "brand:N", "top_10_products:Q", "Top Brands in Top 10 Positions"), use_container_width=True)
    with c2:
        st.altair_chart(bar_chart(bm.sort_values("avg_rating", ascending=False).head(12), "brand:N", "avg_rating:Q", "Brand vs Avg Rating"), use_container_width=True)
        st.altair_chart(bar_chart(bm.sort_values("avg_visibility", ascending=False).head(12), "brand:N", "avg_visibility:Q", "Brand vs Avg Visibility"), use_container_width=True)

with pricing_tab:
    discounted_share = float((df["discount_pct"] > 0).mean() * 100) if not df.empty else 0
    cols = st.columns(4)
    with cols[0]:
        metric_card("Avg Price", summary["avg_price"], "$")
    with cols[1]:
        metric_card("Max Price", float(df["price"].max()) if not df.empty else 0, "$")
    with cols[2]:
        metric_card("Lowest Price", float(df["price"].min()) if not df.empty else 0, "$")
    with cols[3]:
        metric_card("Discounted Products", discounted_share, suffix="%")
    line_separator()

    c1, c2 = st.columns(2)
    with c1:
        st.altair_chart(histogram(df, "price", "Price Distribution"), use_container_width=True)
        price_range = product_counts(df, "price_range")
        st.altair_chart(bar_chart(price_range, "price_range:N", "product_count:Q", "Price Range Distribution"), use_container_width=True)
        bm_discount = brand_metrics(df).sort_values("avg_discount", ascending=False).head(12)
        st.altair_chart(bar_chart(bm_discount, "brand:N", "avg_discount:Q", "Discount % by Brand"), use_container_width=True)
    with c2:
        st.altair_chart(scatter(df, "price", "position", "Price vs Ranking"), use_container_width=True)
        st.altair_chart(scatter(df, "price", "rating", "Price vs Rating"), use_container_width=True)
        pm_discount = platform_metrics(df).sort_values("avg_discount", ascending=False)
        st.altair_chart(bar_chart(pm_discount, "platform:N", "avg_discount:Q", "Discount % by Platform"), use_container_width=True)

with platform_tab:
    pm = platform_metrics(df)
    cols = st.columns(4)
    with cols[0]:
        metric_card("Total Platforms", int(df["platform"].nunique()) if not df.empty else 0)
    with cols[1]:
        metric_card("Best Platform", top_value(df, "platform", "rating"))
    with cols[2]:
        cheapest = pm.sort_values("avg_price").iloc[0]["platform"] if not pm.empty else "N/A"
        metric_card("Cheapest Platform", cheapest)
    with cols[3]:
        metric_card("Most Products", top_value(df, "platform"))
    line_separator()

    c1, c2 = st.columns(2)
    with c1:
        st.altair_chart(bar_chart(pm, "platform:N", "product_count:Q", "Platform vs Product Count"), use_container_width=True)
        st.altair_chart(bar_chart(pm.sort_values("avg_price"), "platform:N", "avg_price:Q", "Platform vs Avg Price"), use_container_width=True)
    with c2:
        st.altair_chart(bar_chart(pm.sort_values("avg_rating", ascending=False), "platform:N", "avg_rating:Q", "Platform vs Avg Rating"), use_container_width=True)
        st.altair_chart(bar_chart(pm.sort_values("avg_position"), "platform:N", "avg_position:Q", "Platform vs Avg Position"), use_container_width=True)

    stacked = (
        alt.Chart(df)
        .mark_bar()
        .encode(
            x=alt.X("platform:N", title=None),
            y=alt.Y("count()", title="Products"),
            color=alt.Color("brand:N", title="Brand"),
            tooltip=["platform", "brand", "count()"],
        )
        .properties(title="Brand Distribution per Platform", height=360)
    )
    st.altair_chart(stacked, use_container_width=True)

with visibility_tab:
    best_product = df.sort_values("position").iloc[0]["title"] if not df.empty else "N/A"
    cols = st.columns(4)
    with cols[0]:
        metric_card("Avg Position", summary["avg_position"])
    with cols[1]:
        metric_card("Best Ranked Product", best_product)
    with cols[2]:
        metric_card("Avg Visibility Score", summary["avg_visibility"], suffix="%")
    with cols[3]:
        metric_card("Products in Top 10", summary["top_10_share"], suffix="%")
    line_separator()

    c1, c2 = st.columns(2)
    with c1:
        st.altair_chart(histogram(df, "position", "Ranking Distribution", bins=20), use_container_width=True)
        bm_vis = brand_metrics(df).sort_values("avg_visibility", ascending=False).head(12)
        st.altair_chart(bar_chart(bm_vis, "brand:N", "avg_visibility:Q", "Visibility Score by Brand"), use_container_width=True)
    with c2:
        st.altair_chart(scatter(df, "rating", "position", "Rating vs Ranking"), use_container_width=True)
        st.altair_chart(scatter(df, "reviews", "position", "Reviews vs Ranking", size="reviews"), use_container_width=True)

with explorer_tab:
    cols = st.columns(3)
    with cols[0]:
        metric_card("Filtered Products", summary["total_products"])
    with cols[1]:
        metric_card("Filtered Avg Price", summary["avg_price"], "$")
    with cols[2]:
        metric_card("Filtered Avg Rating", summary["avg_rating"])
    line_separator()

    search_text = st.text_input("Search by product title", "")
    table_df = df.copy()
    if search_text:
        table_df = table_df[table_df["title"].str.contains(search_text, case=False, na=False)]

    st.altair_chart(scatter(table_df, "rating", "price", "Rating vs Price"), use_container_width=True)
    st.dataframe(
        table_df[
            [
                "title",
                "brand",
                "price",
                "rating",
                "reviews",
                "platform",
                "keyword",
                "position",
                "discount_pct",
                "visibility_score",
            ]
        ].sort_values(["position", "visibility_score"], ascending=[True, False]),
        use_container_width=True,
        hide_index=True,
    )
