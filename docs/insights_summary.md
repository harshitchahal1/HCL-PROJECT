# Executive Insights Summary — Food Delivery Analysis (Project No. 19)

Based on **1,456 clean orders** (**1,405 delivered**, **51 cancelled**) across **20 restaurants** in **4 cities** (Bengaluru, Delhi NCR, Hyderabad, Mumbai):

## 1. Platform-Wide SLA & Rating Benchmarks
- **Average Delivery Time**: **42.26 min** across all delivered orders.
- **On-Time Delivery (OTD) Rate**: **59.29%** (833 on-time vs 572 delayed deliveries).
- **Average Customer Rating**: **3.92 / 5.00** (computed strictly on rated orders; 89 missing ratings and 4 out-of-range ratings were nullified without zero-imputation).
- **Extreme Tail Delays (>= 90 min)**: **8 delivered orders** (reaching up to 210 min) were retained with `is_extreme_delay = 'Y'`, while 4 corrupt telemetry anomalies (`-15`, `0`, `612`, `999`) were quarantined.

## 2. Top 10 Restaurant Leaders
- **#1 Sweet Crumb Bakery (`REST13`, Bengaluru)**: Composite Score **86.38**, Avg Rating **4.65**, Avg Delivery **29.87 min**, OTD **87.32%**.
- **#2 GreenBowl Organics (`REST06`, Mumbai)**: Composite Score **84.22**, Avg Rating **4.53**, Avg Delivery **30.70 min**, OTD **84.06%**.
- **#3 Udupi Tiffin Express (`REST19`, Bengaluru)**: Composite Score **83.36**, Avg Rating **4.57**, Avg Delivery **28.69 min** (fastest overall!), OTD **79.17%**.
- Cloud-kitchen & quick-prep categories (**Desserts, Healthy Bowls, South Indian**) dominate the Top 5 due to shorter prep SLAs (10–12 min) vs traditional dine-in North Indian/Biryani kitchens (20–24 min).
- Bottom performers (`REST05` Wok & Roll Kitchen: 57.25 min / 2.92 rating; `REST07` Dilli Darbar Tandoor: 60.16 min / 2.96 rating) exhibit OTD below 31% and require immediate prep-SLA renegotiation and rider dispatch prioritization.

## 3. Root-Cause Summary of Delivery Delays (572 Delayed Orders)
1. **Traffic Congestion (180 orders, 31.47%)**: Single largest delay driver; adds **+28.83 min** average delay and drags rating down to **3.19**.
2. **Heavy Rain / Weather (105 orders, 18.36%)**: Adds **+27.98 min** average delay and accounts for **3 of 8 extreme delays**.
3. **Kitchen Prep Delay (98 orders, 17.13%)**: Internal operational bottleneck adding **+28.69 min** average delay (rating drops to **3.19**).
4. **Long Distance (97 orders, 16.96%)**: High average transit time (**65.00 min**) even with moderate delay (+22.93 min).
5. **Rider Shortage (51 orders, 8.92%)**: Highest average delay severity (**+29.96 min**) and lowest average rating (**3.17**).
6. **Peak Hour Rush (41 orders, 7.17%)**: Concentrates in Lunch (12–15h) and Dinner (19–22h) peaks (+26.37 min delay).

## 4. Actionable Recommendations
1. **Dynamic Prep Buffers & Kitchen Alerts**: Flag partners with >40% `Kitchen Prep Delay` (`REST07`, `REST05`, `REST11`) and tighten KDS readiness triggers before dispatching riders.
2. **Rain & Peak-Hour Surge Fleet**: Pre-position EV/Scooter riders near Indiranagar, Koramangala, and Connaught Place between 19:00–21:30 and auto-extend promised ETAs during Heavy Rain alerts to protect customer expectation & ratings.
3. **Radius Cap for Slow Prep Tiers**: Restrict >8 km orders on 20+ min prep-SLA restaurants during Traffic Jams to cut extreme delays (`>= 90` min).
