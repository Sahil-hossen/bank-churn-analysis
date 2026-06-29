"""Shared cleaning and feature engineering (used by notebook and run_cleaning.py)."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "customers.csv"
PROCESSED_PATH = ROOT / "data" / "processed" / "customers_clean.csv"

# Kaggle / alternate column name mapping
COLUMN_MAP = {
    "rownumber": "row_number",
    "customerid": "customer_id",
    "surname": "surname",
    "creditscore": "credit_score",
    "geography": "geography",
    "gender": "gender",
    "age": "age",
    "tenure": "tenure",
    "balance": "balance",
    "numofproducts": "num_products",
    "hascrcard": "has_credit_card",
    "isactivemember": "is_active_member",
    "estimatedsalary": "estimated_salary",
    "exited": "exited",
}


def load_raw() -> pd.DataFrame:
    if not RAW_PATH.exists():
        raise FileNotFoundError(
            f"Missing {RAW_PATH}. Run: python scripts/generate_sample_data.py"
        )
    df = pd.read_csv(RAW_PATH)
    df.columns = [COLUMN_MAP.get(c.lower().replace(" ", "_"), c.lower()) for c in df.columns]
    return df


def clean_and_engineer(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Return cleaned dataframe and summary stats for README/docs."""
    summary = {"rows_in": len(df), "missing_before": df.isnull().sum().to_dict()}

    # Drop identifier columns not needed for analysis
    drop_cols = [c for c in ["row_number", "surname"] if c in df.columns]
    df = df.drop(columns=drop_cols, errors="ignore")

    # Fill missing geography with mode; balance with median
    if df["geography"].isnull().any():
        df["geography"] = df["geography"].fillna(df["geography"].mode().iloc[0])
    if df["balance"].isnull().any():
        df["balance"] = df["balance"].fillna(df["balance"].median())

    # Ensure types
    df["customer_id"] = df["customer_id"].astype(str)
    df["credit_score"] = df["credit_score"].astype(int)
    df["age"] = df["age"].astype(int)
    df["tenure"] = df["tenure"].astype(int)
    df["num_products"] = df["num_products"].astype(int)
    df["has_credit_card"] = df["has_credit_card"].astype(int)
    df["is_active_member"] = df["is_active_member"].astype(int)
    df["exited"] = df["exited"].astype(int)

    # Feature engineering (resume bullets)
    df["balance_per_product"] = (df["balance"] / df["num_products"].replace(0, 1)).round(2)
    df["is_high_risk"] = (
        (df["credit_score"] < 650)
        & (df["num_products"] == 1)
        & (df["is_active_member"] == 0)
    )

    summary["rows_out"] = len(df)
    summary["missing_after"] = df.isnull().sum().to_dict()
    summary["churn_rate_pct"] = round(100 * df["exited"].mean(), 2)

    return df, summary


def save_processed(df: pd.DataFrame) -> Path:
    PROCESSED_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROCESSED_PATH, index=False)
    return PROCESSED_PATH
