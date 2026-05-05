-- Average freight cost as a percentage of order price by region
-- (delivery time requires order_delivered_customer_date which is in the raw orders table;
--  this query uses freight_value as the operational delivery-cost metric available in the schema)
SELECT
    r.region_name,
    ROUND(AVG(fs.freight_value), 2)                             AS avg_freight_value,
    ROUND(AVG(fs.price), 2)                                     AS avg_price,
    ROUND(AVG(fs.freight_value / fs.price) * 100, 1)            AS freight_pct_of_price
FROM fact_sales fs
JOIN dim_region r ON fs.region_key = r.region_key
GROUP BY r.region_name
ORDER BY avg_freight_value DESC;
