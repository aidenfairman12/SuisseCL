# Phase E completion report — firmer numbers and what would raise the value of sharing

**Status:** all five tasks done on 2026-12-03 on branch `phase-e`; approved by the owner at the phase gate 2026-12-03 (D-069). The two checkpoint decisions are taken (D-065, D-066; section 4).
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
- New tests: `swiss/tests/test_feed_in_price.py`, `test_leg_battery.py`, `test_leg_bootstrap.py`, `test_leg_gap.py`, `test_leg_tariff_2026.py` (18 tests); all 38 LEG tests that run without CityLearn pass.
- Site: eslint and TypeScript clean; desktop and phone screenshots of the home page, scenarios, controllers and cooling pages with no horizontal overflow and no console errors.
- `swiss/dashboard/lint.py`: the only errors are registry entries without an audit node (A-074, A-075, D-063, D-064, EXP-030 to EXP-033, ISS-061, ISS-062, SRC-019, SRC-020), which the audit-bundle rebuild resolves.

## 4. Owner decisions and open items

1. **Headline reference (E1 checkpoint): decided, D-065, then superseded by D-068 (section 6).** The headline now uses EKZ's 2026 prices.
2. **E3b (heat-pump control on the real PV homes): decided, D-066.** Not run; D5 stays on metered homes with assumed PV.
3. **Retail tariff: done, D-067 (section 5), and the headline moved to 2026 prices, D-068 (section 6).**
5. **Portfolio walk.** Stop 1 of the portfolio walk (a separate repository) still says "About 5 %" and "the export price matters more"; it should follow D-068 once the owner agrees to the change there.
4. **Audit bundle and push: done after the gate (D-069).** The audit bundle is rebuilt on a clean committed tree (`PYTHONPATH=. cl/bin/python -I swiss/dashboard/build_bundle.py`, then `lint.py --check-fresh`), and `phase-e` goes to `main` through a pull request. Merging it redeploys the site.

## 5. Follow-up: EKZ's 2026 prices on both sides of the meter (D-067)

On the owner's request, what the homes draw is now also priced with EKZ's 2026 household tariff (SRC-021, A-076, EXP-034, `docs/experiments/results/leg_tariff_2026.md`). The 2026 tariff has a seasonal energy price (13.30 Rp/kWh from October to March, 9.00 from April to September) and a flat grid-use price (7.95 Rp/kWh, standard product 400ST), against 10.35 / 11.45 and 4.70 / 7.60 Rp/kWh in low and high tariff hours in 2023.

| Case, 40 % discount, net reconstruction (medians) | Saving, % of the net bill | Saving, CHF a year | Community net bill, CHF a year |
|---|---|---|---|
| 2023 tariff, 8 Rp/kWh (headline) | 4.99 | 1,751 | 35,030 |
| 2023 tariff, EKZ 2026 payment (E1) | 4.77 to 5.23 | 1,668 to 1,853 | 35,194 to 35,521 |
| 2026 tariff, EKZ 2026 payment | 3.64 to 4.02 | 1,627 to 1,815 | 44,807 to 45,164 |
| 2026 tariff with the heat-pump grid product 400WP, EKZ 2026 payment | 3.55 to 3.96 | 1,447 to 1,634 | 40,913 to 41,234 |

At 2026 prices the community saves about the same in francs, but its bill is about 28 % higher, because heat-pump homes draw most in winter, when the 2026 energy price is highest; the saving falls to about 4 % of the bill (3.1 to 3.4 % if the surcharges of 3.19 Rp/kWh are counted in the bill). The site's 2026 line, the price figure, the details table, the PDF summary and the README now report the all-2026 case; the headline is unchanged (D-065).

## 6. The headline at EKZ's 2026 prices (D-068)

On the owner's instruction the headline now prices both sides of the meter at EKZ's 2026 prices: about 4 % of the community's net bill, 3.64 to 4.02 % for the two cases of the unpublished Q4 2026 payment (value 3.83 %, their midpoint), 1,627 to 1,815 CHF a year for the community. The grid-fee discount carries 2.14 points and the price gap 1.69. At flat export prices the saving runs from 6.0 % (4 Rp/kWh) to 2.6 % (10 Rp/kWh). The bootstrap over homes was rerun with 2026-price outputs: the 90 % interval of the median is 3.78 to 4.36 % and 3.42 to 3.94 % for the two Q4 cases (width about 0.6 points); the stations give 4.1 and 3.6 %. The battery was rerun with discharge by quarter: at 2026 prices a 50 kWh battery lifts the saving to 4.7 to 5.2 % (483 to 539 CHF a year) and breaks even at 115 to 129 CHF per kWh (89 to 138 across sizes). The 2023-tariff results stay in the data and the reports as the comparison; the D5 control test keeps its 2023 tariff and says so.

