"""Generate bundled sample customers.csv (~500 rows) for offline pipeline testing."""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "customers.csv"

np.random.seed(42)
n = 500

geographies = np.random.choice(["France", "Germany", "Spain"], n, p=[0.33, 0.33, 0.34])
genders = np.random.choice(["Female", "Male"], n)
ages = np.random.randint(18, 92, n)
tenures = np.random.randint(0, 11, n)
credit_scores = np.random.randint(350, 851, n)
balances = np.round(np.random.exponential(80000, n), 2)
num_products = np.random.choice([1, 2, 3, 4], n, p=[0.25, 0.35, 0.25, 0.15])
has_card = np.random.choice([0, 1], n, p=[0.3, 0.7])
active = np.random.choice([0, 1], n, p=[0.35, 0.65])
salaries = np.round(np.random.uniform(10000, 200000, n), 2)

# Churn correlated with risk factors (realistic-ish rates)
churn_prob = (
    0.08
    + (credit_scores < 650) * 0.12
    + (num_products == 1) * 0.10
    + (active == 0) * 0.15
    + (ages > 60) * 0.05
)
exited = (np.random.random(n) < np.clip(churn_prob, 0.05, 0.55)).astype(int)

df = pd.DataFrame(
    {
        "RowNumber": np.arange(1, n + 1),
        "CustomerId": [f"C{i:06d}" for i in range(1, n + 1)],
        "Surname": [f"User{i}" for i in range(1, n + 1)],
        "CreditScore": credit_scores,
        "Geography": geographies,
        "Gender": genders,
        "Age": ages,
        "Tenure": tenures,
        "Balance": balances,
        "NumOfProducts": num_products,
        "HasCrCard": has_card,
        "IsActiveMember": active,
        "EstimatedSalary": salaries,
        "Exited": exited,
    }
)

# Inject a few missing values for cleaning demo
for idx in np.random.choice(n, 8, replace=False):
    df.loc[idx, "Balance"] = np.nan
for idx in np.random.choice(n, 5, replace=False):
    df.loc[idx, "Geography"] = np.nan

OUT.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT, index=False)
print(f"Wrote {len(df)} rows to {OUT}")
