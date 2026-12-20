# Grounding Pack — Blinkit 10-Minute SLA Diagnostic

## 1. Grounding Data (Verified Project Outputs)
1. **Overall SLA compliance (`<= 10` min):** `on_time_pct = 77.9025%` (`outputs/part_a_results.txt`).
2. **Strict SLA compliance (`< 10` min):** `on_time_pct_strict = 65.0905%`, a difference of `12.8120` percentage points from `on_time_pct` (`outputs/part_a_results.txt`).
3. **Three bottleneck cells (lowest `on_time_pct`):** `Andheri | Evening` (`8.2627%`), `Koramangala | Evening` (`30.5785%`), and `Whitefield | Lunch` (`51.4986%`), totaling `1323` orders (`outputs/part_b_results.txt`).
4. **Fourth-lowest cell:** `Powai | Evening` (`70.1717%`), `18.6731` percentage points above `Whitefield | Lunch` (`outputs/part_b_results.txt`).
5. **Lowest single-dimension slices:** Band `Evening` (`54.2256%`), category `Fruits & Vegetables` (`62.8239%`), cluster `Andheri` (`64.9351%`) (`outputs/part_b_results.txt`).
6. **Welch Test 1 (non-bottleneck vs. bottleneck orders, `alpha = 0.05`):** `mean_a = 8.1374` min, `mean_b = 12.0907` min, `t = -52.8482`, `df = 1676.2445`, `p_one_tail = 0.0000`, `reject_h0 = yes` (`outputs/part_b_results.txt`).
7. **Welch Test 2 (control: Thane vs. Powai, `alpha = 0.05`):** `mean_a = 8.2602` min, `mean_b = 8.3104` min, `t = -0.6139`, `df = 2882.7790`, `p_one_tail = 0.2697`, `reject_h0 = no` (`outputs/part_b_results.txt`).
8. **Multicollinearity check:** `corr_riders_evening_peak = -0.9607` (exceeds `|0.70|`), while `corr_items_distance = -0.0158` (`outputs/part_c_results.txt`).
9. **Full vs. final OLS model (`n = 8734`):** Full 5-predictor model has `R² = 0.6792` with wrong-signed `riders_per_open_order` (`+0.2662`) and `evening_peak` (`+2.7852`); dropping `riders_per_open_order` yields final `R² = 0.6790` (`outputs/part_c_results.txt`).
10. **Final model key coefficients:** `intercept = 2.4396` (`p = 0.0000`), `items = 0.3472`, `fruits_veg = 1.5656` (`p = 0.0000`) (`outputs/part_c_results.txt`).
11. **Sized fixes (4-week minutes saved):** Rank 1 `shorter_radius_0_5km` (`9028.5037` min), Rank 2 `evening_peak_capacity` (`7017.7456` min), Rank 3 `fruits_veg_picking` (`2960.5123` min) (`outputs/part_c_results.txt`).
12. **Residual flag (`> +0.5` min):** Only `Andheri` is flagged, with mean residual `+0.9345` minutes (`outputs/part_c_results.txt`).

## 2. Decision Guidelines
1. **Never rank on one number alone:** Raw minutes saved (`shorter_radius_0_5km` first) ignores customer coverage and revenue risk; prioritise operational fixes (`evening_peak_capacity`, `fruits_veg_picking`) ahead of radius cuts.
2. **Apply significance and selection-bias checks:** A difference counts as statistically real only when `p_one_tail < 0.05`; failing to reject `H0` in Test 2 is not proof of equality, and Test 1's p-value overstates evidence because the three cells were chosen after seeing they looked worst.
3. **Drop redundant levers:** When correlation exceeds `|0.70|` and flips a sign (`riders_per_open_order` at `+0.2662` with `r = -0.9607`), drop the demand-following ratio and use the cleaner model (`R² = 0.6790`).
4. **Separate correlation from causation:** Observational cells and OLS fits cannot prove cause; recommend a randomised A/B test before rollout, and write "cause unknown" where cause is not established.