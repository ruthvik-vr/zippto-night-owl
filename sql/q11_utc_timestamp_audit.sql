-- Q11: Original raw rows containing UTC timestamps.
-- Z denotes UTC. Naive timestamps are treated as IST
-- according to the dataset source-system convention.

SELECT
    COUNT(*) AS raw_total_rows,

    SUM(
        CASE WHEN created_at LIKE '%Z'
        THEN 1 ELSE 0 END
    ) AS raw_utc_timestamp_rows,

    SUM(
        CASE WHEN created_at NOT LIKE '%Z'
        THEN 1 ELSE 0 END
    ) AS raw_ist_timestamp_rows

FROM orders_raw;
