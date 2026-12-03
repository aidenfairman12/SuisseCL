# E2: how much the result depends on which homes are in the sample

Written by `swiss/experiments/leg_bootstrap.py` (EXP-031). Bootstrap over homes: each replicate resamples each station's PV pool and buyer pool with replacement and redraws the reference communities (30 homes, half with PV, 200 per station). 1000 replicates; 300 for each one-pool variant; seed 20261203; 23 minutes on 2 CPU cores. Prices held fixed (8 Rp/kWh and the 2023 tariff, A-015; and EKZ's 2026 prices, D-068) with a 40 % discount, so the interval covers the sample of homes, not the assumptions. Draws measured, exports modeled (M-008), communities constructed.

## Reference result and its interval

| Reconstruction | Stations | Median saving, % of net bill | 90 % interval of the median | Median exchange, % of imports | 90 % interval of the median |
|---|---|---|---|---|---|
| net | both | 4.99 | 4.70 to 5.44 | 11.52 | 10.95 to 12.14 |
| net | 8jB | 5.41 | 4.91 to 5.93 | 12.18 | 11.32 to 12.88 |
| net | Hg | 4.70 | 4.22 to 5.19 | 11.06 | 10.05 to 11.78 |
| shape | both | 5.20 | 4.89 to 5.65 | 11.99 | 11.38 to 12.63 |
| shape | 8jB | 5.63 | 5.09 to 6.16 | 12.69 | 11.76 to 13.38 |
| shape | Hg | 4.87 | 4.38 to 5.40 | 11.46 | 10.47 to 12.29 |

## Where the spread comes from (net reconstruction, both stations)

| Resampled | Replicates | 90 % interval of the median saving | Width, points | 90 % interval of the median exchange |
|---|---|---|---|---|
| PV homes and buyers | 1000 | 4.70 to 5.44 | 0.74 | 10.95 to 12.14 |
| PV homes only | 300 | 4.70 to 5.39 | 0.69 | 10.96 to 12.07 |
| buyers only | 300 | 4.96 to 5.19 | 0.23 | 11.36 to 11.87 |

## At EKZ's 2026 prices (headline basis since D-068; 2026 tariff 400ST and 2026 feed-in payment, 40 % discount)

| Reconstruction | Stations | Q4 2026 payment | Median saving, % of net bill | 90 % interval of the median |
|---|---|---|---|---|
| net | both | at the minimum | 4.02 | 3.78 to 4.36 |
| net | both | at the Q1 2026 price | 3.64 | 3.42 to 3.94 |
| net | 8jB | at the minimum | 4.34 | 3.94 to 4.73 |
| net | 8jB | at the Q1 2026 price | 3.93 | 3.57 to 4.28 |
| net | Hg | at the minimum | 3.78 | 3.38 to 4.17 |
| net | Hg | at the Q1 2026 price | 3.43 | 3.08 to 3.78 |
| shape | both | at the minimum | 4.17 | 3.92 to 4.54 |
| shape | both | at the Q1 2026 price | 3.79 | 3.56 to 4.11 |
| shape | 8jB | at the minimum | 4.52 | 4.09 to 4.92 |
| shape | 8jB | at the Q1 2026 price | 4.08 | 3.71 to 4.46 |
| shape | Hg | at the minimum | 3.93 | 3.51 to 4.33 |
| shape | Hg | at the Q1 2026 price | 3.56 | 3.20 to 3.94 |

Pools (D2): 8jB 46 PV homes and 331 buyers, Hg 49 PV homes and 167 buyers.
