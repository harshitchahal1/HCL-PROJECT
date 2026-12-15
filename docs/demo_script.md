# Demo Walkthrough Script (3–5 Minutes) — Food Delivery Analysis (Project No. 19)

1. **Introduction (0:00–0:40)**
   - Introduce Project No. 19 (*Food Delivery Analysis*) covering Python data cleaning, Oracle Star Schema & analytical views, and interactive Power BI / web dashboarding.
   - State the core objective: clean noisy order feeds, prevent missing ratings & extreme telemetry from skewing metrics, rank the Top 10 restaurants, and isolate delay root causes.

2. **Python Data Cleaning & Test Cases (0:40–1:45)**
   - Show `scripts/generate_dataset.py` and `scripts/clean_and_transform.py`.
   - Highlight the 3 mandatory test cases verified in `docs/data_quality_report.md`:
     - **Duplicate orders**: 15 exact duplicates + 2 conflicting duplicates + whitespace/case ID variants resolved.
     - **Missing & invalid ratings**: 89 missing tokens (`""`, `"NA"`, `"N/A"`, `"null"`, `"-"`) and 4 out-of-range ratings (`-1.5`, `6.8`, `9.0`, `0.0`) standardized to `NULL` without zero-imputation.
     - **Very long delivery times**: 4 corrupt values (`-15`, `0`, `612`, `999`) quarantined while 8 legitimate extreme delays (`>= 90` min) are retained and flagged.
   - Show `docs/hand_check_verification.md` confirming exact manual arithmetic for `REST01`–`REST05`.

3. **Oracle SQL Star Schema & Views (1:45–2:45)**
   - Walk through `docs/star_schema_diagram.md` and `sql/01_ddl_star_schema.sql`.
   - Show `sql/03_ratings_and_delivery_queries.sql` & `sql/04_analytical_views.sql` (`DENSE_RANK()`, Bayesian weighted rating, and delay-cause share %).

4. **Interactive Dashboard & Findings (2:45–4:00)**
   - Open `dashboard/index.html` (or Power BI using `powerbi/powerbi_build_guide.md`).
   - Filter by City (`Bengaluru` / `Mumbai`) and Weather (`Heavy Rain`), show the Top 10 Restaurants bar chart (`Sweet Crumb Bakery` #1), Delay Causes breakdown (`Traffic Congestion` 31.5%, `Heavy Rain` 18.4%, `Kitchen Prep Delay` 17.1%), and click a restaurant row for order-level drill-down.
