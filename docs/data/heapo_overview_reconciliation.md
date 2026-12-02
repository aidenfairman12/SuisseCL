# Reconciliation of the plan counts with HEAPO overview files (ISS-055)

Script: `swiss/validation/heapo_overview_reconcile.py`. Rule reconstructed from the plan: PV flag true, 15-minute time span covers all of 2023, 15-minute Total available, daily kWh_returned column available. The overview flags give a date span and whether a column exists anywhere in 2018 to 2024; they do not give 2023 coverage or non-zero exports.

| Step | Homes |
|---|---|
| PV flag true | 516 |
| ... 15-minute span covers 2023 | 380 |
| ... Total flag | 379 |
| ... daily kWh_returned flag | 371 |
| ... of these, heat-pump sub-meter flag | 0 |
| any_export_value_in_2023 (non-null days > 0) | 254 |
| any positive export in 2023 | 254 |
| export reported on >= 300 days | 160 |
| positive export on >= 300 days | 160 |
| no export value at all in 2023 | 117 |
| of the selected, 2023 coverage >= 0.95 | 311 |
| of the selected, HP sub-meter with 2023 coverage >= 0.95 (D2 screening) | 0 |
