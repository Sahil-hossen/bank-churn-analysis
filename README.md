# Bank Customer Churn Analysis

End-to-end data-analytics pipeline that turns **10,000 bank customer records** into
actionable retention insights.

**Stack:** `Python (Pandas)` → `PostgreSQL` → `SQL` → `Matplotlib`

## Pipeline

```
Raw CSV  →  Pandas cleaning  →  PostgreSQL  →  SQL segmentation  →  Matplotlib charts
```

1. **Ingest** — load 10k customer records.
2. **Clean** — handle missing values (geography → mode, balance → median) and
   engineer an `is_high_risk` flag.
3. **Load** — write the clean dataset into PostgreSQL (auto-fallback to SQLite if
   Postgres is unavailable).
4. **Analyze** — run SQL to compute churn rates by segment.
5. **Visualize** — generate charts of the key drivers.

## Key findings (10,000 customers)

| Metric | Value |
|--------|-------|
| Overall churn | **20.37%** |
| Germany churn | **32.44%** (highest) |
| France / Spain churn | ~16% |
| High-risk segment churn | **36.18%** (vs 18.08% for the rest) |

**High-risk flag:** `credit_score < 650` **AND** `num_products = 1` **AND** `is_active_member = 0`.

**Retention recommendations:**
- Cross-sell to single-product customers in Germany.
- Re-activate inactive, single-product customers.
- Offer credit-wellness support to low-credit-score segments.

## Charts

| | |
|---|---|
| ![Churn by geography](outputs/figures/churn_by_geography.png) | ![Churn by credit band](outputs/figures/churn_by_credit_band.png) |
| ![Age distribution](outputs/figures/age_distribution.png) | ![Geography × products heatmap](outputs/figures/geography_products_heatmap.png) |

## Run it locally

```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

python scripts/download_data.py      # 10,000 rows
python scripts/run_cleaning.py
python scripts/load_to_postgres.py   # PostgreSQL (see below)
python scripts/generate_charts.py
python scripts/run_analysis.py
```

On Windows you can run the whole pipeline with `./scripts/run_all.ps1`.

### PostgreSQL

The easiest way to get a database is Docker:

```bash
docker compose up -d
```

This starts PostgreSQL with:

- Database: `churn_db` · User: `churn_user` · Password: `churn_pass` · Port: `5432`

If Postgres is unavailable, the scripts automatically fall back to a local
`data/churn.db` (SQLite), so the pipeline still runs end-to-end.

## Repository layout

```
data/raw/            10k source records (customers.csv)
data/processed/      cleaned dataset (generated)
scripts/             pipeline steps (download, clean, load, charts, analysis)
sql/                 schema.sql + analysis_queries.sql
notebooks/           EDA notebook
outputs/figures/     generated charts
docker-compose.yml   local PostgreSQL
```

## License

Released under the MIT License.
