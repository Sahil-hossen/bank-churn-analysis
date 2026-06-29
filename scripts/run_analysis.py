"""Run key SQL analysis queries and print results (Postgres or SQLite)."""

import sys
from pathlib import Path

from sqlalchemy import text

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from db import get_engine_with_fallback

QUERIES = {
    "overall_churn": """
        SELECT COUNT(*) AS total, ROUND(100.0 * SUM(exited) / COUNT(*), 2) AS churn_pct
        FROM customers
    """,
    "churn_by_geography": """
        SELECT geography, COUNT(*) AS n,
               ROUND(100.0 * SUM(exited) / COUNT(*), 2) AS churn_pct
        FROM customers GROUP BY geography ORDER BY churn_pct DESC
    """,
    "high_risk_validation": """
        SELECT is_high_risk, COUNT(*) AS n,
               ROUND(100.0 * SUM(exited) / COUNT(*), 2) AS churn_pct
        FROM customers GROUP BY is_high_risk ORDER BY is_high_risk
    """,
}


def main() -> None:
    engine = get_engine_with_fallback()
    with engine.connect() as conn:
        for name, sql in QUERIES.items():
            print(f"\n=== {name} ===")
            rows = conn.execute(text(sql)).fetchall()
            for row in rows:
                print(dict(row._mapping))


if __name__ == "__main__":
    main()
