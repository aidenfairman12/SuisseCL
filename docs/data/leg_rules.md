# LEG rules used in Phase D (task D1)

Read 2026-12-02. Sources: SRC-015 (StromVV change AS 2025 139, in force 2026-01-01), SRC-016 (ElCom FAQ ch. 9). StromVG art. 17d ff. only as cited there. Not read: SRC-017 (VSE recommendation); nothing in this document or in any D4/D5 number relies on it. The table below was first made from a fetch-agent summary; on 2026-12-02 art. 18 and 19e to 19h were re-read word for word from the Fedlex HTML (sha256 aa22cc25...b9b3) and the quotes in the last section are verbatim.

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
- Settled by the text (ISS-054, see "Verbatim reading"): the discount base is the whole standard grid-use tariff, less the items of 19h 5; the ordinance is silent on feed-in-remunerated plants.

## Design consequence

No change to the D2-D4 design, so no execution proposal is needed (plan 9.2). D4 reports the discount at 40 and 20 % as planned.


## Verbatim reading of the ordinance (ISS-054)

Source: SRC-015, AS 2025 139, art. 18, 19e to 19h, read in German on 2026-12-02. Quotes are the sentences that decide the two open questions; the English line after each is a paraphrase.

**19h Abs. 1:** "Der Abschlag auf dem Netznutzungstarif, den die Teilnehmer der Gemeinschaft für den Bezug von selbst erzeugter Elektrizität geltend machen können (Art. 17e Abs. 3 StromVG), beträgt 40 Prozent ihres Netznutzungstarifs nach Artikel 18 Absatz 3." The discount is 40 % of the participant's grid-use tariff as defined in art. 18 para 3.

**18 Abs. 3:** "Die Netzbetreiber legen für jede Kundengruppe einen Standardtarif fest und bezeichnen diesen als solchen. Sie dürfen den Endverbrauchern weitere Tarife zur Auswahl anbieten." So the base is the standard tariff of the customer group. The sentence names no component and no split into energy, power and base charge.

**19h Abs. 2:** "Zum Abschlag berechtigt ist die Elektrizitätsmenge nach Artikel 19g Absatz 4 Buchstabe b." The eligible quantity is the allocated exchange quantity, in kWh.

**19h Abs. 5:** "Ohne Abschlag in Rechnung zu stellen sind: a. die Kosten für Systemdienstleistungen; b. die Kosten für die Stromreserve nach WResV; c. der Netzzuschlag nach Artikel 35 EnG; d. die Abgaben und Leistungen an Gemeinwesen." These four items are the only exclusions the text names.

**19h Abs. 3:** "... verringert sich der Abschlag für alle Endverbraucher der Gemeinschaft auf 20 Prozent." One rate for the whole community, not per pair of members.

**19g Abs. 4 a/b:** "Als selbst erzeugte und unter Inanspruchnahme des Verteilnetzes in der Gemeinschaft abgesetzte Elektrizitätsmenge gilt auf Basis der Lastgangwerte von fünfzehn Minuten die kleinere der beiden Summen von der gesamten innerhalb der Gemeinschaft eingespeisten Elektrizitätsmenge einerseits und der gesamten von der Gemeinschaft bezogenen Elektrizitätsmenge andererseits; ... Die nach Buchstabe a massgebliche Menge wird dem einzelnen Teilnehmer gemäss seinem Anteil an der gesamten von der Gemeinschaft bezogenen Elektrizitätsmenge zugeordnet." This is the rule M-011 implements.

**19g Abs. 6:** "Die Ermittlung der Mengen, die jede einer Gemeinschaft zugeordneten Erzeugungsanlage entweder im Rahmen der Gemeinschaft an einen dritten Abnehmer oder im Rahmen der Abnahme- und Vergütungspflicht an den Verteilnetzbetreiber oder an einen Dritten Abnehmer abgibt, richtet sich nach Absatz 4." Plants assigned to a community can also deliver under the feed-in obligation; the surplus that leaves the community is measured by the same rule.

**19e Abs. 4:** "Erzeugungsanlagen und Speicher dürfen nur in eine Gemeinschaft eingesetzt werden."

### Answers

(a) **Whole tariff or part?** The text says the whole standard grid-use tariff (art. 18 para 3), less the four items of 19h 5. It does not say "energy component only". It also does not say how a fixed or power charge is turned into a discount on a kWh quantity (19h 2 gives the eligible quantity in kWh). The EKZ tariff file used in D4 (SRC-002, "Netz 400F") holds the grid-use tariff as one Rp/kWh figure per interval (4.7 / 7.6). Whether that figure still contains system-services cost, which 19h 5a excludes, is not stated in the file. So: scope 1.0 is the reading of the text and is the base case; it is an upper bound only to the extent that the file's Rp/kWh figure contains the excluded items. The 0.5 case stays as a labelled lower bound: art. 18a para 2 requires the standard tariff of the basic customer group to carry a non-degressive work component of at least 50 % or 70 % (or to be dynamic), so a volumetric share below 0.5 is not allowed for that group. The discount base does not change; no D4 rerun is needed on this account.

(b) **May plants with feed-in remuneration join?** The ordinance is silent: 19e to 19h contain no sentence that admits or bars them. 19g Abs. 6 treats quantities delivered "im Rahmen der Abnahme- und Vergütungspflicht" as a normal output of a plant assigned to a community, which suggests the surplus may still be remunerated, but it is not an express permission. D4 and D5 assume PV homes can join with the surplus beyond the exchange paid at the export price (A-068). Whether a given operator accepts them is an operator question (EKZ conditions, SRC-013), not one the ordinance answers.

### Not read

SRC-017 (VSE branch recommendation BD LEG-CH 2025 V2) was not read. ElCom FAQ 9.2 says one of its requirements has no legal basis, so it is not used as a rule source. Nothing in Phase D depends on it.
