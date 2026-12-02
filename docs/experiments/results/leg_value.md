# D4: LEG value at zero action, real HEAPO homes (constructed communities)

Median [5th, 95th percentile] over 200 draws per setting and station. Reconstruction method `net`, discount 40 % on the whole grid-use tariff of exchanged energy, internal price 9 Rp/kWh, export price 8 Rp/kWh, EKZ standard two-tier tariff (as Phase B). Exports are MODELED (M-008), communities are CONSTRUCTED (same weather station), the tariff and prices are ASSUMED.

## Headline: exchange and bill

| setting | station | exports as % of imports | exchange, % of imports | exchange, % of exported energy | community saving, % of gross import cost | saving, % of net bill (Phase B basis) | share of saving from energy-price spread, % |
|---|---|---|---|---|---|---|---|
| 10 homes, PV share asked 0.5 | 8jB | 43.35 [25.67, 65.17] | 11.79 [9.08, 14.36] | 27.28 [19.72, 41.07] | 4.20 [3.22, 5.09] | 5.27 [3.82, 7.12] | 53.69 [53.64, 53.74] |
| 10 homes, PV share asked 0.5 | Hg | 32.93 [21.79, 50.86] | 10.16 [7.31, 13.83] | 30.44 [20.48, 44.09] | 3.63 [2.62, 4.90] | 4.38 [3.03, 6.13] | 53.68 [53.64, 53.77] |
| 10 homes, PV share asked 1.0 | 8jB | 106.20 [71.48, 150.62] | 7.44 [5.94, 9.52] | 6.97 [4.53, 11.21] | 2.66 [2.11, 3.39] | 5.73 [3.98, 10.75] | 53.70 [53.66, 53.78] |
| 10 homes, PV share asked 1.0 | Hg | 82.88 [53.32, 117.83] | 6.17 [4.61, 7.74] | 7.46 [4.99, 11.21] | 2.20 [1.64, 2.74] | 3.74 [2.55, 5.77] | 53.72 [53.66, 53.92] |
| 100 homes, PV share asked 0.5 | 8jB | 38.99 [36.42, 41.45] | 12.64 [11.96, 13.22] | 32.24 [29.58, 35.61] | 4.50 [4.26, 4.71] | 5.57 [5.29, 5.79] | 53.68 [53.67, 53.69] |
| 100 homes, PV share asked 0.5 | Hg | 33.59 [31.67, 35.43] | 11.29 [10.75, 11.81] | 33.70 [30.72, 36.57] | 4.02 [3.83, 4.20] | 4.80 [4.61, 5.03] | 53.69 [53.68, 53.70] |
| 30 homes, PV share asked 0.5 | 8jB | 41.37 [31.76, 51.12] | 12.29 [10.87, 13.89] | 29.86 [24.17, 38.44] | 4.38 [3.88, 4.95] | 5.50 [4.75, 6.43] | 53.68 [53.66, 53.71] |
| 30 homes, PV share asked 0.5 | Hg | 34.11 [26.90, 42.61] | 11.06 [9.26, 12.27] | 31.84 [26.40, 40.59] | 3.92 [3.30, 4.35] | 4.70 [3.89, 5.41] | 53.69 [53.66, 53.73] |
| 30 homes, PV share asked 1.0 | 8jB | 106.89 [93.16, 121.56] | 8.53 [7.74, 9.21] | 7.93 [6.70, 9.38] | 3.05 [2.77, 3.28] | 6.46 [5.51, 7.79] | 53.70 [53.68, 53.72] |
| 30 homes, PV share asked 1.0 | Hg | 83.30 [71.53, 98.26] | 6.83 [6.30, 7.53] | 8.26 [7.00, 9.53] | 2.43 [2.23, 2.67] | 4.19 [3.59, 4.96] | 53.76 [53.69, 53.79] |

## Mismatch split (share of exported energy that finds no demand at the timescale)

Exchange under netting over a day, a month and a year against the 15-minute rule. Intraday = day netting minus 15-minute; day-to-day = month minus day; seasonal = year minus month. Percent of exported energy.

