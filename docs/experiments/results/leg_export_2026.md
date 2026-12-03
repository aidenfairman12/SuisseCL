# E1: the reference community priced with EKZ's 2026 feed-in payment

Written by `swiss/experiments/leg_export_2026.py` (EXP-030). Reference community: 30 homes, half with PV, 400 constructed communities (two weather stations, 200 draws each). Exports modeled (M-008), draws measured, prices assumed. Median [5th, 95th percentile] across communities. Retail tariff unchanged (EKZ standard 2023, A-015).

## Quarterly export price, Rp/kWh

| Case | Q1 | Q2 | Q3 | Q4 |
|---|---|---|---|---|
| flat 8 Rp/kWh (reference, A-015) | 8.00 | 8.00 | 8.00 | 8.00 |
| flat 6 Rp/kWh (EKZ 2026 minimum, A-073) | 6.00 | 6.00 | 6.00 | 6.00 |
| EKZ 2026, Q4 at the 6 Rp minimum | 10.27 | 6.00 | 8.54 | 6.00 |
| EKZ 2026, Q4 at the Q1 2026 price | 10.27 | 6.00 | 8.54 | 10.27 |

BFE reference market price for solar 2026 (SRC-019): Q1 102.66, Q2 38.96, Q3 85.40 CHF/MWh; Q4 is published on 15 January 2027. EKZ pays the quarterly price, at least 6.00 Rp/kWh for PV under 30 kW (SRC-018, A-074).

## Where the exports and the exchange fall, % of the year (net reconstruction)

| Quarter | Exports | Exchanged at 15 min | Imports |
|---|---|---|---|
| Q1 | 11.31 [9.55, 12.94] | 20.07 [17.28, 22.67] | 36.45 [34.59, 38.23] |
| Q2 | 40.58 [38.77, 42.32] | 34.24 [32.31, 36.76] | 17.80 [16.79, 18.81] |
| Q3 | 39.88 [38.52, 41.38] | 31.41 [28.83, 34.28] | 12.52 [11.17, 13.99] |
| Q4 | 8.21 [6.94, 9.62] | 14.07 [11.96, 16.13] | 33.23 [31.86, 34.55] |

## Saving, % of the community net bill

### Reconstruction: net

| Case | Export-weighted price, Rp/kWh | Price of the shared kWh, Rp/kWh | Discount 40 % | Discount 20 % | Discount 0 % |
|---|---|---|---|---|---|
| flat 8 Rp/kWh (reference, A-015) | 8.00 [8.00, 8.00] | 8.00 [8.00, 8.00] | 4.99 [4.02, 6.26] | 3.83 [3.09, 4.81] | 2.68 [2.16, 3.36] |
| flat 6 Rp/kWh (EKZ 2026 minimum, A-073) | 6.00 [6.00, 6.00] | 6.00 [6.00, 6.00] | 6.38 [5.21, 7.79] | 5.29 [4.32, 6.45] | 4.19 [3.42, 5.10] |
| EKZ 2026, Q4 at the 6 Rp minimum | 7.50 [7.45, 7.53] | 7.66 [7.59, 7.71] | 5.23 [4.25, 6.49] | 4.09 [3.33, 5.06] | 2.94 [2.41, 3.63] |
| EKZ 2026, Q4 at the Q1 2026 price | 7.85 [7.75, 7.94] | 8.26 [8.13, 8.38] | 4.77 [3.90, 5.90] | 3.61 [2.98, 4.45] | 2.46 [2.05, 3.02] |

### Reconstruction: shape

| Case | Export-weighted price, Rp/kWh | Price of the shared kWh, Rp/kWh | Discount 40 % | Discount 20 % | Discount 0 % |
|---|---|---|---|---|---|
| flat 8 Rp/kWh (reference, A-015) | 8.00 [8.00, 8.00] | 8.00 [8.00, 8.00] | 5.20 [4.19, 6.49] | 3.99 [3.22, 4.98] | 2.79 [2.25, 3.48] |
| flat 6 Rp/kWh (EKZ 2026 minimum, A-073) | 6.00 [6.00, 6.00] | 6.00 [6.00, 6.00] | 6.65 [5.42, 8.08] | 5.50 [4.49, 6.68] | 4.36 [3.55, 5.29] |
| EKZ 2026, Q4 at the 6 Rp minimum | 7.50 [7.45, 7.53] | 7.66 [7.59, 7.71] | 5.43 [4.43, 6.70] | 4.25 [3.46, 5.23] | 3.06 [2.50, 3.75] |
| EKZ 2026, Q4 at the Q1 2026 price | 7.85 [7.75, 7.94] | 8.25 [8.12, 8.38] | 4.98 [4.06, 6.12] | 3.77 [3.09, 4.63] | 2.56 [2.13, 3.13] |

## Per home at a 40 % discount (net reconstruction)

| Case | Internal price, Rp/kWh | PV home, CHF a year | PV home, % of own net bill | Buyer, CHF a year | Buyer, % of own bill |
|---|---|---|---|---|---|
| flat 8 Rp/kWh (reference, A-015) | 9.00 [9.00, 9.00] | 36.00 [29.57, 44.46] | 5.82 [3.77, 11.72] | 80.49 [63.05, 105.28] | 4.77 [4.07, 5.51] |
| flat 6 Rp/kWh (EKZ 2026 minimum, A-073) | 8.00 [8.00, 8.00] | 59.70 [49.74, 71.09] | 7.95 [5.48, 12.72] | 97.19 [76.21, 127.15] | 5.76 [4.92, 6.66] |
| EKZ 2026, Q4 at the 6 Rp minimum | 8.75 [8.73, 8.77] | 38.87 [31.67, 47.47] | 5.86 [3.96, 11.16] | 84.98 [66.54, 110.84] | 5.01 [4.30, 5.80] |
| EKZ 2026, Q4 at the Q1 2026 price | 8.92 [8.88, 8.97] | 29.57 [23.48, 37.51] | 4.62 [3.18, 8.86] | 81.98 [64.39, 107.06] | 4.83 [4.17, 5.57] |
