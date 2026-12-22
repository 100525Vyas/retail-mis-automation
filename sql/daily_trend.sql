SELECT date, ROUND(SUM(revenue), 0) AS revenue, SUM(units) AS units
FROM sales
WHERE date > (SELECT DATE(MAX(date), '-30 day') FROM sales)
GROUP BY date
ORDER BY date;
