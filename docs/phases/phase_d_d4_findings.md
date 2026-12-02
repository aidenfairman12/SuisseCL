# Phase D, task D4: what the real homes say about LEG value

Full tables: [leg_value.md](../experiments/results/leg_value.md). Method: swiss/experiments/leg_value.py, leg_value_report.py; 4,000 community-method rows (10, 30, 100 homes, PV share 50 / 100 %, stations 8jB and Hg, 200 draws each). Labels: exports MODELED (M-008), communities CONSTRUCTED (A-063), tariff and prices ASSUMED (EKZ two-tier standard tariff, export 8 Rp/kWh, internal 9 Rp/kWh, discount 40 % on the grid-use tariff, A-062).

## Headline (criterion 6)

The LEG value comes out **larger than in Phase B**, by roughly 3 to 6 times on the same basis (net-bill saving, 100 % PV communities), but about half of it is a price-spread assumption, not the LEG rule.

| | Phase B (six composite buildings, all with PV) | D4, 100 % PV communities | D4, 50 % PV communities |
|---|---|---|---|
| internal exchange, % of imports | 3 to 4 | 6.2 to 8.5 | 10.2 to 12.5 |
| saving, % of net bill | 0.7 to 1.4 | 3.7 to 6.2 | 4.4 to 5.4 |

Medians; communities of 10 homes spread wider (see the table file). The saving is the community total, median of 200 draws, 15-minute rule, `net` reconstruction.

## What drives it

- **Where the energy is lost.** Of exported energy, the 15-minute rule exchanges 7 to 8 % in all-PV communities and 28 to 34 % with half buyers. Intraday mismatch (midday solar, evening and winter demand) loses 28 to 47 % of exports, day-to-day variation 6 to 8 %, the seasonal mismatch 12 to 53 %. In all-PV communities the seasonal loss dominates (about half of exports find no use because summer surplus meets winter heat). With buyers in the community the intraday loss dominates. The portfolio chart should therefore show the daily profile (surplus against demand over the day), and say that the seasonal mismatch is the limit once everyone has PV.
- **Price spread vs discount.** 54 % of the saving comes from the assumed gap between retail energy price (10.35 Rp) and export price (8 Rp); the 40 % grid discount is the other 46 %. With 0 % discount the saving is still about 2.2 % of import cost. A LEG gain at a different feed-in price would be different. The discount sensitivities (40 / 20 / 0 %: 4.1 / 3.2 / 2.2 % of gross import cost) show the rule's own part.
- **Who gains.** At 9 Rp/kWh a buyer saves about 80 CHF a year (about 4.6 to 4.9 % of the bill) and a PV home about 35 CHF; moving the internal price from 6 to 12 Rp swings the split (PV home -14 to +86 CHF, buyer 131 to 30 CHF) and leaves the community total unchanged.
- **Reconstruction.** The `shape` method gives 4 % more exchange than `net`; the validation error is of the same size (ISS-057). Treat both as a range.

## Why it differs from Phase B (criterion 5) - hypotheses, not tested

1. Phase B's six buildings all had PV sized to their annual import, so exports coincided and nobody else could absorb them; the HEAPO 100 %-PV communities are many different homes with mixed PV sizes and timing, which pools demand and surplus better (exchange 6 to 8 % against 3 to 4 %).
2. The 50 %-PV communities have buyers by design, which Phase B did not have.
3. Phase B load was a synthetic composite of sampled meters (ISS-018), smoother than real households.
These explanations are plausible and not separated in a run; a Phase B rerun on a real-home district would be needed.

## Limits

Communities are not legal LEGs (same station, not same municipality, A-063); the buyer pool is made of unknown-flag homes (A-064); the size-100 setting reuses almost all PV homes of a station, so draws differ mostly in buyers; the gap fill (A-067) touches 0.5 % of 15-minute cells and 2,127 export days; the scope of the discount is settled by the ordinance text as the whole standard grid-use tariff (ISS-054); the half-scope case (equal to the 20 % row) is kept as a lower bound.

## Update 2026-12-02 (gate preparation, D-061)

- The daily-file cutoff was corrected (ISS-060) and D2 to D4 rerun: 123 control PV homes, reference community exchange 11.5 % of imports, saving 5.0 % of the net bill (before: 11.6 and 5.1).
- Export-price sensitivity (A-073) in `leg_value.md`: saving at a 40 % discount is 7.6, 6.4, 5.0 and 3.5 % of the net bill at export prices of 4, 6, 8 and 10 Rp/kWh; at 0 % discount 5.5, 4.2, 2.7 and 1.0 %. The share from the price spread is 73, 66, 54 and 29 % at 40 %. The portfolio headline is now in absolute numbers and shows the discount-only case (2.3 % of the bill).
