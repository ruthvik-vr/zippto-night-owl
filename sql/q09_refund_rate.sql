-- Q9: Refunded GMV as a percentage of gross GMV.
-- Refund GMV is negative, so ABS is used.

SELECT
    hour_band,
    COUNT(*) AS total_orders,
    ROUND(SUM(gmv), 2) AS gross_gmv,
    ROUND(SUM(refund_gmv), 2) AS refund_gmv,
    ROUND(
        100.0 * ABS(SUM(refund_gmv))
        / NULLIF(SUM(gmv), 0),
        2
    ) AS refund_rate_percentage
FROM post_launch
GROUP BY hour_band
ORDER BY
    CASE WHEN hour_band = 'Day' THEN 1 ELSE 2 END;
