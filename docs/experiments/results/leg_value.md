# D4: LEG value at zero action, real HEAPO homes (constructed communities)

Median [5th, 95th percentile] over 200 draws per setting and station. Reconstruction method `net`, discount 40 % on the whole grid-use tariff of exchanged energy, internal price 9 Rp/kWh, export price 8 Rp/kWh, EKZ standard two-tier tariff (as Phase B). Exports are MODELED (M-008), communities are CONSTRUCTED (same weather station), the tariff and prices are ASSUMED.

## Headline: exchange and bill

| setting | station | exports as % of imports | exchange, % of imports | exchange, % of exported energy | community saving, % of gross import cost | saving, % of net bill (Phase B basis) | share of saving from energy-price spread, % |
|---|---|---|---|---|---|---|---|
| 10 homes, PV share asked 0.5 | 8jB | 41.45 [24.58, 63.00] | 11.40 [8.59, 14.74] | 28.07 [20.07, 40.56] | 4.05 [3.08, 5.25] | 5.08 [3.62, 7.43] | 53.69 [53.64, 53.74] |
| 10 homes, PV share asked 0.5 | Hg | 32.93 [21.79, 50.86] | 10.16 [7.31, 13.83] | 30.44 [20.48, 44.09] | 3.63 [2.62, 4.90] | 4.38 [3.03, 6.13] | 53.68 [53.64, 53.77] |
| 10 homes, PV share asked 1.0 | 8jB | 102.35 [72.91, 143.55] | 7.45 [5.84, 9.74] | 7.53 [4.43, 10.89] | 2.66 [2.09, 3.48] | 5.47 [3.80, 9.87] | 53.70 [53.66, 53.77] |
| 10 homes, PV share asked 1.0 | Hg | 82.88 [53.32, 117.83] | 6.17 [4.61, 7.74] | 7.46 [4.99, 11.21] | 2.20 [1.64, 2.74] | 3.74 [2.55, 5.77] | 53.72 [53.66, 53.92] |
| 100 homes, PV share asked 0.5 | 8jB | 37.09 [34.37, 39.26] | 12.47 [11.84, 13.25] | 33.68 [31.00, 37.09] | 4.44 [4.22, 4.71] | 5.42 [5.16, 5.73] | 53.68 [53.67, 53.69] |
| 100 homes, PV share asked 0.5 | Hg | 33.59 [31.67, 35.43] | 11.29 [10.75, 11.81] | 33.70 [30.72, 36.57] | 4.02 [3.83, 4.20] | 4.80 [4.61, 5.03] | 53.69 [53.68, 53.70] |
| 30 homes, PV share asked 0.5 | 8jB | 40.39 [31.35, 51.71] | 12.18 [10.72, 13.85] | 29.47 [24.39, 39.15] | 4.34 [3.82, 4.94] | 5.41 [4.67, 6.44] | 53.68 [53.66, 53.71] |
| 30 homes, PV share asked 0.5 | Hg | 34.11 [26.90, 42.61] | 11.06 [9.26, 12.27] | 31.84 [26.40, 40.59] | 3.92 [3.30, 4.35] | 4.70 [3.89, 5.41] | 53.69 [53.66, 53.73] |
| 30 homes, PV share asked 1.0 | 8jB | 104.02 [91.27, 118.58] | 8.45 [7.39, 9.14] | 8.14 [6.46, 9.43] | 3.01 [2.64, 3.26] | 6.18 [5.41, 7.25] | 53.71 [53.69, 53.73] |
| 30 homes, PV share asked 1.0 | Hg | 83.30 [71.53, 98.26] | 6.83 [6.30, 7.53] | 8.26 [7.00, 9.53] | 2.43 [2.23, 2.67] | 4.19 [3.59, 4.96] | 53.76 [53.69, 53.79] |

## Mismatch split (share of exported energy that finds no demand at the timescale)

Exchange under netting over a day, a month and a year against the 15-minute rule. Intraday = day netting minus 15-minute; day-to-day = month minus day; seasonal = year minus month. Percent of exported energy.

