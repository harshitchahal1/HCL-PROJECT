# Star Schema & ER Diagram — Food Delivery Analysis (Project No. 19)

The warehouse follows a classic **Star Schema** centered on `fact_food_orders` surrounded by five conformed dimension tables (`dim_restaurants`, `dim_customers`, `dim_riders`, `dim_date`, `dim_delay_causes`), plus `dq_audit_log` for data-quality traceability.

```mermaid
erDiagram
    DIM_RESTAURANTS ||--o{ FACT_FOOD_ORDERS : "restaurant_id"
    DIM_CUSTOMERS   ||--o{ FACT_FOOD_ORDERS : "customer_id"
    DIM_RIDERS      ||--o{ FACT_FOOD_ORDERS : "rider_id"
    DIM_DATE        ||--o{ FACT_FOOD_ORDERS : "date_key"
    DIM_DELAY_CAUSES ||--o{ FACT_FOOD_ORDERS : "delay_cause_id"

    DIM_RESTAURANTS {
        varchar2 restaurant_id PK
        varchar2 restaurant_name
        varchar2 city
        varchar2 zone
        varchar2 cuisine_type
        varchar2 price_tier
        number   prep_sla_minutes
        char     is_cloud_kitchen
        date     partner_since
    }

    DIM_CUSTOMERS {
        varchar2 customer_id PK
        varchar2 customer_segment
        varchar2 city
        date     signup_date
    }

    DIM_RIDERS {
        varchar2 rider_id PK
        varchar2 rider_name
        varchar2 vehicle_type
        varchar2 experience_band
        varchar2 city
        number   avg_speed_kmph
    }

    DIM_DATE {
        number   date_key PK
        date     full_date
        varchar2 day_of_week
        char     is_weekend
        number   month_num
        varchar2 month_name
        varchar2 quarter
    }

    DIM_DELAY_CAUSES {
        varchar2 delay_cause_id PK
        varchar2 delay_cause_name
        varchar2 cause_category
        varchar2 description
    }

    FACT_FOOD_ORDERS {
        varchar2 order_id PK
        varchar2 restaurant_id FK
        varchar2 customer_id FK
        varchar2 rider_id FK
        number   date_key FK
        varchar2 delay_cause_id FK
        timestamp order_timestamp
        number   order_hour
        varchar2 time_slot
        varchar2 city
        number   distance_km
        number   order_amount_inr
        number   promised_time_min
        number   actual_delivery_min
        number   delay_minutes
        char     is_delayed
        char     is_extreme_delay
        varchar2 order_status
        number   customer_rating
        char     rating_missing_flag
    }
```
