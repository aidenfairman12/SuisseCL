# E4: why real homes exchange more than the six-building composite

Written by `swiss/experiments/leg_gap.py` (EXP-033). Zero action everywhere; exchange = min(community feed-in, community draw) in each step, as a share of the community draw. Composite: the six Phase B buildings (modeled loads, PV modeled with assumed sizes); real homes: the D2 communities of 30 homes (draws measured, exports modeled, M-008). For several members: median [5th, 95th percentile] across communities or choices. The composite with PV on all six reproduces Phase B exactly (4,607 kWh of 157,880 kWh). The composite at 15 minutes is not built (its zero-action run needs the CityLearn 15-minute datasets, which are not committed).

| Case | Step | Members | Exchange, % of imports | Exports, % of imports | Exchange, % of exports |
|---|---|---|---|---|---|
| Composite, PV on all six (Phase B) | hour | 1 | 2.92 | 48.46 | 6.02 |
| Composite, PV on all six at ratio 0.5 | hour | 1 | 1.71 | 27.65 | 6.18 |
| Composite, PV on three of six | hour | 20 | 9.41 [5.10, 12.40] | 20.57 [12.08, 30.79] | 48.05 [16.41, 91.34] |
| Real homes, all with PV (net) | hour | 400 | 7.71 [6.60, 9.28] | 94.27 [74.94, 115.53] | 8.42 [6.89, 9.77] |
| Real homes, all with PV (net) | 15 min | 400 | 7.48 [6.38, 9.03] | 94.27 [74.94, 115.53] | 8.18 [6.68, 9.47] |
| Real homes, half with PV (net) | hour | 400 | 11.67 [9.85, 13.78] | 37.26 [27.37, 50.08] | 31.08 [25.44, 40.28] |
| Real homes, half with PV (net) | 15 min | 400 | 11.52 [9.70, 13.58] | 37.26 [27.37, 50.08] | 30.67 [25.00, 39.75] |
| Real homes, all with PV (shape) | hour | 400 | 8.38 [7.17, 10.02] | 94.27 [74.94, 115.53] | 9.14 [7.52, 10.57] |
| Real homes, all with PV (shape) | 15 min | 400 | 8.12 [6.94, 9.74] | 94.27 [74.94, 115.53] | 8.86 [7.25, 10.24] |
| Real homes, half with PV (shape) | hour | 400 | 12.18 [10.25, 14.34] | 37.26 [27.37, 50.08] | 32.36 [26.56, 41.78] |
| Real homes, half with PV (shape) | 15 min | 400 | 11.99 [10.09, 14.10] | 37.26 [27.37, 50.08] | 31.83 [26.11, 41.23] |

Composite with PV on three of six, lowest and highest choice: MFH-small+MFH-medium+MFH-large 3.33 %, SFH-mid+SFH-high+MFH-large 12.57 %.

## The gap step by step (net reconstruction, medians, % of imports)

| Path | Step | From | To | Change, points |
|---|---|---|---|---|
| A | PV on three of the six buildings instead of all six | 2.92 | 9.41 | +6.49 |
| A | real homes instead of the composite, half with PV | 9.41 | 11.67 | +2.27 |
| A, B | 15 minutes instead of hours | 11.67 | 11.52 | -0.16 |
| B | real homes instead of the composite, all with PV | 2.92 | 7.71 | +4.79 |
| B | half the homes with PV instead of all | 7.71 | 11.67 | +3.96 |

The two paths split the gap differently because the steps interact. Both show that it matters a lot whether every building has panels or only half of them, that real homes exchange more than the composite at the same PV share, and that the 15-minute rule takes away little. For given building series, a longer step can only raise the community exchange (the minimum of sums is at least the sum of minimums), so the hourly step of Phase B does not by itself explain why it exchanged less; how the composite would behave at 15 minutes is not built.
