-- Monthly revenue and order volume for trend analysis
SELECT
    d.year,
    d.month,
    d.month_name,
    COUNT(DISTINCT fs.order_id)    AS total_orders,
    ROUND(SUM(fs.price), 2)        AS total_revenue,
    ROUND(AVG(fs.price), 2)        AS avg_order_price
FROM fact_sales fs
JOIN dim_date d ON fs.date_key = d.date_key
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;
