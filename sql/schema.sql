-- Bank customer churn schema (run via docker init or load_to_postgres.py)

CREATE TABLE IF NOT EXISTS customers (
    customer_id       VARCHAR(32) PRIMARY KEY,
    credit_score      INTEGER NOT NULL,
    geography         VARCHAR(32) NOT NULL,
    gender            VARCHAR(16),
    age               INTEGER NOT NULL,
    tenure            INTEGER NOT NULL,
    balance           NUMERIC(14, 2),
    num_products      INTEGER NOT NULL,
    has_credit_card   SMALLINT NOT NULL,
    is_active_member  SMALLINT NOT NULL,
    estimated_salary  NUMERIC(14, 2),
    exited            SMALLINT NOT NULL,
    balance_per_product NUMERIC(14, 2),
    is_high_risk      BOOLEAN NOT NULL DEFAULT FALSE,
    loaded_at         TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_customers_exited ON customers (exited);
CREATE INDEX IF NOT EXISTS idx_customers_geography ON customers (geography);
CREATE INDEX IF NOT EXISTS idx_customers_high_risk ON customers (is_high_risk);
