OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/cleaned/dim_date.csv'
INTO TABLE dim_date
TRUNCATE
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    date_key,
    full_date DATE "YYYY-MM-DD",
    day_of_week,
    is_weekend,
    month_num,
    month_name,
    quarter
)
