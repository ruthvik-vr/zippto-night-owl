-- Q12: Night orders per assigned user and free-delivery lift.
-- All assigned users are retained, including users with zero orders.

WITH night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_order_count
    FROM post_launch
    WHERE hour_band = 'Night'
    GROUP BY customer_id
),

group_summary AS (
    SELECT
        e.experiment_group,
        COUNT(*) AS assigned_users,
        SUM(COALESCE(n.night_order_count, 0))
            AS total_night_orders,
        AVG(COALESCE(n.night_order_count, 0))
            AS orders_per_assigned_user
    FROM experiment e
    LEFT JOIN night_orders n
        ON e.customer_id = n.customer_id
    GROUP BY e.experiment_group
),

rates AS (
    SELECT
        MAX(CASE WHEN experiment_group = 'control'
            THEN assigned_users END) AS control_users,

        MAX(CASE WHEN experiment_group = 'control'
            THEN total_night_orders END) AS control_orders,

        MAX(CASE WHEN experiment_group = 'control'
            THEN orders_per_assigned_user END) AS control_rate,

        MAX(CASE WHEN experiment_group = 'free_delivery'
            THEN assigned_users END) AS treatment_users,

        MAX(CASE WHEN experiment_group = 'free_delivery'
            THEN total_night_orders END) AS treatment_orders,

        MAX(CASE WHEN experiment_group = 'free_delivery'
            THEN orders_per_assigned_user END) AS treatment_rate

    FROM group_summary
)

SELECT
    control_users,
    control_orders,
    ROUND(control_rate, 5) AS control_orders_per_user,

    treatment_users,
    treatment_orders,
    ROUND(treatment_rate, 5) AS free_orders_per_user,

    ROUND(
        100.0 * (treatment_rate - control_rate)
        / NULLIF(control_rate, 0),
        2
    ) AS lift_percentage

FROM rates;
