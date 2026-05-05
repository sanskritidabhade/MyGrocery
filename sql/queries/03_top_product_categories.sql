-- Revenue, unit count, and average price per product category (English names)
SELECT
    p.category_english,
    COUNT(*)                       AS units_sold,
    ROUND(SUM(fs.price), 2)        AS total_revenue,
    ROUND(AVG(fs.price), 2)        AS avg_price
FROM fact_sales fs
JOIN dim_product p ON fs.product_key = p.product_key
GROUP BY p.category_english
ORDER BY total_revenue DESC
LIMIT 15;
