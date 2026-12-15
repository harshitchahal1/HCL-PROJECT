-- ============================================================================
-- Project No. 19: Food Delivery Analysis
-- File: sql/01_ddl_star_schema.sql
-- Purpose: Oracle SQL Star Schema DDL (Dimensions, Fact Table, Audit Log, Indexes)
-- ============================================================================

-- Drop existing objects cleanly (Oracle 12c+ / 19c+ safe block)
BEGIN
    FOR t IN (
        SELECT table_name FROM user_tables
        WHERE table_name IN (
            'FACT_FOOD_ORDERS', 'DIM_RESTAURANTS', 'DIM_CUSTOMERS',
            'DIM_RIDERS', 'DIM_DATE', 'DIM_DELAY_CAUSES', 'DQ_AUDIT_LOG',
            'STG_FOOD_ORDERS'
        )
    ) LOOP
        EXECUTE IMMEDIATE 'DROP TABLE ' || t.table_name || ' CASCADE CONSTRAINTS PURGE';
    END LOOP;
END;
/

-- 1. Dimension: Restaurants
CREATE TABLE dim_restaurants (
    restaurant_id     VARCHAR2(16)  CONSTRAINT pk_dim_restaurants PRIMARY KEY,
    restaurant_name   VARCHAR2(120) NOT NULL,
    city              VARCHAR2(50)  NOT NULL,
    zone              VARCHAR2(80)  NOT NULL,
    cuisine_type      VARCHAR2(50)  NOT NULL,
    price_tier        VARCHAR2(20)  CHECK (price_tier IN ('Budget', 'Mid-Range', 'Premium')),
    prep_sla_minutes  NUMBER(4)     NOT NULL CHECK (prep_sla_minutes > 0),
    is_cloud_kitchen  CHAR(1)       DEFAULT 'N' CHECK (is_cloud_kitchen IN ('Y', 'N')),
    partner_since     DATE          NOT NULL
);

-- 2. Dimension: Customers
CREATE TABLE dim_customers (
    customer_id       VARCHAR2(16)  CONSTRAINT pk_dim_customers PRIMARY KEY,
    customer_segment  VARCHAR2(30)  NOT NULL CHECK (customer_segment IN ('Regular', 'Gold', 'New', 'Corporate')),
    city              VARCHAR2(50)  NOT NULL,
    signup_date       DATE          NOT NULL
);

-- 3. Dimension: Riders
CREATE TABLE dim_riders (
    rider_id          VARCHAR2(16)  CONSTRAINT pk_dim_riders PRIMARY KEY,
    rider_name        VARCHAR2(80)  NOT NULL,
    vehicle_type      VARCHAR2(20)  NOT NULL CHECK (vehicle_type IN ('Bike', 'Scooter', 'EV')),
    experience_band   VARCHAR2(30)  NOT NULL,
    city              VARCHAR2(50)  NOT NULL,
    avg_speed_kmph    NUMBER(5, 1)  NOT NULL CHECK (avg_speed_kmph > 0)
);

-- 4. Dimension: Date
CREATE TABLE dim_date (
    date_key          NUMBER(8)     CONSTRAINT pk_dim_date PRIMARY KEY,
    full_date         DATE          NOT NULL UNIQUE,
    day_of_week       VARCHAR2(15)  NOT NULL,
    is_weekend        CHAR(1)       NOT NULL CHECK (is_weekend IN ('Y', 'N')),
    month_num         NUMBER(2)     NOT NULL CHECK (month_num BETWEEN 1 AND 12),
    month_name        VARCHAR2(20)  NOT NULL,
    quarter           VARCHAR2(10)  NOT NULL
);

-- 5. Dimension: Delay Causes
CREATE TABLE dim_delay_causes (
    delay_cause_id    VARCHAR2(10)  CONSTRAINT pk_dim_delay_causes PRIMARY KEY,
    delay_cause_name  VARCHAR2(60)  NOT NULL UNIQUE,
    cause_category    VARCHAR2(30)  NOT NULL CHECK (cause_category IN ('External', 'Operations', 'Fleet', 'None')),
    description       VARCHAR2(250)
);

