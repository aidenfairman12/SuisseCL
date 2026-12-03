# E2: how much the result depends on which homes are in the sample

Written by `swiss/experiments/leg_bootstrap.py` (EXP-031). Bootstrap over homes: each replicate resamples each station's PV pool and buyer pool with replacement and redraws the reference communities (30 homes, half with PV, 200 per station). 1000 replicates; 300 for each one-pool variant; seed 20261203; 20 minutes on 2 CPU cores. Export price 8 Rp/kWh and 40 % discount held fixed (A-015), so the interval covers the sample of homes, not the assumptions. Draws measured, exports modeled (M-008), communities constructed.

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

Pools (D2): 8jB 46 PV homes and 331 buyers, Hg 49 PV homes and 167 buyers.
