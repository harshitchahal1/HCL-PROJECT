OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/cleaned/dim_delay_causes.csv'
INTO TABLE dim_delay_causes
TRUNCATE
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    delay_cause_id,
    delay_cause_name,
    cause_category,
    description
)