| setting | station | exchanged at 15 min, % of exports | intraday loss | day-to-day loss | seasonal loss |
|---|---|---|---|---|---|
| 10 homes, PV share asked 0.5 | 8jB | 28.07 [20.07, 40.56] | 44.04 [35.95, 53.80] | 6.96 [4.18, 9.23] | 18.83 [2.80, 37.50] |
| 10 homes, PV share asked 0.5 | Hg | 30.44 [20.48, 44.09] | 46.71 [37.54, 56.05] | 7.17 [4.01, 9.38] | 13.38 [0.29, 32.77] |
| 10 homes, PV share asked 1.0 | 8jB | 7.53 [4.43, 10.89] | 28.20 [20.64, 35.87] | 6.28 [4.90, 7.83] | 50.30 [35.18, 58.39] |
| 10 homes, PV share asked 1.0 | Hg | 7.46 [4.99, 11.21] | 32.19 [24.79, 41.65] | 6.87 [5.48, 8.33] | 50.86 [38.59, 60.19] |
| 100 homes, PV share asked 0.5 | 8jB | 33.68 [31.00, 37.09] | 44.84 [43.47, 46.33] | 7.58 [6.89, 8.05] | 13.78 [10.36, 17.24] |
| 100 homes, PV share asked 0.5 | Hg | 33.70 [30.72, 36.57] | 46.15 [44.92, 47.38] | 7.76 [6.52, 8.32] | 12.45 [10.17, 15.50] |
| 30 homes, PV share asked 0.5 | 8jB | 29.47 [24.39, 39.15] | 44.09 [38.91, 48.33] | 7.20 [5.45, 8.50] | 18.80 [8.45, 28.96] |
| 30 homes, PV share asked 0.5 | Hg | 31.84 [26.40, 40.59] | 46.26 [41.20, 50.56] | 7.79 [5.28, 9.13] | 13.48 [5.21, 22.90] |
| 30 homes, PV share asked 1.0 | 8jB | 8.14 [6.46, 9.43] | 27.65 [24.77, 30.33] | 6.68 [5.83, 7.34] | 53.17 [45.93, 57.13] |
| 30 homes, PV share asked 1.0 | Hg | 8.26 [7.00, 9.53] | 31.86 [28.27, 34.83] | 6.69 [6.04, 7.21] | 53.37 [49.35, 57.40] |

## Who gains (CHF per home and year; internal price 9 Rp/kWh)

| setting | station | PV home, CHF | buyer, CHF | buyer, % of own bill |
|---|---|---|---|---|
| 10 homes, PV share asked 0.5 | 8jB | 33.07 [21.85, 48.87] | 77.42 [54.29, 115.73] | 4.69 [3.50, 5.96] |
| 10 homes, PV share asked 0.5 | Hg | 30.42 [20.47, 41.95] | 72.69 [47.34, 113.47] | 4.41 [3.26, 5.68] |
| 100 homes, PV share asked 0.5 | 8jB | 41.23 [39.92, 42.90] | 82.51 [73.99, 93.16] | 4.83 [4.54, 5.16] |
| 100 homes, PV share asked 0.5 | Hg | 35.66 [34.54, 36.82] | 81.63 [72.41, 90.33] | 4.69 [4.45, 4.93] |
| 30 homes, PV share asked 0.5 | 8jB | 38.69 [31.49, 47.15] | 82.03 [68.37, 109.32] | 4.87 [4.28, 5.60] |
| 30 homes, PV share asked 0.5 | Hg | 33.64 [29.11, 38.44] | 78.98 [60.22, 98.06] | 4.59 [3.95, 5.19] |

## Sensitivities (communities of 30 homes, 50 % PV, both stations pooled)

