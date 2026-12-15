# Data Quality Report — Food Delivery Analysis (Project No. 19)

## 1. Reconciliation Summary

| Metric | Count / Value |
|---|---:|
| Raw order rows ingested (`orders_raw.csv`) | 1479 |
| Exact duplicate rows removed | 15 |
| Conflicting duplicate `order_id` rows resolved | 2 |
| Orphan foreign-key orders quarantined | 2 |
| Corrupt delivery times (`<= 0` or `> 360` min) quarantined | 4 |
| **Clean rows loaded into `fact_food_orders.csv`** | **1456** |
| Delivered orders | 1405 |
| Cancelled orders | 51 |
| Missing ratings standardized to `NULL` | 89 |
| Out-of-range ratings (`< 1.0` or `> 5.0`) nullified | 4 |
| Legitimate extreme delays (`90-360` min) flagged & retained | 8 |
| Dirty city strings standardized | 52 |

## 2. Anomaly Breakdown by Rule

| Issue Type | Occurrences | Handling Policy |
|---|---:|---|
| `MISSING_RATING_STANDARDIZED` | 89 | Converted `''`, `'NA'`, `'N/A'`, `'null'`, `'-'` to `NULL` (`rating_missing_flag='Y'`); never zero-filled. |
| `EXACT_DUPLICATE_ORDER_DROPPED` | 15 | Deduplicated by full row; retained first occurrence. |
| `EXTREME_DELIVERY_TIME_FLAGGED` | 8 | Retained in `fact_food_orders.csv` with `is_extreme_delay='Y'` (>= 90 min). |
| `OUT_OF_RANGE_RATING_NULLIFIED` | 4 | Nullified invalid ratings outside `[1.0, 5.0]` so averages remain unbiased. |
| `CORRUPT_DELIVERY_TIME_REJECTED` | 4 | Moved to `rejected_orders.csv` (sensor error outside 1-360 min). |
| `ORDER_ID_WHITESPACE_CASE_NORMALIZED` | 3 | Trimmed whitespace and uppercased `order_id` prior to dedup. |
| `CONFLICTING_DUPLICATE_ORDER_RESOLVED` | 2 | Deduplicated by normalized `order_id`; retained latest corrected record. |
| `ORPHAN_FOREIGN_KEY_REJECTED` | 2 | Moved to `rejected_orders.csv` to protect star-schema FK integrity. |

## 3. Quarantined / Rejected Orders Sample

| Order ID | Restaurant ID | Customer ID | Actual Min | Rejection Reason |
|---|---|---|---:|---|
| `ORD999001` | `REST99` | `CUST0020` | 76 | `ORPHAN_FOREIGN_KEY: restaurant_id=REST99` |
| `ORD999002` | `REST01` | `CUST9999` | 41 | `ORPHAN_FOREIGN_KEY: customer_id=CUST9999` |
| `ORD000062` | `REST02` | `CUST0034` | -15 | `INVALID_DELIVERY_TIME: -15` |
| `ORD000194` | `REST14` | `CUST0107` | 0 | `INVALID_DELIVERY_TIME: 0` |
| `ORD000403` | `REST03` | `CUST0139` | 999 | `INVALID_DELIVERY_TIME: 999` |
| `ORD000786` | `REST06` | `CUST0011` | 612 | `INVALID_DELIVERY_TIME: 612` |

## 4. Key Test Cases Verified
1. **Missing ratings**: Standardized 5 token formats to `NULL` and verified rating denominator equals `rated_orders` (not `delivered_orders`).
2. **Very long delivery times**: Separated impossible telemetry (`-15`, `0`, `999`, `612`) from genuine extreme delays (`132`–`210` min), preserving real delays with `is_extreme_delay='Y'` and reporting median & P90 alongside mean.
3. **Duplicate orders**: Removed exact duplicates, normalized whitespace/case near-duplicates (` ord000151 `), and resolved conflicting timestamps deterministically.
