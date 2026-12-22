SELECT
    category,
    ROUND(SUM(revenue), 0) AS revenue_30d,
    SUM(units) AS units_30d
FROM sales
WHERE date > (SELECT DATE(MAX(date), '-30 day') FROM sales)
GROUP BY category
ORDER BY revenue_30d DESC;
