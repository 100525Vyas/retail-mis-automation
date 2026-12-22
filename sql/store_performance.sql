-- Last 7 days compared with the 7 days before, per store
WITH latest AS (SELECT MAX(date) AS d FROM sales)
SELECT
    store_id,
    ROUND(SUM(CASE WHEN date > DATE(d, '-7 day') THEN revenue ELSE 0 END), 0) AS revenue_last_7d,
    ROUND(SUM(CASE WHEN date > DATE(d, '-14 day') AND date <= DATE(d, '-7 day')
                   THEN revenue ELSE 0 END), 0) AS revenue_prev_7d,
    SUM(CASE WHEN date > DATE(d, '-7 day') THEN units ELSE 0 END) AS units_last_7d
FROM sales CROSS JOIN latest
GROUP BY store_id
ORDER BY revenue_last_7d DESC;
