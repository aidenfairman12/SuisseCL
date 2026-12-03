# Phase D completion report: energy community with real homes (D1 to D6)

Date: 2026-12-03 (approved at the gate, D-063) · Status: **implemented (D-058, D-059, D-060); approved by the owner at the phase gate 2026-12-03 (D-063).** D5 was authorised afterwards and ran on metered homes with ASSUMED PV (section 11). Interpretation is marked "reading". Labels: measured, modeled, assumed (assumption), constructed.

## 1. Summary

**Question.** What is a local electricity community (LEG) worth to heat-pump homes with solar, measured with real households instead of the six-building composite of Phase B?

**Headline (criterion 6, rewritten in absolute numbers).** A community of 30 heat-pump homes, half of them with solar, saves about 5.0 % of its net electricity bill by sharing the solar (range 4.0 to 6.3 % across 400 constructed communities; ASSUMED prices, MODELED exports). The new 40 % grid-fee discount alone accounts for 2.3 % of the bill (assumed); the other 2.7 % comes from the assumed gap between the retail and the 8 Rp/kWh export price, not from the discount; at an export price of 4 Rp the saving is 7.6 % and at 10 Rp 3.5 % (assumed). 11.5 % of the community's grid imports are covered by neighbours' solar (modeled). With ASSUMED solar on 12 of 24 metered homes, steering heat pumps to the community adds only 0.4 percentage points of the bill beyond tariff-only steering and raises the community's highest 15-minute import by 34 %, or 11 % with a peak term.

The comparison with Phase B (exchange 3 to 4 % of imports, saving 0.7 to 1.4 % of the net bill) is kept in the portfolio file under `phase_b_comparison` but is not used in the headline: the gap is unexplained (ISS-058), so the criterion-6 verdict "larger than Phase B" is reported as a measured difference, not as an explained one (section 7).

Labels of the numbers: the drawn electricity is measured; exports and every exchange built on them are modeled (M-008, no measured 15-minute exports exist for HEAPO); tariff, prices and discount are assumed; communities are constructed.

## 2. Task status

| Task | Status | Output |
|---|---|---|
| D1 Rules and review | Done | `docs/data/leg_rules.md`, SRC-015 to SRC-017, A-062, A-063, ISS-039 updated, ISS-054; no design change |
| D2 Household selection and communities | Done | `select_leg_households.py`, `leg_communities.py`, `docs/data/leg_household_selection.md`, A-064, A-065, ISS-055, ISS-056 |
| D3 Reconstruct 15-minute exports | Done (modeled) | M-008, `leg_export_reconstruction.md`, `leg_export_reconstruction_ekz.md`, A-066, ISS-057 |
| D4 LEG value at zero action | Done | EXP-027, `docs/experiments/results/leg_value.md`, `docs/phases/phase_d_d4_findings.md`, A-067, A-068, ISS-058 |
| D5 LEG-aware control | Done on metered homes with assumed PV (D-059, D-060); extension to real PV homes not run | `docs/phases/phase_d_d5_findings.md`, M-009, M-010, EXP-028, EXP-029, A-069 to A-072, ISS-059 |
| D6 Outputs | Done, see section 8 | portfolio JSON, page `/community/`, this report |

## 3. Rules and what changed from the EKZ-only assumptions

Read from the ordinance text (StromVV change AS 2025 139, in force 2026-01-01) and chapter 9 of the ElCom FAQ; StromVG art. 17d ff. only as the FAQ cites it, and the VSE recommendation was not read. Exchange per 15-minute interval is min(total fed in, total drawn); the discount is 40 % on the grid-use tariff of the exchanged energy (20 % if a voltage transformation is needed); the metering tariff, surcharge, system services and levies get no discount; a LEG needs 5 % generation, one municipality, one grid area and level (at most 36 kV) and smart meters. The Phase B rule and discount match the law. New: the perimeter is one municipality (the constructed communities are weaker, A-063), the metering tariff is not discounted, and two points were open, now settled by the text (ISS-054, verbatim quotes in `docs/data/leg_rules.md`): the 40 % is 40 % of the standard grid-use tariff of art. 18 para 3 as a whole, less system services, reserve, grid surcharge and levies (19h 5), with no split into energy and other components; the ordinance is silent on feed-in-remunerated plants. Art. 18 and 19e to 19h were re-read word for word on 2026-12-02. The discount base did not change, so D4 was not rerun on that account. The VSE recommendation (SRC-017) was not read and nothing relies on it.

