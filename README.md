# Blinkit Delivery SLA Diagnostic

A reproducible Decision Pack investigating where Blinkit's 10-minute delivery promise breaks, why those delays happen, and which three operational fixes to fund first. All data is synthetic and generated locally; the generated `data/` folder is intentionally excluded from Git.

## Problem Statement
A single city-wide on-time percentage makes delivery performance look calmer than it is. This repository answers three core operational questions using one connected pipeline:
1. **Trust the extract:** Deduplicate, standardize spellings, handle missing/impossible values, and define KPI ownership (`docs/kpi_tree.md`, `docs/data_dictionary.md`).
2. **Locate real bottlenecks:** Isolate cluster, hour-band, and category breakdowns and test whether spikes are signal or four-week noise (`outputs/part_b_*.csv`, `docs/part_b_findings.md`).
3. **Prioritize fixes & govern AI:** Size three candidate interventions in minutes saved via regression, audit residuals, and document AI assistant grounding and verification (`outputs/part_c_*.csv`, `docs/part_c_findings.md`, `agent/`, `docs/chart_spec.md`, `docs/executive_memo.md`).

## Environment Setup
- Python 3.9+ with pinned versions in `requirements.txt` (`pandas`, `numpy`, `scipy`).
- Root data and helper modules: `generate_data.py` and `helpers.py`.

## Run Order
Always run from the repository root (`python code/part_a.py`, `python code/part_b.py`, `python code/part_c.py`). Running from inside `code/` will fail to resolve `helpers.py` and the local `data/` directory.

```bash
python code/part_a.py
python code/part_b.py
python code/part_c.py

## Fingerprint
data/orders_raw.csv written: 9060 rows

## Decision Pack Map
- `code/`: `part_a.py`, `part_b.py`, `part_c.py`
- `outputs/`: `fingerprint.txt`, `part_a_results.txt`, `part_b_results.txt`, `part_c_results.txt`, `part_b_band_table.csv`, `part_b_category_table.csv`, `part_b_cell_table.csv`, `part_b_cluster_table.csv`, `part_c_regression.csv`, `part_c_residual_by_cluster.csv`
- `docs/`: `kpi_tree.md`, `data_dictionary.md`, `part_b_findings.md`, `part_c_findings.md`, `chart_spec.md`, `executive_memo.md`
- `agent/`: `agent_spec.md`, `grounding_pack.md`, `baseline_run.md`, `run_1.md`, `verification_log.md`

## AI Assistance Note
An AI assistant helped draft, structure, and debug parts of the Python scripts (`code/part_a.py`, `code/part_b.py`, `code/part_c.py`) and organize repository documentation. Every metric reported in this repository comes from scripts executed locally on this repository and committed `outputs/` artifacts.