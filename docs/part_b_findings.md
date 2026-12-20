# Part B Findings — Where the Promise Breaks & Hypothesis Tests

## (a) Three Bottleneck Patterns & Gap to Fourth-Lowest Cell
The three worst-performing cells (`on_time_pct` ascending) are `Andheri | Evening` (`8.2627%`), `Koramangala | Evening` (`30.5785%`), and `Whitefield | Lunch` (`51.4986%`). The fourth-lowest cell is `Powai | Evening` (`70.1717%`), which is `70.1717 - 51.4986 = 18.6731` percentage points higher than `Whitefield | Lunch` and `70.1717 - 8.2627 = 61.9090` percentage points higher than `Andheri | Evening`.

## (b) Lowest Slices & Cluster-Level Masking
The lowest time band is `Evening` (`54.2256%`), the lowest category is `Fruits & Vegetables` (`62.8239%`), and the lowest cluster is `Andheri` (`64.9351%`). A cluster-level average alone would have hidden a pattern because averaging across all time bands blends severe pockets like `Andheri | Evening` (`8.2627%`) with faster bands in the same cluster, masking localized SLA failures.

## (c) Boundary Note: `on_time_pct` vs `on_time_pct_strict`
Standard `on_time_pct` (`77.9025%`, using `delivery_min <= 10`) is `77.9025 - 65.0905 = 12.8120` percentage points higher than `on_time_pct_strict` (`65.0905%`, using `delivery_min < 10`). "Within 10 minutes" must be written explicitly as `<= 10` or `< 10` because orders landing exactly at `10.0` minutes change SLA compliance depending on which side of the boundary is included.

## (d) Test 1 — Bottlenecks vs the Rest
For Test 1 (`alpha = 0.05`), `H0: mean(a) >= mean(b)` and `H1: mean(a) < mean(b)`, where `a` is non-bottleneck orders (`mean_a = 8.1374`) and `b` is the `1323` orders in the three bottleneck cells (`mean_b = 12.0907`). With `t = -52.8482`, `df = 1676.2445`, and `p_one_tail = 0.0000` (`< 0.05`), we reject `H0` (`test1_reject_h0=yes`). In this business, a Type I error would mean falsely flagging normal non-bottleneck operations as a SLA bottleneck and misallocating dispatch or staffing resources. Because the three cells were picked specifically after seeing they looked worst in the cell table, the p-value overstates the evidence relative to a pre-specified, fair coin-toss test.

## (e) Test 2 — Control Comparison (Thane vs Powai)
For Test 2 (`alpha = 0.05`), `H0: mean(a) >= mean(b)` and `H1: mean(a) < mean(b)`, where `a` is Thane (`mean_a = 8.2602`) and `b` is Powai (`mean_b = 8.3104`). With `t = -0.6139`, `df = 2882.7790`, and `p_one_tail = 0.2697` (`>= 0.05`), we fail to reject `H0` (`test2_reject_h0=no`). Failing to reject `H0` is not proof that Thane and Powai have equal true delivery times—it only means the sample does not provide enough evidence under a one-tailed test at `alpha = 0.05` that Thane is faster—and a Type II error here would mean missing a real speed advantage in Thane over Powai.

## (f) Correlation, Not Causation
A cell-level SLA drop shows where the promise breaks rather than why because grouping by `cluster | band` is observational correlation, not causation; a lurking variable such as `distance_km`, `items`, or `riders_per_open_order` could be driving the slower deliveries.