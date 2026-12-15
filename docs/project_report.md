# Project Report: Food Delivery Analysis (Project No. 19)

**Domain:** Travel, Transport and Food  
**Tech Stack:** Python (`pandas`, `numpy`, `streamlit`), Oracle SQL (`DDL`, `MERGE`, `DENSE_RANK`, Views, SQL*Loader), Power BI (DAX & Star Schema)  
**GitHub Repository:** [https://github.com/harshitchahal1/HCL-PROJECT](https://github.com/harshitchahal1/HCL-PROJECT)

---

## 1. Executive Summary
This project delivers an end-to-end **Food Delivery Analytics** platform designed to measure delivery SLA adherence, compute unbiased restaurant ratings, rank the **Top 10 Restaurant Partners**, and diagnose root causes behind delivery delays across four major Indian metro cities (**Bengaluru**, **Delhi NCR**, **Hyderabad**, **Mumbai**).

Starting from **1,479 raw order records** with injected real-world anomalies (duplicate feeds, missing/invalid ratings, corrupt sensor durations, and extreme tail delays), the Python cleaning pipeline produces **1,456 clean fact rows** (**1,405 delivered**, **51 cancelled**) modeled into a normalized **Oracle Star Schema** and visualized in an interactive dashboard and Power BI kit.

- **Platform Average Delivery Time:** `42.26 min`
- **Platform On-Time Delivery (OTD) Rate:** `59.29%`
- **Platform Average Customer Rating:** `3.92 / 5.00`
- **Top-Ranked Restaurant:** **Sweet Crumb Bakery (`REST13`, Bengaluru)** — Composite Score `86.38`, Avg Rating `4.65`, Avg Delivery `29.87 min`, OTD `87.32%`
- **#1 Delay Driver:** **Traffic Congestion** (`180` delayed orders, `31.47%` share, `+28.83 min` avg delay)

**Source Code & Deliverables on GitHub:** [https://github.com/harshitchahal1/HCL-PROJECT](https://github.com/harshitchahal1/HCL-PROJECT)

---

## 2. Problem Statement & Objectives
Food delivery marketplaces frequently suffer from distorted restaurant leaderboards and flawed SLA reporting caused by:
1. **Duplicate order transmissions** inflating order counts and distorting city volumes.
2. **Missing or invalid ratings** (`""`, `"NA"`, `"N/A"`, `"null"`, `"-"`, `-1.5`, `6.8`) pulling restaurant averages down when mistakenly zero-imputed.
3. **Extreme and corrupt delivery times** (`-15`, `0`, `612`, `999` minutes vs legitimate `90–210` minute weather/traffic tail delays).

### Objectives
- Build an automated, reproducible **Python ETL & validation pipeline** (`scripts/clean_and_transform.py`) with full anomaly audit logging.
- Implement an **Oracle SQL Star Schema** (`sql/01_ddl_star_schema.sql` through `sql/05_verification_queries.sql`) supporting SQL*Loader ingestion, `MERGE` deduplication, `DENSE_RANK()` restaurant scoring, and analytical views.
- Verify **exact arithmetic accuracy** for 5 sample restaurants (`REST01`–`REST05`) across Python, SQL, and dashboards.
- Deliver an interactive **Power BI Desktop kit** (`powerbi/`) and standalone offline **HTML / Streamlit dashboards** (`dashboard/`).

---

## 3. Data Model & Star Schema Architecture
The warehouse uses a Star Schema centered on `fact_food_orders` linked to five conformed dimensions:
- `dim_restaurants` (20 restaurants across 4 cities, 6 cuisines, 3 price tiers)
- `dim_customers` (150 customers across Regular, Gold, New, Corporate segments)
- `dim_riders` (40 delivery partners across Bike, Scooter, EV vehicles)
- `dim_date` (90 calendar days, Q3–Q4 2026)
- `dim_delay_causes` (8 standardized delay/status classifications)
- `fact_food_orders` (1,456 validated orders) + `dq_audit_log`

Full Mermaid ER diagram is available in [`docs/star_schema_diagram.md`](star_schema_diagram.md).

---

## 4. Data Quality & Test Case Verification

| Reconciliation Metric | Count |
|---|---:|
| Raw rows ingested (`orders_raw.csv`) | 1,479 |
| Exact duplicate rows dropped | 15 |
| Conflicting duplicate `order_id` rows resolved | 2 |
| Orphan foreign keys quarantined (`REST99`, `CUST9999`) | 2 |
| Corrupt delivery times (`<= 0` or `> 360` min) quarantined | 4 |
| **Clean rows in `fact_food_orders.csv`** | **1,456** |
| Missing ratings standardized to `NULL` | 89 |
| Out-of-range ratings (`-1.5`, `6.8`, `9.0`, `0.0`) nullified | 4 |
| Legitimate extreme delays (`90–360` min) flagged & retained | 8 |
| Dirty city strings standardized (`Bangalore` -> `Bengaluru`, etc.) | 52 |

### Key Test Cases Verified
1. **Missing Ratings:** Standardized 5 blank/placeholder formats to `NULL` (`rating_missing_flag = 'Y'`), ensuring `AVG(customer_rating)` divides strictly by rated orders (`COUNT(customer_rating)`).
2. **Very Long Delivery Times:** Rejected impossible telemetry (`-15`, `0`, `612`, `999`) into `rejected_orders.csv`, while preserving legitimate extreme delays (`132–210` min) with `is_extreme_delay = 'Y'`.
3. **Duplicate Orders:** Normalized whitespace/case IDs (` ord000151 ` -> `ORD000151`), removed 15 exact duplicates, and resolved 2 conflicting timestamps cleanly.

---

## 5. Manual Hand-Check Verification (5 Restaurants)

| Restaurant ID | Restaurant Name | Delivered ($N$) | Sum Delivery Min | Exact Avg Delivery (Min) | Rated ($N_r$) | Sum Ratings | Exact Avg Rating | OTD % |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `REST01` | Spice Garden Bistro | 69 | 2,647 | **38.36** | 65 | 284.3 | **4.37** | 71.01% |
| `REST02` | Biryani Blues Express | 68 | 2,883 | **42.40** | 64 | 255.6 | **3.99** | 55.88% |
| `REST03` | Coastal Curry House | 68 | 3,267 | **48.04** | 63 | 238.8 | **3.79** | 50.00% |
| `REST04` | Urban Crust Pizzeria | 70 | 2,477 | **35.39** | 66 | 290.7 | **4.40** | 72.86% |
| `REST05` | Wok & Roll Kitchen | 72 | 4,122 | **57.25** | 63 | 184.1 | **2.92** | 27.78% |

All 5 restaurant averages reconcile identically across Python (`clean_and_transform.py`), SQLite parity tests (`tests/test_pipeline.py`), Oracle SQL queries (`sql/05_verification_queries.sql`), and the interactive dashboard.

---

## 6. Top 10 Restaurants Ranking
Restaurants (`delivered_orders >= 20`) are ranked using a Composite Score (`0.55 * Bayesian_Rating_Pct + 0.30 * OTD% + 0.15 * Speed_Score`):

| Rank | Restaurant | City | Cuisine | Delivered | Avg Rating | Avg Delivery (Min) | OTD % | Score |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | Sweet Crumb Bakery (`REST13`) | Bengaluru | Desserts | 71 | 4.65 | 29.87 | 87.32% | **86.38** |
| 2 | GreenBowl Organics (`REST06`) | Mumbai | Healthy Bowls | 69 | 4.53 | 30.70 | 84.06% | **84.22** |
| 3 | Udupi Tiffin Express (`REST19`) | Bengaluru | South Indian | 72 | 4.57 | 28.69 | 79.17% | **83.36** |
| 4 | Madras Filter Cafe (`REST09`) | Bengaluru | South Indian | 70 | 4.50 | 29.23 | 80.00% | **82.93** |
| 5 | Gelato & Waffle Co. (`REST17`) | Mumbai | Desserts | 71 | 4.40 | 31.13 | 76.06% | **80.61** |
| 6 | Urban Crust Pizzeria (`REST04`) | Delhi NCR | Pizza & Burgers | 70 | 4.40 | 35.39 | 72.86% | **78.98** |
| 7 | Spice Garden Bistro (`REST01`) | Bengaluru | North Indian | 69 | 4.37 | 38.36 | 71.01% | **77.69** |
| 8 | Dragon Flame Express (`REST12`) | Hyderabad | Chinese | 71 | 4.17 | 35.17 | 73.24% | **77.05** |
| 9 | FitFuel Kitchen (`REST15`) | Delhi NCR | Healthy Bowls | 72 | 4.24 | 36.85 | 63.89% | **74.65** |
| 10 | Deccan Nizam Kitchen (`REST08`) | Hyderabad | Biryani | 72 | 4.09 | 47.22 | 55.56% | **69.24** |

---

## 7. Delay Causes Summary (572 Delayed Orders)

| Delay Cause | Category | Delayed Orders | Share (%) | Avg Delay (Min) | Max Delay (Min) | Extreme Delays | Avg Rating |
|---|---|---:|---:|---:|---:|---:|---:|
| Traffic Congestion | External | 180 | 31.47% | +28.83 | 165 | 2 | 3.19 |
| Heavy Rain / Weather | External | 105 | 18.36% | +27.98 | 172 | 3 | 3.30 |
| Kitchen Prep Delay | Operations | 98 | 17.13% | +28.69 | 188 | 1 | 3.19 |
| Long Distance | External | 97 | 16.96% | +22.93 | 42 | 0 | 3.31 |
| Rider Shortage | Fleet | 51 | 8.92% | +29.96 | 103 | 2 | 3.17 |
| Peak Hour Rush | Operations | 41 | 7.17% | +26.37 | 44 | 0 | 3.17 |

---

## 8. Conclusion & Project Links
- **Key Takeaway:** Controlling `Kitchen Prep Delay` (17.13% of delays) and pre-positioning riders during `Heavy Rain` / peak dinner hours directly improves both OTD% and customer ratings (delayed orders average `3.17–3.31` rating vs `4.4+` on on-time orders).
- **GitHub Repository:** [https://github.com/harshitchahal1/HCL-PROJECT](https://github.com/harshitchahal1/HCL-PROJECT)
- **Interactive Dashboard:** `dashboard/index.html` & `dashboard/app.py`
- **Power BI Kit:** `powerbi/dax_measures.dax`, `powerbi/powerbi_theme.json`, `powerbi/powerbi_build_guide.md`
