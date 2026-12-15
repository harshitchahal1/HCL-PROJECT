OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/cleaned/dim_customers.csv'
INTO TABLE dim_customers
TRUNCATE
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    customer_id,
    customer_segment,
    city,
    signup_date DATE "YYYY-MM-DD"
)
