-- Q5: On-time delivery percentage by hour band

SELECT
    hour_band,
    COUNT(*) AS total_orders,
    SUM(
        CASE
            WHEN delivered_minutes <= promised_minutes
            THEN 1 ELSE 0
        END
    ) AS on_time_orders,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN delivered_minutes <= promised_minutes
                THEN 1 ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS on_time_percentage
FROM post_launch
GROUP BY hour_band
ORDER BY
    CASE WHEN hour_band = 'Day' THEN 1 ELSE 2 END;
