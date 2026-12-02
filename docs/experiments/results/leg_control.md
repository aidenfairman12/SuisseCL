# D5: LEG-aware heat-pump control in a community of metered homes with assumed PV

24 HEAPO control homes with a measured heat-pump meter (air-source, house), PV ASSUMED on 12 of them (Phase B rule, 6 random assignments), one community, no battery, tariff EKZ two-tier, export 8 Rp/kWh, discount 40 % (A-062, A-068). Eight Phase B test weeks on the UTC year. 15-minute steps, 36 h horizon, replanned every 3 h; the plant is the RC model (M-005), so results isolate forecast error and the objective, not model mismatch. Heat-pump electricity is MODELED from derived heat (M-001); other load measured; PV assumed. Totals over the 8 weeks; median [min, max] over the 6 assignments. Weeks without heating (June to September) change nothing: the planners have no flexibility there.


## Forecast: other load = same quarter one week earlier (naive); weather and PV known

All eight weeks:

| controller | saving, % of bill with LEG | saving, % of bill without LEG | exchange, % of imports | exchange change vs thermostat, kWh | highest community 15-min import, kW (change %) | cold K h per home | hot K h per home (thermostat itself exceeds the band) | heat-pump electricity change, % | share of ceiling, % |
|---|---|---|---|---|---|---|---|---|---|
| Thermostat (reference) | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 6.7 [5.7, 8.3] | 0 [0, 0] | 135 [135, 135] (0 [0, 0]) | 0.0 [0.0, 0.0] | 1908 [1908, 1908] | 0.0 [0.0, 0.0] | - |
| Planner, own bill only | 7.1 [6.5, 7.4] | 7.2 [6.6, 7.4] | 6.5 [5.7, 8.1] | -328 [-455, -220] | 180 [180, 180] (34 [34, 34]) | 0.0 [0.0, 0.0] | 1907 [1907, 1907] | -6.2 [-6.4, -6.2] | 94 [93, 95] |
| Planner with community exchange term | 7.5 [6.9, 7.7] | 6.8 [6.2, 7.1] | 8.4 [7.3, 10.0] | 604 [482, 649] | 180 [180, 180] (34 [34, 34]) | 0.0 [0.0, 0.0] | 1907 [1907, 1907] | -6.2 [-6.2, -6.2] | 99 [99, 99] |
| Planner with exchange term and peak term | 7.2 [6.6, 7.4] | 6.5 [5.9, 6.8] | 8.4 [7.3, 10.0] | 610 [480, 650] | 150 [150, 150] (11 [11, 11]) | 0.0 [0.0, 0.0] | 1907 [1907, 1907] | -6.3 [-6.3, -6.3] | 94 [94, 94] |
| Exact optimum with exchange term (ceiling, perfect foresight) | 7.6 [7.0, 7.8] | 6.9 [6.3, 7.3] | 8.4 [7.2, 10.0] | 600 [449, 647] | 180 [180, 180] (34 [34, 34]) | 0.0 [0.0, 0.0] | 1909 [1909, 1909] | -6.1 [-6.1, -6.0] | 100 [100, 100] |

Heating weeks only (weeks 3, 10, 16, 49):

| controller | saving, % of bill with LEG | saving, % of bill without LEG | exchange, % of imports | exchange change vs thermostat, kWh | highest community 15-min import, kW (change %) | cold K h per home | hot K h per home (thermostat itself exceeds the band) | heat-pump electricity change, % | share of ceiling, % |
|---|---|---|---|---|---|---|---|---|---|
| Thermostat (reference) | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 3.2 [2.4, 4.0] | 0 [0, 0] | 135 [135, 135] (0 [0, 0]) | 0.0 [0.0, 0.0] | 4 [4, 4] | 0.0 [0.0, 0.0] | - |
| Planner, own bill only | 7.1 [6.7, 7.3] | 7.3 [6.9, 7.5] | 2.8 [2.1, 3.3] | -247 [-329, -164] | 180 [180, 180] (34 [34, 34]) | 0.0 [0.0, 0.0] | 0 [0, 0] | -6.2 [-6.3, -6.1] | 95 [94, 96] |
| Planner with community exchange term | 7.4 [7.1, 7.6] | 6.9 [6.5, 7.2] | 4.7 [3.8, 5.4] | 422 [332, 454] | 180 [180, 180] (34 [34, 34]) | 0.0 [0.0, 0.0] | 0 [0, 0] | -6.1 [-6.1, -6.1] | 99 [99, 99] |
| Planner with exchange term and peak term | 7.1 [6.7, 7.2] | 6.5 [6.1, 6.8] | 4.7 [3.8, 5.5] | 431 [333, 459] | 150 [150, 150] (11 [11, 11]) | 0.0 [0.0, 0.0] | 0 [0, 0] | -6.2 [-6.3, -6.2] | 94 [94, 94] |
| Exact optimum with exchange term (ceiling, perfect foresight) | 7.5 [7.1, 7.7] | 7.0 [6.6, 7.3] | 4.6 [3.6, 5.4] | 392 [287, 420] | 180 [180, 180] (34 [34, 34]) | 0.0 [0.0, 0.0] | 2 [2, 2] | -6.0 [-6.0, -6.0] | 100 [100, 100] |

