# LEG rules used in Phase D (task D1)

Read 2026-12-02. Sources: SRC-015 (StromVV change AS 2025 139, in force 2026-01-01), SRC-016 (ElCom FAQ ch. 9). StromVG art. 17d ff. only as cited there. Not read: SRC-017. Articles were summarised by a fetch agent; re-read verbatim before quoting in the completion report.

| Topic | Rule | Source |
|---|---|---|
| Perimeter | one municipality, by location of the grid connection point; same grid area; same grid level (7, or 7 using 5); none above 36 kV and no use of levels above 36 kV | StromVG 17d 2-3; StromVV 19e 3; FAQ 9.2-9.3 |
| Generation share | generation capacity at least 5 % of the connection capacity of all consumers; plants under 500 h/year excluded | StromVV 19e 1-2 |
| Metering | all participants have a smart meter; operator installs within 3 months on request | StromVG 17d 2b; StromVV 8a decies 6 |
| Exchange per interval | 15-minute values; exchanged = min(total fed in, total drawn); allocated by share of draw | StromVV 19g 4 |
| Discount | 40 % on the grid-use tariff of exchanged energy; 20 % if reaching a participant needs voltage transformation | StromVV 19h 1-3 |
| Not discounted | metering tariff, system services, reserve, grid surcharge, levies | 19h 5; FAQ 9.4 |
| Storage | feeds in no more per billing period than it draws; arbitrage barred (out of Phase D scope) | 19h 4; FAQ 9.1 |
| Fees | internal data processing, billing and cost split in a written agreement; metering fee owed by each consumer | 19f 1; FAQ 9.5 |

## What changes against Phase B (A-027)

- Interval accounting min(feed-in, draw) matches the Phase B rule. The 40 / 20 % discount matches. The Phase B finding is not contradicted by the law.
- New: perimeter is one municipality, so a weather-station group is a weaker constraint (A-063).
- New: metering tariff gets no discount; Phase B did not model metering fees.
- Open (ISS-054): scope of the discount within the grid-use tariff; feed-in-remunerated plants.

## Design consequence

No change to the D2-D4 design, so no execution proposal is needed (plan 9.2). D4 reports the discount at 40 and 20 % as planned.
