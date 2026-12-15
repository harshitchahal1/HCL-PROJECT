"""
Generate a realistic, deterministic Food Delivery dataset (Project No. 19)
with deliberately injected data-quality anomalies for testing:
  1. Duplicate orders (exact duplicates, whitespace/case variants, conflicting duplicates)
  2. Missing & invalid ratings (NULL, '', 'NA', 'N/A', '-', out-of-range -1.5 / 6.8)
  3. Very long delivery times (legitimate extreme delays 95-240 min + corrupt values -15, 0, 999)
  4. Mixed timestamp formats & dirty categorical strings
  5. Orphan foreign-key references & cancelled orders
"""

from __future__ import annotations

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

SEED = 20261215


def build_restaurants() -> list[dict]:
    return [
        {"restaurant_id": "REST01", "restaurant_name": "Spice Garden Bistro", "city": "Bengaluru", "zone": "Indiranagar", "cuisine_type": "North Indian", "price_tier": "Mid-Range", "prep_sla_minutes": 18, "is_cloud_kitchen": "N", "partner_since": "2023-03-15"},
        {"restaurant_id": "REST02", "restaurant_name": "Biryani Blues Express", "city": "Hyderabad", "zone": "Madhapur", "cuisine_type": "Biryani", "price_tier": "Mid-Range", "prep_sla_minutes": 16, "is_cloud_kitchen": "Y", "partner_since": "2022-11-01"},
        {"restaurant_id": "REST03", "restaurant_name": "Coastal Curry House", "city": "Mumbai", "zone": "Bandra West", "cuisine_type": "South Indian", "price_tier": "Premium", "prep_sla_minutes": 20, "is_cloud_kitchen": "N", "partner_since": "2023-06-20"},
        {"restaurant_id": "REST04", "restaurant_name": "Urban Crust Pizzeria", "city": "Delhi NCR", "zone": "Gurugram CyberHub", "cuisine_type": "Pizza & Burgers", "price_tier": "Mid-Range", "prep_sla_minutes": 17, "is_cloud_kitchen": "N", "partner_since": "2024-01-10"},
        {"restaurant_id": "REST05", "restaurant_name": "Wok & Roll Kitchen", "city": "Bengaluru", "zone": "Koramangala", "cuisine_type": "Chinese", "price_tier": "Budget", "prep_sla_minutes": 14, "is_cloud_kitchen": "Y", "partner_since": "2023-08-05"},
        {"restaurant_id": "REST06", "restaurant_name": "GreenBowl Organics", "city": "Mumbai", "zone": "Powai", "cuisine_type": "Healthy Bowls", "price_tier": "Premium", "prep_sla_minutes": 12, "is_cloud_kitchen": "Y", "partner_since": "2024-04-12"},
        {"restaurant_id": "REST07", "restaurant_name": "Dilli Darbar Tandoor", "city": "Delhi NCR", "zone": "Connaught Place", "cuisine_type": "North Indian", "price_tier": "Mid-Range", "prep_sla_minutes": 22, "is_cloud_kitchen": "N", "partner_since": "2022-05-18"},
        {"restaurant_id": "REST08", "restaurant_name": "Deccan Nizam Kitchen", "city": "Hyderabad", "zone": "Banjara Hills", "cuisine_type": "Biryani", "price_tier": "Premium", "prep_sla_minutes": 21, "is_cloud_kitchen": "N", "partner_since": "2022-09-09"},
        {"restaurant_id": "REST09", "restaurant_name": "Madras Filter Cafe", "city": "Bengaluru", "zone": "Jayanagar", "cuisine_type": "South Indian", "price_tier": "Budget", "prep_sla_minutes": 10, "is_cloud_kitchen": "N", "partner_since": "2023-01-25"},
        {"restaurant_id": "REST10", "restaurant_name": "BurgerCraft Co.", "city": "Mumbai", "zone": "Andheri West", "cuisine_type": "Pizza & Burgers", "price_tier": "Budget", "prep_sla_minutes": 15, "is_cloud_kitchen": "Y", "partner_since": "2024-02-14"},
        {"restaurant_id": "REST11", "restaurant_name": "Saffron & Clay", "city": "Delhi NCR", "zone": "Saket", "cuisine_type": "North Indian", "price_tier": "Premium", "prep_sla_minutes": 24, "is_cloud_kitchen": "N", "partner_since": "2023-07-01"},
        {"restaurant_id": "REST12", "restaurant_name": "Dragon Flame Express", "city": "Hyderabad", "zone": "Gachibowli", "cuisine_type": "Chinese", "price_tier": "Budget", "prep_sla_minutes": 15, "is_cloud_kitchen": "Y", "partner_since": "2024-05-03"},
        {"restaurant_id": "REST13", "restaurant_name": "Sweet Crumb Bakery", "city": "Bengaluru", "zone": "HSR Layout", "cuisine_type": "Desserts", "price_tier": "Mid-Range", "prep_sla_minutes": 11, "is_cloud_kitchen": "N", "partner_since": "2023-10-19"},
        {"restaurant_id": "REST14", "restaurant_name": "Bombay Street Wok", "city": "Mumbai", "zone": "Lower Parel", "cuisine_type": "Chinese", "price_tier": "Mid-Range", "prep_sla_minutes": 16, "is_cloud_kitchen": "Y", "partner_since": "2023-12-01"},
        {"restaurant_id": "REST15", "restaurant_name": "FitFuel Kitchen", "city": "Delhi NCR", "zone": "Noida Sec 18", "cuisine_type": "Healthy Bowls", "price_tier": "Mid-Range", "prep_sla_minutes": 13, "is_cloud_kitchen": "Y", "partner_since": "2024-06-11"},
        {"restaurant_id": "REST16", "restaurant_name": "Charminar Spice Hub", "city": "Hyderabad", "zone": "Jubilee Hills", "cuisine_type": "Biryani", "price_tier": "Mid-Range", "prep_sla_minutes": 19, "is_cloud_kitchen": "N", "partner_since": "2023-04-08"},
        {"restaurant_id": "REST17", "restaurant_name": "Gelato & Waffle Co.", "city": "Mumbai", "zone": "Colaba", "cuisine_type": "Desserts", "price_tier": "Premium", "prep_sla_minutes": 12, "is_cloud_kitchen": "N", "partner_since": "2024-03-22"},
        {"restaurant_id": "REST18", "restaurant_name": "Capital Slice House", "city": "Delhi NCR", "zone": "Rajouri Garden", "cuisine_type": "Pizza & Burgers", "price_tier": "Budget", "prep_sla_minutes": 16, "is_cloud_kitchen": "Y", "partner_since": "2023-09-14"},
        {"restaurant_id": "REST19", "restaurant_name": "Udupi Tiffin Express", "city": "Bengaluru", "zone": "Whitefield", "cuisine_type": "South Indian", "price_tier": "Budget", "prep_sla_minutes": 11, "is_cloud_kitchen": "N", "partner_since": "2022-12-05"},
        {"restaurant_id": "REST20", "restaurant_name": "Royal Kebab Factory", "city": "Hyderabad", "zone": "Kondapur", "cuisine_type": "North Indian", "price_tier": "Mid-Range", "prep_sla_minutes": 20, "is_cloud_kitchen": "N", "partner_since": "2023-11-17"},
    ]


