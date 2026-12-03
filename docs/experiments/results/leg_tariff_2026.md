# The reference community at EKZ's 2026 prices

Written by `swiss/experiments/leg_tariff_2026.py` (EXP-034). Reference community: 30 homes, half with PV, 400 constructed communities. Draws measured, exports modeled (M-008), prices from EKZ's 2026 tariff sheets (SRC-021) and the BFE reference prices (SRC-019), with the stated Q4 cases of A-074. Median [5th, 95th percentile] across communities. The bill counts energy and grid use, as in A-068; surcharges and fixed charges are left out except in the last table.

## 2026 prices, Rp/kWh excluding VAT

| Quarter | Energy (EKZ Energie Erneuerbar) | Grid use 400ST | Grid use 400WP | Export payment |
|---|---|---|---|---|
| Q1 | 13.30 | 7.95 | 6.45 | 10.27 |
| Q2 | 9.00 | 7.95 | 6.45 | 6.00 |
| Q3 | 9.00 | 7.95 | 6.45 | 8.54 |
| Q4 | 13.30 | 7.95 | 6.45 | 10.27 or 6.00 |

The 2023 tariff (A-068): energy 10.35 / 11.45, grid use 4.70 / 7.60 Rp/kWh in low / high tariff hours.

## Saving, % of the community net bill (reconstruction: net)

| Tariff | Export price | Discount 40 % | Discount 20 % | Discount 0 % | Value per shared kWh at 40 %, Rp | Export-weighted price, Rp/kWh |
|---|---|---|---|---|---|---|
| 2023 tariff | 8 Rp/kWh (headline) | 4.99 [4.02, 6.26] | 3.83 [3.09, 4.81] | 2.68 [2.16, 3.36] | 5.81 [5.77, 5.84] | 8.00 [8.00, 8.00] |
| 2023 tariff | EKZ 2026, Q4 at the minimum | 5.23 [4.25, 6.49] | 4.09 [3.33, 5.06] | 2.94 [2.41, 3.63] | 6.15 [6.09, 6.22] | 7.50 [7.45, 7.53] |
| 2023 tariff | EKZ 2026, Q4 at the Q1 2026 price | 4.77 [3.90, 5.90] | 3.61 [2.98, 4.45] | 2.46 [2.05, 3.02] | 5.55 [5.42, 5.68] | 7.85 [7.75, 7.94] |
| 2026 tariff, grid 400ST | 8 Rp/kWh | 3.83 [3.06, 4.75] | 2.75 [2.18, 3.42] | 1.67 [1.30, 2.11] | 5.65 [5.46, 5.82] | 8.00 [8.00, 8.00] |
| 2026 tariff, grid 400ST | EKZ 2026, Q4 at the minimum | 4.02 [3.23, 4.94] | 2.95 [2.38, 3.64] | 1.89 [1.50, 2.32] | 6.00 [5.84, 6.14] | 7.50 [7.45, 7.53] |
| 2026 tariff, grid 400ST | EKZ 2026, Q4 at the Q1 2026 price | 3.64 [2.95, 4.48] | 2.57 [2.07, 3.16] | 1.49 [1.20, 1.84] | 5.39 [5.32, 5.46] | 7.85 [7.75, 7.94] |
| 2026 tariff, grid 400WP | EKZ 2026, Q4 at the minimum | 3.96 [3.17, 4.91] | 3.02 [2.41, 3.72] | 2.07 [1.64, 2.56] | 5.40 [5.24, 5.54] | 7.50 [7.45, 7.53] |
| 2026 tariff, grid 400WP | EKZ 2026, Q4 at the Q1 2026 price | 3.55 [2.86, 4.39] | 2.59 [2.09, 3.21] | 1.64 [1.31, 2.03] | 4.79 [4.72, 4.86] | 7.85 [7.75, 7.94] |

## Saving, % of the community net bill (reconstruction: shape)

