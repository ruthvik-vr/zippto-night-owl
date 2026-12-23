-- Q8: Percentage of night customers placing at least two night orders.

WITH customer_night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM post_launch
    WHERE hour_band = 'Night'
    GROUP BY customer_id
)

SELECT
    COUNT(*) AS unique_night_customers,
    SUM(
        CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END
    ) AS repeat_night_customers,
    ROUND(
        100.0 * SUM(
            CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END
        ) / COUNT(*),
        2
    ) AS night_repeat_rate_percentage
FROM customer_night_orders;
