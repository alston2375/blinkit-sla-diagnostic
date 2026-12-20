# Executive Memo: Fixing Blinkit's 10-Minute Delivery Promise

**To:** Regional Operations Director, Mumbai & Bengaluru  
**From:** Analytics Team  
**Subject:** Priority Fixes for Evening Peak & Picking Bottlenecks

## Problem
Across the four-week cleaned sample of 8,734 orders, overall on-time delivery (`<= 10` min) is `77.9025%` (`65.0905%` strict `< 10` min). Performance drops sharply in three cells totaling `1,323` orders: `Andheri | Evening` (`8.2627%`), `Koramangala | Evening` (`30.5785%`), and `Whitefield | Lunch` (`51.4986%`), versus `70.1717%` in the fourth-lowest cell (`Powai | Evening`).

## Challenge
Two analytical issues prevent naive action. First, `riders_per_open_order` and `evening_peak` are nearly collinear (`r = -0.9607`), giving a wrong-signed rider coefficient (`+0.2662`) in the 5-predictor model (`R² = 0.6792`). Dropping `riders_per_open_order` yields a cleaner final model (`R² = 0.6790`). Second, these findings are observational: `Test 1` (`p = 0.0000`) overstates evidence because the three worst cells were picked post hoc, and `Andheri` still has an unexplained residual of `+0.9345` minutes (cause unknown).

## Resolution
Execute fixes in operational priority order rather than pure minutes saved:
1. **`evening_peak_capacity` (`7,017.75` min saved):** Add evening rider capacity first to address the two worst cells without cutting coverage.
2. **`fruits_veg_picking` (`2,960.51` min saved):** Fix `Fruits & Vegetables` picking (`+1.5656` min/order, `62.8239%` on-time).
3. **`shorter_radius_0_5km` (`9,028.50` min saved):** Hold as a last resort because cutting radius risks customer loss and revenue (cost in INR not available in dataset).

**Caveat:** Because correlation does not prove causation, the `7,017.75` minutes saved estimate could fall if unmeasured factors drive `Andheri`'s residual.  
**Next step:** Regional Operations Lead to launch a randomised evening-peak A/B shift test (`alpha = 0.05`) across eligible dark stores by **January 15, 2027**.