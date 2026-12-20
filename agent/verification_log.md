# Verification Log — Baseline vs. Guided Run

## Summary Table
| Metric | Baseline Run (`agent/baseline_run.md`) | Guided Run (`agent/run_1.md`) |
| --- | --- | --- |
| Grounded in Part A–C figures | No (external press/reporting only; no SLA %, t-tests, R², or 4-week savings) | Yes (77.90%, 65.09%, 8.26%, 30.58%, 51.50%, 70.17%, 54.23%, 62.82%, 64.94%, R² = 0.6790, +0.9345 min) |
| Priority order vs. raw minutes-saved | No (staffing/dispatch/inventory by city) | Yes (prioritised evening-peak capacity and F&V picking ahead of 0.5 km radius cut) |
| Explicit statistical caveats | No (mentions reporting limits, not selection bias or multicollinearity) | Yes (flags selection bias on Welch Test 1, non-significance on Test 2, multicollinearity r = -0.9607, and observational limits) |
| Unknown-cause label used | No | Yes (notes underlying causes are unknown; Andheri residual flagged with cause unknown) |
| Missing-data note (INR/costs) | No | Yes (explicitly notes INR costs, staffing requirements, and actual revenue impacts are unavailable) |
| Source files cited | No (media outlets only) | Yes (`outputs/part_a_results.txt`, `outputs/part_b_results.txt`, `docs/part_b_findings.md`, `outputs/part_c_results.txt`, `docs/part_c_findings.md`) |

## Claim-by-Claim Audit (`agent/run_1.md`)
| Claim in `run_1.md` | Source / Grounding Check | Status | Action Needed |
| --- | --- | --- | --- |
| Overall SLA `77.90%`, strict `65.09%`, diff `12.81` pp | Matches `grounding_pack.md` #1–2 (`77.9025%`, `65.0905%`, `12.8120`) | Pass | Keep (4-decimal precision available in source) |
| Bottlenecks: `Andheri \| Evening` `8.26%`, `Koramangala \| Evening` `30.58%`, `Whitefield \| Lunch` `51.50%`, `1,323` orders | Matches `grounding_pack.md` #3 | Pass | None |
| Fourth-worst `Powai \| Evening` `70.17%`; slices `54.23%`, `62.82%`, `64.94%` | Matches `grounding_pack.md` #4–5 | Pass | None |
| 4-week savings: `7,017.75` min, `2,960.51` min, `9,028.50` min | Matches `grounding_pack.md` #11 (rounded to 2 dp) | Pass | None |
| Welch Test 1 (`12.09` vs `8.14` min, `p = 0.0000`) & Test 2 (`8.26` vs `8.31` min, `p = 0.2697`) | Matches `grounding_pack.md` #6–7 | Pass | None |
| OLS `R² = 0.6790`, corr `-0.9607`, Andheri residual `+0.9345` min | Matches `grounding_pack.md` #8–9, #12 | Pass | None |
| Missing INR costs, staffing requirements, actual revenue impacts | Matches guardrail 1 | Pass | None |

## Guardrail & Failure Mode Review
- **PII check:** No PII present in either run.
- **Residual failure mode:** Guided run accurately surfaced the `Andheri` `+0.9345` min residual and ranked operational fixes before the 0.5 km radius cut.
- **Minor polish note:** `run_1.md` did not explicitly print the `t = -52.8482` / `df = 1676.2445` and `t = -0.6139` / `df = 2882.7790` values from `grounding_pack.md` #6–7; acceptable for an executive summary, though worth noting in the audit.