def build_customers(rng: random.Random) -> list[dict]:
    cities = ["Bengaluru", "Hyderabad", "Mumbai", "Delhi NCR"]
    segments = ["Regular", "Gold", "New", "Corporate"]
    weights = [0.45, 0.25, 0.20, 0.10]
    customers = []
    base_date = datetime(2023, 1, 1)
    for idx in range(1, 151):
        cid = f"CUST{idx:04d}"
        customers.append({
            "customer_id": cid,
            "customer_segment": rng.choices(segments, weights=weights, k=1)[0],
            "city": cities[(idx - 1) % len(cities)],
            "signup_date": (base_date + timedelta(days=rng.randint(0, 1200))).strftime("%Y-%m-%d"),
        })
    return customers


def build_riders(rng: random.Random) -> list[dict]:
    cities = ["Bengaluru", "Hyderabad", "Mumbai", "Delhi NCR"]
    vehicles = ["Bike", "Scooter", "EV"]
    exp_bands = ["<6 Months", "6-18 Months", "18+ Months"]
    first_names = ["Aarav", "Vikram", "Rohan", "Karthik", "Suresh", "Deepak", "Manish", "Imran", "Nitin", "Arjun"]
    last_names = ["Sharma", "Verma", "Reddy", "Nair", "Patel", "Khan", "Yadav", "Joshi"]
    riders = []
    for idx in range(1, 41):
        rid = f"RDR{idx:03d}"
        vehicle = rng.choices(vehicles, weights=[0.50, 0.30, 0.20], k=1)[0]
        speed = {"Bike": 26.5, "Scooter": 23.0, "EV": 21.5}[vehicle] + rng.uniform(-2.0, 2.5)
        riders.append({
            "rider_id": rid,
            "rider_name": f"{rng.choice(first_names)} {rng.choice(last_names)}",
            "vehicle_type": vehicle,
            "experience_band": rng.choices(exp_bands, weights=[0.25, 0.45, 0.30], k=1)[0],
            "city": cities[(idx - 1) % len(cities)],
            "avg_speed_kmph": round(speed, 1),
        })
    return riders


