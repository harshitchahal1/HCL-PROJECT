-- ============================================================================
-- Project No. 19: Food Delivery Analysis
-- File: sql/03_ratings_and_delivery_queries.sql
-- Purpose: Core Oracle SQL Queries for Ratings, Delivery Times, Rankings & Delays
-- ============================================================================

-- Query 1: Average Delivery Time & Rating per Restaurant (NULL ratings excluded)
SELECT
    r.restaurant_id,
    r.restaurant_name,
    r.city,
    r.cuisine_type,
    COUNT(*)                                                                  AS total_orders,
    SUM(CASE WHEN f.order_status = 'Delivered' THEN 1 ELSE 0 END)             AS delivered_orders,
    SUM(CASE WHEN f.order_status = 'Cancelled' THEN 1 ELSE 0 END)             AS cancelled_orders,
    COUNT(f.customer_rating)                                                  AS rated_orders,
    ROUND(AVG(CASE WHEN f.order_status = 'Delivered' THEN f.actual_delivery_min END), 2) AS avg_delivery_min,
    ROUND(MEDIAN(CASE WHEN f.order_status = 'Delivered' THEN f.actual_delivery_min END), 2) AS median_delivery_min,
    ROUND(AVG(f.customer_rating), 2)                                          AS avg_rating,
    ROUND(
        SUM(CASE WHEN f.order_status = 'Delivered' AND f.is_delayed = 'N' THEN 1 ELSE 0 END)
        * 100.0 / NULLIF(SUM(CASE WHEN f.order_status = 'Delivered' THEN 1 ELSE 0 END), 0),
        2
    ) AS otd_pct
FROM fact_food_orders f
JOIN dim_restaurants r ON r.restaurant_id = f.restaurant_id
GROUP BY r.restaurant_id, r.restaurant_name, r.city, r.cuisine_type
ORDER BY avg_rating DESC, avg_delivery_min ASC;


-- Query 2: Top 10 Restaurants using Bayesian Rating + Composite Score + DENSE_RANK()
WITH global_stats AS (
    SELECT AVG(customer_rating) AS global_avg_rating
    FROM fact_food_orders
    WHERE order_status = 'Delivered' AND customer_rating IS NOT NULL
),
rest_agg AS (
    SELECT
        r.restaurant_id,
        r.restaurant_name,
        r.city,
        r.cuisine_type,
        r.price_tier,
        COUNT(*)                                                  AS delivered_orders,
        COUNT(f.customer_rating)                                  AS rated_orders,
        ROUND(AVG(f.customer_rating), 2)                          AS avg_rating,
        ROUND(AVG(f.actual_delivery_min), 2)                      AS avg_delivery_min,
        ROUND(SUM(CASE WHEN f.is_delayed = 'N' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS otd_pct,
        ROUND(SUM(f.order_amount_inr), 2)                         AS total_revenue_inr
    FROM fact_food_orders f
    JOIN dim_restaurants r ON r.restaurant_id = f.restaurant_id
    WHERE f.order_status = 'Delivered'
    GROUP BY r.restaurant_id, r.restaurant_name, r.city, r.cuisine_type, r.price_tier
    HAVING COUNT(*) >= 20
),
scored AS (
    SELECT
        a.*,
        ROUND(
            (a.rated_orders / (a.rated_orders + 15.0)) * a.avg_rating
            + (15.0 / (a.rated_orders + 15.0)) * g.global_avg_rating,
            3
        ) AS bayesian_rating
    FROM rest_agg a
    CROSS JOIN global_stats g
),
ranked AS (
    SELECT
        s.*,
        ROUND(
            0.55 * (s.bayesian_rating / 5.0 * 100.0)
            + 0.30 * s.otd_pct
            + 0.15 * GREATEST(0, 100.0 - s.avg_delivery_min),
            2
        ) AS composite_score
    FROM scored s
)
SELECT
    DENSE_RANK() OVER (ORDER BY composite_score DESC) AS composite_rank,
    DENSE_RANK() OVER (ORDER BY avg_rating DESC)      AS rating_rank,
    restaurant_id,
    restaurant_name,
    city,
    cuisine_type,
    delivered_orders,
    avg_rating,
    bayesian_rating,
    avg_delivery_min,
    otd_pct,
    composite_score,
    total_revenue_inr
FROM ranked
ORDER BY composite_rank, restaurant_id
FETCH FIRST 10 ROWS ONLY;


-- Query 3: Delay Causes Summary across Delayed Orders
SELECT
    dc.delay_cause_name                                          AS delay_cause,
    dc.cause_category,
    COUNT(*)                                                     AS delayed_orders,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)           AS share_of_delays_pct,
    ROUND(AVG(f.delay_minutes), 2)                               AS avg_delay_minutes,
    MAX(f.delay_minutes)                                         AS max_delay_minutes,
    ROUND(AVG(f.actual_delivery_min), 2)                         AS avg_delivery_min,
    SUM(CASE WHEN f.is_extreme_delay = 'Y' THEN 1 ELSE 0 END)    AS extreme_delays,
    ROUND(AVG(f.customer_rating), 2)                             AS avg_rating
FROM fact_food_orders f
JOIN dim_delay_causes dc ON dc.delay_cause_id = f.delay_cause_id
WHERE f.order_status = 'Delivered'
  AND f.is_delayed = 'Y'
GROUP BY dc.delay_cause_name, dc.cause_category
ORDER BY delayed_orders DESC;


-- Query 4: City and Peak Time-Slot Delivery SLA Breakdown
SELECT
    f.city,
    f.time_slot,
    COUNT(*)                                                                  AS delivered_orders,
    ROUND(AVG(f.actual_delivery_min), 2)                                      AS avg_delivery_min,
    ROUND(SUM(CASE WHEN f.is_delayed = 'N' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS otd_pct,
    ROUND(AVG(f.customer_rating), 2)                                          AS avg_rating
FROM fact_food_orders f
WHERE f.order_status = 'Delivered'
GROUP BY f.city, f.time_slot
ORDER BY f.city, avg_delivery_min DESC;


-- Query 5: Weather & Traffic Impact on Delivery Delays
SELECT
    f.weather_condition,
    f.traffic_density,
    COUNT(*)                                                                  AS delivered_orders,
    ROUND(AVG(f.actual_delivery_min), 2)                                      AS avg_delivery_min,
    ROUND(SUM(CASE WHEN f.is_delayed = 'Y' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS delay_rate_pct,
    ROUND(AVG(f.customer_rating), 2)                                          AS avg_rating
FROM fact_food_orders f
WHERE f.order_status = 'Delivered'
GROUP BY f.weather_condition, f.traffic_density
ORDER BY delay_rate_pct DESC;


-- Query 6: Extreme Delays Audit (>= 90 Minutes)
SELECT
    f.order_id,
    r.restaurant_name,
    f.city,
    f.order_timestamp,
    f.promised_time_min,
    f.actual_delivery_min,
    f.delay_minutes,
    f.delay_cause,
    f.weather_condition,
    f.customer_rating
FROM fact_food_orders f
JOIN dim_restaurants r ON r.restaurant_id = f.restaurant_id
WHERE f.is_extreme_delay = 'Y'
ORDER BY f.actual_delivery_min DESC;
