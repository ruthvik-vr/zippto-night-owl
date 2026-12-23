-- Q4: Average order value by day and night
-- AOV uses gross GMV divided by order count.

SELECT
    hour_band,
    COUNT(*) AS total_orders,
    ROUND(SUM(gmv), 2) AS gross_gmv,
    ROUND(SUM(gmv) / COUNT(*), 2) AS aov
FROM post_launch
GROUP BY hour_band
ORDER BY
    CASE WHEN hour_band = 'Day' THEN 1 ELSE 2 END;
