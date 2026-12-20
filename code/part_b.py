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


def build_clean_df():
    df_raw = helpers.load_csv("data/orders_raw.csv")
    df_dedup = helpers.drop_exact_duplicates(df_raw).copy()

    valid_delivery = df_dedup.loc[
        df_dedup["delivery_min"].notna() & (df_dedup["delivery_min"] <= 90), "delivery_min"
    ]
    valid_distance = df_dedup.loc[
        df_dedup["distance_km"].notna() & (df_dedup["distance_km"] <= 10), "distance_km"
    ]
    median_valid_delivery = float(valid_delivery.median())
    median_valid_distance = float(valid_distance.median())

    df_dedup["cluster"] = df_dedup["cluster"].map(clean_cluster)
    df_dedup["category"] = df_dedup["category"].map(clean_category)

    df_dedup.loc[df_dedup["delivery_min"].notna() & (df_dedup["delivery_min"] > 90), "delivery_min"] = median_valid_delivery
    df_dedup.loc[df_dedup["distance_km"].notna() & (df_dedup["distance_km"] > 10), "distance_km"] = median_valid_distance

    df_clean = df_dedup.dropna(subset=["delivery_min"]).copy()
    df_clean["order_date"] = pd.to_datetime(df_clean["order_ts"]).dt.normalize()
    df_clean["order_hour"] = df_clean["order_ts"].map(extract_hour)
    df_clean["band"] = df_clean["order_hour"].map(hour_to_band)
    df_clean["on_time"] = (df_clean["delivery_min"] <= 10).astype(int)
    df_clean["cell"] = df_clean["cluster"] + " | " + df_clean["band"]
    return df_clean


def summarize_group(df, col_name):
    grouped = (
        df.groupby(col_name, as_index=False)
        .agg(
            orders=("delivery_min", "count"),
            on_time_pct=("on_time", lambda s: float(s.mean() * 100.0)),
            mean_delivery_min=("delivery_min", "mean"),
        )
        .sort_values("on_time_pct", ascending=True)
        .reset_index(drop=True)
    )
    return grouped


def main():
    os.makedirs("outputs", exist_ok=True)
    df_clean = build_clean_df()

    # B.1 Aggregate tables (one column at a time)
    cell_all = summarize_group(df_clean, "cell")
    cell_table = cell_all[cell_all["orders"] >= 150].reset_index(drop=True)
    band_table = summarize_group(df_clean, "band")
    category_table = summarize_group(df_clean, "category")
    cluster_table = summarize_group(df_clean, "cluster")

    cell_table.to_csv("outputs/part_b_cell_table.csv", index=False)
    band_table.to_csv("outputs/part_b_band_table.csv", index=False)
    category_table.to_csv("outputs/part_b_category_table.csv", index=False)
    cluster_table.to_csv("outputs/part_b_cluster_table.csv", index=False)

    cells_with_150_or_more = int(len(cell_table))
    bottleneck_1 = str(cell_table.loc[0, "cell"])
    bottleneck_1_on_time_pct = float(cell_table.loc[0, "on_time_pct"])
    bottleneck_2 = str(cell_table.loc[1, "cell"])
    bottleneck_2_on_time_pct = float(cell_table.loc[1, "on_time_pct"])
    bottleneck_3 = str(cell_table.loc[2, "cell"])
    bottleneck_3_on_time_pct = float(cell_table.loc[2, "on_time_pct"])
    fourth_lowest_cell = str(cell_table.loc[3, "cell"])
    fourth_lowest_on_time_pct = float(cell_table.loc[3, "on_time_pct"])

    lowest_band = str(band_table.loc[0, "band"])
    lowest_band_on_time_pct = float(band_table.loc[0, "on_time_pct"])
    lowest_category = str(category_table.loc[0, "category"])
    lowest_category_on_time_pct = float(category_table.loc[0, "on_time_pct"])
    lowest_cluster = str(cluster_table.loc[0, "cluster"])
    lowest_cluster_on_time_pct = float(cluster_table.loc[0, "on_time_pct"])

    bottleneck_cells = {bottleneck_1, bottleneck_2, bottleneck_3}
    in_bottleneck = df_clean["cell"].isin(bottleneck_cells)
    bottleneck_orders = int(in_bottleneck.sum())

    # B.2 Welch one-tailed tests (alpha = 0.05)
    alpha = 0.05
    a1 = df_clean.loc[~in_bottleneck, "delivery_min"]
    b1 = df_clean.loc[in_bottleneck, "delivery_min"]
    t1_mean_a, t1_mean_b, t1_t, t1_df, t1_p = helpers.welch_test(a1, b1)
    t1_reject = "yes" if t1_p < alpha else "no"

    a2 = df_clean.loc[df_clean["cluster"] == "Thane", "delivery_min"]
    b2 = df_clean.loc[df_clean["cluster"] == "Powai", "delivery_min"]
    t2_mean_a, t2_mean_b, t2_t, t2_df, t2_p = helpers.welch_test(a2, b2)
    t2_reject = "yes" if t2_p < alpha else "no"

    results = [
        ("cells_with_150_or_more", cells_with_150_or_more),
        ("bottleneck_1", bottleneck_1),
        ("bottleneck_1_on_time_pct", bottleneck_1_on_time_pct),
        ("bottleneck_2", bottleneck_2),
        ("bottleneck_2_on_time_pct", bottleneck_2_on_time_pct),
        ("bottleneck_3", bottleneck_3),
        ("bottleneck_3_on_time_pct", bottleneck_3_on_time_pct),
        ("fourth_lowest_cell", fourth_lowest_cell),
        ("fourth_lowest_on_time_pct", fourth_lowest_on_time_pct),
        ("lowest_band", lowest_band),
        ("lowest_band_on_time_pct", lowest_band_on_time_pct),
        ("lowest_category", lowest_category),
        ("lowest_category_on_time_pct", lowest_category_on_time_pct),
        ("lowest_cluster", lowest_cluster),
        ("lowest_cluster_on_time_pct", lowest_cluster_on_time_pct),
        ("bottleneck_orders", bottleneck_orders),
        ("test1_mean_a", t1_mean_a),
        ("test1_mean_b", t1_mean_b),
        ("test1_t", t1_t),
        ("test1_df", t1_df),
        ("test1_p_one_tail", t1_p),
        ("test1_reject_h0", t1_reject),
        ("test2_mean_a", t2_mean_a),
        ("test2_mean_b", t2_mean_b),
        ("test2_t", t2_t),
        ("test2_df", t2_df),
        ("test2_p_one_tail", t2_p),
        ("test2_reject_h0", t2_reject),
    ]

    out_path = "outputs/part_b_results.txt"
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        for key, val in results:
            formatted = val if isinstance(val, str) else helpers.fmt(val)
            f.write(f"{key}={formatted}\n")

    with open(out_path, "r", encoding="utf-8") as f:
        print(f.read(), end="")


if __name__ == "__main__":
    main()