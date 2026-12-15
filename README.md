# Food Delivery Analysis (Project No. 19)

An end-to-end **Travel, Transport & Food Analytics** project built with **Python (pandas)**, **Oracle SQL (Star Schema, MERGE, Window Functions, Views)**, and **Power BI / Interactive Dashboards** to clean noisy order feeds, compute unbiased restaurant ratings and delivery SLAs, rank the **Top 10 Restaurants**, and summarize **delay root causes**.

**GitHub Repository:** [https://github.com/harshitchahal1/HCL-PROJECT](https://github.com/harshitchahal1/HCL-PROJECT)  
**Project Report:** [`docs/project_report.md`](docs/project_report.md) | [`docs/project_report.html`](docs/project_report.html)

---

## Key Features & Test Cases Verified

- **Python Data Cleaning & Star Schema (`scripts/clean_and_transform.py`)**:
  - **Duplicate orders**: Removes 15 exact duplicates, normalizes whitespace/casing IDs (` ord000151 ` -> `ORD000151`), and resolves conflicting duplicate records deterministically.
  - **Missing & invalid ratings**: Standardizes 89 missing tokens (`""`, `"NA"`, `"N/A"`, `"null"`, `"-"`) and nullifies 4 out-of-range ratings (`-1.5`, `6.8`, `9.0`, `0.0`) so restaurant averages are never skewed by zero-imputation.
  - **Very long delivery times**: Quarantines 4 corrupt telemetry readings (`-15`, `0`, `612`, `999` min) into `data/cleaned/rejected_orders.csv` while preserving 8 genuine extreme delays (`>= 90` min) with `is_extreme_delay = 'Y'`.
- **Oracle SQL Star Schema & Analytical Views (`sql/`)**:
  - Normalized Star Schema (`dim_restaurants`, `dim_customers`, `dim_riders`, `dim_date`, `dim_delay_causes`, `fact_food_orders`, `dq_audit_log`).
  - `MERGE` deduplication (`sql/02_load_and_merge.sql`) and SQL*Loader control files (`sql/sqlldr/*.ctl`).
  - Restaurant ranking with Bayesian weighted rating and `DENSE_RANK()` (`sql/03_ratings_and_delivery_queries.sql`, `sql/04_analytical_views.sql`).
- **5-Restaurant Hand-Check & Acceptance Criteria (`docs/hand_check_verification.md`, `tests/test_pipeline.py`)**:
  - Exact arithmetic sum/count verification for `REST01`–`REST05` across Python, SQLite SQL parity checks, and dashboard outputs.
  - Top 10 restaurants ranked cleanly; 6 delay causes summarized (`Traffic Congestion` 31.47%, `Heavy Rain / Weather` 18.36%, `Kitchen Prep Delay` 17.13%, etc.).
- **Dashboards & Power BI Kit**:
  - Standalone offline interactive dashboard: [`dashboard/index.html`](dashboard/index.html)
  - Streamlit web dashboard: [`dashboard/app.py`](dashboard/app.py)
  - Power BI Desktop kit: [`powerbi/dax_measures.dax`](powerbi/dax_measures.dax), [`powerbi/powerbi_theme.json`](powerbi/powerbi_theme.json), [`powerbi/powerbi_build_guide.md`](powerbi/powerbi_build_guide.md)

---

## Project Structure

```text
food-delivery-analysis/
├── dashboard/
│   ├── index.html                        # Offline interactive HTML dashboard
│   └── app.py                            # Streamlit interactive dashboard
├── data/
│   ├── raw/                              # Raw CSV inputs with injected anomalies
│   └── cleaned/                          # Cleaned star schema CSVs, summaries & audit logs
├── docs/
│   ├── project_report.md                 # Full project report (with GitHub link)
│   ├── project_report.html               # Styled printable HTML project report
│   ├── problem_statement_and_kpis.md
│   ├── star_schema_diagram.md
│   ├── data_quality_report.md
│   ├── hand_check_verification.md
│   ├── insights_summary.md
│   └── demo_script.md
├── notebooks/
│   └── food_delivery_analysis.ipynb
├── powerbi/
│   ├── dax_measures.dax
│   ├── powerbi_theme.json
│   └── powerbi_build_guide.md
├── scripts/
│   ├── generate_dataset.py
│   ├── clean_and_transform.py
│   ├── build_dashboard.py
│   └── build_report.py
├── sql/
│   ├── 01_ddl_star_schema.sql
│   ├── 02_load_and_merge.sql
│   ├── 03_ratings_and_delivery_queries.sql
│   ├── 04_analytical_views.sql
│   ├── 05_verification_queries.sql
│   └── sqlldr/*.ctl
└── tests/
    └── test_pipeline.py
```

---

## Quick Start

```powershell
# 1. Generate raw dataset (optional, already included)
python scripts/generate_dataset.py

# 2. Clean & transform data into Star Schema + generate reports
python scripts/clean_and_transform.py

# 3. Build interactive offline dashboard & HTML project report
python scripts/build_dashboard.py
python scripts/build_report.py

# 4. Run automated verification test suite (including SQL parity & hand-check math)
python -m unittest discover -s tests -v

# 5. Launch Streamlit dashboard (optional)
streamlit run dashboard/app.py
```
