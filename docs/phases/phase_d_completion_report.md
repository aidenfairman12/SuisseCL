# Phase D completion report: energy community with real homes (D1 to D6)

Date: 2026-12-02 · Status: **implemented (D-058, D-059, D-060); not yet approved at the phase gate.** D5 was authorised afterwards and ran on metered homes with ASSUMED PV (section 11). Interpretation is marked "reading". Labels: measured, modeled, assumed (assumption), constructed.

## 1. Summary

**Question.** What is a local electricity community (LEG) worth to heat-pump homes with solar, measured with real households instead of the six-building composite of Phase B?

**Headline (criterion 6).** On real homes the zero-action LEG value comes out **larger than in Phase B**: internal exchange is 6.2 to 8.5 % of imports with solar on every home and 10.2 to 12.6 % with half the homes buying (Phase B: 3 to 4 %); the community saves 3.7 to 6.5 % and 4.4 to 5.6 % of its net bill (Phase B: 0.7 to 1.4 %). **About 54 % of that saving comes from the assumed gap between the retail energy price (10.35 Rp/kWh) and the export price (8 Rp/kWh), not from the 40 % grid-fee discount** (ISS-058). The discount alone gives 2.2 % (0 % discount) to 4.1 % (40 %) of gross import cost in a 30-home community with half solar.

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

Read from the ordinance text (StromVV change AS 2025 139, in force 2026-01-01) and chapter 9 of the ElCom FAQ; StromVG art. 17d ff. only as the FAQ cites it, and the VSE recommendation was not read. Exchange per 15-minute interval is min(total fed in, total drawn); the discount is 40 % on the grid-use tariff of the exchanged energy (20 % if a voltage transformation is needed); the metering tariff, surcharge, system services and levies get no discount; a LEG needs 5 % generation, one municipality, one grid area and level (at most 36 kV) and smart meters. The Phase B rule and discount match the law. New: the perimeter is one municipality (the constructed communities are weaker, A-063), the metering tariff is not discounted, and two points are open: whether the 40 % applies to the whole grid-use tariff or its energy part, and whether feed-in-remunerated plants may join (ISS-054). The ordinance summary was made by a fetch agent; the cited articles should be re-read verbatim before quoting.

## 4. Household selection and data quality

HEAPO has 1,407 homes with 15-minute data. Flagged PV: 516; clean in 2023 (coverage 0.95 or more, no duplicates, no negatives): 321; with any daily export: 215; with exports on 300 or more days: 132; control group only: 124 (47 at station 8jB, 49 at Hg, 28 elsewhere). **The plan's count of 371 and of 3 PV homes with a separate heat-pump meter are not reproduced** (ISS-055). UTC day 2023-10-29 is missing in every home checked and some homes have gaps of up to 18 days (ISS-056); the gap fill (A-067) touches 0.5 % of cells and 4.8 % of export days. Visit effects: only treatment homes carry visit marks, so control homes only are used. Buyers are unknown-flag homes with no reported export (A-064): 8jB 331, Hg 167.

## 5. Community construction and its limits

Members from one weather station (8jB or Hg), 200 draws per setting: sizes 10 and 30 at PV shares 50 and 100 %, size 100 at 50 % (47 and 49 % achieved); size 100 at 100 % is infeasible. Results are distributions over draws. Limits: same station is not same municipality (no real LEG perimeter), the size-100 draws reuse almost all PV homes of a station, and hidden PV in the buyer pool cannot be excluded.

## 6. Export reconstruction and validation

Each home-day's measured daily export is allocated to intervals with import at or below 1 Wh, with weights from a modeled PV shape (two methods, `net` and `shape`); daily sums match exactly (error 1e-13 kWh). Validation (a) on 60 synthetic homes: 15-minute error 0.10 to 0.30, hourly 0.08 to 0.16, annual community exchange within about 5 %. Validation (b), which the plan allowed if an open dataset exists, on 51 measured EKZ installations: 15-minute error 0.33, hourly 0.24, community exchange error -1.2 % (`net`) and +1.2 % (`shape`). In the EKZ data 32 % of export intervals also show an import above 1 Wh, so the zero-import constraint is approximate; HEAPO meters could not be checked. The exports stay labelled modeled; D4 reports both methods (exchange 11.6 and 12.0 % of imports in the reference community).

