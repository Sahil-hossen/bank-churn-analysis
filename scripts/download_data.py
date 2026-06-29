"""Download the 10k-row Bank Churn Modeling CSV (Kaggle-equivalent)."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "customers.csv"
URL = "https://raw.githubusercontent.com/selva86/datasets/master/Churn_Modelling.csv"


def main() -> None:
    print(f"Downloading from {URL} ...")
    df = pd.read_csv(URL)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"Wrote {len(df)} rows to {OUT}")


if __name__ == "__main__":
    main()