## 4. Household selection and data quality

HEAPO has 1,407 homes with 15-minute data. Flagged PV: 516; clean in 2023 (coverage 0.95 or more, no duplicates, no negatives): 321; with any daily export: 215; with exports on 300 or more days: 131; control group only: 123 (46 at station 8jB, 49 at Hg, 28 elsewhere). **The plan's 371 is explained** (ISS-055, closed): it counts overview-file flags (PV flag, date span, column exists), not 2023 coverage or exports; the flags reproduce 371, of which 254 report any export in 2023 and 160 on 300 or more days (`docs/data/heapo_overview_reconciliation.md`). The plan's 3 PV homes with a separate heat-pump meter is not reproduced (0 among the 371). A date-cutoff error in the selection (daily rows are stamped 23:59:59, so the 2024-01-01 row was admitted) was found on the way and fixed; D2 to D4 were rerun (ISS-060): one PV home dropped out, the reference result moved from 5.06 to 4.99 % of the net bill. UTC day 2023-10-29 is missing in every home checked and some homes have gaps of up to 18 days (ISS-056); the gap fill (A-067) touches 0.5 % of cells and 4.7 % of export days. Visit effects: only treatment homes carry visit marks, so control homes only are used. Buyers are unknown-flag homes with no reported export (A-064): 8jB 331, Hg 167.

## 5. Community construction and its limits

Members from one weather station (8jB or Hg), 200 draws per setting: sizes 10 and 30 at PV shares 50 and 100 %, size 100 at 50 % (46 and 49 % achieved); size 100 at 100 % is infeasible. Results are distributions over draws. Limits: same station is not same municipality (no real LEG perimeter), the size-100 draws reuse almost all PV homes of a station, and hidden PV in the buyer pool cannot be excluded.

## 6. Export reconstruction and validation

Each home-day's measured daily export is allocated to intervals with import at or below 1 Wh, with weights from a modeled PV shape (two methods, `net` and `shape`); daily sums match exactly (error 1e-13 kWh). Validation (a) on 60 synthetic homes: 15-minute error 0.10 to 0.30, hourly 0.08 to 0.16, annual community exchange within about 5 %. Validation (b), which the plan allowed if an open dataset exists, on 51 measured EKZ installations: 15-minute error 0.33, hourly 0.24, community exchange error -1.2 % (`net`) and +1.2 % (`shape`). In the EKZ data 32 % of export intervals also show an import above 1 Wh, so the zero-import constraint is approximate; HEAPO meters could not be checked. The exports stay labelled modeled; D4 reports both methods (exchange 11.5 and 12.0 % of imports in the reference community).

## 7. D4 results, sensitivities and comparison with Phase B

