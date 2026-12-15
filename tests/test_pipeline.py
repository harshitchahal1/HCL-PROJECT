"""
End-to-end verification tests for Project No. 19: Food Delivery Analysis.
Tests data quality rules, edge cases, 5-restaurant hand-check math,
Top 10 rankings, delay-cause totals, SQLite SQL parity, and deliverables.
"""

from __future__ import annotations

import sqlite3
import unittest
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
CLEAN_DIR = BASE_DIR / "data" / "cleaned"
DOCS_DIR = BASE_DIR / "docs"


class TestFoodDeliveryPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.raw_orders = pd.read_csv(RAW_DIR / "orders_raw.csv", dtype=str, keep_default_na=False)
        cls.fact = pd.read_csv(CLEAN_DIR / "fact_food_orders.csv")
        cls.restaurants = pd.read_csv(CLEAN_DIR / "dim_restaurants.csv")
        cls.rest_summary = pd.read_csv(CLEAN_DIR / "restaurant_ranking_summary.csv")
        cls.delay_summary = pd.read_csv(CLEAN_DIR / "delay_causes_summary.csv")
        cls.hand_check = pd.read_csv(CLEAN_DIR / "hand_check_5_restaurants.csv")
        cls.rejected = pd.read_csv(CLEAN_DIR / "rejected_orders.csv")
        cls.issues = pd.read_csv(CLEAN_DIR / "data_quality_issues.csv")

    def test_no_duplicate_order_ids_in_fact(self) -> None:
        self.assertEqual(self.fact["order_id"].nunique(), len(self.fact))
        self.assertGreater(len(self.raw_orders), len(self.fact))

    def test_referential_integrity(self) -> None:
        self.assertTrue(set(self.fact["restaurant_id"]).issubset(set(self.restaurants["restaurant_id"])))
        orphan_rej = self.rejected[self.rejected["rejection_reason"].str.startswith("ORPHAN_FOREIGN_KEY")]
        self.assertEqual(len(orphan_rej), 2)

    def test_missing_and_invalid_ratings_nullified_not_zeroed(self) -> None:
        delivered = self.fact[self.fact["order_status"] == "Delivered"]
        null_ratings = delivered[delivered["customer_rating"].isna()]
        self.assertGreaterEqual(len(null_ratings), 90)
        self.assertTrue((null_ratings["rating_missing_flag"] == "Y").all())
        valid_ratings = delivered["customer_rating"].dropna()
        self.assertTrue(((valid_ratings >= 1.0) & (valid_ratings <= 5.0)).all())

    def test_corrupt_vs_extreme_delivery_times(self) -> None:
        delivered = self.fact[self.fact["order_status"] == "Delivered"]
        self.assertTrue(((delivered["actual_delivery_min"] >= 1) & (delivered["actual_delivery_min"] <= 360)).all())
        extreme = delivered[delivered["is_extreme_delay"] == "Y"]
        self.assertGreaterEqual(len(extreme), 5)
        self.assertTrue((extreme["actual_delivery_min"] >= 90).all())
        corrupt_rej = self.rejected[self.rejected["rejection_reason"].str.startswith("INVALID_DELIVERY_TIME")]
        self.assertEqual(len(corrupt_rej), 4)

    def test_five_restaurant_hand_check_reconciliation(self) -> None:
        self.assertEqual(len(self.hand_check), 5)
        delivered = self.fact[self.fact["order_status"] == "Delivered"]
        for _, row in self.hand_check.iterrows():
            rid = row["restaurant_id"]
            sub = delivered[delivered["restaurant_id"] == rid]
            expected_avg_del = round(sub["actual_delivery_min"].mean(), 2)
            expected_avg_rat = round(sub["customer_rating"].dropna().mean(), 2)
            self.assertAlmostEqual(row["manual_avg_delivery_min"], expected_avg_del, places=2)
            self.assertAlmostEqual(row["manual_avg_rating"], expected_avg_rat, places=2)

            summary_row = self.rest_summary[self.rest_summary["restaurant_id"] == rid].iloc[0]
            self.assertAlmostEqual(summary_row["avg_delivery_min"], expected_avg_del, places=2)
            self.assertAlmostEqual(summary_row["avg_rating"], expected_avg_rat, places=2)

    def test_top_10_restaurants_and_delay_causes(self) -> None:
        top10 = self.rest_summary[self.rest_summary["is_top_10"] == "Y"]
        self.assertEqual(len(top10), 10)
        self.assertAlmostEqual(self.delay_summary["share_of_delays_pct"].sum(), 100.0, delta=0.1)
        delivered_delayed = self.fact[(self.fact["order_status"] == "Delivered") & (self.fact["is_delayed"] == "Y")]
        self.assertEqual(int(self.delay_summary["delayed_orders"].sum()), len(delivered_delayed))

    def test_sql_parity_with_sqlite(self) -> None:
        conn = sqlite3.connect(":memory:")
        self.fact.to_sql("fact_food_orders", conn, index=False, if_exists="replace")
        self.restaurants.to_sql("dim_restaurants", conn, index=False, if_exists="replace")

        sql = """
        SELECT
            f.restaurant_id,
            ROUND(AVG(f.actual_delivery_min), 2) AS avg_del,
            ROUND(AVG(f.customer_rating), 2)     AS avg_rat
        FROM fact_food_orders f
        WHERE f.order_status = 'Delivered'
        GROUP BY f.restaurant_id
        """
        sql_df = pd.read_sql_query(sql, conn)
        merged = sql_df.merge(self.rest_summary, on="restaurant_id")
        for _, r in merged.iterrows():
            self.assertAlmostEqual(r["avg_del"], r["avg_delivery_min"], places=2)
            self.assertAlmostEqual(r["avg_rat"], r["avg_rating"], places=2)
        conn.close()

    def test_deliverables_and_report_github_link(self) -> None:
        required_files = [
            BASE_DIR / "README.md",
            BASE_DIR / "dashboard" / "index.html",
            BASE_DIR / "dashboard" / "app.py",
            BASE_DIR / "powerbi" / "dax_measures.dax",
            BASE_DIR / "powerbi" / "powerbi_theme.json",
            BASE_DIR / "powerbi" / "powerbi_build_guide.md",
            DOCS_DIR / "problem_statement_and_kpis.md",
            DOCS_DIR / "star_schema_diagram.md",
            DOCS_DIR / "data_quality_report.md",
            DOCS_DIR / "hand_check_verification.md",
            DOCS_DIR / "insights_summary.md",
            DOCS_DIR / "demo_script.md",
            DOCS_DIR / "project_report.md",
            DOCS_DIR / "project_report.html",
        ]
        for path in required_files:
            self.assertTrue(path.exists(), f"Missing deliverable: {path}")

        report_md = (DOCS_DIR / "project_report.md").read_text(encoding="utf-8")
        report_html = (DOCS_DIR / "project_report.html").read_text(encoding="utf-8")
        self.assertIn("https://github.com/harshitchahal1/HCL-PROJECT", report_md)
        self.assertIn("https://github.com/harshitchahal1/HCL-PROJECT", report_html)


if __name__ == "__main__":
    unittest.main()
