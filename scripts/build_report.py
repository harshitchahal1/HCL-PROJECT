"""
Generate a formatted HTML Project Report (docs/project_report.html) dynamically
from the cleaned CSV outputs, embedding the GitHub repository link.
"""

from __future__ import annotations

from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_DIR = BASE_DIR / "data" / "cleaned"
DOCS_DIR = BASE_DIR / "docs"
GITHUB_URL = "https://github.com/harshitchahal1/HCL-PROJECT"


def build_html_report() -> None:
    fact = pd.read_csv(CLEAN_DIR / "fact_food_orders.csv")
    rest = pd.read_csv(CLEAN_DIR / "restaurant_ranking_summary.csv")
    delay = pd.read_csv(CLEAN_DIR / "delay_causes_summary.csv")
    hand = pd.read_csv(CLEAN_DIR / "hand_check_5_restaurants.csv")
    rejected = pd.read_csv(CLEAN_DIR / "rejected_orders.csv")

    delivered = fact[fact["order_status"] == "Delivered"]
    avg_del = delivered["actual_delivery_min"].mean()
    avg_rat = delivered["customer_rating"].dropna().mean()
    otd_pct = (delivered["is_delayed"] == "N").mean() * 100.0
    top10 = rest[rest["is_top_10"] == "Y"]

    top10_rows = "\n".join(
        f"<tr><td>#{int(r['composite_rank'])}</td><td>{r['restaurant_name']} ({r['restaurant_id']})</td>"
        f"<td>{r['city']}</td><td>{r['cuisine_type']}</td><td>{int(r['delivered_orders'])}</td>"
        f"<td>{r['avg_rating']:.2f}</td><td>{r['avg_delivery_min']:.2f}</td>"
        f"<td>{r['otd_pct']:.2f}%</td><td><strong>{r['composite_score']:.2f}</strong></td></tr>"
        for _, r in top10.iterrows()
    )

    delay_rows = "\n".join(
        f"<tr><td>{r['delay_cause']}</td><td>{r['cause_category']}</td><td>{int(r['delayed_orders'])}</td>"
        f"<td>{r['share_of_delays_pct']:.2f}%</td><td>+{r['avg_delay_minutes']:.2f} min</td>"
        f"<td>{int(r['max_delay_minutes'])} min</td><td>{r['avg_rating']:.2f}</td></tr>"
        for _, r in delay.iterrows()
    )

    hand_rows = "\n".join(
        f"<tr><td>{r['restaurant_id']}</td><td>{r['restaurant_name']}</td><td>{int(r['delivered_orders'])}</td>"
        f"<td>{int(r['sum_delivery_min']):,}</td><td><strong>{r['manual_avg_delivery_min']:.2f}</strong></td>"
        f"<td>{int(r['rated_orders'])}</td><td>{r['sum_ratings']:.1f}</td>"
        f"<td><strong>{r['manual_avg_rating']:.2f}</strong></td><td>{r['manual_otd_pct']:.2f}%</td></tr>"
        for _, r in hand.iterrows()
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>Project Report — Food Delivery Analysis (Project No. 19)</title>
  <style>
    body {{
      font-family: "Segoe UI", Arial, sans-serif;
      color: #0f172a;
      max-width: 960px;
      margin: 32px auto;
      padding: 0 24px;
      line-height: 1.55;
    }}
    .cover {{
      border-bottom: 3px solid #ea580c;
      padding-bottom: 18px;
      margin-bottom: 26px;
    }}
    .cover h1 {{ margin: 0 0 6px; font-size: 28px; color: #0f172a; }}
    .cover .meta {{ font-size: 14px; color: #475569; }}
    .repo-box {{
      background: #fff7ed;
      border: 1px solid #fdba74;
      border-left: 5px solid #ea580c;
      padding: 12px 16px;
      border-radius: 6px;
      margin: 16px 0 24px;
      font-size: 14px;
    }}
    .repo-box a {{ color: #c2410c; font-weight: 700; text-decoration: none; }}
    .kpis {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 12px;
      margin: 16px 0 24px;
    }}
    .kpi {{
      border: 1px solid #e2e8f0;
      border-radius: 8px;
      padding: 12px;
      background: #f8fafc;
    }}
    .kpi .lbl {{ font-size: 11px; text-transform: uppercase; color: #64748b; font-weight: 700; }}
    .kpi .val {{ font-size: 22px; font-weight: 700; margin-top: 4px; }}
    h2 {{ color: #0f172a; border-bottom: 1px solid #e2e8f0; padding-bottom: 6px; margin-top: 28px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 13px; margin: 12px 0 20px; }}
    th, td {{ border: 1px solid #e2e8f0; padding: 8px 10px; text-align: left; }}
    th {{ background: #f1f5f9; font-size: 12px; }}
    @media print {{
      body {{ margin: 12px; }}
      .repo-box {{ break-inside: avoid; }}
      table {{ break-inside: avoid; }}
    }}
  </style>
</head>
<body>
  <div class="cover">
    <h1>Food Delivery Analysis — Project Report (Project No. 19)</h1>
    <div class="meta">
      <strong>Domain:</strong> Travel, Transport &amp; Food &nbsp;|&nbsp;
      <strong>Stack:</strong> Python (pandas), Oracle SQL, Power BI &amp; Interactive Dashboard
    </div>
  </div>

  <div class="repo-box">
    <strong>GitHub Repository Link:</strong>
    <a href="{GITHUB_URL}" target="_blank">{GITHUB_URL}</a>
  </div>

  <div class="kpis">
    <div class="kpi"><div class="lbl">Clean Fact Orders</div><div class="val">{len(fact):,}</div></div>
    <div class="kpi"><div class="lbl">Avg Delivery Time</div><div class="val">{avg_del:.2f} min</div></div>
    <div class="kpi"><div class="lbl">Avg Customer Rating</div><div class="val">{avg_rat:.2f} / 5.0</div></div>
    <div class="kpi"><div class="lbl">On-Time Delivery %</div><div class="val">{otd_pct:.2f}%</div></div>
  </div>

  <h2>1. Problem Statement &amp; Scope</h2>
  <p>
    This project delivers an end-to-end analytics pipeline for food delivery operations across 20 restaurants in
    Bengaluru, Delhi NCR, Hyderabad, and Mumbai. Raw order feeds (1,479 rows) contain duplicate transmissions,
    missing/invalid ratings, orphan foreign keys, and extreme/corrupt delivery durations. Our Python + Oracle SQL
    pipeline cleans and reconciles these datasets into a Star Schema, verifies average delivery times and ratings
    across 5 sample restaurants by manual arithmetic, ranks the Top 10 restaurants, and quantifies delay root causes.
  </p>

  <h2>2. Data Quality &amp; Edge-Case Handling</h2>
  <ul>
    <li><strong>Duplicate Orders:</strong> Removed 15 exact duplicate rows, normalized whitespace/casing IDs, and resolved 2 conflicting duplicate records.</li>
    <li><strong>Missing &amp; Out-of-Range Ratings:</strong> Converted 89 blank/placeholder tokens (<code>NA</code>, <code>N/A</code>, <code>null</code>, <code>-</code>) and 4 invalid ratings (<code>-1.5</code>, <code>6.8</code>, <code>9.0</code>, <code>0.0</code>) to <code>NULL</code> without zero-imputation.</li>
    <li><strong>Very Long vs Corrupt Delivery Times:</strong> Quarantined {len(rejected)} invalid/orphan rows (including <code>-15</code>, <code>0</code>, <code>612</code>, <code>999</code> min sensor glitches) while retaining 8 genuine extreme tail delays (<code>&ge; 90</code> min) with <code>is_extreme_delay='Y'</code>.</li>
  </ul>

  <h2>3. Manual Hand-Check Verification (5 Restaurants)</h2>
  <table>
    <thead>
      <tr>
        <th>ID</th><th>Restaurant</th><th>Delivered</th><th>Sum Min</th><th>Avg Delivery</th>
        <th>Rated</th><th>Sum Rating</th><th>Avg Rating</th><th>OTD %</th>
      </tr>
    </thead>
    <tbody>{hand_rows}</tbody>
  </table>

  <h2>4. Top 10 Restaurants Ranking</h2>
  <table>
    <thead>
      <tr>
        <th>Rank</th><th>Restaurant</th><th>City</th><th>Cuisine</th><th>Delivered</th>
        <th>Avg Rating</th><th>Avg Delivery</th><th>OTD %</th><th>Score</th>
      </tr>
    </thead>
    <tbody>{top10_rows}</tbody>
  </table>

  <h2>5. Delay Causes Summary</h2>
  <table>
    <thead>
      <tr>
        <th>Delay Cause</th><th>Category</th><th>Delayed Orders</th><th>Share %</th>
        <th>Avg Delay</th><th>Max Delay</th><th>Avg Rating</th>
      </tr>
    </thead>
    <tbody>{delay_rows}</tbody>
  </table>

  <h2>6. Repository &amp; Deliverables Reference</h2>
  <p>
    Complete source code, SQL scripts (DDL, MERGE, analytical views, SQL*Loader control files), Python cleaning and
    dashboard scripts, Power BI DAX kit, automated unit tests, and documentation are hosted at:
    <a href="{GITHUB_URL}">{GITHUB_URL}</a>.
  </p>
</body>
</html>
"""
    (DOCS_DIR / "project_report.html").write_text(html, encoding="utf-8")
    print(f"Generated HTML project report: {DOCS_DIR / 'project_report.html'}")


if __name__ == "__main__":
    build_html_report()
