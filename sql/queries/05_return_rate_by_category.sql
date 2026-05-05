-- Return rate: cancelled/unavailable orders as a percentage of all orders per region
SELECT
    r.region_name,
    COUNT(DISTINCT fs.order_id)                                       AS total_orders,
    COUNT(DISTINCT fr.order_id)                                       AS returned_orders,
    ROUND(
        COUNT(DISTINCT fr.order_id) * 100.0 / COUNT(DISTINCT fs.order_id),
        2
    )                                                                  AS return_rate_pct
FROM fact_sales fs
JOIN dim_region r ON fs.region_key = r.region_key
LEFT JOIN fact_returns fr ON fs.order_id = fr.order_id
GROUP BY r.region_name
ORDER BY return_rate_pct DESC;
