-- 1. Overall KPI summary by sales channel (GROUP BY)
SELECT
    channel,
    COUNT(DISTINCT order_id) AS total_orders,
    SUM(quantity) AS total_units,
    SUM(quantity * unit_price) AS total_revenue,
    AVG(quantity * unit_price) AS avg_order_value
FROM sales_orders
GROUP BY channel
ORDER BY total_revenue DESC;

-- 2. High-performing branch and product combinations using GROUP BY with HAVING
SELECT
    branch,
    product,
    COUNT(order_id) AS order_count,
    SUM(quantity * unit_price) AS total_revenue
FROM sales_orders
GROUP BY branch, product
HAVING SUM(quantity * unit_price) >= 5000000
ORDER BY total_revenue DESC;

-- 3. Cumulative revenue and branch revenue rank over time using a WINDOW FUNCTION
SELECT
    order_id,
    order_date,
    branch,
    channel,
    (quantity * unit_price) AS order_revenue,
    SUM(quantity * unit_price) OVER (
        PARTITION BY branch
        ORDER BY order_date, order_id
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS branch_cumulative_revenue,
    RANK() OVER (
        PARTITION BY branch
        ORDER BY (quantity * unit_price) DESC
    ) AS revenue_rank_in_branch
FROM sales_orders;

-- 4. Monthly revenue progression by channel
SELECT
    strftime('%Y-%m', order_date) AS year_month,
    channel,
    COUNT(order_id) AS orders,
    SUM(quantity * unit_price) AS monthly_revenue
FROM sales_orders
GROUP BY strftime('%Y-%m', order_date), channel
ORDER BY year_month, monthly_revenue DESC;

-- 5. JOIN example joining sales_orders with a branch_targets lookup table
-- (Assumes a branch_targets(branch, monthly_target) table exists in SQLite)
SELECT
    s.branch,
    COUNT(s.order_id) AS total_orders,
    SUM(s.quantity * s.unit_price) AS total_revenue,
    t.monthly_target,
    ROUND(CAST(SUM(s.quantity * s.unit_price) AS REAL) / NULLIF(t.monthly_target, 0), 2) AS target_ratio
FROM sales_orders s
INNER JOIN branch_targets t
    ON s.branch = t.branch
GROUP BY s.branch, t.monthly_target
ORDER BY total_revenue DESC;
