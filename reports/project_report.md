# Brand Visibility Intelligence Dashboard Report

## Objective

The project builds a business intelligence workflow for comparing e-commerce product visibility across brands, platforms, rankings, pricing, ratings, reviews, and discounts.

## Data Sources

- `brand_dirty_dataset.csv`: noisy product search data used for CSV integration.
- SerpAPI Google Shopping extractor: implemented in `src/extract.py` for live API extraction when `SERPAPI_KEY` is available.

## Cleaning Summary

The pipeline standardizes column names, merges compatible inputs, converts price/rating/review/ranking fields to numeric values, handles invalid values, fills missing delivery labels, removes duplicate product rows, caps extreme prices, and normalizes platform names.

## Feature Engineering

- `brand`: extracted from product title using a known brand list.
- `discount_pct`: calculated from raw price and selling price.
- `price_range`: Budget, Value, Mid Range, Premium, or Luxury.
- `visibility_score`: higher score for stronger search position.
- `top_10_flag`: identifies products ranking in the top 10.

## Dashboard Pages

1. Overview: market KPIs, price distribution, products per keyword, platform share.
2. Brand Insights: top brand, highest rated brand, brand visibility and ranking charts.
3. Pricing Analysis: price spread, price/ranking relationship, discounts by brand and platform.
4. Platform Analysis: product count, average price, rating, ranking, and brand mix by platform.
5. Visibility & Ranking: rank distribution, rating/reviews vs ranking, brand visibility.
6. Product Explorer: searchable and sortable product-level table.

## Business Insights To Validate

- Brands with high count are not always the strongest on visibility.
- Discounts can improve conversion appeal but do not guarantee top rank.
- Premium products may rank well when ratings and reviews are strong.
- Platform comparison helps identify where a brand is most visible or competitively priced.

## How To Reproduce

```bash
python scripts/generate_sample_data.py
python scripts/run_pipeline.py
streamlit run app.py
```
