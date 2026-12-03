<!--
PHASE E PLAN — draft 1 (2026-12-03)
Extension after the Phase D gate (D-063). Authorisation, changes and the final scope are recorded in docs/decisions/decision_log.md.
-->

# Phase E — Firmer numbers and what would raise the value of sharing

**Document type:** Agent execution specification
**Status:** Authorised 2026-12-03 (D-064) on the owner's agreement to the five proposals below. Tasks E1 to E5 done on 2026-12-03; see `phase_e_completion_report.md`. Phase E approved at the gate 2026-12-03 (D-069).
**Builds on:** Phase D as approved (D-063). Phase D outputs may gain fields; no Phase D number changes without a new decision. Phases A to C stay frozen.

---

## 1. Objective

Phase D found that sharing solar saves a community of 30 heat-pump homes about 5 % of its bill, that the export price moves that most, and that most shared solar arrives at the wrong time. Phase E makes the headline firmer and asks what would raise it:

1. Price the exports with what EKZ actually pays in 2026, not an assumed 8 Rp/kWh (the open item of D-063).
2. Give the uncertainty that comes from which homes were measured, not only from how communities were drawn.
3. Test whether a shared battery recovers the solar that arrives at the wrong time of day, and what it may cost to pay off.
4. Explain why real homes exchange about three times more than the six-building composite (ISS-058).
5. Bring the results to the site, finish its detail pages, meet the CC BY attribution terms, and write a two-page summary.

## 2. Tasks

**E1 — Export price from 2026 data**

- Record EKZ's 2026 rule (SRC-018: base payment at least 6.00 Rp/kWh for PV under 30 kW, equal to the BFE quarterly reference market price where higher, plus up to 3.00 Rp/kWh for guarantees of origin) and the published 2026 BFE quarterly reference market prices for solar as a new source.
- Compute the 2026 export price a small installation receives, quarter by quarter, and weight it by the quarter's modeled exports.
- Add it as a labelled case to the export-price block (A-073 method, bills are linear in the export price). The headline reference stays 8 Rp/kWh until the owner decides (E1 ends with that question). Decided: it stays (D-065).

**E2 — Uncertainty from the homes**

- Bootstrap over homes: resample each station's PV pool and buyer pool with replacement, redraw the reference communities (30 homes, half with PV) from the resampled pools, and take the median saving and exchange of each replicate. Report the 90 % interval of the median across replicates.
- Report the reference result per weather station as well.
- Fixed seeds; at least 200 replicates; runtime recorded.

**E3 — Shared battery**

- One battery per community, owned by the community, charged only from community surplus (feed-in above draw in the interval) and discharged only to cover community draw. This complies with StromVV 19h 4 (storage feeds in no more than it draws, no arbitrage) and 19e 4 (one community only).
- Sizes 0, 25, 50, 100 and 200 kWh for the reference community; power half the capacity per hour; round-trip efficiency 90 %; empty on 1 January. All assumptions.
- Report the added exchange, the added saving (CHF a year and % of the net bill, by export price) and the battery cost per kWh at which it pays off over 15 years at 3 % (all assumed), for both export reconstructions.
- E3b (separate decision after E3): heat-pump control on the real PV homes, the D5 extension left open in D-063. Not run (D-066).

**E4 — Why real homes share more (ISS-058)**

- Decompose the gap between the composite (exchange 3 to 4 % of imports, Phase B) and the real-home result (11.5 %) with the same 15-minute rule: the composite as in Phase B, the composite with solar on half the buildings, real homes all with PV, real homes half with PV, and a check of the time step (hourly against 15 minutes).
- Each step changes one thing; the steps that cannot be built from committed data are reported as not built, not estimated.

**E5 — Site and summary**

- Home page: the 2026 price case, the bootstrap interval in "How far to trust it", and a battery section.
- Detail pages (Scenarios, Controllers, Climate, Cooling, Houses, Explorer): plain labels, no registry IDs in prose, shorter text.
- Footer: a link to each licence and a note that the project changed the data (CC BY 4.0 terms; open item 1 in `web/README.md`).
- A two-page PDF summary of both studies for applications.

## 3. Labels and rules

- Every new number is labelled measured, modeled, synthetic or assumed; communities stay constructed.
- New code has tests; new results are written by scripts from committed or reproducible inputs; registries are updated (SRC, A, EXP, D, ISS).
- Numbers on the site come from bundle files; prose holds no digits outside placeholders.
- The audit bundle is rebuilt on a clean committed tree on the owner's machine (it needs the CityLearn environment), then `lint.py --check-fresh`.

## 4. Order and checkpoints

E1 → E2 → E3 → E4 → E5. Checkpoints with the owner: after E1 (whether the 2026 price becomes the headline reference), after E3 (whether to run E3b), and at the gate.