## Forecast: perfect

All eight weeks:

| controller | saving, % of bill with LEG | saving, % of bill without LEG | exchange, % of imports | exchange change vs thermostat, kWh | highest community 15-min import, kW (change %) | cold K h per home | hot K h per home (thermostat itself exceeds the band) | heat-pump electricity change, % | share of ceiling, % |
|---|---|---|---|---|---|---|---|---|---|
| Thermostat (reference) | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 6.7 [5.7, 8.3] | 0 [0, 0] | 135 [135, 135] (0 [0, 0]) | 0.0 [0.0, 0.0] | 1908 [1908, 1908] | 0.0 [0.0, 0.0] | - |
| Planner, own bill only | 7.2 [6.6, 7.5] | 7.4 [6.8, 7.7] | 6.2 [5.4, 7.8] | -480 [-569, -392] | 180 [180, 180] (34 [34, 34]) | 0.0 [0.0, 0.0] | 1907 [1907, 1907] | -6.2 [-6.4, -6.1] | 95 [94, 96] |
| Planner with community exchange term | 7.6 [7.0, 7.9] | 6.9 [6.3, 7.3] | 8.4 [7.2, 10.1] | 605 [453, 657] | 180 [180, 180] (34 [34, 34]) | 0.0 [0.0, 0.0] | 1907 [1907, 1907] | -6.1 [-6.2, -6.1] | 100 [100, 100] |
| Planner with exchange term and peak term | 7.3 [6.7, 7.5] | 6.6 [6.0, 7.0] | 8.4 [7.2, 10.1] | 617 [458, 660] | 140 [140, 140] (4 [4, 4]) | 0.0 [0.0, 0.0] | 1907 [1907, 1907] | -6.3 [-6.3, -6.2] | 96 [96, 96] |
| Exact optimum with exchange term (ceiling, perfect foresight) | 7.6 [7.0, 7.8] | 6.9 [6.3, 7.3] | 8.4 [7.2, 10.0] | 600 [449, 647] | 180 [180, 180] (34 [34, 34]) | 0.0 [0.0, 0.0] | 1909 [1909, 1909] | -6.1 [-6.1, -6.0] | 100 [100, 100] |

Heating weeks only (weeks 3, 10, 16, 49):

| controller | saving, % of bill with LEG | saving, % of bill without LEG | exchange, % of imports | exchange change vs thermostat, kWh | highest community 15-min import, kW (change %) | cold K h per home | hot K h per home (thermostat itself exceeds the band) | heat-pump electricity change, % | share of ceiling, % |
|---|---|---|---|---|---|---|---|---|---|
| Thermostat (reference) | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 3.2 [2.4, 4.0] | 0 [0, 0] | 135 [135, 135] (0 [0, 0]) | 0.0 [0.0, 0.0] | 4 [4, 4] | 0.0 [0.0, 0.0] | - |
| Planner, own bill only | 7.2 [6.8, 7.4] | 7.5 [7.1, 7.7] | 2.5 [1.7, 3.1] | -353 [-415, -291] | 180 [180, 180] (34 [34, 34]) | 0.0 [0.0, 0.0] | 0 [0, 0] | -6.2 [-6.3, -6.1] | 96 [95, 97] |
| Planner with community exchange term | 7.6 [7.2, 7.7] | 7.0 [6.6, 7.3] | 4.7 [3.7, 5.4] | 404 [296, 434] | 180 [180, 180] (34 [34, 34]) | 0.0 [0.0, 0.0] | 0 [0, 0] | -6.1 [-6.1, -6.1] | 101 [100, 101] |
| Planner with exchange term and peak term | 7.2 [6.8, 7.3] | 6.6 [6.2, 6.9] | 4.7 [3.8, 5.5] | 417 [303, 450] | 140 [140, 140] (4 [4, 4]) | 0.0 [0.0, 0.0] | 0 [0, 0] | -6.2 [-6.3, -6.2] | 96 [95, 96] |
| Exact optimum with exchange term (ceiling, perfect foresight) | 7.5 [7.1, 7.7] | 7.0 [6.6, 7.3] | 4.6 [3.6, 5.4] | 392 [287, 420] | 180 [180, 180] (34 [34, 34]) | 0.0 [0.0, 0.0] | 2 [2, 2] | -6.0 [-6.0, -6.0] | 100 [100, 100] |