| case | exchange, % of imports | community saving, % of gross import cost | PV home CHF | buyer CHF |
|---|---|---|---|---|
| reconstruction net | 11.52 [9.70, 13.58] | 4.11 [3.44, 4.83] | 36.00 [29.57, 44.46] | 80.49 [63.05, 105.28] |
| reconstruction shape | 11.99 [10.09, 14.10] | 4.27 [3.59, 5.01] | 37.80 [31.25, 46.62] | 83.54 [64.89, 108.61] |
| discount 40 % | 11.52 [9.70, 13.58] | 4.11 [3.44, 4.83] | 36.00 [29.57, 44.46] | 80.49 [63.05, 105.28] |
| discount 20 % | 11.52 [9.70, 13.58] | 3.16 [2.64, 3.71] | 31.58 [26.29, 38.22] | 57.98 [45.41, 75.84] |
| discount 0 % | 11.52 [9.70, 13.58] | 2.20 [1.85, 2.59] | 27.15 [22.72, 32.49] | 35.47 [27.76, 46.39] |
| discount 40 % on half of the grid tariff | 11.52 [9.70, 13.58] | 3.16 [2.64, 3.71] | 31.58 [26.29, 38.22] | 57.98 [45.41, 75.84] |
| internal price 6 Rp | 11.52 [9.70, 13.58] | 4.11 [3.44, 4.83] | -15.07 [-27.46, -2.84] | 130.61 [102.56, 170.88] |
| internal price 12 Rp | 11.52 [9.70, 13.58] | 4.11 [3.44, 4.83] | 86.36 [71.84, 106.45] | 30.29 [23.47, 39.90] |

## Export-price sensitivity (communities of 30 homes, 50 % PV, both stations pooled; A-073)

Net bill = import cost minus export price times exports, so the denominator falls as the export price rises. Internal price = midpoint of the export price and 10 Rp/kWh. The community total does not depend on the internal price; only the PV/buyer split does. Exports MODELED, prices ASSUMED. No registered source gives a 2026 EKZ feed-in rate, so no such case is shown (A-073).

| export price, Rp/kWh | discount, % | case | internal price, Rp/kWh | saving, % of net bill | share from price spread, % | PV home, CHF/yr | PV home, % of own net bill | buyer, CHF/yr | buyer, % of own bill |
|---|---|---|---|---|---|---|---|---|---|
| 4 | 40 |  | 7.0 | 7.61 [6.30, 9.20] | 72.58 [72.50, 72.67] | 83.06 [69.81, 99.24] | 9.43 [6.91, 13.46] | 113.90 [89.39, 149.01] | 6.75 [5.77, 7.81] |
| 4 | 20 |  | 7.0 | 6.56 [5.43, 7.94] | 84.11 [84.06, 84.17] | 78.56 [66.02, 93.47] | 8.91 [6.49, 12.89] | 91.38 [71.75, 119.57] | 5.42 [4.63, 6.26] |
| 4 | 0 |  | 7.0 | 5.52 [4.57, 6.68] | 100 | 74.23 [62.20, 88.62] | 8.38 [6.06, 12.20] | 68.89 [54.11, 90.12] | 4.08 [3.49, 4.72] |
| 6 | 40 | EKZ 2026 minimum for PV under 30 kW, base payment (SRC-018) | 8.0 | 6.38 [5.21, 7.79] | 65.55 [65.49, 65.64] | 59.70 [49.74, 71.09] | 7.95 [5.48, 12.72] | 97.19 [76.21, 127.15] | 5.76 [4.92, 6.66] |
| 6 | 20 | EKZ 2026 minimum for PV under 30 kW, base payment (SRC-018) | 8.0 | 5.29 [4.32, 6.45] | 79.19 [79.14, 79.25] | 55.11 [46.27, 65.91] | 7.33 [5.06, 11.84] | 74.68 [58.57, 97.70] | 4.42 [3.78, 5.12] |
| 6 | 0 | EKZ 2026 minimum for PV under 30 kW, base payment (SRC-018) | 8.0 | 4.19 [3.42, 5.10] | 100 | 50.65 [42.50, 60.31] | 6.74 [4.58, 10.95] | 52.17 [40.93, 68.25] | 3.09 [2.64, 3.58] |
| 8 | 40 | reference (A-015) | 9.0 | 4.99 [4.02, 6.26] | 53.69 [53.66, 53.72] | 36.00 [29.57, 44.46] | 5.82 [3.77, 11.72] | 80.49 [63.05, 105.28] | 4.77 [4.07, 5.51] |
| 8 | 20 | reference (A-015) | 9.0 | 3.83 [3.09, 4.81] | 69.86 [69.84, 69.89] | 31.58 [26.29, 38.22] | 5.11 [3.27, 10.35] | 57.98 [45.41, 75.84] | 3.43 [2.93, 3.97] |
| 8 | 0 | reference (A-015) | 9.0 | 2.68 [2.16, 3.36] | 100 | 27.15 [22.72, 32.49] | 4.40 [2.81, 8.90] | 35.47 [27.76, 46.39] | 2.10 [1.80, 2.43] |
| 9 | 40 | EKZ 2026 minimum plus the maximum HKN payment of 3.00 Rp, only if guarantees of origin are sold to EKZ (SRC-018) | 9.5 | 4.26 [3.40, 5.39] | 44.05 [44.01, 44.08] | 23.92 [19.22, 31.15] | 4.39 [2.79, 10.16] | 72.14 [56.45, 94.35] | 4.27 [3.65, 4.94] |
| 9 | 20 | EKZ 2026 minimum plus the maximum HKN payment of 3.00 Rp, only if guarantees of origin are sold to EKZ (SRC-018) | 9.5 | 3.07 [2.45, 3.88] | 61.16 [61.12, 61.19] | 19.86 [16.07, 25.04] | 3.60 [2.22, 8.57] | 49.63 [38.80, 64.90] | 2.94 [2.51, 3.40] |
| 9 | 0 | EKZ 2026 minimum plus the maximum HKN payment of 3.00 Rp, only if guarantees of origin are sold to EKZ (SRC-018) | 9.5 | 1.88 [1.50, 2.38] | 100 | 15.43 [12.83, 18.53] | 2.80 [1.69, 6.82] | 27.12 [21.16, 35.46] | 1.60 [1.37, 1.86] |
| 10 | 40 |  | 10.0 | 3.48 [2.75, 4.42] | 29.36 [29.15, 29.51] | 12.01 [8.53, 18.20] | 2.55 [1.47, 7.08] | 63.79 [49.84, 83.42] | 3.77 [3.23, 4.37] |
| 10 | 20 |  | 10.0 | 2.25 [1.78, 2.86] | 45.39 [45.14, 45.57] | 7.76 [5.52, 11.78] | 1.65 [0.94, 4.58] | 41.28 [32.20, 53.97] | 2.44 [2.09, 2.82] |
| 10 | 0 |  | 10.0 | 1.02 [0.81, 1.30] | 100 | 3.49 [2.48, 5.37] | 0.75 [0.42, 2.07] | 18.71 [14.56, 24.59] | 1.11 [0.95, 1.28] |

