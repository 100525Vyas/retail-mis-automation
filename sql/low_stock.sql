-- Items with less than 7 days of stock left
WITH demand AS (
    SELECT store_id, category, SUM(units) / 14.0 AS avg_daily_units
    FROM sales
    WHERE date > (SELECT DATE(MAX(date), '-14 day') FROM sales)
    GROUP BY store_id, category
)
SELECT
    i.store_id,
    i.category,
    i.stock_units,
    ROUND(d.avg_daily_units, 1) AS avg_daily_units,
    ROUND(i.stock_units / d.avg_daily_units, 1) AS days_of_cover
FROM inventory i
JOIN demand d USING (store_id, category)
WHERE d.avg_daily_units > 0 AND i.stock_units / d.avg_daily_units < 7
ORDER BY days_of_cover;