| setting | station | exchanged at 15 min, % of exports | intraday loss | day-to-day loss | seasonal loss |
|---|---|---|---|---|---|
| 10 homes, PV share asked 0.5 | 8jB | 27.28 [19.72, 41.07] | 44.13 [34.33, 53.45] | 6.81 [4.40, 9.00] | 21.07 [2.88, 39.74] |
| 10 homes, PV share asked 0.5 | Hg | 30.44 [20.48, 44.09] | 46.71 [37.54, 56.05] | 7.17 [4.01, 9.38] | 13.38 [0.29, 32.77] |
| 10 homes, PV share asked 1.0 | 8jB | 6.97 [4.53, 11.21] | 27.83 [20.53, 36.40] | 6.19 [4.85, 7.83] | 49.33 [33.39, 57.50] |
| 10 homes, PV share asked 1.0 | Hg | 7.46 [4.99, 11.21] | 32.19 [24.79, 41.65] | 6.87 [5.48, 8.33] | 50.86 [38.59, 60.19] |
| 100 homes, PV share asked 0.5 | 8jB | 32.24 [29.58, 35.61] | 44.22 [42.46, 45.76] | 7.38 [7.03, 8.00] | 16.06 [11.66, 19.93] |
| 100 homes, PV share asked 0.5 | Hg | 33.70 [30.72, 36.57] | 46.15 [44.92, 47.38] | 7.76 [6.52, 8.32] | 12.45 [10.17, 15.50] |
| 30 homes, PV share asked 0.5 | 8jB | 29.86 [24.17, 38.44] | 43.75 [38.49, 48.85] | 7.11 [5.51, 8.45] | 18.97 [8.36, 29.57] |
| 30 homes, PV share asked 0.5 | Hg | 31.84 [26.40, 40.59] | 46.26 [41.20, 50.56] | 7.79 [5.28, 9.13] | 13.48 [5.21, 22.90] |
| 30 homes, PV share asked 1.0 | 8jB | 7.93 [6.70, 9.38] | 27.01 [24.56, 29.36] | 6.46 [5.60, 7.30] | 51.94 [43.93, 57.47] |
| 30 homes, PV share asked 1.0 | Hg | 8.26 [7.00, 9.53] | 31.86 [28.27, 34.83] | 6.69 [6.04, 7.21] | 53.37 [49.35, 57.40] |

## Who gains (CHF per home and year; internal price 9 Rp/kWh)

| setting | station | PV home, CHF | buyer, CHF | buyer, % of own bill |
|---|---|---|---|---|
| 10 homes, PV share asked 0.5 | 8jB | 34.09 [23.44, 51.23] | 77.37 [55.86, 117.65] | 4.79 [3.70, 5.93] |
| 10 homes, PV share asked 0.5 | Hg | 30.42 [20.47, 41.95] | 72.69 [47.34, 113.47] | 4.41 [3.26, 5.68] |
| 100 homes, PV share asked 0.5 | 8jB | 41.45 [40.19, 43.02] | 83.80 [74.82, 94.94] | 4.92 [4.62, 5.17] |
| 100 homes, PV share asked 0.5 | Hg | 35.66 [34.54, 36.82] | 81.63 [72.41, 90.33] | 4.69 [4.45, 4.93] |
| 30 homes, PV share asked 0.5 | 8jB | 39.00 [31.68, 47.14] | 82.23 [68.27, 109.87] | 4.93 [4.31, 5.57] |
| 30 homes, PV share asked 0.5 | Hg | 33.64 [29.11, 38.44] | 78.98 [60.22, 98.06] | 4.59 [3.95, 5.19] |

## Sensitivities (communities of 30 homes, 50 % PV, both stations pooled)

| case | exchange, % of imports | community saving, % of gross import cost | PV home CHF | buyer CHF |
|---|---|---|---|---|
| reconstruction net | 11.58 [9.70, 13.63] | 4.13 [3.44, 4.85] | 36.12 [29.50, 44.75] | 80.53 [63.11, 105.74] |
| reconstruction shape | 12.02 [10.09, 14.17] | 4.28 [3.59, 5.03] | 37.97 [31.25, 46.86] | 83.30 [65.67, 109.18] |
| discount 40 % | 11.58 [9.70, 13.63] | 4.13 [3.44, 4.85] | 36.12 [29.50, 44.75] | 80.53 [63.11, 105.74] |
| discount 20 % | 11.58 [9.70, 13.63] | 3.17 [2.64, 3.73] | 31.75 [26.29, 38.94] | 58.01 [45.46, 76.17] |
| discount 0 % | 11.58 [9.70, 13.63] | 2.22 [1.85, 2.60] | 27.29 [22.72, 33.55] | 35.49 [27.81, 46.60] |
| discount 40 % on half of the grid tariff | 11.58 [9.70, 13.63] | 3.17 [2.64, 3.73] | 31.75 [26.29, 38.94] | 58.01 [45.46, 76.17] |
| internal price 6 Rp | 11.58 [9.70, 13.63] | 4.13 [3.44, 4.85] | -14.34 [-27.34, -3.01] | 130.87 [102.57, 171.51] |
| internal price 12 Rp | 11.58 [9.70, 13.63] | 4.13 [3.44, 4.85] | 86.39 [71.37, 106.69] | 30.36 [23.76, 39.94] |
