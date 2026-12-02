# Phase D household selection (task D2)

Scripts: `swiss/pipeline/select_leg_households.py` (screen, about 3 minutes), `swiss/pipeline/leg_communities.py` (roles and draws). Tests: `swiss/tests/test_leg_communities.py`.

## Counts against plan section 2 (ISS-055)

| Step | Homes |
|---|---|
| households with 15-minute data | 1,407 (1,408 in total) |
| flagged PV with 15-minute data | 516 |
| ... 2023 coverage 0.95 or more, no duplicates, no negatives | 321 |
| ... any daily export reported | 215 |
| ... exports on 300 or more days, positive on 100 or more | 131 (132 before the cutoff fix, ISS-060) |
| ... control group only | 123 (8 treatment homes dropped) |
| ... flagged PV usable in the two big stations | 8jB 46, Hg 49 |

The plan's 371 is reproduced from the overview-file flags (`docs/data/heapo_overview_reconciliation.md`, ISS-055 closed); it counts date span and column existence, not 2023 coverage or exports. Of those 371, 254 report any export in 2023 and 160 do so on 300 or more days; the screening above is stricter (coverage, duplicates, negatives). The count of 3 PV homes with a separate HP meter is not reproduced: the overview flag gives 0 among the 371 and 1 PV home with a clean 2023 sub-meter.

## Visit marks

`Group` is control (1,193) or treatment (214). `AffectsTimePoint` is `unknown` for control homes and before/during/after visit for treatment homes (2023: 137 after-visit-only, 44 with all three, 19 before-visit-only). Rule: control homes only, so no visit effect enters any comparison.

## Buyer pools

Flagged-False homes do not pass the filters, so buyers are unknown-flag homes with no reported daily export (A-064): 8jB 331, Hg 167.

## Communities

Sizes 10 and 30 at PV shares 50 and 100 %, size 100 at 50 % (46/49 % achieved), 200 draws each, stations 8jB and Hg. Size 100 at 100 % PV is infeasible. Communities are constructed (same weather station, not the same municipality; A-063).

## Gaps

UTC day 2023-10-29 is missing for every home checked (60 of 60); other gaps of up to 18 days exist (ISS-056).
