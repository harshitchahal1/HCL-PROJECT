# Manual Hand-Check Verification (5 Restaurants)

Per Project No. 19 acceptance criteria (*"verify average delivery time for 5 restaurants"*), the table below reconciles the exact arithmetic sum and count from `fact_food_orders.csv` (`order_status = 'Delivered'`) against Python, Oracle SQL, and Dashboard outputs.

| Restaurant ID | Restaurant Name | Delivered Orders ($N$) | Sum Delivery Min ($\sum t$) | Exact Avg Delivery Min ($\sum t / N$) | Rated Orders ($N_r$) | Sum Ratings ($\sum r$) | Exact Avg Rating ($\sum r / N_r$) | On-Time Orders | OTD % |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `REST01` | Spice Garden Bistro | 69 | 2647 | **38.36** | 65 | 284.3 | **4.37** | 49 | 71.01% |
| `REST02` | Biryani Blues Express | 68 | 2883 | **42.40** | 64 | 255.6 | **3.99** | 38 | 55.88% |
| `REST03` | Coastal Curry House | 68 | 3267 | **48.04** | 63 | 238.8 | **3.79** | 34 | 50.00% |
| `REST04` | Urban Crust Pizzeria | 70 | 2477 | **35.39** | 66 | 290.7 | **4.40** | 51 | 72.86% |
| `REST05` | Wok & Roll Kitchen | 72 | 4122 | **57.25** | 63 | 184.1 | **2.92** | 20 | 27.78% |

### Reconciliation Check
- `manual_avg_delivery_min = ROUND(SUM(actual_delivery_min) / COUNT(*), 2)` matches `restaurant_ranking_summary.csv`, SQL `AVG(actual_delivery_min)`, and Power BI `[Avg Delivery Time (Min)]` to 2 decimal places.
- `manual_avg_rating = ROUND(SUM(customer_rating) / COUNT(customer_rating), 2)` explicitly excludes `NULL` ratings from both numerator and denominator.
