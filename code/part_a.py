import sys
sys.path.insert(0, ".")
import os
import pandas as pd
import helpers

def clean_cluster(val):
    if pd.isna(val):
        return val
    key = str(val).strip().lower()
    mapping = {
        "andheri": "Andheri",
        "andheri w": "Andheri",
        "powai": "Powai",
        "thane": "Thane",
        "koramangala": "Koramangala",
        "kormangala": "Koramangala",
        "whitefield": "Whitefield",
        "white field": "Whitefield",
        "hsr": "HSR Layout",
        "hsr layout": "HSR Layout",
    }
    return mapping.get(key, str(val).strip())


def clean_category(val):
    if pd.isna(val):
        return val
    s = str(val).strip().lower().replace("and", "&")
    return s.title()


def extract_hour(ts_val):
    return int(str(ts_val)[11:13])


def hour_to_band(hour):
    if 6 <= hour <= 10:
        return "Morning"
    if 11 <= hour <= 14:
        return "Lunch"
    if 15 <= hour <= 18:
        return "Afternoon"
    if 19 <= hour <= 22:
        return "Evening"
    return ""


def main():
    os.makedirs("outputs", exist_ok=True)

    df_raw = helpers.load_csv("data/orders_raw.csv")
    raw_rows = len(df_raw)

    # Rule 1: Duplicates (keep first occurrence, preserve order)
    df_dedup = helpers.drop_exact_duplicates(df_raw).copy()
    rows_after_dedupe = len(df_dedup)
    duplicate_rows = raw_rows - rows_after_dedupe

    # Rule 2: Count defects after dedupe and before any replacement
    blank_delivery_min = int(df_dedup["delivery_min"].isna().sum())
    impossible_delivery = int((df_dedup["delivery_min"].notna() & (df_dedup["delivery_min"] > 90)).sum())
    impossible_distance = int((df_dedup["distance_km"].notna() & (df_dedup["distance_km"] > 10)).sum())
    distinct_cluster_spellings_before = helpers.count_distinct(df_dedup["cluster"])
    distinct_category_spellings_before = helpers.count_distinct(df_dedup["category"])

    # Compute medians of valid values on de-duplicated table before replacing anything
    valid_delivery = df_dedup.loc[
        df_dedup["delivery_min"].notna() & (df_dedup["delivery_min"] <= 90), "delivery_min"
    ]
    valid_distance = df_dedup.loc[
        df_dedup["distance_km"].notna() & (df_dedup["distance_km"] <= 10), "distance_km"
    ]
    median_valid_delivery = float(valid_delivery.median())
    median_valid_distance = float(valid_distance.median())

    # Rule 3: Standardise text
    df_dedup["cluster"] = df_dedup["cluster"].map(clean_cluster)
    df_dedup["category"] = df_dedup["category"].map(clean_category)
    distinct_cluster_after = helpers.count_distinct(df_dedup["cluster"])
    distinct_category_after = helpers.count_distinct(df_dedup["category"])

    # Rule 4: Replace impossible values with medians computed above
    df_dedup.loc[df_dedup["delivery_min"].notna() & (df_dedup["delivery_min"] > 90), "delivery_min"] = median_valid_delivery
    df_dedup.loc[df_dedup["distance_km"].notna() & (df_dedup["distance_km"] > 10), "distance_km"] = median_valid_distance

    # Rule 5: Drop rows with blank delivery_min
    df_clean = df_dedup.dropna(subset=["delivery_min"]).copy()
    rows_clean = len(df_clean)

    # Rule 6: Derived columns
    df_clean["order_date"] = pd.to_datetime(df_clean["order_ts"]).dt.normalize()
    df_clean["order_hour"] = df_clean["order_ts"].map(extract_hour)
    df_clean["band"] = df_clean["order_hour"].map(hour_to_band)
    df_clean["on_time"] = (df_clean["delivery_min"] <= 10).astype(int)
    df_clean["on_time_strict"] = (df_clean["delivery_min"] < 10).astype(int)
    df_clean["fruits_veg"] = (df_clean["category"] == "Fruits & Vegetables").astype(int)
    df_clean["evening_peak"] = (df_clean["band"] == "Evening").astype(int)

    distinct_order_dates = helpers.count_distinct(df_clean["order_date"])
    orders_mumbai = int((df_clean["city"] == "Mumbai").sum())
    orders_bengaluru = int((df_clean["city"] == "Bengaluru").sum())
    on_time_pct = float(df_clean["on_time"].mean() * 100.0)
    on_time_pct_strict = float(df_clean["on_time_strict"].mean() * 100.0)
    mean_delivery_min = float(df_clean["delivery_min"].mean())
    median_delivery_min = float(df_clean["delivery_min"].median())
    fruits_veg_orders = int(df_clean["fruits_veg"].sum())
    evening_peak_orders = int(df_clean["evening_peak"].sum())

    results = [
        ("raw_rows", raw_rows),
        ("duplicate_rows", duplicate_rows),
        ("rows_after_dedupe", rows_after_dedupe),
        ("blank_delivery_min", blank_delivery_min),
        ("impossible_delivery", impossible_delivery),
        ("impossible_distance", impossible_distance),
        ("distinct_cluster_spellings_before", distinct_cluster_spellings_before),
        ("distinct_category_spellings_before", distinct_category_spellings_before),
        ("distinct_cluster_after", distinct_cluster_after),
        ("distinct_category_after", distinct_category_after),
        ("median_valid_delivery", median_valid_delivery),
        ("median_valid_distance", median_valid_distance),
        ("rows_clean", rows_clean),
        ("distinct_order_dates", distinct_order_dates),
        ("orders_mumbai", orders_mumbai),
        ("orders_bengaluru", orders_bengaluru),
        ("on_time_pct", on_time_pct),
        ("on_time_pct_strict", on_time_pct_strict),
        ("mean_delivery_min", mean_delivery_min),
        ("median_delivery_min", median_delivery_min),
        ("fruits_veg_orders", fruits_veg_orders),
        ("evening_peak_orders", evening_peak_orders),
    ]

    out_path = "outputs/part_a_results.txt"
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        for key, val in results:
            f.write(f"{key}={helpers.fmt(val)}\n")

    with open(out_path, "r", encoding="utf-8") as f:
        print(f.read(), end="")


if __name__ == "__main__":
    main()