# Problem Statement & KPI Definitions — Food Delivery Analysis (Project No. 19)

## 1. Business Problem Statement
Online food delivery aggregators operate under tight delivery SLAs while balancing restaurant kitchen prep times, rider fleet availability, traffic congestion, and weather disruptions. When customer ratings go missing or sensor glitches inject extreme/corrupt delivery durations (`-15`, `0`, `999` minutes) and duplicate order feeds, operations teams misrank restaurant partners and miss root causes of late deliveries.

This project builds an end-to-end **Python + Oracle SQL + Power BI / Interactive Analytics** pipeline to:
1. Clean, deduplicate, and validate raw food delivery order feeds while preserving genuine extreme delays (`>= 90` min) and quarantining impossible telemetry (`<= 0` or `> 360` min).
2. Accurately calculate average delivery time and unbiased customer ratings per restaurant (explicitly excluding `NULL`/missing ratings from denominators).
3. Rank the **Top 10 Restaurants** using Bayesian-smoothed customer ratings, On-Time Delivery (OTD) %, and speed.
4. Quantify and summarize primary **delay causes** across cities, time slots, and weather/traffic regimes.

---

## 2. Core KPI Definitions

| KPI | Formula / Rule | Scope |
|---|---|---|
| **Delivered Orders** | `COUNT(*)` where `order_status = 'Delivered'` | Excludes cancelled orders |
| **Avg Delivery Time (Min)** | `AVG(actual_delivery_min)` | Delivered orders (valid `1..360` min) |
| **Median & P90 Delivery Time** | 50th and 90th percentile of `actual_delivery_min` | Protects SLA view from tail skew |
| **Avg Customer Rating** | `SUM(customer_rating) / COUNT(customer_rating)` | Delivered orders with non-NULL rating (`1.0..5.0`) |
| **Rating Coverage %** | `Rated Orders / Delivered Orders * 100` | Tracks feedback completeness |
| **On-Time Delivery (OTD) %** | `COUNT(actual_delivery_min <= promised_time_min) / Delivered Orders * 100` | SLA adherence KPI |
| **Delay Rate %** | `100 - OTD %` | Delayed deliveries (`is_delayed = 'Y'`) |
| **Extreme Delay Orders** | `COUNT(*)` where `actual_delivery_min >= 90` | Severe SLA breach audit (`is_extreme_delay = 'Y'`) |
| **Bayesian Weighted Rating** | `(v / (v + m)) * R + (m / (v + m)) * C` (`m = 15`) | Prevents low-volume bias |
| **Composite Performance Score** | `0.55 * (Bayes/5 * 100) + 0.30 * OTD% + 0.15 * MAX(0, 100 - AvgDel)` | Ranks Top 10 Restaurants |
| **Delay Cause Share %** | `Cause Delayed Orders / Total Delayed Orders * 100` | Root-cause Pareto breakdown |