| Tariff | Export price | Discount 40 % | Discount 20 % | Discount 0 % | Value per shared kWh at 40 %, Rp | Export-weighted price, Rp/kWh |
|---|---|---|---|---|---|---|
| 2023 tariff | 8 Rp/kWh (headline) | 5.20 [4.19, 6.49] | 3.99 [3.22, 4.98] | 2.79 [2.25, 3.48] | 5.81 [5.77, 5.83] | 8.00 [8.00, 8.00] |
| 2023 tariff | EKZ 2026, Q4 at the minimum | 5.43 [4.43, 6.70] | 4.25 [3.46, 5.23] | 3.06 [2.50, 3.75] | 6.15 [6.08, 6.21] | 7.50 [7.45, 7.53] |
| 2023 tariff | EKZ 2026, Q4 at the Q1 2026 price | 4.98 [4.06, 6.12] | 3.77 [3.09, 4.63] | 2.56 [2.13, 3.13] | 5.55 [5.43, 5.69] | 7.85 [7.75, 7.94] |
| 2026 tariff, grid 400ST | 8 Rp/kWh | 3.99 [3.17, 4.92] | 2.87 [2.27, 3.53] | 1.74 [1.34, 2.19] | 5.65 [5.46, 5.83] | 8.00 [8.00, 8.00] |
| 2026 tariff, grid 400ST | EKZ 2026, Q4 at the minimum | 4.17 [3.35, 5.12] | 3.07 [2.46, 3.77] | 1.96 [1.56, 2.41] | 5.99 [5.84, 6.14] | 7.50 [7.45, 7.53] |
| 2026 tariff, grid 400ST | EKZ 2026, Q4 at the Q1 2026 price | 3.79 [3.07, 4.65] | 2.68 [2.16, 3.28] | 1.55 [1.26, 1.92] | 5.40 [5.32, 5.47] | 7.85 [7.75, 7.94] |
| 2026 tariff, grid 400WP | EKZ 2026, Q4 at the minimum | 4.13 [3.29, 5.07] | 3.14 [2.50, 3.86] | 2.15 [1.71, 2.66] | 5.39 [5.24, 5.54] | 7.50 [7.45, 7.53] |
| 2026 tariff, grid 400WP | EKZ 2026, Q4 at the Q1 2026 price | 3.70 [2.98, 4.57] | 2.70 [2.17, 3.33] | 1.70 [1.37, 2.11] | 4.80 [4.72, 4.87] | 7.85 [7.75, 7.94] |

## Per home at a 40 % discount (net reconstruction)

| Tariff | Export price | Internal price, Rp/kWh | PV home, CHF a year | PV home, % of own net bill | Buyer, CHF a year | Buyer, % of own bill |
|---|---|---|---|---|---|---|
| 2023 tariff | 8 Rp/kWh (headline) | 9.00 [9.00, 9.00] | 36 [30, 44] | 5.82 [3.77, 11.72] | 80 [63, 105] | 4.77 [4.07, 5.51] |
| 2023 tariff | EKZ 2026, Q4 at the minimum | 8.75 [8.73, 8.77] | 39 [32, 47] | 5.86 [3.96, 11.16] | 85 [67, 111] | 5.01 [4.30, 5.80] |
| 2023 tariff | EKZ 2026, Q4 at the Q1 2026 price | 8.92 [8.88, 8.97] | 30 [23, 38] | 4.62 [3.18, 8.86] | 82 [64, 107] | 4.83 [4.17, 5.57] |
| 2026 tariff, grid 400ST | 8 Rp/kWh | 9.24 [9.14, 9.32] | 40 [33, 50] | 4.41 [2.95, 7.61] | 73 [57, 95] | 3.59 [3.03, 4.20] |
| 2026 tariff, grid 400ST | EKZ 2026, Q4 at the minimum | 9.06 [8.94, 9.18] | 45 [37, 54] | 4.65 [3.19, 7.72] | 76 [60, 99] | 3.73 [3.16, 4.36] |
| 2026 tariff, grid 400ST | EKZ 2026, Q4 at the Q1 2026 price | 9.37 [9.20, 9.51] | 37 [30, 45] | 3.97 [2.74, 6.61] | 71 [56, 93] | 3.51 [3.00, 4.08] |
| 2026 tariff, grid 400WP | EKZ 2026, Q4 at the minimum | 9.06 [8.94, 9.18] | 43 [35, 51] | 5.04 [3.37, 8.71] | 66 [52, 86] | 3.50 [2.96, 4.11] |
| 2026 tariff, grid 400WP | EKZ 2026, Q4 at the Q1 2026 price | 9.37 [9.20, 9.51] | 35 [29, 42] | 4.26 [2.87, 7.53] | 61 [48, 80] | 3.26 [2.79, 3.80] |

## Counting the surcharges in the bill (2026 tariff, grid 400ST, net reconstruction, discount 40 %)

Surcharges of 3.19 Rp/kWh are paid on every imported kWh with or without a community, so they change the bill, not the saving.

| Export price | Saving, % of energy and grid use | Saving, % of energy, grid use and surcharges |
|---|---|---|
| EKZ 2026, Q4 at the minimum | 4.02 [3.23, 4.94] | 3.39 [2.73, 4.13] |
| EKZ 2026, Q4 at the Q1 2026 price | 3.64 [2.95, 4.48] | 3.07 [2.50, 3.74] |