## 7. D4 results, sensitivities and comparison with Phase B

Full tables in `docs/experiments/results/leg_value.md`. Reference community of 30 homes, half with solar (medians of 400 draws): exchange 11.6 % of imports (9.7 to 13.6), saving 5.1 % of the net bill. Mismatch split (share of exported energy): used at the 15-minute rule 7 to 8 % with solar on every home and 27 to 34 % with half buyers; lost within the day 27 to 47 %, between days of a month 6 to 8 %, between seasons 12 to 53 % (about half of the exports when everyone has solar). With buyers the daily profile is the limit, with solar on every home the seasonal mismatch is. Who gains at 9 Rp/kWh: a buyer about 80 CHF a year (4.6 to 4.9 % of the bill), a PV home about 35 CHF; the internal price moves the split, not the total. Discount 40, 20 and 0 %: 4.1, 3.2 and 2.2 % of gross import cost. The differences from Phase B are explained by three hypotheses that were not separated in a run (solar on every building at once, smoother synthetic load, no buyers); a Phase B rerun on a real-home district would be needed (ISS-058).

## 8. Outputs (D6)

- Portfolio file: `swiss/experiments/leg_results/leg_portfolio.json` from `swiss/pipeline/export_leg_portfolio.py` (one question, one day-profile chart, one mismatch chart, headline numbers each with a measured / modeled / assumed label, Phase B comparison).
- Dashboard page `/community/` (Deep dive, Explore) reads the same file as `web/public/bundle/leg.json`; the Phase A to C pages and their bundle files were not edited.
- Registries: SRC-015 to SRC-017, M-008 and parameters, A-062 to A-068, ISS-039 (updated), ISS-054 to ISS-058, TR-021 to TR-023, EXP-027, D-058.

## 9. Acceptance criteria

| # | Criterion | Status |
|---|---|---|
| 1 | Rules from statute and ordinance, ISS-039 closed or updated | Met for the ordinance; statute read only via ElCom; ISS-039 updated (partly closed) |
| 2 | Selection reproducible by script; counts confirmed or differences explained | Reproducible; counts **not** confirmed, differences recorded (ISS-055), cause not found |
| 3 | Communities labelled constructed, results as distributions | Met |
| 4 | Daily export sums match, error on synthetic homes reported, exports modeled unless validated | Met (also validated on measured EKZ exports; HEAPO exports stay modeled) |
| 5 | D4 compared with Phase B, differences explained | Compared; explanations are untested hypotheses |
| 6 | Headline states smaller, similar or larger | Larger, with the price-spread caveat |
| 7 | Controller saving with comfort and peak | Met: every D5 saving is shown with its cold-comfort violation and community 15-minute peak (`leg_control.md`) |
| 8 | New code has tests, registries updated | 14 new tests in `test_export_reconstruction.py`, `test_leg_communities.py`, `test_leg_exchange.py`; registries updated; the dashboard lint needs the audit bundle rebuilt (section 10) |
| 9 | Phase A to C outputs rebuild byte for byte, pages unchanged | Met for the data pipeline: `bash swiss/run_pipeline.sh` ran to the end (exit 0) on 2026-12-02; no tracked file under `data/` changed (git diff empty) and every hash of `data/canonical/MANIFEST.sha256` verifies. Dashboard pages A to C: no source or bundle file of theirs was edited; only a navigation entry and a type were added; the audit bundle itself was not rebuilt (section 10) |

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
The audit bundle (`swiss/dashboard/build_bundle.py`) must be rebuilt on a clean committed tree so that the new registry rows become nodes; until then `swiss/dashboard/lint.py` reports 21 "registry row has no node" errors for the Phase D rows and nothing else.