Full tables in `docs/experiments/results/leg_value.md`. Reference community of 30 homes, half with solar (medians of 400 draws): exchange 11.5 % of imports (9.7 to 13.6), saving 5.0 % of the net bill (4.0 to 6.3), of which 2.3 points come from the 40 % discount and 2.7 points from the price gap. Mismatch split (share of exported energy): used at the 15-minute rule 7 to 8 % with solar on every home and 28 to 34 % with half buyers; lost within the day 28 to 47 %, between days of a month 6 to 8 %, between seasons 12 to 53 % (about half of the exports when everyone has solar). With buyers the daily profile is the limit, with solar on every home the seasonal mismatch is. Who gains at 9 Rp/kWh: a buyer about 80 CHF a year (4.4 to 4.9 % of the bill), a PV home about 36 CHF; the internal price moves the split, not the total. Discount 40, 20 and 0 %: 4.1, 3.2 and 2.2 % of gross import cost. **Export-price sensitivity** (A-073; 30 homes, half with solar; saving as % of net bill, median): at a 40 % discount 7.6 % at 4 Rp/kWh, 6.4 % at 6, 5.0 % at 8 (reference), 3.5 % at 10; at 0 % discount 5.5, 4.2, 2.7 and 1.0 %. The share from the price spread falls from 73 % (4 Rp) to 29 % (10 Rp) at the 40 % discount; buyers gain 114 to 64 CHF a year and PV homes 83 to 12 CHF. Because the saving depends this much on the assumed export price, the headline gives it at 4 and 10 Rp. The EKZ 2026 feed-in sheet (SRC-018, downloaded with the owner's approval) gives a minimum of 6.00 Rp/kWh for PV under 30 kW (saving 6.4 % at a 40 % discount, 34 % of it from the discount and 66 % from the price spread) and up to 3.00 Rp more for guarantees of origin (9 Rp: 4.3 %, 56 % from the discount); the base payment is the quarterly BFE reference price, not stated in the sheet, so it can only be above 6 Rp. The 8 Rp reference is kept; switching is for the gate. The differences from Phase B are explained by three hypotheses that were not separated in a run (solar on every building at once, smoother synthetic load, no buyers); a Phase B rerun on a real-home district would be needed (ISS-058).

## 8. Outputs (D6)

- Portfolio file: `swiss/experiments/leg_results/leg_portfolio.json` from `swiss/pipeline/export_leg_portfolio.py` (one question, one day-profile chart, one mismatch chart, headline numbers each with a measured / modeled / assumed label, Phase B comparison).
- Dashboard page `/community/` (Deep dive, Explore) reads the same file as `web/public/bundle/leg.json`; the Phase A to C pages and their bundle files were not edited.
- Registries: SRC-015 to SRC-018, M-008 to M-011 and parameters, A-062 to A-073, ISS-039 (updated), ISS-054 to ISS-060, TR-021 to TR-024, EXP-027 to EXP-029, D-058 to D-062. The headline sentence was rewritten in absolute numbers on 2026-12-02 (D-061). `leg_portfolio.json` also has a `stop` block (question, answer under 40 words, three labelled numbers; D-062). SRC-018 and D-062 were added at the last update.

## 9. Acceptance criteria

| # | Criterion | Status |
|---|---|---|
| 1 | Rules from statute and ordinance, ISS-039 closed or updated | Met for the ordinance (art. 18, 19e to 19h read verbatim, ISS-054 settled); statute read only via ElCom; VSE recommendation not read; ISS-039 updated (partly closed) |
| 2 | Selection reproducible by script; counts confirmed or differences explained | Reproducible; the plan's 371 is explained and reproduced from the overview flags (ISS-055 closed); the plan's 3 HP-metered PV homes is not reproduced; cutoff error found and fixed (ISS-060) |
| 3 | Communities labelled constructed, results as distributions | Met |
| 4 | Daily export sums match, error on synthetic homes reported, exports modeled unless validated | Met (also validated on measured EKZ exports; HEAPO exports stay modeled) |
| 5 | D4 compared with Phase B, differences explained | Compared; the explanations are untested hypotheses and the headline therefore uses absolute numbers (ISS-058) |
| 6 | Headline states smaller, similar or larger | Reported as larger than Phase B on the same basis, with the price-spread caveat; the headline states absolute numbers, each with its label, and the discount-only case |
| 7 | Controller saving with comfort and peak | Met: every D5 saving is shown with its cold-comfort violation and community 15-minute peak (`leg_control.md`) |
| 8 | New code has tests, registries updated | new tests in `test_export_reconstruction.py`, `test_leg_communities.py`, `test_leg_exchange.py`, `test_leg_lp.py`, `test_hp_disaggregation.py`, `test_select_leg_households.py` (cutoff regression); registries updated |
| 9 | Phase A to C outputs rebuild byte for byte, pages unchanged | Met for the data pipeline: `bash swiss/run_pipeline.sh` ran to the end (exit 0) on 2026-12-02; no tracked file under `data/` changed (git diff empty) and every hash of `data/canonical/MANIFEST.sha256` verifies. Dashboard pages A to C: no source or bundle file of theirs was edited; only a navigation entry and a type were added; the audit bundle was rebuilt on the clean committed tree after the gate-preparation commits |

## 11. D5: LEG-aware control (summary; details in `phase_d_d5_findings.md`)

24 metered HEAPO homes, PV assumed on 12, eight Phase B test weeks, 15-minute community LP. A planner ignoring the community saves 7.1 % of the bill with LEG (mostly tariff tiers); adding the exchange term gives 7.5 % (+0.4 points, +600 kWh exchange), the exact optimum 7.6 %. Every price-following planner raises the highest community 15-minute import by 34 %; the peak term limits it to +11 % at 7.2 % saving. No cold comfort violation (plant = model). The disaggregation passes its pre-set rule on 47 metered homes (median annual error 10 %, hourly NMAE 0.39), but the extension to real PV homes was not run.

## 10. Remaining limitations and reproduction

Limitations: constructed perimeters; modeled exports; one irradiance series for all homes; the tariff, prices and discount scope are assumptions; the legal sources are partly secondary; the plan's household counts are not reproduced; D5 limits are in ISS-059 (assumed PV, mixed stations, plant equals model, 8 weeks); the extension to the real PV homes is open.

Reproduction (after `swiss/run_pipeline.sh`; raw HEAPO and EKZ files as in `docs/reproduction.md`):
```bash
cl/bin/python -I swiss/pipeline/select_leg_households.py        # about 3 min
cl/bin/python -I swiss/pipeline/leg_communities.py
cl/bin/python -I swiss/pipeline/build_leg_exports.py
cl/bin/python -I swiss/validation/leg_export_validation.py 60
cl/bin/python -I swiss/validation/leg_export_validation_ekz.py
cl/bin/python -I swiss/pipeline/build_leg_homes.py               # about 8 min
cl/bin/python -I swiss/experiments/leg_value.py                  # about 1 min
cl/bin/python -I swiss/experiments/leg_value_report.py
cl/bin/python -I swiss/pipeline/export_leg_portfolio.py
cl/bin/python -I swiss/pipeline/build_leg_hp_homes.py
cl/bin/python -I swiss/validation/hp_disaggregation_validation.py
cl/bin/python -I swiss/experiments/leg_control.py --draws 6 --mode naive --out leg_control_naive.csv    # about 15 min, 4 workers
cl/bin/python -I swiss/experiments/leg_control.py --draws 6 --mode perfect --out leg_control_perfect.csv
cl/bin/python -I swiss/experiments/leg_control_report.py
PYTHONPATH=. cl/bin/python -m pytest swiss/tests/test_export_reconstruction.py swiss/tests/test_leg_communities.py swiss/tests/test_leg_exchange.py -q
```
The audit bundle (`swiss/dashboard/build_bundle.py`) is built on a clean committed tree so that the registry rows become nodes; `swiss/dashboard/lint.py --check-fresh` is the check.

## 12. Issues of Phase D

| ID | Topic | Status |
|---|---|---|
| ISS-039 | EKZ-only LEG rules | updated, rules from statute and ordinance |
| ISS-054 | scope of the discount; feed-in plants | resolved by the text (2026-12-02): whole standard grid-use tariff; ordinance silent on feed-in plants |
| ISS-055 | plan counts not reproduced | closed: 371 reproduced from overview flags; 3 HP-metered PV homes not reproduced |
| ISS-056 | gap day 2023-10-29 and longer gaps | open limitation, gap fill A-067 |
| ISS-057 | exports are modeled | open limitation |
| ISS-058 | price spread share and unexplained Phase B gap | open limitation; headline uses absolute numbers and shows the discount-only case |
| ISS-059 | D5 limits (assumed PV, mixed stations) | open limitation |
| ISS-060 | daily-file cutoff admitted 2024-01-01 | resolved; D2 to D4 rerun; regression test `swiss/tests/test_select_leg_households.py` |

## 13. Deployment (checked 2026-12-02, read-only)

The repository has no `vercel.json` and no `.vercel` folder; `web/README.md` documents the setup (Root Directory `web`, Production Branch `main`, merging to `main` redeploys, public on purpose). The live site confirms it: `https://suisse-cl.vercel.app/community/` returns 200 and `/bundle/leg.json` serves the rewritten headline of the gate-preparation push, so pushes to `main` deploy and `/community/` is already public. No setting was changed.
