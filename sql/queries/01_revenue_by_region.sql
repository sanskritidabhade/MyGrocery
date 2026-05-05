-- Total revenue and order count by geographic region
SELECT
    r.region_name,
    COUNT(DISTINCT fs.order_id)    AS total_orders,
    ROUND(SUM(fs.price), 2)        AS total_revenue,
    ROUND(AVG(fs.price), 2)        AS avg_order_price
FROM fact_sales fs
JOIN dim_region r ON fs.region_key = r.region_key
GROUP BY r.region_name
ORDER BY total_revenue DESC;
