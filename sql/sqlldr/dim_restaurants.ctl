OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/cleaned/dim_restaurants.csv'
INTO TABLE dim_restaurants
TRUNCATE
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    restaurant_id,
    restaurant_name,
    city,
    zone,
    cuisine_type,
    price_tier,
    prep_sla_minutes,
    is_cloud_kitchen,
    partner_since DATE "YYYY-MM-DD"
)
