<!--
PHASE D PLAN — draft 1 (2026-12-02)
Proposed extension of the master plan (docs/master_plan.md). Not part of version 1.0.
Authorisation, changes and the final scope are to be recorded in docs/decisions/decision_log.md.
-->

# Phase D — Energy community with real homes

**Document type:** Agent execution specification
**Status:** Authorised 2026-12-02 (D-058) for D1 to D4 and D6. D5 authorised 2026-12-02 (D-059). Phase D approved at the gate 2026-12-03 (D-063).
**Reopens:** a project marked complete. Phases A to C stay frozen (see acceptance criterion 9).

---

## 1. Objective

Measure what a local electricity community (LEG) is worth to heat-pump homes with solar, using real households instead of the six-building composite, and test whether control can raise that value without raising the community peak.

The Phase B result this phase replaces (`phase_b_completion_report.md` section 7, A-027): six composite buildings with assumed PV, one EKZ document as the rule source (ISS-039); zero-action bill falls 0.7 to 1.4 %, internal exchange is 3 to 4 % of imports because exports and imports rarely coincide.

The phase also produces the data for one portfolio stop: one question, one chart, one number, each labelled measured, modeled or assumed.

## 2. Data facts that shape the phase

Checked on 2026-12-02 against `data/raw/heapo/extracted/heapo_data/` (SRC-001). Re-check in D2; differences go to the issues register.

| Fact | Count / detail |
|---|---|
| Households in HEAPO | 1,408 |
| Flagged with PV (`Installation_HasPVSystem`) | 516 (134 flagged without, 758 unknown) |
| PV households with 15-minute total imports for all of 2023 and daily exports | **371** |
| ... by weather station | 8jB 166, Hg 120 (both in DER-006), wDD 21, z6I 19, HbsbG 18, sV3mR 16, ceOxS 10, MqO 1 |
| ... with a separate 15-minute heat-pump meter | **3** |
| Exports (`kWh_returned_Total`) | daily files only; 15-minute files hold imports only |

Consequences:

- 15-minute imports are net of self-consumption, so PV output and gross consumption are not observed in sunny intervals, and 15-minute exports are not observed at all. Task D3 reconstructs them.
- For almost every home the heat-pump load is not metered separately. Any control work (D5) needs it disaggregated first.
- Location is known only to the weather station. A real LEG perimeter cannot be reproduced.
- No indoor temperature and no thermal output (SRC-001 notes).

## 3. Tasks

**Task D1 — Rules and review**

- Read the statute and ordinance cited in ISS-039 (StromVG art. 17d ff., StromVV art. 19e ff.), the ElCom FAQ on the Mantelerlass (LEG chapter, update of 2026-02-10) and the VSE branch recommendation BD LEG – CH 2025 V2.
- Record as sources and assumptions: eligibility (perimeter, grid level, minimum generation share), the grid-fee discount (40 %, 20 % across a transformer), which tariff components it applies to, how internal exchange is counted per metering interval, and fees.
- Close or update ISS-039.
- Prepare an execution proposal if the rules change the design (plan 9.2).

**Task D2 — Household selection and communities**

- Select households from raw data with a script: 2023 coverage, gaps, duplicates and negatives as in Phase A. Do not assume the Phase A gap (2023-10-29) applies to all homes; check it.
- Treatment households had on-site visits. Check what `Group` and `AffectsTimePoint` mark and keep visit effects out of every comparison (for example, use only periods the field marks as unaffected, or control households only).
- PV status: use the flag plus daily exports. Record the rule for homes with unknown flags as an assumption.
- Communities: draw members from one weather-station group only. Label them constructed (same weather, not the same street). Settings: community sizes 10, 30 and 100; PV shares 50 % and 100 % (homes without PV are the buyers of surplus). Draw many communities per setting so results are distributions, not one district.

**Task D3 — Reconstruct 15-minute exports**

