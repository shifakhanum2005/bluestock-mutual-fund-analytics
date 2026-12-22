
-- =====================================================
-- BLUESTOCK MUTUAL FUND ANALYTICS
-- DAY 2: ANALYTICAL SQL QUERIES
-- =====================================================


-- 1. TOP 5 FUND HOUSES BY AUM
SELECT
    a.fund_house,
    ROUND(a.aum_crore, 2) AS total_aum_crore,
    d.full_date
FROM fact_aum a
JOIN dim_date d ON a.date_key = d.date_key
WHERE d.full_date = (
    SELECT MAX(d2.full_date)
    FROM fact_aum a2
    JOIN dim_date d2 ON a2.date_key = d2.date_key
    WHERE a2.fund_house = a.fund_house
)
ORDER BY a.aum_crore DESC
LIMIT 5;

-- 2. AVERAGE NAV PER MONTH
SELECT
    d.year,
    d.month,
    ROUND(AVG(n.nav), 2) AS average_nav
FROM fact_nav n
JOIN dim_date d ON n.date_key = d.date_key
GROUP BY d.year, d.month
ORDER BY d.year, d.month;


-- 3. SIP YEAR-OVER-YEAR GROWTH
SELECT
    month,
    sip_inflow_crore,
    yoy_growth_pct
FROM monthly_sip_inflows
ORDER BY month;


-- 4. TRANSACTIONS BY STATE
SELECT
    state,
    COUNT(*) AS transaction_count,
    ROUND(SUM(amount_inr), 2) AS total_transaction_amount
FROM fact_transactions
GROUP BY state
ORDER BY total_transaction_amount DESC;


-- 5. FUNDS WITH EXPENSE RATIO BELOW 1%
SELECT
    f.scheme_name,
    f.fund_house,
    f.category,
    p.expense_ratio_pct
FROM dim_fund f
JOIN fact_performance p ON f.fund_key = p.fund_key
WHERE p.expense_ratio_pct < 1
ORDER BY p.expense_ratio_pct ASC;


-- 6. TRANSACTION BREAKDOWN BY TYPE
SELECT
    transaction_type,
    COUNT(*) AS transaction_count,
    ROUND(SUM(amount_inr), 2) AS total_amount
FROM fact_transactions
GROUP BY transaction_type
ORDER BY total_amount DESC;


-- 7. TOP 10 FUNDS BY 3-YEAR RETURNS
SELECT
    f.scheme_name,
    f.fund_house,
    p.return_3yr_pct
FROM fact_performance p
JOIN dim_fund f ON p.fund_key = f.fund_key
ORDER BY p.return_3yr_pct DESC
LIMIT 10;


-- 8. AVERAGE EXPENSE RATIO BY FUND CATEGORY
SELECT
    f.category,
    ROUND(AVG(p.expense_ratio_pct), 2) AS average_expense_ratio
FROM dim_fund f
JOIN fact_performance p ON f.fund_key = p.fund_key
GROUP BY f.category
ORDER BY average_expense_ratio;


-- 9. KYC STATUS DISTRIBUTION
SELECT
    kyc_status,
    COUNT(*) AS transaction_count
FROM fact_transactions
GROUP BY kyc_status
ORDER BY transaction_count DESC;


-- 10. MONTHLY SIP INFLOW TREND
SELECT
    month,
    sip_inflow_crore,
    active_sip_accounts_crore,
    new_sip_accounts_lakh
FROM monthly_sip_inflows
ORDER BY month;
