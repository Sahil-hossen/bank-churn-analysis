"""Generate Matplotlib charts from PostgreSQL or processed CSV fallback."""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from cleaning import PROCESSED_PATH

FIGURES_DIR = ROOT / "outputs" / "figures"


def load_data() -> pd.DataFrame:
    """Prefer Postgres; fall back to processed CSV if DB unavailable."""
    try:
        from db import get_engine_with_fallback
        from sqlalchemy import text

        engine = get_engine_with_fallback()
        with engine.connect() as conn:
            return pd.read_sql(text("SELECT * FROM customers"), conn)
    except Exception as exc:
        print(f"PostgreSQL unavailable ({exc}). Using processed CSV.")
        if not PROCESSED_PATH.exists():
            raise FileNotFoundError(
                f"No DB and no {PROCESSED_PATH}. Run cleaning first."
            ) from exc
        return pd.read_csv(PROCESSED_PATH)


def credit_band(score: int) -> str:
    if score < 650:
        return "Low (<650)"
    if score <= 750:
        return "Medium (650-750)"
    return "High (>750)"


def main() -> None:
    sns.set_theme(style="whitegrid")
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    df = load_data()

    # 1. Churn rate by geography
    geo = (
        df.groupby("geography")["exited"]
        .agg(churn_rate=lambda x: 100 * x.mean())
        .reset_index()
        .sort_values("churn_rate", ascending=False)
    )
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(data=geo, x="geography", y="churn_rate", hue="geography", ax=ax, legend=False, palette="Blues_d")
    ax.set_title("Churn Rate by Geography")
    ax.set_ylabel("Churn Rate (%)")
    ax.set_xlabel("Geography")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "churn_by_geography.png", dpi=120)
    plt.close(fig)

    # 2. Age distribution — churned vs retained
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.histplot(
        data=df,
        x="age",
        hue="exited",
        bins=20,
        kde=False,
        stat="count",
        multiple="layer",
        ax=ax,
        palette=["#2ecc71", "#e74c3c"],
        hue_order=[0, 1],
    )
    ax.set_title("Age Distribution: Retained (0) vs Churned (1)")
    ax.set_xlabel("Age")
    ax.legend(title="Exited", labels=["Retained", "Churned"])
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "age_distribution.png", dpi=120)
    plt.close(fig)

    # 3. Churn by credit score band
    df = df.copy()
    df["credit_band"] = df["credit_score"].apply(credit_band)
    band_order = ["Low (<650)", "Medium (650-750)", "High (>750)"]
    credit = (
        df.groupby("credit_band")["exited"]
        .agg(churn_rate=lambda x: 100 * x.mean())
        .reindex(band_order)
        .reset_index()
    )
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(data=credit, x="credit_band", y="churn_rate", hue="credit_band", ax=ax, legend=False, palette="Oranges_d")
    ax.set_title("Churn Rate by Credit Score Band")
    ax.set_ylabel("Churn Rate (%)")
    ax.set_xlabel("Credit Band")
    plt.xticks(rotation=15)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "churn_by_credit_band.png", dpi=120)
    plt.close(fig)

    # 4. Heatmap: churn rate geography x num_products
    heat = (
        df.groupby(["geography", "num_products"])["exited"]
        .mean()
        .mul(100)
        .unstack(fill_value=0)
    )
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.heatmap(heat, annot=True, fmt=".1f", cmap="YlOrRd", ax=ax, cbar_kws={"label": "Churn %"})
    ax.set_title("Churn Rate (%) — Geography × Number of Products")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "geography_products_heatmap.png", dpi=120)
    plt.close(fig)

    print(f"Saved 4 charts to {FIGURES_DIR}")


if __name__ == "__main__":
    main()
