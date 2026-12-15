OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/cleaned/dim_riders.csv'
INTO TABLE dim_riders
TRUNCATE
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    rider_id,
    rider_name,
    vehicle_type,
    experience_band,
    city,
    avg_speed_kmph
)
