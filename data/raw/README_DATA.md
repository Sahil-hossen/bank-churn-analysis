# Data source

## Full dataset (resume: ~10,000 rows)

1. Create a free account at [Kaggle](https://www.kaggle.com/).
2. Download [Bank Customer Churn](https://www.kaggle.com/datasets/gauravduttakiit/bank-customer-churn).
3. Save the CSV as `data/raw/customers.csv` (replace the bundled sample).

Expected columns (Kaggle naming may vary slightly — the notebook normalizes them):

- `RowNumber`, `CustomerId`, `Surname`, `CreditScore`, `Geography`, `Gender`, `Age`, `Tenure`, `Balance`, `NumOfProducts`, `HasCrCard`, `IsActiveMember`, `EstimatedSalary`, `Exited`

## Bundled sample

This repo includes ~500 synthetic rows in `customers.csv` so you can run the pipeline before downloading Kaggle data.
