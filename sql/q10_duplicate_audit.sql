-- Q10: Duplicate rows removed during canonicalisation.
-- Compare the original raw table with exact-deduplicated
-- and final canonical tables.

WITH counts AS (
    SELECT
        (SELECT COUNT(*) FROM orders_raw) AS raw_rows,

        (SELECT COUNT(*)
         FROM (SELECT DISTINCT * FROM orders_raw) d)
            AS after_exact_deduplication,

        (SELECT COUNT(*) FROM clean_orders)
            AS final_clean_rows
)

SELECT
    raw_rows,
    after_exact_deduplication,
    final_clean_rows,

    raw_rows - after_exact_deduplication
        AS exact_duplicate_rows_removed,

    after_exact_deduplication - final_clean_rows
        AS additional_order_id_duplicates_removed,

    raw_rows - final_clean_rows
        AS total_duplicate_rows_removed

FROM counts;
