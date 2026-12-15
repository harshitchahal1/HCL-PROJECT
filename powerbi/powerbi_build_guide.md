# Power BI Desktop Build Guide — Food Delivery Analysis (Project No. 19)

Follow these steps in **Power BI Desktop** (Windows) to build the `.pbix` report backed by the cleaned Star Schema (`data/cleaned/*.csv`) or Oracle Database views (`sql/04_analytical_views.sql`).

## 1. Data Model & Star Schema Relationships
Import the following tables from `data/cleaned/`:
- **Fact**: `fact_food_orders.csv`
- **Dimensions**: `dim_restaurants.csv`, `dim_customers.csv`, `dim_riders.csv`, `dim_date.csv`, `dim_delay_causes.csv`

Configure **1-to-Many (`1:*`) Single-Direction** relationships:
- `dim_restaurants[restaurant_id]` -> `fact_food_orders[restaurant_id]`
- `dim_customers[customer_id]` -> `fact_food_orders[customer_id]`
- `dim_riders[rider_id]` -> `fact_food_orders[rider_id]`
- `dim_date[date_key]` -> `fact_food_orders[date_key]`
- `dim_delay_causes[delay_cause_id]` -> `fact_food_orders[delay_cause_id]`

Mark `dim_date` as the Date Table (`full_date`).

## 2. Theme & Measures
1. **View -> Themes -> Browse for themes** -> select `powerbi/powerbi_theme.json`.
2. Create a `_Measures` table and paste all DAX measures from `powerbi/dax_measures.dax`.

## 3. Report Pages, Slicers & Drill-Down
### Shared Slicer Panel (All Pages)
- `dim_restaurants[city]` (Bengaluru, Delhi NCR, Hyderabad, Mumbai)
- `dim_restaurants[cuisine_type]`
- `dim_restaurants[price_tier]`
- `fact_food_orders[time_slot]` (Breakfast, Lunch, Evening Snacks, Dinner, Late Night)
- `fact_food_orders[weather_condition]`

### Page 1: Executive Overview & Top 10 Restaurant Ranking
- **6 KPI Cards**: `Delivered Orders`, `Avg Delivery Time (Min)`, `Avg Customer Rating`, `On-Time Delivery %`, `Delay Rate %`, `Total Revenue (INR)`
- **Clustered Bar Chart**: Top 10 Restaurants by `[Restaurant Composite Score]` (filter `[Restaurant Composite Rank] <= 10`)
- **Scatter Plot**: `Avg Delivery Time (Min)` (X-axis) vs `Avg Customer Rating` (Y-axis), Bubble Size = `Delivered Orders`, Legend = `dim_restaurants[city]`
- **Matrix Table**: All 20 restaurants with `Composite Rank`, `Rating Rank`, `Avg Rating`, `Avg Delivery Time`, `OTD %`, `Delivered Orders`, and right-click **Drill-through** to Page 3.

### Page 2: Delay Causes & SLA Bottlenecks
- **Horizontal Bar Chart**: `Delayed Orders` & `Delay Cause Share %` by `dim_delay_causes[delay_cause_name]`
- **Line & Clustered Column Chart**: `Avg Delivery Time (Min)` & `On-Time Delivery %` by `fact_food_orders[time_slot]`
- **Matrix Heatmap**: `Delay Rate %` by `weather_condition` (rows) x `traffic_density` (columns)
- **Audit Table**: Extreme Delays (`is_extreme_delay = "Y"`, `>= 90` min) showing `order_id`, `restaurant_name`, `actual_delivery_min`, `delay_cause`, `customer_rating`.

### Page 3: Restaurant Drill-Through & Data Quality Audit
- **Drill-Through Filter**: `dim_restaurants[restaurant_name]`
- **KPIs**: `Median Delivery Time (Min)`, `Rating Coverage %`, `Missing Rating Orders`, `Extreme Delay Orders (>= 90m)`
- **Daily Trend Line**: `Avg Delivery Time (Min)` by `dim_date[full_date]`
- **Order-Level Detail Table**: `order_id`, `order_timestamp`, `time_slot`, `distance_km`, `promised_time_min`, `actual_delivery_min`, `delay_cause`, `customer_rating`.