### Where the EKZ 2026 feed-in rate falls (SRC-018)

EKZ publishes for 2026 (tariff sheet valid 1 January to 31 December 2026, excl. VAT) a base payment equal to the quarterly BFE reference market price, with a minimum of **6.00 Rp/kWh for PV plants under 30 kW** (the case of a small residential plant), plus up to 3.00 Rp/kWh for guarantees of origin (HKN) if they are sold to EKZ; base plus HKN is capped at 10.96 Rp/kWh for plants under 100 kW with self-consumption, and plants under 2 kVA get no HKN payment. The sheet does not state the 2026 reference market price, so the 6.00 Rp is the only fixed published figure: the base payment can only be at or above it. The 8 Rp reference is kept (A-015).

- At **6 Rp/kWh** (minimum, no HKN): saving 6.38 [5.21, 7.79] % of the net bill at a 40 % discount, of which 65.55 [65.49, 65.64] % comes from the price spread (so the discount's share is the remainder, about 34 %); at 20 % discount 5.29 [4.32, 6.45] %, at 0 % 4.19 [3.42, 5.10] %. Buyer 97.19 [76.21, 127.15] CHF, PV home 59.70 [49.74, 71.09] CHF a year. This is 1.4 points of the bill above the 8 Rp reference (4.99 [4.02, 6.26] %).
- At **9 Rp/kWh** (minimum plus the maximum HKN payment, for a plant that sells its guarantees of origin to EKZ while the base stays at the minimum): saving 4.26 [3.40, 5.39] %, spread share 44.05 [44.01, 44.08] % (discount's share about 56 %).
- Not covered: a base payment above 6 Rp when the reference market price is higher; the actual 2026 quarterly prices are not in this document and were not downloaded.

