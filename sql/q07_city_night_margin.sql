-- Q7: City with the lowest night contribution per order.

WITH city_contribution AS (
    SELECT
        city,
        COUNT(*) AS total_orders,
        SUM(contribution_before_store_cost)
            AS contribution_before_store_cost
    FROM cm_orders
    WHERE hour_band = 'Night'
    GROUP BY city
),

city_fixed_cost AS (
    SELECT
        city,
        SUM(night_store_cost) AS fixed_cost
    FROM store_nights
    GROUP BY city
)

SELECT
    c.city,
    c.total_orders,
    ROUND(c.contribution_before_store_cost, 2)
        AS contribution_before_store_cost,
    ROUND(f.fixed_cost, 2) AS night_store_fixed_cost,
    ROUND(
        c.contribution_before_store_cost - f.fixed_cost, 2
    ) AS total_contribution,
    ROUND(
        (c.contribution_before_store_cost - f.fixed_cost)
        / c.total_orders, 2
    ) AS contribution_per_night_order

FROM city_contribution c
JOIN city_fixed_cost f
    ON c.city = f.city
ORDER BY contribution_per_night_order ASC;
