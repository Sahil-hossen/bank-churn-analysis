"""Run cleaning pipeline without Jupyter (for automation / verify)."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from cleaning import clean_and_engineer, load_raw, save_processed


def main() -> None:
    df = load_raw()
    cleaned, summary = clean_and_engineer(df)
    path = save_processed(cleaned)
    print(f"Cleaned {summary['rows_in']} -> {summary['rows_out']} rows")
    print(f"Churn rate: {summary['churn_rate_pct']}%")
    print(f"Saved: {path}")


if __name__ == "__main__":
    main()
