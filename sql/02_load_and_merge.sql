-- ============================================================================
-- Project No. 19: Food Delivery Analysis
-- File: sql/02_load_and_merge.sql
-- Purpose: Deduplicate staging records, validate bounds, and MERGE into Fact
-- ============================================================================

-- Step 1: Log any corrupt delivery times or out-of-range ratings from staging
INSERT INTO dq_audit_log (order_id, issue_type, severity, details)
SELECT
    UPPER(TRIM(order_id)),
    'CORRUPT_DELIVERY_TIME',
    'High',
    'Rejected actual_delivery_min=' || TO_CHAR(actual_delivery_min)
FROM stg_food_orders
WHERE UPPER(TRIM(order_status)) = 'DELIVERED'
  AND (actual_delivery_min IS NULL OR actual_delivery_min <= 0 OR actual_delivery_min > 360);

-- Step 2: Deduplicate staging by normalized order_id & MERGE valid rows into fact_food_orders
MERGE INTO fact_food_orders tgt
USING (
    WITH ranked_stg AS (
        SELECT
            UPPER(TRIM(s.order_id))      AS order_id,
            UPPER(TRIM(s.restaurant_id)) AS restaurant_id,
            UPPER(TRIM(s.customer_id))   AS customer_id,
            UPPER(TRIM(s.rider_id))      AS rider_id,
            TO_TIMESTAMP(TRIM(s.order_timestamp), 'YYYY-MM-DD HH24:MI:SS') AS order_ts,
            INITCAP(TRIM(s.city))        AS city,
            s.distance_km,
            s.order_amount_inr,
            NVL(s.discount_inr, 0)       AS discount_inr,
            NVL(s.delivery_fee_inr, 0)   AS delivery_fee_inr,
            s.promised_time_min,
            s.actual_delivery_min,
            TRIM(s.delay_cause)          AS delay_cause,
            INITCAP(TRIM(s.weather_condition)) AS weather_condition,
            INITCAP(TRIM(s.traffic_density))   AS traffic_density,
            INITCAP(TRIM(s.order_status))      AS order_status,
            CASE
                WHEN UPPER(TRIM(NVL(s.customer_rating, ''))) IN ('', 'NA', 'N/A', 'NULL', '-') THEN NULL
                WHEN TO_NUMBER(s.customer_rating) BETWEEN 1.0 AND 5.0 THEN ROUND(TO_NUMBER(s.customer_rating), 1)
                ELSE NULL
            END AS clean_rating,
            CASE
                WHEN UPPER(TRIM(NVL(s.food_rating, ''))) IN ('', 'NA', 'N/A', 'NULL', '-') THEN NULL
                WHEN TO_NUMBER(s.food_rating) BETWEEN 1.0 AND 5.0 THEN ROUND(TO_NUMBER(s.food_rating), 1)
                ELSE NULL
            END AS clean_food_rating,
            CASE
                WHEN UPPER(TRIM(NVL(s.delivery_rating, ''))) IN ('', 'NA', 'N/A', 'NULL', '-') THEN NULL
                WHEN TO_NUMBER(s.delivery_rating) BETWEEN 1.0 AND 5.0 THEN ROUND(TO_NUMBER(s.delivery_rating), 1)
                ELSE NULL
            END AS clean_delivery_rating,
            ROW_NUMBER() OVER (
                PARTITION BY UPPER(TRIM(s.order_id))
                ORDER BY s.order_timestamp DESC
            ) AS rn
        FROM stg_food_orders s
        WHERE EXISTS (SELECT 1 FROM dim_restaurants r WHERE r.restaurant_id = UPPER(TRIM(s.restaurant_id)))
          AND EXISTS (SELECT 1 FROM dim_customers c   WHERE c.customer_id   = UPPER(TRIM(s.customer_id)))
          AND EXISTS (SELECT 1 FROM dim_riders d      WHERE d.rider_id      = UPPER(TRIM(s.rider_id)))
          AND (
              INITCAP(TRIM(s.order_status)) = 'Cancelled'
              OR (s.actual_delivery_min BETWEEN 1 AND 360)
          )
    )
    SELECT
        r.*,
        TO_NUMBER(TO_CHAR(r.order_ts, 'YYYYMMDD')) AS date_key,
        TRUNC(r.order_ts)                          AS order_date,
        EXTRACT(HOUR FROM r.order_ts)              AS order_hour,
        CASE
            WHEN EXTRACT(HOUR FROM r.order_ts) BETWEEN 6 AND 11  THEN 'Breakfast'
            WHEN EXTRACT(HOUR FROM r.order_ts) BETWEEN 12 AND 15 THEN 'Lunch'
            WHEN EXTRACT(HOUR FROM r.order_ts) BETWEEN 16 AND 18 THEN 'Evening Snacks'
            WHEN EXTRACT(HOUR FROM r.order_ts) BETWEEN 19 AND 22 THEN 'Dinner'
            ELSE 'Late Night'
        END AS time_slot,
        CASE
            WHEN r.order_status = 'Cancelled' THEN 'N'
            WHEN r.actual_delivery_min > r.promised_time_min THEN 'Y'
            ELSE 'N'
        END AS is_delayed,
        CASE
            WHEN r.order_status = 'Cancelled' THEN 'N'
            WHEN r.actual_delivery_min >= 90 THEN 'Y'
            ELSE 'N'
        END AS is_extreme_delay,
        dc.delay_cause_id
    FROM ranked_stg r
    JOIN dim_delay_causes dc
      ON LOWER(dc.delay_cause_name) = LOWER(
          CASE
              WHEN r.order_status = 'Cancelled' THEN 'Order Cancelled'
              WHEN r.actual_delivery_min <= r.promised_time_min THEN 'On Time'
              WHEN LOWER(r.delay_cause) = 'traffic jam' THEN 'Traffic Congestion'
              WHEN LOWER(r.delay_cause) = 'kitchen delay' THEN 'Kitchen Prep Delay'
              ELSE r.delay_cause
          END
      )
    WHERE r.rn = 1
) src
ON (tgt.order_id = src.order_id)
WHEN MATCHED THEN
    UPDATE SET
        tgt.actual_delivery_min   = src.actual_delivery_min,
        tgt.delivery_variance_min = CASE WHEN src.order_status = 'Delivered' THEN src.actual_delivery_min - src.promised_time_min END,
        tgt.delay_minutes         = CASE WHEN src.order_status = 'Delivered' THEN GREATEST(0, src.actual_delivery_min - src.promised_time_min) END,
        tgt.is_delayed            = src.is_delayed,
        tgt.is_extreme_delay      = src.is_extreme_delay,
        tgt.customer_rating       = src.clean_rating,
        tgt.rating_missing_flag   = CASE WHEN src.clean_rating IS NULL THEN 'Y' ELSE 'N' END
