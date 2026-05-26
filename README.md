# Brand Visibility Intelligence Dashboard

An end-to-end e-commerce analytics project for measuring product visibility, pricing, ratings, reviews, discounts, and platform competition across online shopping search results.

## What Is Included

- API extraction scaffold for Google Shopping results through SerpAPI.
- Dirty CSV integration with a generated sample dataset.
- Data cleaning and feature engineering pipeline.
- SQLite database for dashboard queries.
- Streamlit dashboard with six analysis tabs.
- EDA helpers and a concise project report.

## Project Structure

```text
.
├── app.py
├── requirements.txt
├── data/
│   ├── raw/
│   └── processed/
├── database/
├── reports/
├── scripts/
│   ├── generate_sample_data.py
│   └── run_pipeline.py
└── src/
    ├── database.py
    ├── eda.py
    ├── extract.py
    ├── settings.py
    └── transform.py
```

## Quick Start

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Generate sample data and build the SQLite database:

```bash
python scripts/generate_sample_data.py
python scripts/run_pipeline.py
```

3. Start the dashboard:

```bash
streamlit run app.py
```

## Optional SerpAPI Extraction

Set your API key before running extraction:

```bash
set SERPAPI_KEY=your_key_here
```

Then import and call `fetch_google_shopping_results` from `src/extract.py`, or extend `scripts/run_pipeline.py` to include live API rows.

## Main Metrics

- Total products
- Average price and rating
- Total reviews
- Visibility score
- Top brands by count, rating, and visibility
- Discount percentage
- Product rank and top-10 share

## Notes

The included sample CSV intentionally contains noisy values, missing fields, duplicate-like records, inconsistent platform names, mixed price formats, and invalid review/rating values so the cleaning pipeline demonstrates the full project workflow.
