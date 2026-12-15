"""
Streamlit Interactive Dashboard — Food Delivery Analysis (Project No. 19)
Run: streamlit run dashboard/app.py
"""

from pathlib import Path

import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_DIR = BASE_DIR / "data" / "cleaned"

st.set_page_config(page_title="Food Delivery Analysis (Project 19)", layout="wide")
st.title("Food Delivery Analysis — Executive Dashboard")
st.caption("Project No. 19 | Python Cleaning + Oracle Star Schema + Interactive Analytics")

fact = pd.read_csv(CLEAN_DIR / "fact_food_orders.csv")
restaurants = pd.read_csv(CLEAN_DIR / "dim_restaurants.csv")
rest_summary = pd.read_csv(CLEAN_DIR / "restaurant_ranking_summary.csv")
delay_summary = pd.read_csv(CLEAN_DIR / "delay_causes_summary.csv")

df = fact.merge(restaurants[["restaurant_id", "restaurant_name", "cuisine_type", "price_tier"]], on="restaurant_id", how="left")

with st.sidebar:
    st.header("Slicers")
    city_sel = st.multiselect("City", sorted(df["city"].unique()), default=sorted(df["city"].unique()))
    cuisine_sel = st.multiselect("Cuisine Type", sorted(df["cuisine_type"].unique()), default=sorted(df["cuisine_type"].unique()))
    slot_sel = st.multiselect("Time Slot", ["Breakfast", "Lunch", "Evening Snacks", "Dinner", "Late Night"], default=["Breakfast", "Lunch", "Evening Snacks", "Dinner", "Late Night"])

filt = df[df["city"].isin(city_sel) & df["cuisine_type"].isin(cuisine_sel) & df["time_slot"].isin(slot_sel)]
delivered = filt[filt["order_status"] == "Delivered"]

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Delivered Orders", f"{len(delivered):,}")
c2.metric("Avg Delivery Time", f"{delivered['actual_delivery_min'].mean():.2f} min")
c3.metric("Avg Customer Rating", f"{delivered['customer_rating'].dropna().mean():.2f} / 5")
c4.metric("On-Time Delivery %", f"{(delivered['is_delayed'] == 'N').mean() * 100:.2f}%")
c5.metric("Extreme Delays (>=90m)", f"{int((delivered['is_extreme_delay'] == 'Y').sum())}")

col_left, col_right = st.columns(2)
with col_left:
    st.subheader("Top 10 Restaurants (Composite Score)")
    top10 = rest_summary[rest_summary["is_top_10"] == "Y"][
        ["composite_rank", "restaurant_name", "city", "avg_rating", "avg_delivery_min", "otd_pct", "composite_score"]
    ]
    st.dataframe(top10, use_container_width=True, hide_index=True)

with col_right:
    st.subheader("Delay Causes Summary")
    st.dataframe(delay_summary, use_container_width=True, hide_index=True)

st.subheader("Restaurant Drill-Down")
chosen = st.selectbox("Select Restaurant", sorted(delivered["restaurant_name"].unique()))
drill = delivered[delivered["restaurant_name"] == chosen][
    ["order_id", "order_timestamp", "time_slot", "distance_km", "promised_time_min", "actual_delivery_min", "delay_cause", "customer_rating"]
].sort_values("actual_delivery_min", ascending=False)
st.dataframe(drill, use_container_width=True, hide_index=True)
