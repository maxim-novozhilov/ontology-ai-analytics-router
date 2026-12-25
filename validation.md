# Validation Report

Status: **passed for the deterministic local pipeline**

Reproduce with Python 3.12 and seed 42. Run these commands from the repository root.

```bash
python3 data/generate_synthetic_data.py
python3 -m unittest discover -s tests -v
```

The local checks cover the 100 synthetic towers, the registry, diagnostic flags, exports and the questions below. The live LLM and generated tools are outside this validation. A capacity of zero means unknown capacity. An absent reading is stored as null.

## 1. Which data-quality issues appear in the snapshot?

Tool: `get_global_summary_report`

Result: 34 towers exceed rated CPH, 15 lack capacity data, 15 lack readings and 14 report fuel above known capacity. The synthetic audit records 50 filtered glitches, 3 ghost sites, 0 regional mismatches and 30 towers with alarm history. Duplicate IDs, missing coordinates, missing CPH, and efficiency warnings: 0.

## 2. How many towers are currently critical?

Tool: `count_sites`

Parameters: `{"filters": {"solver_priority": "critical"}}`

Result: **65 towers**.

## 3. How many towers are planned?

Tool: `count_sites`

Parameters: `{"filters": {"solver_priority": "planned"}}`

Result: **4 towers**.

## 4. Which towers are ghost sites?

Tool: `get_sites_list`

Parameters: `{"filters": {"data_flags": "ghost_site"}}`

Result: **SITE-0059, SITE-0085, SITE-0094**.

## 5. How many towers have missing tank-capacity data?

Tool: `get_global_summary_report`

Result: **15 towers** (`count_missing_capacity`).

## 6. Are there duplicate tower IDs in the accounting data?

Tool: `get_global_summary_report`

Result: **0 duplicate IDs** (`count_duplicate_ids`).

## 7. What discrepancies between accounting and visits were recorded for November 2025?

Tool: `get_regional_accounting_mismatch`

Parameters: `{"field": "month", "value": "2025-11"}`

Result: **No records** in the stored mismatch list for November 2025. The global audit also reports zero mismatches.

## 8. What did accounting report by region for November 2025?

Tool: `get_regional_accounting_summary`

Parameters: `{"match_field": "month", "match_value": "2025-11"}`

| Region | Consumption (L) | Cost (USD) | Delivered (L) | Sites |
|---|---:|---:|---:|---:|
| North Province | 372.5 | 558.8 | 391.1 | 17 |
| East Province | 1948.3 | 2922.4 | 2045.7 | 18 |
| Central District | 1179.7 | 1769.6 | 1238.7 | 26 |
| South Basin | 335.8 | 503.7 | 352.6 | 25 |
| West Highlands | 126.0 | 189.0 | 132.3 | 14 |

## 9. Which five towers have the largest tank capacity?

Tool: `get_top_sites`

Parameters: `{"filters": {}, "sort_by": "total_capacity_liters", "sort_order": "desc", "top_n": 5}`

Result: **SITE-0009, SITE-0014, SITE-0015, SITE-0019, SITE-0024**, each with **2,000 L** capacity.

## 10. Which tower has the highest historical fuel consumption?

Tool: `get_top_sites`

Parameters: `{"filters": {}, "sort_by": "historical_cph", "sort_order": "desc", "top_n": 1}`

Result: **SITE-0011**, South Basin, **5.90 CPH**.
