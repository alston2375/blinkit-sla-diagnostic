# Blinkit Delivery SLA Diagnostic

## Data Fingerprint

```
data/orders_raw.csv written: 9060 rows
```

## Part A Cleaning Rules & Rationale

1. **Duplicates (`drop_exact_duplicates`, keep first):** Exact duplicate rows are dropped because counting the same order twice inflates order volume and distorts SLA percentages.
2. **Count the defects (before replacement):** Defect counts are recorded after deduplication and before any replacement so the raw data quality issues are measured accurately without double-counting duplicates or masking impossible values.
3. **Standardise text (`cluster` and `category`):** Variant casings, spaces, and typos are mapped to canonical names so orders from the same zone or category are grouped together instead of split across separate labels.
4. **Impossible values (`delivery_min > 90`, `distance_km > 10`):** Out-of-range values are replaced with the median of valid values rather than dropped so usable order rows are retained without letting extreme recording errors skew averages.
5. **Blank delivery times (`dropna` on `delivery_min`):** Rows missing `delivery_min` are dropped rather than filled because delivery duration is the outcome variable needed to judge SLA compliance and filling it would fabricate SLA results.
6. **Derived columns:** Date, hour, time band, SLA flags (`on_time`, `on_time_strict`), and segment flags (`fruits_veg`, `evening_peak`) are derived once on the clean table so every downstream analysis uses the exact same fixed definitions.

**Note on medians computed before replacement:** Both `median_valid_delivery` (`9.0000`) and `median_valid_distance` (`1.8000`) were computed on the de-duplicated table using only valid rows (`delivery_min <= 90`, `distance_km <= 10`, excluding blanks) *before* replacing any impossible values.