def format_mixed_timestamp(dt: datetime, idx: int) -> str:
    mode = idx % 5
    if mode == 0:
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    if mode == 1:
        return dt.strftime("%d-%m-%Y %H:%M")
    if mode == 2:
        return dt.strftime("%Y/%m/%d %H:%M")
    if mode == 3:
        return dt.strftime("%d/%m/%Y %H:%M:%S")
    return dt.strftime("%Y-%m-%d %H:%M")


def dirty_city(city: str, idx: int) -> str:
    if idx % 37 == 0 and city == "Bengaluru":
        return "Bangalore "
    if idx % 41 == 0 and city == "Delhi NCR":
        return " delhi ncr "
    if idx % 43 == 0:
        return f" {city.lower()} "
    return city


def generate_orders(
    rng: random.Random,
    restaurants: list[dict],
    customers: list[dict],
    riders: list[dict],
) -> list[dict]:
    # Restaurant operational profiles: (base_delivery_min, base_rating, delay_propensity)
    rest_profiles = {
        "REST01": (31, 4.55, 0.22),
        "REST02": (35, 4.42, 0.30),
        "REST03": (39, 4.28, 0.38),
        "REST04": (28, 4.65, 0.16),
        "REST05": (44, 3.85, 0.52),
        "REST06": (26, 4.72, 0.14),
        "REST07": (47, 3.74, 0.58),
        "REST08": (36, 4.48, 0.32),
        "REST09": (24, 4.68, 0.12),
        "REST10": (33, 4.18, 0.33),
        "REST11": (49, 3.92, 0.56),
        "REST12": (30, 4.35, 0.24),
        "REST13": (25, 4.76, 0.11),
        "REST14": (38, 4.10, 0.42),
        "REST15": (29, 4.52, 0.19),
        "REST16": (42, 3.96, 0.46),
        "REST17": (27, 4.60, 0.17),
        "REST18": (37, 4.05, 0.40),
        "REST19": (23, 4.70, 0.10),
        "REST20": (45, 3.82, 0.54),
    }

    delay_causes = [
        "Traffic Congestion",
        "Kitchen Prep Delay",
        "Heavy Rain / Weather",
        "Rider Shortage",
        "Peak Hour Rush",
        "Long Distance",
    ]
    delay_weights = [0.30, 0.24, 0.15, 0.13, 0.12, 0.06]

    weather_options = ["Clear", "Cloudy", "Light Rain", "Heavy Rain"]
    traffic_options = ["Low", "Medium", "High", "Jam"]

    start_dt = datetime(2026, 9, 1, 8, 0)
    orders: list[dict] = []

    # Create 1,460 primary orders across 90 days (about 73 per restaurant)
    for i in range(1, 1461):
        rest = restaurants[(i - 1) % len(restaurants)]
        rid = rest["restaurant_id"]
        city = rest["city"]
        base_del, base_rat, delay_prob = rest_profiles[rid]

        city_customers = [c for c in customers if c["city"] == city]
        city_riders = [r for r in riders if r["city"] == city]
        cust = rng.choice(city_customers)
        rider = rng.choice(city_riders)

        day_offset = rng.randint(0, 89)
        hour = rng.choices(
            [8, 9, 12, 13, 14, 17, 19, 20, 21, 22, 23],
            weights=[0.04, 0.05, 0.14, 0.16, 0.09, 0.08, 0.14, 0.15, 0.09, 0.04, 0.02],
            k=1,
        )[0]
        minute = rng.randint(0, 59)
        order_dt = start_dt.replace(hour=0, minute=0) + timedelta(days=day_offset, hours=hour, minutes=minute)

        distance_km = round(rng.uniform(1.2, 11.5), 2)
        promised_time = int(round(rest["prep_sla_minutes"] + distance_km * 2.2 + rng.randint(2, 6)))
        promised_time = max(22, min(55, promised_time))

        # Order status (~4% cancelled)
        is_cancelled = rng.random() < 0.04
        order_status = "Cancelled" if is_cancelled else "Delivered"

        # Determine weather & traffic
        is_peak = hour in (13, 19, 20, 21)
        weather = rng.choices(weather_options, weights=[0.52, 0.24, 0.16, 0.08], k=1)[0]
        traffic = rng.choices(
            traffic_options,
            weights=[0.12, 0.35, 0.35, 0.18] if is_peak else [0.35, 0.42, 0.18, 0.05],
            k=1,
        )[0]

        if is_cancelled:
            actual_delivery = ""
            delay_cause = "Order Cancelled"
            rating_str = ""
            food_rating = ""
            delivery_rating = ""
        else:
            # Determine if delayed
            effective_delay_prob = delay_prob + (0.15 if is_peak else 0.0) + (0.20 if weather == "Heavy Rain" else 0.0)
            is_delayed = rng.random() < min(0.85, effective_delay_prob)

            if is_delayed:
                # Choose delay cause correlated with weather / traffic / distance
                if weather == "Heavy Rain" and rng.random() < 0.65:
                    cause = "Heavy Rain / Weather"
                elif traffic == "Jam" and rng.random() < 0.60:
                    cause = "Traffic Congestion"
                elif distance_km > 8.5 and rng.random() < 0.50:
                    cause = "Long Distance"
                else:
                    cause = rng.choices(delay_causes, weights=delay_weights, k=1)[0]

                extra_delay = rng.randint(5, 28)
                # Inject ~18 legitimate very long delivery times (95 - 220 min)
                if i % 82 == 0:
                    extra_delay = rng.randint(65, 165)
                actual_min = max(promised_time + 2, int(round(base_del + distance_km * 1.1 + extra_delay)))
            else:
                cause = "On Time"
                actual_min = max(14, int(round(promised_time - rng.randint(1, 10))))

            actual_delivery = str(actual_min)
            delay_cause = cause

            # Rating linked to delivery timeliness and restaurant baseline
            delay_delta = actual_min - promised_time
            rating_penalty = 0.0
            if delay_delta > 30:
                rating_penalty = 1.4
            elif delay_delta > 15:
                rating_penalty = 0.8
            elif delay_delta > 0:
                rating_penalty = 0.35

            raw_rating = base_rat - rating_penalty + rng.uniform(-0.35, 0.35)
            clamped_rating = round(max(1.0, min(5.0, raw_rating)), 1)
            rating_str = str(clamped_rating)
            food_rating = str(round(max(1.0, min(5.0, base_rat + rng.uniform(-0.4, 0.4))), 1))
            delivery_rating = str(round(max(1.0, min(5.0, clamped_rating + rng.uniform(-0.3, 0.3))), 1))

        # Order financials
        tier_base = {"Budget": 260, "Mid-Range": 480, "Premium": 820}[rest["price_tier"]]
        order_amount = round(tier_base * rng.uniform(0.65, 1.85), 2)
        discount = round(order_amount * rng.choice([0.0, 0.0, 0.10, 0.15, 0.20]), 2)
        delivery_fee = 0.0 if cust["customer_segment"] == "Gold" else round(20.0 + distance_km * 3.5, 2)

        orders.append({
            "order_id": f"ORD{i:06d}",
            "restaurant_id": rid,
            "customer_id": cust["customer_id"],
            "rider_id": rider["rider_id"],
            "order_timestamp": format_mixed_timestamp(order_dt, i),
            "city": dirty_city(city, i),
            "distance_km": str(distance_km),
            "order_amount_inr": str(order_amount),
            "discount_inr": str(discount),
            "delivery_fee_inr": str(delivery_fee),
            "promised_time_min": str(promised_time),
            "actual_delivery_min": actual_delivery,
            "delay_cause": delay_cause,
            "weather_condition": weather,
            "traffic_density": traffic,
            "order_status": "delivered" if (order_status == "Delivered" and i % 29 == 0) else order_status,
            "customer_rating": rating_str,
            "food_rating": food_rating,
            "delivery_rating": delivery_rating,
        })

    # --- Inject Test Case 1: Missing & invalid ratings ---
    missing_tokens = ["", "NA", "N/A", "null", "-"]
    missing_indices = [4, 17, 23, 38, 52, 64, 79, 91, 105, 118, 132, 147, 161, 174, 188,
                       203, 219, 234, 248, 263, 277, 291, 306, 321, 336, 352, 368, 384, 399,
                       415, 431, 447, 462, 478, 493, 509, 524, 540, 555, 571, 586, 602, 618,
                       633, 649, 664, 680, 695, 711, 727, 742, 758, 773, 789, 804, 820, 835,
                       851, 867, 882, 898, 913, 929, 944, 960, 975, 991, 1006, 1022, 1037,
                       1053, 1068, 1084, 1099, 1115, 1130, 1146, 1161, 1177, 1192, 1208, 1223,
                       1239, 1254, 1270, 1285, 1301, 1316, 1332, 1347, 1363, 1378, 1394, 1409]
    for k, idx in enumerate(missing_indices):
        if orders[idx]["order_status"].lower() == "delivered":
            orders[idx]["customer_rating"] = missing_tokens[k % len(missing_tokens)]

    # Out-of-range invalid ratings (4 records)
    invalid_rating_cases = [(28, "-1.5"), (144, "6.8"), (312, "9.0"), (518, "0.0")]
    for idx, bad_val in invalid_rating_cases:
        if orders[idx]["order_status"].lower() == "delivered":
            orders[idx]["customer_rating"] = bad_val

    # --- Inject Test Case 2: Very long & corrupt delivery times ---
    # Corrupt impossible values (will be rejected/quarantined during cleaning)
    corrupt_time_cases = [(61, "-15"), (193, "0"), (402, "999"), (785, "612")]
    for idx, bad_time in corrupt_time_cases:
        orders[idx]["order_status"] = "Delivered"
        orders[idx]["actual_delivery_min"] = bad_time
        orders[idx]["delay_cause"] = "System Error"

    # Explicit legitimate extreme delays (95 - 220 min, preserved with is_extreme_delay='Y')
    extreme_cases = [
        (87, "148", "Heavy Rain / Weather"),
        (214, "165", "Traffic Congestion"),
        (376, "132", "Rider Shortage"),
        (612, "195", "Heavy Rain / Weather"),
        (945, "210", "Kitchen Prep Delay"),
    ]
    for idx, mins, cause in extreme_cases:
        orders[idx]["order_status"] = "Delivered"
        orders[idx]["actual_delivery_min"] = mins
        orders[idx]["delay_cause"] = cause
        orders[idx]["customer_rating"] = "1.8"

    # Dirty delay_cause variants
    for idx in [15, 73, 129, 255, 488, 701, 892]:
        if orders[idx]["delay_cause"] == "Traffic Congestion":
            orders[idx]["delay_cause"] = "traffic jam"
        elif orders[idx]["delay_cause"] == "Kitchen Prep Delay":
            orders[idx]["delay_cause"] = "kitchen delay"

    # --- Inject Test Case 3: Duplicate orders & orphan FKs ---
    # 12 exact duplicate rows
    exact_dup_indices = [9, 24, 39, 54, 88, 120, 210, 340, 470, 600, 750, 910]
    for idx in exact_dup_indices:
        orders.append(dict(orders[idx]))

    # 3 whitespace/casing near-duplicate rows
    for idx in [150, 300, 450]:
        dup = dict(orders[idx])
        dup["order_id"] = f" {dup['order_id'].lower()} "
        orders.append(dup)

    # 2 conflicting duplicate order_ids (same order_id, slightly later corrected delivery time)
    for idx in [620, 810]:
        dup = dict(orders[idx])
        if dup["actual_delivery_min"].isdigit():
            dup["actual_delivery_min"] = str(int(dup["actual_delivery_min"]) + 3)
        orders.append(dup)

    # 2 orphan restaurant_id rows (will be quarantined)
    orphan_row_1 = dict(orders[10])
    orphan_row_1["order_id"] = "ORD999001"
    orphan_row_1["restaurant_id"] = "REST99"
    orphan_row_2 = dict(orders[20])
    orphan_row_2["order_id"] = "ORD999002"
    orphan_row_2["customer_id"] = "CUST9999"
    orders.extend([orphan_row_1, orphan_row_2])

    return orders


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    rng = random.Random(SEED)
    restaurants = build_restaurants()
    customers = build_customers(rng)
    riders = build_riders(rng)
    orders = generate_orders(rng, restaurants, customers, riders)

    write_csv(RAW_DIR / "restaurants_raw.csv", restaurants)
    write_csv(RAW_DIR / "customers_raw.csv", customers)
    write_csv(RAW_DIR / "riders_raw.csv", riders)
    write_csv(RAW_DIR / "orders_raw.csv", orders)

    print(
        f"Generated raw datasets in {RAW_DIR}: "
        f"{len(restaurants)} restaurants, {len(customers)} customers, "
        f"{len(riders)} riders, {len(orders)} raw order rows."
    )


if __name__ == "__main__":
    main()
