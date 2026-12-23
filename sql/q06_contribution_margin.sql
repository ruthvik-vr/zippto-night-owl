-- Q6: Contribution margin by day and night.
-- Night fixed costs include every night-enabled store-night,
-- including store-nights with zero orders.

WITH night_fixed_cost AS (
    SELECT SUM(night_store_cost) AS total_fixed_cost
    FROM store_nights
),

band_contribution AS (
    SELECT
        hour_band,
        COUNT(*) AS total_orders,
        SUM(contribution_before_store_cost) AS contribution_before_cost
    FROM cm_orders
    GROUP BY hour_band
)

SELECT
    b.hour_band,
    b.total_orders,
    ROUND(b.contribution_before_cost, 2)
        AS contribution_before_store_cost,

    ROUND(
        CASE
            WHEN b.hour_band = 'Night'
            THEN f.total_fixed_cost
            ELSE 0
        END, 2
    ) AS night_store_fixed_cost,

    ROUND(
        b.contribution_before_cost -
        CASE
            WHEN b.hour_band = 'Night'
            THEN f.total_fixed_cost
            ELSE 0
        END, 2
    ) AS total_contribution,

    ROUND(
        (
            b.contribution_before_cost -
            CASE
                WHEN b.hour_band = 'Night'
                THEN f.total_fixed_cost
                ELSE 0
            END
        ) / b.total_orders,
        2
    ) AS contribution_per_order

FROM band_contribution b
CROSS JOIN night_fixed_cost f
ORDER BY
    CASE WHEN b.hour_band = 'Day' THEN 1 ELSE 2 END;
