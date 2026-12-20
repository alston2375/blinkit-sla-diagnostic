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
    df_clean["evening_peak"] = (df_clean["band"] == "Evening").astype(int)
    df_clean["fruits_veg"] = (df_clean["category"] == "Fruits & Vegetables").astype(int)
    return df_clean


def main():
    os.makedirs("outputs", exist_ok=True)
    df = build_clean_df()

    # C.1 Step 1: Correlation check across candidate predictors
    full_predictors = [
        "items",
        "distance_km",
        "evening_peak",
        "fruits_veg",
        "riders_per_open_order",
    ]
    corr_matrix = df[full_predictors].corr()
    corr_riders_evening_peak = float(corr_matrix.loc["riders_per_open_order", "evening_peak"])
    corr_items_distance = float(corr_matrix.loc["items", "distance_km"])

    # C.1 Step 2: Full OLS model (5 predictors)
    full_table, full_r2, _ = helpers.ols_report(df[full_predictors], df["delivery_min"])
    full_indexed = full_table
    full_model_r2 = float(full_r2)
    full_model_coef_evening_peak = float(full_indexed.loc["evening_peak", "coef"])
    full_model_coef_riders = float(full_indexed.loc["riders_per_open_order", "coef"])

    # C.1 Step 3: Final OLS model (dropping riders_per_open_order)
    final_predictors = ["items", "distance_km", "evening_peak", "fruits_veg"]
    final_table, final_r2, final_n = helpers.ols_report(df[final_predictors], df["delivery_min"])

    expected_order = ["intercept", "items", "distance_km", "evening_peak", "fruits_veg"]
    final_indexed = final_table.loc[expected_order]
    final_csv = final_indexed.reset_index()
    final_csv.columns = ["term", "coef", "std_err", "t", "p_value"]
    final_csv.to_csv("outputs/part_c_regression.csv", index=False)
    model_n = int(final_n)
    model_r2 = float(final_r2)

    coef_intercept = float(final_indexed.loc["intercept", "coef"])
    p_intercept = float(final_indexed.loc["intercept", "p_value"])
    coef_items = float(final_indexed.loc["items", "coef"])
    p_items = float(final_indexed.loc["items", "p_value"])
    coef_distance_km = float(final_indexed.loc["distance_km", "coef"])
    p_distance_km = float(final_indexed.loc["distance_km", "p_value"])
    coef_evening_peak = float(final_indexed.loc["evening_peak", "coef"])
    p_evening_peak = float(final_indexed.loc["evening_peak", "p_value"])
    coef_fruits_veg = float(final_indexed.loc["fruits_veg", "coef"])
    p_fruits_veg = float(final_indexed.loc["fruits_veg", "p_value"])

    # C.2 Size the three candidate fixes (minutes saved across the 4 weeks)
    evening_peak_orders = int(df["evening_peak"].sum())
    fruits_veg_orders = int(df["fruits_veg"].sum())

    fixes = [
        ("evening_peak_capacity", float(coef_evening_peak * evening_peak_orders)),
        ("fruits_veg_picking", float(coef_fruits_veg * fruits_veg_orders)),
        ("shorter_radius_0_5km", float(coef_distance_km * 0.5 * model_n)),
    ]
    fixes_sorted = sorted(fixes, key=lambda x: x[1], reverse=True)

    # C.2 Residual check by cluster using df.apply(..., axis=1)
    def predict_row(row):
        return (
            coef_intercept
            + coef_items * row["items"]
            + coef_distance_km * row["distance_km"]
            + coef_evening_peak * row["evening_peak"]
            + coef_fruits_veg * row["fruits_veg"]
        )

    df["prediction"] = df.apply(predict_row, axis=1)
    df["residual"] = df["delivery_min"] - df["prediction"]

    resid_by_cluster = (
        df.groupby("cluster", as_index=False)["residual"]
        .mean()
        .sort_values("residual", ascending=False)
        .reset_index(drop=True)
    )
    resid_by_cluster.to_csv("outputs/part_c_residual_by_cluster.csv", index=False)

    flagged = sorted(
        resid_by_cluster.loc[resid_by_cluster["residual"] > 0.5, "cluster"].tolist()
    )
    clusters_flagged = "; ".join(flagged) if flagged else "none"
    top_residual_cluster = str(resid_by_cluster.loc[0, "cluster"])
    top_residual_cluster_mean = float(resid_by_cluster.loc[0, "residual"])

    results = [
        ("corr_riders_evening_peak", corr_riders_evening_peak),
        ("corr_items_distance", corr_items_distance),
        ("full_model_r2", full_model_r2),
        ("full_model_coef_evening_peak", full_model_coef_evening_peak),
        ("full_model_coef_riders", full_model_coef_riders),
        ("model_n", model_n),
        ("model_r2", model_r2),
        ("coef_intercept", coef_intercept),
        ("p_intercept", p_intercept),
        ("coef_items", coef_items),
        ("p_items", p_items),
        ("coef_distance_km", coef_distance_km),
        ("p_distance_km", p_distance_km),
        ("coef_evening_peak", coef_evening_peak),
        ("p_evening_peak", p_evening_peak),
        ("coef_fruits_veg", coef_fruits_veg),
        ("p_fruits_veg", p_fruits_veg),
        ("fix_rank_1", fixes_sorted[0][0]),
        ("fix_rank_1_minutes_saved", fixes_sorted[0][1]),
        ("fix_rank_2", fixes_sorted[1][0]),
        ("fix_rank_2_minutes_saved", fixes_sorted[1][1]),
        ("fix_rank_3", fixes_sorted[2][0]),
        ("fix_rank_3_minutes_saved", fixes_sorted[2][1]),
        ("clusters_flagged_residual_gt_0_5", clusters_flagged),
        ("top_residual_cluster", top_residual_cluster),
        ("top_residual_cluster_mean", top_residual_cluster_mean),
    ]

    out_path = "outputs/part_c_results.txt"
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        for key, val in results:
            formatted = val if isinstance(val, str) else helpers.fmt(val)
            f.write(f"{key}={formatted}\n")

    with open(out_path, "r", encoding="utf-8") as f:
        print(f.read(), end="")


if __name__ == "__main__":
    main()
