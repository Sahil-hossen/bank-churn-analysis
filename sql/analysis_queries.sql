-- =============================================================================
-- Bank Customer Churn — 8 analysis queries (run in pgAdmin or psql)
-- =============================================================================

-- 1. Overall churn rate
SELECT
    COUNT(*) AS total_customers,
    SUM(exited) AS churned_customers,
    ROUND(100.0 * SUM(exited) / COUNT(*), 2) AS churn_rate_pct
FROM customers;

-- 2. Churn rate by age bucket
SELECT
    CASE
        WHEN age < 30 THEN 'Under 30'
        WHEN age BETWEEN 30 AND 45 THEN '30-45'
        WHEN age BETWEEN 46 AND 60 THEN '46-60'
        ELSE 'Over 60'
    END AS age_bucket,
    COUNT(*) AS customers,
    SUM(exited) AS churned,
    ROUND(100.0 * SUM(exited) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY 1
ORDER BY MIN(age);

-- 3. Churn rate by geography
SELECT
    geography,
    COUNT(*) AS customers,
    SUM(exited) AS churned,
    ROUND(100.0 * SUM(exited) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY geography
ORDER BY churn_rate_pct DESC;

-- 4. Churn rate by credit score band
SELECT
    CASE
        WHEN credit_score < 650 THEN 'Low (<650)'
        WHEN credit_score BETWEEN 650 AND 750 THEN 'Medium (650-750)'
        ELSE 'High (>750)'
    END AS credit_band,
    COUNT(*) AS customers,
    SUM(exited) AS churned,
    ROUND(100.0 * SUM(exited) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY 1
ORDER BY MIN(credit_score);

-- 5. Churn rate by tenure band
SELECT
    CASE
        WHEN tenure <= 2 THEN '0-2 years'
        WHEN tenure BETWEEN 3 AND 5 THEN '3-5 years'
        WHEN tenure BETWEEN 6 AND 8 THEN '6-8 years'
        ELSE '9+ years'
    END AS tenure_band,
    COUNT(*) AS customers,
    SUM(exited) AS churned,
    ROUND(100.0 * SUM(exited) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY 1
ORDER BY MIN(tenure);

-- 6. Top 5 high-churn segments (geography x products x active)
SELECT
    geography,
    num_products,
    is_active_member,
    COUNT(*) AS customers,
    ROUND(100.0 * SUM(exited) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY geography, num_products, is_active_member
HAVING COUNT(*) >= 10
ORDER BY churn_rate_pct DESC
LIMIT 5;

-- 7. Data quality — NULL counts per column
SELECT 'credit_score' AS column_name, COUNT(*) FILTER (WHERE credit_score IS NULL) AS null_count FROM customers
UNION ALL SELECT 'geography', COUNT(*) FILTER (WHERE geography IS NULL) FROM customers
UNION ALL SELECT 'gender', COUNT(*) FILTER (WHERE gender IS NULL) FROM customers
UNION ALL SELECT 'age', COUNT(*) FILTER (WHERE age IS NULL) FROM customers
UNION ALL SELECT 'balance', COUNT(*) FILTER (WHERE balance IS NULL) FROM customers
UNION ALL SELECT 'estimated_salary', COUNT(*) FILTER (WHERE estimated_salary IS NULL) FROM customers;

-- 8. High-risk flag validation (single product + inactive + low credit)
SELECT
    is_high_risk,
    COUNT(*) AS customers,
    SUM(exited) AS churned,
    ROUND(100.0 * SUM(exited) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY is_high_risk
ORDER BY is_high_risk;
