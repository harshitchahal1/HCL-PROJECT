-- ============================================================================
-- Project No. 19: Food Delivery Analysis
-- File: sql/05_verification_queries.sql
-- Purpose: Data Quality & 5-Restaurant Hand-Check Reconciliation Queries
-- ============================================================================

-- 1. Table Row Count Reconciliation
SELECT 'dim_restaurants'   AS table_name, COUNT(*) AS row_count FROM dim_restaurants
UNION ALL
SELECT 'dim_customers',                   COUNT(*) FROM dim_customers
UNION ALL
SELECT 'dim_riders',                      COUNT(*) FROM dim_riders
UNION ALL
SELECT 'dim_date',                        COUNT(*) FROM dim_date
UNION ALL
SELECT 'dim_delay_causes',                COUNT(*) FROM dim_delay_causes
UNION ALL
SELECT 'fact_food_orders',                COUNT(*) FROM fact_food_orders;

-- 2. Verify Zero Duplicate order_ids in Fact Table (Expected: 0 rows)
SELECT order_id, COUNT(*) AS dup_count
FROM fact_food_orders
GROUP BY order_id
HAVING COUNT(*) > 1;

-- 3. Verify Zero Invalid Delivery Times (<= 0 or > 360) for Delivered Orders (Expected: 0)
SELECT COUNT(*) AS invalid_delivery_time_rows
FROM fact_food_orders
WHERE order_status = 'Delivered'
  AND (actual_delivery_min IS NULL OR actual_delivery_min <= 0 OR actual_delivery_min > 360);

-- 4. Verify Missing Rating Flag Consistency (Expected: 0 mismatches)
SELECT COUNT(*) AS rating_flag_mismatches
FROM fact_food_orders
WHERE (customer_rating IS NULL AND rating_missing_flag <> 'Y')
   OR (customer_rating IS NOT NULL AND rating_missing_flag <> 'N');

-- 5. Hand-Check Verification for 5 Sample Restaurants (REST01 - REST05)
SELECT
    f.restaurant_id,
    r.restaurant_name,
    COUNT(*)                                                                  AS delivered_orders,
    SUM(f.actual_delivery_min)                                                AS sum_delivery_min,
    ROUND(SUM(f.actual_delivery_min) / COUNT(*), 2)                           AS manual_avg_delivery_min,
    COUNT(f.customer_rating)                                                  AS rated_orders,
    ROUND(SUM(f.customer_rating), 1)                                          AS sum_ratings,
    ROUND(SUM(f.customer_rating) / COUNT(f.customer_rating), 2)               AS manual_avg_rating,
    SUM(CASE WHEN f.is_delayed = 'N' THEN 1 ELSE 0 END)                       AS on_time_orders,
    ROUND(SUM(CASE WHEN f.is_delayed = 'N' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS manual_otd_pct
FROM fact_food_orders f
JOIN dim_restaurants r ON r.restaurant_id = f.restaurant_id
WHERE f.order_status = 'Delivered'
  AND f.restaurant_id IN ('REST01', 'REST02', 'REST03', 'REST04', 'REST05')
GROUP BY f.restaurant_id, r.restaurant_name
ORDER BY f.restaurant_id;
