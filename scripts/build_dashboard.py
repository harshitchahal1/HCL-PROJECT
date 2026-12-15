"""
Build a standalone, offline interactive HTML dashboard (dashboard/index.html)
from the cleaned Food Delivery Analysis CSVs.
Includes live slicers (City, Cuisine, Price Tier, Time Slot), KPI cards,
Top 10 Restaurant Ranking, Delay Causes breakdown, and Restaurant Drill-Down.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_DIR = BASE_DIR / "data" / "cleaned"
OUT_HTML = BASE_DIR / "dashboard" / "index.html"


def build_html() -> None:
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)

    restaurants = pd.read_csv(CLEAN_DIR / "dim_restaurants.csv")
    fact = pd.read_csv(CLEAN_DIR / "fact_food_orders.csv")
    issues = pd.read_csv(CLEAN_DIR / "data_quality_issues.csv")
    rejected = pd.read_csv(CLEAN_DIR / "rejected_orders.csv")

    merged = fact.merge(
        restaurants[["restaurant_id", "restaurant_name", "zone", "cuisine_type", "price_tier"]],
        on="restaurant_id",
        how="left",
    )

    records = []
    for _, r in merged.iterrows():
        records.append({
            "id": r["order_id"],
            "rid": r["restaurant_id"],
            "rname": r["restaurant_name"],
            "city": r["city"],
            "zone": r["zone"],
            "cuisine": r["cuisine_type"],
            "tier": r["price_tier"],
            "date": r["order_date"],
            "slot": r["time_slot"],
            "dist": round(float(r["distance_km"]), 2),
            "amt": round(float(r["order_amount_inr"]), 2),
            "prom": int(r["promised_time_min"]),
            "act": None if pd.isna(r["actual_delivery_min"]) else int(r["actual_delivery_min"]),
            "del": None if pd.isna(r["delay_minutes"]) else int(r["delay_minutes"]),
            "delayed": r["is_delayed"] == "Y",
            "extreme": r["is_extreme_delay"] == "Y",
            "cause": r["delay_cause"],
            "weather": r["weather_condition"],
            "traffic": r["traffic_density"],
            "status": r["order_status"],
            "rating": None if pd.isna(r["customer_rating"]) else float(r["customer_rating"]),
        })

    dq_summary = {
        "issues_logged": int(len(issues)),
        "rejected_rows": int(len(rejected)),
        "missing_ratings": int((merged["rating_missing_flag"] == "Y").sum() - (merged["order_status"] == "Cancelled").sum()),
        "extreme_delays": int((merged["is_extreme_delay"] == "Y").sum()),
    }

    payload = json.dumps({"orders": records, "dq": dq_summary})

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Food Delivery Analysis — Executive Dashboard (Project No. 19)</title>
  <style>
    :root {{
      --bg: #f8fafc;
      --card: #ffffff;
      --ink: #0f172a;
      --muted: #64748b;
      --border: #e2e8f0;
      --accent: #ea580c;
      --teal: #0f766e;
      --blue: #2563eb;
      --green: #059669;
      --red: #dc2626;
      --amber: #d97706;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
      background: var(--bg);
      color: var(--ink);
    }}
    header {{
      background: linear-gradient(120deg, #0f172a, #1e293b);
      color: #fff;
      padding: 20px 28px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
    }}
    header h1 {{ margin: 0; font-size: 22px; letter-spacing: -0.02em; }}
    header p {{ margin: 4px 0 0; color: #cbd5e1; font-size: 13px; }}
    .badge {{
      background: rgba(234, 88, 12, 0.2);
      border: 1px solid #fb923c;
      color: #fed7aa;
      padding: 6px 12px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 600;
    }}
    .container {{ max-width: 1360px; margin: 0 auto; padding: 20px 24px 48px; }}
    .slicers {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 12px;
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px 16px;
      margin-bottom: 18px;
    }}
    .slicer label {{
      display: block;
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--muted);
      margin-bottom: 5px;
      font-weight: 600;
    }}
    .slicer select {{
      width: 100%;
      padding: 8px 10px;
      border: 1px solid var(--border);
      border-radius: 8px;
      font-size: 13px;
      background: #fff;
      color: var(--ink);
    }}
    .kpis {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
      gap: 14px;
      margin-bottom: 18px;
    }}
    .kpi {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 16px;
      position: relative;
      overflow: hidden;
    }}
    .kpi::before {{
      content: "";
      position: absolute;
      left: 0; top: 0; bottom: 0; width: 4px;
      background: var(--accent);
    }}
    .kpi.teal::before {{ background: var(--teal); }}
    .kpi.blue::before {{ background: var(--blue); }}
    .kpi.green::before {{ background: var(--green); }}
    .kpi.red::before {{ background: var(--red); }}
    .kpi .label {{ font-size: 12px; color: var(--muted); font-weight: 600; }}
    .kpi .value {{ font-size: 26px; font-weight: 700; margin: 6px 0 2px; }}
    .kpi .sub {{ font-size: 11.5px; color: var(--muted); }}
    .grid-2 {{
      display: grid;
      grid-template-columns: 1.25fr 1fr;
      gap: 16px;
      margin-bottom: 18px;
    }}
    @media (max-width: 960px) {{ .grid-2 {{ grid-template-columns: 1fr; }} }}
    .card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px;
      margin-bottom: 18px;
    }}
    .card h2 {{
      margin: 0 0 4px;
      font-size: 16px;
    }}
    .card .desc {{
      margin: 0 0 14px;
      font-size: 12.5px;
      color: var(--muted);
    }}
    .bar-row {{
      display: grid;
      grid-template-columns: 175px 1fr 110px;
      align-items: center;
      gap: 10px;
      margin-bottom: 9px;
      font-size: 12.5px;
    }}
    .bar-track {{
      height: 12px;
      background: #f1f5f9;
      border-radius: 999px;
      overflow: hidden;
    }}
    .bar-fill {{
      height: 100%;
      border-radius: 999px;
      background: linear-gradient(90deg, #ea580c, #fb923c);
    }}
    .bar-fill.teal {{ background: linear-gradient(90deg, #0f766e, #14b8a6); }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 12.5px;
    }}
    th, td {{
      padding: 9px 10px;
      border-bottom: 1px solid var(--border);
      text-align: left;
    }}
    th {{
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--muted);
      background: #f8fafc;
    }}
    tr:hover td {{ background: #fff7ed; cursor: pointer; }}
    .pill {{
      display: inline-block;
      padding: 2px 8px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 600;
    }}
    .pill.top {{ background: #dcfce7; color: #166534; }}
    .pill.std {{ background: #f1f5f9; color: #475569; }}
    .pill.warn {{ background: #fee2e2; color: #991b1b; }}
    .btn-reset {{
      background: #0f172a;
      color: #fff;
      border: none;
      border-radius: 8px;
      padding: 8px 14px;
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
      margin-top: 18px;
    }}
    .drill-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px;
    }}
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Food Delivery Analysis — Executive Dashboard</h1>
      <p>Project No. 19 | Python Cleaning &bull; Oracle Star Schema &bull; Power BI / Interactive Analytics</p>
    </div>
    <div class="badge">Clean Fact Rows: <span id="hdr-rows">-</span></div>
  </header>

  <div class="container">
    <div class="slicers">
      <div class="slicer">
        <label for="f-city">City</label>
        <select id="f-city"><option value="ALL">All Cities</option></select>
      </div>
      <div class="slicer">
        <label for="f-cuisine">Cuisine Type</label>
        <select id="f-cuisine"><option value="ALL">All Cuisines</option></select>
      </div>
      <div class="slicer">
        <label for="f-tier">Price Tier</label>
        <select id="f-tier"><option value="ALL">All Price Tiers</option></select>
      </div>
      <div class="slicer">
        <label for="f-slot">Time Slot</label>
        <select id="f-slot"><option value="ALL">All Time Slots</option></select>
      </div>
      <div class="slicer">
        <label for="f-weather">Weather Condition</label>
        <select id="f-weather"><option value="ALL">All Weather</option></select>
      </div>
      <div class="slicer" style="display:flex;align-items:end;">
        <button class="btn-reset" id="btn-reset" style="margin-top:0;width:100%;">Reset Slicers</button>
      </div>
    </div>

    <div class="kpis">
      <div class="kpi"><div class="label">Delivered Orders</div><div class="value" id="k-del">-</div><div class="sub" id="k-tot">-</div></div>
      <div class="kpi teal"><div class="label">Avg Delivery Time</div><div class="value" id="k-avg-time">-</div><div class="sub" id="k-med-time">-</div></div>
      <div class="kpi blue"><div class="label">Avg Customer Rating</div><div class="value" id="k-rating">-</div><div class="sub" id="k-cov">-</div></div>
      <div class="kpi green"><div class="label">On-Time Delivery %</div><div class="value" id="k-otd">-</div><div class="sub" id="k-delayed">-</div></div>
      <div class="kpi red"><div class="label">Extreme Delays (&ge;90m)</div><div class="value" id="k-ext">-</div><div class="sub">Sensor outliers (&le;0 / &gt;360m) quarantined</div></div>
    </div>

    <div class="grid-2">
      <div class="card">
        <h2>Top 10 Restaurants (Composite Performance Score)</h2>
        <p class="desc">Weighted score combining Bayesian Rating (55%), On-Time Delivery % (30%), and Delivery Speed (15%).</p>
        <div id="top10-bars"></div>
      </div>
      <div class="card">
        <h2>Delay Causes Summary</h2>
        <p class="desc">Root-cause distribution across delayed deliveries (actual &gt; promised minutes).</p>
        <div id="delay-bars"></div>
        <div id="delay-table-wrap" style="margin-top:14px;"></div>
      </div>
    </div>

    <div class="card">
      <h2>All Restaurants Ranking & SLA Scorecard</h2>
      <p class="desc">Click any restaurant row to inspect order-level delivery performance and rating details below.</p>
      <div style="overflow-x:auto;">
        <table id="rest-table">
          <thead>
            <tr>
              <th>Rank</th>
              <th>Restaurant</th>
              <th>City</th>
              <th>Cuisine</th>
              <th>Delivered</th>
              <th>Avg Rating</th>
              <th>Rating Cov %</th>
              <th>Avg Del (Min)</th>
              <th>OTD %</th>
              <th>Score</th>
              <th>Tier</th>
            </tr>
          </thead>
          <tbody></tbody>
        </table>
      </div>
    </div>

    <div class="card">
      <div class="drill-header">
        <div>
          <h2 id="drill-title">Restaurant Drill-Down: Select a Restaurant Above</h2>
          <p class="desc" id="drill-sub">Showing latest 15 delivered &amp; extreme-delay orders for the selected partner.</p>
        </div>
      </div>
      <div style="overflow-x:auto;">
        <table id="drill-table">
          <thead>
            <tr>
              <th>Order ID</th>
              <th>Timestamp</th>
              <th>Time Slot</th>
              <th>Distance (km)</th>
              <th>Promised (Min)</th>
              <th>Actual (Min)</th>
              <th>Delay Cause</th>
              <th>Weather</th>
              <th>Rating</th>
            </tr>
          </thead>
          <tbody></tbody>
        </table>
      </div>
    </div>
  </div>

  <script>
    const DATA = {payload};
    const orders = DATA.orders;
    document.getElementById("hdr-rows").textContent = orders.length.toLocaleString();

    const fillSelect = (id, vals) => {{
      const el = document.getElementById(id);
      vals.forEach(v => {{
        const opt = document.createElement("option");
        opt.value = v;
        opt.textContent = v;
        el.appendChild(opt);
      }});
    }};

    fillSelect("f-city", [...new Set(orders.map(o => o.city))].sort());
    fillSelect("f-cuisine", [...new Set(orders.map(o => o.cuisine))].sort());
    fillSelect("f-tier", ["Budget", "Mid-Range", "Premium"]);
    fillSelect("f-slot", ["Breakfast", "Lunch", "Evening Snacks", "Dinner", "Late Night"]);
    fillSelect("f-weather", [...new Set(orders.map(o => o.weather))].sort());

    let selectedRestaurantId = "REST13";

    const median = arr => {{
      if (!arr.length) return 0;
      const s = [...arr].sort((a,b) => a - b);
      const mid = Math.floor(s.length / 2);
      return s.length % 2 ? s[mid] : (s[mid - 1] + s[mid]) / 2;
    }};

    function render() {{
      const city = document.getElementById("f-city").value;
      const cuisine = document.getElementById("f-cuisine").value;
      const tier = document.getElementById("f-tier").value;
      const slot = document.getElementById("f-slot").value;
      const weather = document.getElementById("f-weather").value;

      const filtered = orders.filter(o =>
        (city === "ALL" || o.city === city) &&
        (cuisine === "ALL" || o.cuisine === cuisine) &&
        (tier === "ALL" || o.tier === tier) &&
        (slot === "ALL" || o.slot === slot) &&
        (weather === "ALL" || o.weather === weather)
      );

      const delivered = filtered.filter(o => o.status === "Delivered");
      const rated = delivered.filter(o => o.rating !== null);
      const onTime = delivered.filter(o => !o.delayed);
      const delayed = delivered.filter(o => o.delayed);
      const extreme = delivered.filter(o => o.extreme);

      const avgDel = delivered.length ? delivered.reduce((s, o) => s + o.act, 0) / delivered.length : 0;
      const medDel = median(delivered.map(o => o.act));
      const avgRat = rated.length ? rated.reduce((s, o) => s + o.rating, 0) / rated.length : 0;
      const covPct = delivered.length ? (rated.length / delivered.length) * 100 : 0;
      const otdPct = delivered.length ? (onTime.length / delivered.length) * 100 : 0;

      document.getElementById("k-del").textContent = delivered.length.toLocaleString();
      document.getElementById("k-tot").textContent = `${{filtered.length}} total (${{filtered.length - delivered.length}} cancelled)`;
      document.getElementById("k-avg-time").textContent = `${{avgDel.toFixed(2)}} min`;
      document.getElementById("k-med-time").textContent = `Median: ${{medDel.toFixed(1)}} min`;
      document.getElementById("k-rating").textContent = avgRat ? `${{avgRat.toFixed(2)}} / 5` : "N/A";
      document.getElementById("k-cov").textContent = `${{rated.length}} rated (${{covPct.toFixed(1)}}% coverage)`;
      document.getElementById("k-otd").textContent = `${{otdPct.toFixed(1)}}%`;
      document.getElementById("k-delayed").textContent = `${{delayed.length}} delayed orders`;
      document.getElementById("k-ext").textContent = extreme.length.toLocaleString();

      // Restaurant aggregation
      const byRest = new Map();
      delivered.forEach(o => {{
        if (!byRest.has(o.rid)) {{
          byRest.set(o.rid, {{ rid: o.rid, rname: o.rname, city: o.city, cuisine: o.cuisine, tier: o.tier, del: [], rat: [], otd: 0 }});
        }}
        const g = byRest.get(o.rid);
        g.del.push(o.act);
        if (o.rating !== null) g.rat.push(o.rating);
        if (!o.delayed) g.otd += 1;
      }});

      const globalMean = avgRat || 4.0;
      const rows = [...byRest.values()].map(g => {{
        const n = g.del.length;
        const nr = g.rat.length;
        const rAvgDel = g.del.reduce((a,b) => a+b, 0) / n;
        const rAvgRat = nr ? g.rat.reduce((a,b) => a+b, 0) / nr : 0;
        const rOtd = (g.otd / n) * 100;
        const bayes = nr ? ((nr / (nr + 15)) * rAvgRat + (15 / (nr + 15)) * globalMean) : globalMean;
        const score = 0.55 * (bayes / 5 * 100) + 0.30 * rOtd + 0.15 * Math.max(0, 100 - rAvgDel);
        return {{
          ...g, n, nr,
          cov: (nr / n) * 100,
          avgDel: rAvgDel,
          avgRat: rAvgRat,
          otdPct: rOtd,
          score
        }};
      }}).sort((a,b) => b.score - a.score);

      // Top 10 bars
      const top10 = rows.slice(0, 10);
      document.getElementById("top10-bars").innerHTML = top10.map((r, idx) => `
        <div class="bar-row">
          <div><strong>#${{idx+1}}</strong> ${{r.rname}}</div>
          <div class="bar-track"><div class="bar-fill" style="width:${{Math.min(100, r.score)}}%"></div></div>
          <div style="text-align:right;"><strong>${{r.score.toFixed(1)}}</strong> &bull; ${{r.avgRat.toFixed(2)}}&#9733;</div>
        </div>
      `).join("") || "<p class='desc'>No restaurants match current filter.</p>";

      // Delay causes
      const byCause = new Map();
      delayed.forEach(o => {{
        if (!byCause.has(o.cause)) byCause.set(o.cause, []);
        byCause.get(o.cause).push(o);
      }});
      const causes = [...byCause.entries()].map(([cause, list]) => ({{
        cause,
        count: list.length,
        share: delayed.length ? (list.length / delayed.length) * 100 : 0,
        avgDelay: list.reduce((s, o) => s + (o.del || 0), 0) / list.length,
        avgRat: (() => {{ const rt = list.filter(x => x.rating !== null); return rt.length ? rt.reduce((s,x)=>s+x.rating,0)/rt.length : 0; }})()
      }})).sort((a,b) => b.count - a.count);

      document.getElementById("delay-bars").innerHTML = causes.map(c => `
        <div class="bar-row">
          <div>${{c.cause}}</div>
          <div class="bar-track"><div class="bar-fill teal" style="width:${{Math.min(100, c.share * 2.2)}}%"></div></div>
          <div style="text-align:right;"><strong>${{c.count}}</strong> (${{c.share.toFixed(1)}}%)</div>
        </div>
      `).join("") || "<p class='desc'>No delayed orders in current selection.</p>";

      document.getElementById("delay-table-wrap").innerHTML = causes.length ? `
        <table>
          <thead><tr><th>Cause</th><th>Orders</th><th>Share</th><th>Avg Delay</th><th>Avg Rating</th></tr></thead>
          <tbody>
            ${{causes.map(c => `<tr><td>${{c.cause}}</td><td>${{c.count}}</td><td>${{c.share.toFixed(1)}}%</td><td>+${{c.avgDelay.toFixed(1)}}m</td><td>${{c.avgRat.toFixed(2)}}</td></tr>`).join("")}}
          </tbody>
        </table>
      ` : "";

      // Full restaurant table
      const tbody = document.querySelector("#rest-table tbody");
      tbody.innerHTML = rows.map((r, idx) => `
        <tr data-rid="${{r.rid}}">
          <td><strong>#${{idx+1}}</strong></td>
          <td>${{r.rname}}</td>
          <td>${{r.city}}</td>
          <td>${{r.cuisine}}</td>
          <td>${{r.n}}</td>
          <td><strong>${{r.avgRat.toFixed(2)}}</strong></td>
          <td>${{r.cov.toFixed(1)}}%</td>
          <td>${{r.avgDel.toFixed(2)}}</td>
          <td>${{r.otdPct.toFixed(1)}}%</td>
          <td><strong>${{r.score.toFixed(2)}}</strong></td>
          <td><span class="pill ${{idx < 10 ? "top" : "std"}}">${{idx < 10 ? "Top 10" : "Rank " + (idx+1)}}</span></td>
        </tr>
      `).join("");

      tbody.querySelectorAll("tr").forEach(tr => {{
        tr.addEventListener("click", () => {{
          selectedRestaurantId = tr.getAttribute("data-rid");
          renderDrill(delivered);
        }});
      }});

      if (!rows.some(r => r.rid === selectedRestaurantId) && rows.length) {{
        selectedRestaurantId = rows[0].rid;
      }}
      renderDrill(delivered);
    }}

    function renderDrill(delivered) {{
      const sub = delivered.filter(o => o.rid === selectedRestaurantId)
        .sort((a, b) => (b.extreme - a.extreme) || (b.act - a.act))
        .slice(0, 15);
      const titleEl = document.getElementById("drill-title");
      const bodyEl = document.querySelector("#drill-table tbody");
      if (!sub.length) {{
        titleEl.textContent = "Restaurant Drill-Down: No Delivered Orders";
        bodyEl.innerHTML = "";
        return;
      }}
      titleEl.textContent = `Restaurant Drill-Down: ${{sub[0].rname}} (${{sub[0].city}})`;
      bodyEl.innerHTML = sub.map(o => `
        <tr>
          <td><code>${{o.id}}</code></td>
          <td>${{o.date}}</td>
          <td>${{o.slot}}</td>
          <td>${{o.dist}}</td>
          <td>${{o.prom}}</td>
          <td>${{o.extreme ? `<span class="pill warn">${{o.act}}m (Extreme)</span>` : `${{o.act}}m`}}</td>
          <td>${{o.cause}}</td>
          <td>${{o.weather}}</td>
          <td>${{o.rating === null ? "<em>Missing</em>" : o.rating.toFixed(1)}}</td>
        </tr>
      `).join("");
    }}

    ["f-city", "f-cuisine", "f-tier", "f-slot", "f-weather"].forEach(id => {{
      document.getElementById(id).addEventListener("change", render);
    }});

    document.getElementById("btn-reset").addEventListener("click", () => {{
      ["f-city", "f-cuisine", "f-tier", "f-slot", "f-weather"].forEach(id => {{
        document.getElementById(id).value = "ALL";
      }});
      render();
    }});

    render();
  </script>
</body>
</html>
"""
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Interactive offline dashboard built at: {OUT_HTML}")


if __name__ == "__main__":
    build_html()
