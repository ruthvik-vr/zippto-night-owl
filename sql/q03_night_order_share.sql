-- Q3: Night order share since launch
-- Night = 00:00 to before 04:00 IST.

SELECT
    COUNT(*) AS total_orders,
    SUM(CASE WHEN hour_band = 'Night' THEN 1 ELSE 0 END)
        AS night_orders,
    SUM(CASE WHEN hour_band = 'Day' THEN 1 ELSE 0 END)
        AS day_orders,
    ROUND(
        100.0 * SUM(
            CASE WHEN hour_band = 'Night' THEN 1 ELSE 0 END
        ) / COUNT(*),
        2
    ) AS night_order_share_pct
FROM post_launch;
