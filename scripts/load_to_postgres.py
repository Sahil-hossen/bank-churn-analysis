"""Load cleaned customer data into PostgreSQL."""

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from db import get_engine_with_fallback, run_sql_file
from cleaning import PROCESSED_PATH

SCHEMA_PATH = ROOT / "sql" / "schema.sql"


def main() -> None:
    if not PROCESSED_PATH.exists():
        print(f"Missing {PROCESSED_PATH}. Run notebooks/01_eda_and_cleaning.ipynb or scripts/run_cleaning.py")
        sys.exit(1)

    df = pd.read_csv(PROCESSED_PATH)

    load_cols = [
        "customer_id",
        "credit_score",
        "geography",
        "gender",
        "age",
        "tenure",
        "balance",
        "num_products",
        "has_credit_card",
        "is_active_member",
        "estimated_salary",
        "exited",
        "balance_per_product",
        "is_high_risk",
    ]
    df = df[load_cols]
    df["is_high_risk"] = df["is_high_risk"].astype(bool)

    engine = get_engine_with_fallback()
    print("Applying schema...")
    run_sql_file(engine, SCHEMA_PATH)

    print("Loading data into customers...")
    with engine.begin() as conn:
        from sqlalchemy import text

        if engine.dialect.name == "sqlite":
            conn.execute(text("DELETE FROM customers"))
        else:
            conn.execute(text("TRUNCATE TABLE customers"))
    if engine.dialect.name == "sqlite":
        df.to_sql("customers", engine, if_exists="append", index=False, chunksize=500)
    else:
        df.to_sql("customers", engine, if_exists="append", index=False, method="multi")

    with engine.connect() as conn:
        from sqlalchemy import text

        row = conn.execute(
            text(
                "SELECT COUNT(*) AS n, ROUND(100.0 * SUM(exited) / COUNT(*), 2) AS churn_pct FROM customers"
            )
        ).one()
    print(f"Loaded {row.n} rows. Overall churn rate: {row.churn_pct}%")
    print("Done. Run queries from sql/analysis_queries.sql in pgAdmin.")


if __name__ == "__main__":
    main()
