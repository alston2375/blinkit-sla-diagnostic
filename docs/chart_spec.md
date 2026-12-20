# Chart Specification — Blinkit 10-Minute SLA Diagnostic Dashboard

## Chart 1 — Bottleneck Cells vs. Fourth-Lowest Cell
- **Question answered:** Which cluster-and-band cells break the 10-minute promise most severely, and how wide is the gap to the next cell?
- **Chart type & rule:** Horizontal bar chart — justified by the **comparison** rule for categorical items (`cluster | band`).
- **Axes & units:** X-axis = On-time delivery rate (`%`, `delivery_min <= 10`); Y-axis = Cell (`cluster | band`).
- **Baseline:** Zero (`0%`). A non-zero baseline would create a lie factor above 1 and visually exaggerate the gap between `Andheri | Evening` and `Powai | Evening`.
- **Colour:** Colour-blind-friendly sequential orange-blue/slate palette (high saturation for the three bottleneck cells, muted grey-blue for the fourth-lowest benchmark); no rainbow palette.
- **Data table (from `outputs/part_b_results.txt`):**

| Cell | On-time % |
| --- | ---: |
| Andheri \| Evening | 8.2627 |
| Koramangala \| Evening | 30.5785 |
| Whitefield \| Lunch | 51.4986 |
| Powai \| Evening | 70.1717 |

## Chart 2 — Sized Candidate Fixes (4-Week Minutes Saved)
- **Question answered:** How many total delivery minutes could each candidate fix save across four weeks?
- **Chart type & rule:** Horizontal bar chart — justified by the **comparison** rule across three discrete interventions.
- **Axes & units:** X-axis = Estimated minutes saved (minutes over 4 weeks); Y-axis = Candidate fix key.
- **Baseline:** Zero (`0` minutes) so bar lengths remain strictly proportional to minutes saved (lie factor = 1).
- **Colour:** Single hue with saturation scaled by ordered magnitude, or one distinct colour-blind-friendly highlight hue for the top recommended operational fix (`evening_peak_capacity`) vs. muted slate for the others; no rainbow.
- **Data table (from `outputs/part_c_results.txt`):**

| Fix Key | Estimated Minutes Saved |
| --- | ---: |
| shorter_radius_0_5km | 9028.5037 |
| evening_peak_capacity | 7017.7456 |
| fruits_veg_picking | 2960.5123 |

## Chart 3 — Mean Delivery Time Comparison (Welch Tests)
- **Question answered:** How large are the mean delivery time gaps in the bottleneck comparison (Test 1) and the control comparison (Test 2)?
- **Chart type & rule:** Grouped bar chart — justified by the **comparison** rule contrasting two pairs of group means.
- **Axes & units:** X-axis = Comparison pair (`Test 1: Other vs Bottleneck`, `Test 2: Thane vs Powai`); Y-axis = Mean delivery time (`minutes`).
- **Baseline:** Zero (`0` minutes) so the difference between `8.1374` and `12.0907` minutes is not overstated relative to `8.2602` and `8.3104` minutes.
- **Colour:** Two colour-blind-friendly hues (blue for group `a`, vermilion/orange for group `b`) kept consistent across both pairs.
- **Data table (from `outputs/part_b_results.txt`):**

| Test | Group | Mean Delivery (min) |
| --- | --- | ---: |
| Test 1 | Other orders (`a`) | 8.1374 |
| Test 1 | Bottleneck orders (`b`) | 12.0907 |
| Test 2 | Thane (`a`) | 8.2602 |
| Test 2 | Powai (`b`) | 8.3104 |

## Dashboard Layout
The three charts sit on a single **tiled layout** (Chart 1 top-left spanning wider, Chart 2 top-right, Chart 3 bottom spanning full width) so nothing overlaps and executives can scan from *where* it breaks to *how much* fixes save to *whether differences are real*. **Chart 1 (`cluster | band`) acts as the cross-filter** for the others when an operator selects a cell to inspect its related delivery time and fix relevance. The reader gets one global **Cluster** dropdown filter at the top right (All, Andheri, Koramangala, Whitefield, Powai, Thane, HSR Layout).