- Model each home's 15-minute PV shape (`swiss/models/pv.py`, `swiss/pipeline/build_pv.py`; irradiance as in Phase B). Capacity is unknown for most homes; fit it from daily exports.
- Constraint: exports occur only in intervals where measured import is at or near zero, and each day's reconstructed exports equal the measured daily export.
- Validation: daily totals are the input, so held-out days cannot validate the method. Use (a) synthetic homes with known PV and load, aggregated to the HEAPO format and reconstructed; (b) any open dataset with 15-minute import and export, if one can be found (register it and ask before downloading). If (b) is not found, label the reconstructed exports as modeled.
- Report the reconstruction error from (a) and how much the D4 results move with it.

**Task D4 — LEG value at zero action (main result)**

- Per interval: internal exchange under the D1 rules. Per home and community: bill change, and who gains (PV owners against buyers).
- Split the mismatch: is it mostly seasonal (winter heat, summer solar) or mostly daily (midday solar, evening heat)? The answer decides the portfolio chart.
- Compare with Phase B section 7 (0.7 to 1.4 %, 3 to 4 %) and explain differences.
- Sensitivities: discount 40 / 20 %, internal price, community size, PV share.
- D4 does not depend on D5 and is reported on its own.

**Task D5 — LEG-aware control (authorised separately after D4)**

- Heat-pump load per home: disaggregate from the 15-minute totals. Starting reference: Brudermueller, Breer and Staake (2023), *Disaggregation of Heat Pump Load Profiles From Low-Resolution Smart Meter Data*, doi:10.1145/3600100.3623731. Validate on the 3 homes with separate meters and state that 3 is too few to generalise.
- Thermal demand through the heat-pump model (`swiss/models/heat_pump.py`) and RC parameters per home (`swiss/pipeline/fit_rc_params.py`). Start with a subset of homes.
- Controllers: MPC (`swiss/experiments/mpc.py`) with an LEG price term and the district peak term from Phase B section 8c; the exact optimum as ceiling where feasible (extend `oracle_ev_leg.py`). Cluster runs as in Phase B.
- Report change in internal exchange, bill, comfort and community peak together.

**Task D6 — Outputs**

- Registries: sources, models, experiments; assumptions from A-062, issues from ISS-054, decisions from D-058.
- Dashboard: a new page or District-view scenario. Phase A to C pages unchanged.
- Portfolio export: one script that writes a small JSON with the chart series, the headline numbers and a measured / modeled / assumed label on each.
- Phase D completion report (section 5).

## 4. Acceptance criteria

1. LEG rules are taken from the statute and ordinance and cited; ISS-039 is closed or updated.
2. Household selection is reproducible from raw data by a script; the counts in section 2 are confirmed or the differences are explained.
3. Communities are labelled constructed, and results are reported as distributions across draws.
4. For every home and day, reconstructed exports sum to the measured daily export; the reconstruction error on synthetic homes is reported; exports are labelled modeled unless validated on measured 15-minute exports.
5. D4 results are compared with Phase B section 7 and differences explained.
6. The headline states what the data show, whether the LEG value comes out smaller, similar or larger than in Phase B.
7. If D5 runs, no controller saving is shown without its comfort and community-peak effect beside it.
8. New code has tests; all registries are updated.
9. Phase A to C outputs rebuild byte for byte (`swiss/run_pipeline.sh`) and their dashboard pages are unchanged.

## 5. Phase D completion report

- Rule sources and what changed from the EKZ-only assumptions.
- Household selection and data quality.
- Community construction and its limits.
- Export reconstruction method and validation.
- D4 results and sensitivities; comparison with Phase B.
- D5 results, if authorised.
- Portfolio headline and the label of each number.
- Remaining limitations and reproduction instructions.

## 6. Out of scope

Real LEG perimeters or locations; batteries; EVs; other operators' LEG tariffs beyond the D4 sensitivities; reinforcement learning.

## 7. Indicative effort

D1 to D4: 5 to 8 working days. D5: 8 to 15 working days. Indicative, not deadlines; data and validation issues take precedence.
