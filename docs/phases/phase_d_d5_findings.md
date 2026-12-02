# Phase D, task D5: what LEG-aware heat-pump control adds

Authorised by D-059; design by D-060 (metered homes with assumed PV first). Tables: [leg_control.md](../experiments/results/leg_control.md), disaggregation: [hp_disaggregation.md](../experiments/validation_reports/hp_disaggregation.md). Code: `swiss/models/leg_lp.py`, `swiss/experiments/leg_control.py`, `leg_control_report.py`, `swiss/models/hp_disaggregation.py`.

Set-up (A-069 to A-072): 24 HEAPO control homes with a measured heat-pump meter, one constructed community, PV ASSUMED on a random half (6 assignments), no battery, EKZ two-tier tariff, export 8 Rp/kWh, 40 % discount; eight Phase B test weeks, 15-minute steps, 36 h horizon replanned every 3 h; the plant is the same RC model as the planner. Heat-pump electricity is modeled from derived heat; household load is measured; PV assumed. Results are totals over the 8 weeks, median over the 6 assignments.

## Results with the forecast of the other load = one week earlier (criterion 7: every saving beside its comfort and peak effect)

| Controller | Saving, % of bill with LEG | Exchange change, kWh (8 weeks) | Highest community 15-min import | Cold comfort violation | Share of ceiling |
|---|---|---|---|---|---|
| Thermostat (reference) | 0 | 0 | 135 kW | 0 K h | n/a |
| Planner, own bill only | 7.1 | -328 | 180 kW (+34 %) | 0 K h | 94 % |
| Planner with community exchange term | 7.5 | +604 | 180 kW (+34 %) | 0 K h | 99 % |
| Planner with exchange and peak term | 7.2 | +610 | 150 kW (+11 %) | 0 K h | 94 % |
| Exact optimum with exchange term | 7.6 | +600 | 180 kW (+34 %) | 0 K h | 100 % |

With a perfect forecast the planner with the exchange term reaches 7.6 % and the peak variant 7.3 % (peak +4 %). Heating weeks alone give the same picture (7.1, 7.5, 7.1 %).

## Reading

1. **Most of the saving is not the LEG.** A planner that ignores the community saves 7.1 % of the bill with LEG, almost entirely by moving heat to the cheap tariff tier. Adding the exchange term adds **0.4 percentage points** (about 28 CHF over eight weeks of 6,970 CHF) and lifts internal exchange by about 600 kWh (from 6.5 to 8.4 % of imports); the bill without LEG gets worse by 0.4 points as the price of that. The exchange term is worth little here because the exchange is small to begin with and the energy-price spread, not the discount, dominates the LEG value (ISS-058).
2. **Peak.** Every planner that follows the price tiers synchronises the homes and raises the highest community 15-minute import by 34 % (135 to 180 kW). The peak term holds it to +11 % (+4 % with perfect foresight) and costs 0.3 points of saving: the saving and the peak move against each other, which is why neither number stands alone.
3. **Comfort.** No cold violation in any run; the upper limit is never below what the thermostat reaches (the RC model has no cooling, so summer weeks overheat in all runs alike). Because the plant is the planner's own model, comfort here is a model result, not a test against reality.
4. **Forecast.** The naive load forecast costs 0.1 to 0.2 points against perfect foresight.
5. **Summer.** Weeks 23, 29 and 36 offer nothing to move: hot water and base load are not shiftable here (A-072).

## Disaggregation (D-060 extension test)

On 47 metered homes the degree-day method (M-010) has a median annual error of 10 % (9 % on the 24 homes), pooled hourly NMAE 0.39 and daily correlation 0.96, so it **passes the rule fixed beforehand** (A-071: 15 % and 0.6); the simple subtraction comparator does not (17 %, 0.36). The 3 homes the plan mentions are 47 in the data. D-060 makes the extension to the real PV homes (124, disaggregated load) a second step; it is **not run**. It would also need the gross PV and load of each real PV home, which HEAPO only gives net.

## Limits (ISS-059)

PV is assumed, not HEAPO's; the community is not one station; 24 homes; the plant equals the model; hot water is not flexible; the optimum's end state is valued at a mean price (so a controller can sit up to 1 point from 100 %); no cluster runs were made (not asked).
