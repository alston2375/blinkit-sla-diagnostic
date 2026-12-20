# Part C Findings — Drivers, Sized Fixes & Recommendation

## (a) Recommended Priority Order (vs. Pure Minutes-Saved Ranking)
By pure estimated minutes saved across the four weeks, the ranking from `outputs/part_c_results.txt` is:
1. `shorter_radius_0_5km` (`9028.5037` minutes saved)
2. `evening_peak_capacity` (`7017.7456` minutes saved)
3. `fruits_veg_picking` (`2960.5123` minutes saved)

For the regional operations director, however, the recommended execution priority differs from the raw ranking:
1. **Priority 1 — `evening_peak_capacity` (`7017.7456` minutes saved):** Directly targets the two worst bottleneck cells identified in Part B (`Andheri | Evening` at `8.2627%` on-time and `Koramangala | Evening` at `30.5785%` on-time, as well as the lowest overall band `Evening` at `54.2256%`). Adding rider capacity during evening peak is fast to pilot operationally without shrinking store coverage.
2. **Priority 2 — `fruits_veg_picking` (`2960.5123` minutes saved):** Addresses the lowest-performing category (`Fruits & Vegetables` at `62.8239%` on-time, adding `+1.5656` minutes per order, `p = 0.0000`). Although it saves fewer total minutes than shrinking the delivery radius, fixing dark-store picking is a localized process change that does not cut customer reach.
3. **Priority 3 — `shorter_radius_0_5km` (`9028.5037` minutes saved):** Even though it ranks first in estimated minutes saved (saving `9028.5037 - 7017.7456 = 2010.7581` more minutes than `evening_peak_capacity`), reducing the average delivery radius by `0.5 km` across all `8734` orders is a structural change that risks losing serviceable customers and revenue, so it should only be evaluated after operational capacity and picking fixes are deployed.

## (b) Full Model vs. Final Model (Multicollinearity on `riders_per_open_order`)
In the correlation check, `riders_per_open_order` and `evening_peak` have a correlation of `-0.9607` (far exceeding `0.70` in absolute value), whereas `items` and `distance_km` are nearly uncorrelated at `-0.0158`. Because `riders_per_open_order` is almost a mirror image of `evening_peak`, the full 5-predictor model (`R² = 0.6792`) produces a counterintuitive positive coefficient on `riders_per_open_order` (`+0.2662`) alongside `evening_peak` (`+2.7852`). Physically, having more riders per open order should make deliveries faster (a negative coefficient), not slower; that wrong-looking sign is a classic symptom of multicollinearity. Dropping `riders_per_open_order`—which also follows demand rather than acting as a direct lever—leaves `R²` virtually unchanged at `0.6790` (a drop of only `0.6792 - 0.6790 = 0.0002`), giving a cleaner, more interpretable final model on `8734` orders.

## (c) Flagged Cluster & Model Limits
Only one cluster exceeds the `+0.5` minute residual threshold: **`Andheri`**, with a mean residual of **`+0.9345` minutes** (`top_residual_cluster=Andheri`, `top_residual_cluster_mean=0.9345`). A positive residual means actual deliveries in `Andheri` take nearly a full minute longer on average than the final model predicts from `items`, `distance_km`, `evening_peak`, and `fruits_veg`. This shows the limits of the regression model: something specific to `Andheri` (a lurking variable such as traffic congestion, dark-store layout, or local parking/elevator delays) is missing from the predictors.

## (d) Testing `evening_peak_capacity` as a Randomised A/B Experiment
To test the first fix (`evening_peak_capacity`) causally before a full rollout:
- **What is randomised:** Store-shift blocks (cluster × evening peak shifts) or eligible dark stores, assigned randomly rather than picking the worst-performing shifts.
- **Control and test groups:** Control shifts keep standard evening rider staffing; test shifts receive the added evening-peak rider capacity.
- **Metric:** Mean `delivery_min` (with on-time rate `delivery_min <= 10` tracked as the guardrail).
- **Hypotheses and alpha:** One-tailed Welch test at `alpha = 0.05` with `H0: mean(test) >= mean(control)` and `H1: mean(test) < mean(control)`.
- **Caveat:** Because the Part C regression is observational (correlation, not causation), the estimated `7017.7456` minutes saved assumes no confounding or diminishing returns—a randomised experiment is required to verify that adding riders actually reduces `delivery_min` in practice.