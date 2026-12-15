OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/cleaned/fact_food_orders.csv'
INTO TABLE fact_food_orders
TRUNCATE
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    order_id,
    restaurant_id,
    customer_id,
    rider_id,
    date_key,
    delay_cause_id,
    order_timestamp TIMESTAMP "YYYY-MM-DD HH24:MI:SS",
    order_date      DATE "YYYY-MM-DD",
    order_hour,
    time_slot,
    city,
    distance_km,
    order_amount_inr,
    discount_inr,
    delivery_fee_inr,
    promised_time_min,
    actual_delivery_min,
    delivery_variance_min,
    delay_minutes,
    is_delayed,
    is_extreme_delay,
    delay_cause,
    weather_condition,
    traffic_density,
    order_status,
    customer_rating,
    rating_missing_flag,
    food_rating,
    delivery_rating
)