WHEN NOT MATCHED THEN
    INSERT (
        order_id, restaurant_id, customer_id, rider_id, date_key, delay_cause_id,
        order_timestamp, order_date, order_hour, time_slot, city, distance_km,
        order_amount_inr, discount_inr, delivery_fee_inr, promised_time_min,
        actual_delivery_min, delivery_variance_min, delay_minutes, is_delayed,
        is_extreme_delay, delay_cause, weather_condition, traffic_density,
        order_status, customer_rating, rating_missing_flag, food_rating, delivery_rating
    )
    VALUES (
        src.order_id, src.restaurant_id, src.customer_id, src.rider_id, src.date_key, src.delay_cause_id,
        src.order_ts, src.order_date, src.order_hour, src.time_slot, src.city, src.distance_km,
        src.order_amount_inr, src.discount_inr, src.delivery_fee_inr, src.promised_time_min,
        src.actual_delivery_min,
        CASE WHEN src.order_status = 'Delivered' THEN src.actual_delivery_min - src.promised_time_min END,
        CASE WHEN src.order_status = 'Delivered' THEN GREATEST(0, src.actual_delivery_min - src.promised_time_min) END,
        src.is_delayed, src.is_extreme_delay, src.delay_cause, src.weather_condition, src.traffic_density,
        src.order_status, src.clean_rating,
        CASE WHEN src.clean_rating IS NULL THEN 'Y' ELSE 'N' END,
        src.clean_food_rating, src.clean_delivery_rating
    );

COMMIT;
