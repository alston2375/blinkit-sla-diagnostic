# Blinkit Delivery SLA KPI Tree

## KPI Tree (Plain Markdown)

* **North Star — On-Time Delivery Rate (`on_time_pct`)**: `77.9025%` (`delivery_min <= 10`) — **Owner:** Last-Mile Operations Lead
  * **Influencing Metric — Evening Peak Order Share (`evening_peak_orders / rows_clean`)**: `2757 / 8734 = 0.31566` (`31.57%`) — **Owner:** Demand & Slot Planning Lead
    * Higher concentration of orders during evening peak hours increases rider queue and dispatch congestion, which can pull `on_time_pct` down if evening capacity is tight.
  * **Influencing Metric — Fruits & Vegetables Order Share (`fruits_veg_orders / rows_clean`)**: `1891 / 8734 = 0.21651` (`21.65%`) — **Owner:** Dark Store Picking & Inventory Lead
    * Fresh produce picking and weighing can add store-level handling time, which shifts total delivery duration and affects whether orders finish in `<= 10` minutes.
  * **Influencing Metric — Mean Delivery Time (`mean_delivery_min`)**: `8.7362` minutes — **Owner:** Fleet & Dispatch Operations Lead
    * Lowering average delivery duration moves more orders under the 10-minute threshold, directly raising `on_time_pct`.
  * **Influencing Metric — Daily Order Volume (`rows_clean / distinct_order_dates`)**: `8734 / 28 = 311.9286` orders/day — **Owner:** Dark Store Capacity & Staffing Lead
    * Higher daily order volume increases picking and rider workload per store, which can reduce `on_time_pct` if staffing and rider availability do not scale with demand.
  * **Guardrail — Strict On-Time Delivery Rate (`on_time_pct_strict`)**: `65.0905%` (`delivery_min < 10`) — **Owner:** SLA Quality & Compliance Lead
    * Pushing `on_time_pct` by clustering deliveries right on the 10.0-minute boundary can leave `on_time_pct_strict` flat or declining even as the `<= 10` minute metric rises.
  * **Guardrail — Median Delivery Time (`median_delivery_min`)**: `9.0000` minutes — **Owner:** Fleet & Dispatch Operations Lead
    * Teams might prioritize fast, easy-to-reach orders to lift `on_time_pct` while letting typical or harder deliveries drift slower, pushing `median_delivery_min` upward.
  * **Guardrail — Blank Delivery Time Share (`blank_delivery_min / rows_after_dedupe`)**: `266 / 9000 = 0.02956` (`2.96%`) — **Owner:** Data & Telemetry Engineering Lead
    * Rushing dispatch or dropping/skipping completion logging during SLA pushes can increase missing `delivery_min` timestamps and distort reported SLA performance.

## Analytical Scope

This KPI tree is descriptive because it summarizes current observed performance and structural relationships in the cleaned data, while Part C adds prescriptive guidance by turning diagnostic findings into concrete operational actions and trade-offs to take.