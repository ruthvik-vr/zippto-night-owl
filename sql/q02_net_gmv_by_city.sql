-- Q2: Net GMV by city since launch
-- Refunds are stored as negative GMV.

SELECT
    city,
    COUNT(*) AS delivered_orders,
    ROUND(SUM(gmv), 2) AS gross_gmv,
    ROUND(SUM(refund_gmv), 2) AS refunded_gmv,
    ROUND(SUM(net_gmv), 2) AS net_gmv
FROM post_launch
GROUP BY city
ORDER BY net_gmv DESC;
