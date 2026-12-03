# Phase E completion report — firmer numbers and what would raise the value of sharing

**Status:** all five tasks done on 2026-12-03 on branch `phase-e`; awaiting the owner's gate. Two owner decisions are open (section 4).
**Plan:** `docs/phases/phase_e_plan.md` (authorised by D-064). Phase D numbers are unchanged; every Phase E output is additive.

## 1. Results

| Task | Result | Labels | Records |
|---|---|---|---|
| E1 Export price from 2026 data | EKZ pays the BFE quarterly reference price for solar, at least 6.00 Rp/kWh: 10.27, 6.00 and 8.54 Rp/kWh for Q1 to Q3 2026. Weighted by when the reference community exports, that is 7.50 Rp/kWh (Q4 at the minimum) or 7.85 Rp/kWh (Q4 at the Q1 price). The saving is 5.23 or 4.77 % of the net bill, against 4.99 % at the flat 8 Rp/kWh reference. The shared kWh would have earned 7.66 or 8.26 Rp/kWh, more than the average export, because the payment is highest in the quarters where a larger part of the sharing happens. | prices assumed (published Q1 to Q3, stated Q4), exports modeled | SRC-019, A-074, EXP-030, ISS-061; `docs/experiments/results/leg_export_2026.md` |
| E2 Uncertainty from the homes | Bootstrap over homes, 1,000 replicates: the median saving's 90 % interval is 4.70 to 5.44 % (exchange 10.95 to 12.14 % of imports). The PV pool drives the spread (width 0.69 points alone, buyers 0.23). By weather station: 5.41 % (8jB) and 4.70 % (Hg). | modeled exports, measured draws | EXP-031, ISS-062; `docs/experiments/results/leg_bootstrap.md` |
| E3 Shared battery | Charged only from the community surplus and discharged only into its deficit (StromVV 19h 4, 19e 4). At 8 Rp/kWh and 40 %: 50 kWh lifts the draw covered inside the community from 11.5 to 15.7 % and the saving from 5.0 to 6.4 %, about 487 CHF a year; 200 kWh reaches 8.8 %. Break-even over 15 years at 3 %: 130, 116, 98 and 80 CHF per kWh of capacity for 25 to 200 kWh (126 to 141 CHF/kWh for 25 kWh with the 2026 payment). Swissolar reports about 586 CHF/kWh for installed home batteries and 313 CHF/kWh for a 50 MWh grid battery, so a shared battery does not pay at 2025 prices. | battery and prices assumed | A-075, SRC-020, EXP-032, ISS-062; `docs/experiments/results/leg_battery.md` |
| E4 Why real homes share more (ISS-058) | Same rule, zero action: the composite exchanges 2.92 % of imports with PV on all six buildings (reproduces Phase B exactly) and 9.41 % with PV on three of the six (3.33 to 12.57 % over the 20 choices); real homes all with PV 7.71 % hourly, 7.48 % at 15 minutes; half with PV 11.67 % hourly, 11.52 % at 15 minutes. The gap comes mostly from PV on every Phase B building and from real homes exchanging more at the same PV share; the 15-minute rule costs 0.16 points. The composite at 15 minutes is not built (its datasets are not committed). | composite modeled; real-home draws measured, exports modeled | EXP-033, ISS-058 update; `docs/experiments/results/leg_gap.md` |
| E5 Site and summary | Home page: the 2026 range beside the 8 Rp/kWh headline, the 2026 payment as a strip on the price chart, a battery section, the bootstrap interval in "How far to trust it", the Phase B gap explained in the details. Detail pages: no registry IDs in the visible prose (plain links, register entries folded), the S3 section retitled. Footer: CC BY 4.0 links and a note on how the project changed the data. A two-page PDF summary of both studies (`docs/summary/suissecl_summary.pdf`, written by `swiss/dashboard/summary_pdf.py` from the bundle). | — | `web/README.md` open item 1 closed |

`leg.json` gained `sensitivity_export_price.ekz_2026`, `uncertainty_homes`, `battery` and `phase_b_gap`; two notes that called the Phase B gap unexplained now point to `phase_b_gap`. No existing number changed.

## 2. What E5 did not finish

- The detail pages still use the rung codes S0 to S3, because their charts and the bundle text (`swiss/dashboard/ui_map.yaml`) use them; replacing them needs a ui_map edit and a bundle rebuild.
- Shorter text: the controllers and cooling pages are shorter (1,664 to 1,476 and 2,094 to 1,697 visible words) because the register entries are folded; no page was rewritten. The scenarios page grew slightly (1,135 to 1,258 words) because the links now carry titles instead of IDs.

## 3. Checks

- Each new script checks itself against the committed Phase D results before reporting: the quarterly sums add up to the D4 annual sums and reproduce the 8 Rp saving (E1); the matrix path reproduces the D4 communities (E2, E3, E4); the composite reproduces the Phase B exchange exactly (E4).
- New tests: `swiss/tests/test_feed_in_price.py`, `test_leg_battery.py`, `test_leg_bootstrap.py`, `test_leg_gap.py` (15 tests); all 35 LEG tests that run without CityLearn pass.
- Site: eslint and TypeScript clean; desktop and phone screenshots of the home page, scenarios, controllers and cooling pages with no horizontal overflow and no console errors.
- `swiss/dashboard/lint.py`: the only errors are registry entries without an audit node (A-074, A-075, D-063, D-064, EXP-030 to EXP-033, ISS-061, ISS-062, SRC-019, SRC-020), which the audit-bundle rebuild resolves.

## 4. Open items for the owner

1. **Headline reference (E1 checkpoint).** The headline stays at 8 Rp/kWh; the site shows the 2026 range beside it. Recommendation: keep this until the Q4 2026 price is published on 15 January 2027, then switch to the single 2026 number. If the 2026 framing is adopted, the portfolio-walk stop sentence "the feed-in price matters more: 3.5 to 7.6 % across 10 to 4 Rp/kWh" should change as well, since within EKZ's actual payment the saving moves only between 4.8 and 5.2 %.
2. **E3b (heat-pump control on the real PV homes).** Recommendation: do not run it. D5 found +0.4 points on metered homes with assumed PV, so even twice that would not change the result, and it would add the heat-pump disaggregation as a new model risk.
3. **Retail tariff.** The bill still uses EKZ's standard tariff of 2023 (A-015); pricing imports with the 2026 tariff would make the bill a single year (ISS-061).
4. **Audit bundle and push.** Rebuild the audit bundle on a clean committed tree on the owner's machine (`PYTHONPATH=. cl/bin/python -I swiss/dashboard/build_bundle.py`, then `lint.py --check-fresh`), then push `phase-e`. Merging to `main` redeploys the site.