-- 6. Fact Table: Food Delivery Orders
CREATE TABLE fact_food_orders (
    order_id               VARCHAR2(20)  CONSTRAINT pk_fact_food_orders PRIMARY KEY,
    restaurant_id          VARCHAR2(16)  NOT NULL CONSTRAINT fk_fact_restaurant REFERENCES dim_restaurants(restaurant_id),
    customer_id            VARCHAR2(16)  NOT NULL CONSTRAINT fk_fact_customer   REFERENCES dim_customers(customer_id),
    rider_id               VARCHAR2(16)  NOT NULL CONSTRAINT fk_fact_rider      REFERENCES dim_riders(rider_id),
    date_key               NUMBER(8)     NOT NULL CONSTRAINT fk_fact_date       REFERENCES dim_date(date_key),
    delay_cause_id         VARCHAR2(10)  NOT NULL CONSTRAINT fk_fact_delay      REFERENCES dim_delay_causes(delay_cause_id),
    order_timestamp        TIMESTAMP     NOT NULL,
    order_date             DATE          NOT NULL,
    order_hour             NUMBER(2)     NOT NULL CHECK (order_hour BETWEEN 0 AND 23),
    time_slot              VARCHAR2(20)  NOT NULL,
    city                   VARCHAR2(50)  NOT NULL,
    distance_km            NUMBER(6, 2)  NOT NULL CHECK (distance_km > 0),
    order_amount_inr       NUMBER(10, 2) NOT NULL CHECK (order_amount_inr >= 0),
    discount_inr           NUMBER(10, 2) DEFAULT 0 CHECK (discount_inr >= 0),
    delivery_fee_inr       NUMBER(8, 2)  DEFAULT 0 CHECK (delivery_fee_inr >= 0),
    promised_time_min      NUMBER(4)     NOT NULL CHECK (promised_time_min > 0),
    actual_delivery_min    NUMBER(4)     CHECK (actual_delivery_min IS NULL OR actual_delivery_min BETWEEN 1 AND 360),
    delivery_variance_min  NUMBER(5),
    delay_minutes          NUMBER(4)     CHECK (delay_minutes IS NULL OR delay_minutes >= 0),
    is_delayed             CHAR(1)       NOT NULL CHECK (is_delayed IN ('Y', 'N')),
    is_extreme_delay       CHAR(1)       NOT NULL CHECK (is_extreme_delay IN ('Y', 'N')),
    delay_cause            VARCHAR2(60)  NOT NULL,
    weather_condition      VARCHAR2(30)  NOT NULL,
    traffic_density        VARCHAR2(20)  NOT NULL,
    order_status           VARCHAR2(20)  NOT NULL CHECK (order_status IN ('Delivered', 'Cancelled')),
    customer_rating        NUMBER(3, 1)  CHECK (customer_rating IS NULL OR customer_rating BETWEEN 1.0 AND 5.0),
    rating_missing_flag    CHAR(1)       NOT NULL CHECK (rating_missing_flag IN ('Y', 'N')),
    food_rating            NUMBER(3, 1)  CHECK (food_rating IS NULL OR food_rating BETWEEN 1.0 AND 5.0),
    delivery_rating        NUMBER(3, 1)  CHECK (delivery_rating IS NULL OR delivery_rating BETWEEN 1.0 AND 5.0)
);

-- 7. Staging & Data Quality Audit Tables
CREATE TABLE stg_food_orders (
    order_id               VARCHAR2(40),
    restaurant_id          VARCHAR2(40),
    customer_id            VARCHAR2(40),
    rider_id               VARCHAR2(40),
    order_timestamp        VARCHAR2(40),
    city                   VARCHAR2(50),
    distance_km            NUMBER(6, 2),
    order_amount_inr       NUMBER(10, 2),
    discount_inr           NUMBER(10, 2),
    delivery_fee_inr       NUMBER(8, 2),
    promised_time_min      NUMBER(4),
    actual_delivery_min    NUMBER(6),
    delay_cause            VARCHAR2(60),
    weather_condition      VARCHAR2(30),
    traffic_density        VARCHAR2(20),
    order_status           VARCHAR2(20),
    customer_rating        VARCHAR2(20),
    food_rating            VARCHAR2(20),
    delivery_rating        VARCHAR2(20)
);

CREATE TABLE dq_audit_log (
    audit_id       NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_timestamp  TIMESTAMP DEFAULT SYSTIMESTAMP,
    order_id       VARCHAR2(40),
    issue_type     VARCHAR2(60) NOT NULL,
    severity       VARCHAR2(15) NOT NULL,
    details        VARCHAR2(250)
);

-- Performance Indexes on Fact Foreign Keys & Analytical Filters
CREATE INDEX idx_fact_restaurant ON fact_food_orders(restaurant_id, order_status);
CREATE INDEX idx_fact_date       ON fact_food_orders(date_key);
CREATE INDEX idx_fact_delay      ON fact_food_orders(delay_cause_id, is_delayed);
CREATE INDEX idx_fact_city_slot  ON fact_food_orders(city, time_slot);
