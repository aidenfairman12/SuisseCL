# E3: a shared battery for the reference community

Written by `swiss/experiments/leg_battery.py` (EXP-032). 400 reference communities (30 homes, half with PV). Battery owned by the community, charged only from the community surplus in a 15-minute interval and discharged only into its deficit (StromVV art. 19h para 4, 19e para 4); usable capacity 25, 50, 100, 200 kWh, power half the capacity per hour, round trip 90 %, empty on 1 January, greedy rule (A-075). Draws measured, exports modeled (M-008), battery and prices assumed, communities constructed. Median [5th, 95th percentile] across communities. Break-even: battery price per kWh of usable capacity that the yearly value pays back over 15 years at 3 % (annuity factor 0.0838), no running costs, replacement or degradation. Runtime 5 s.

## At EKZ's 2026 prices (headline basis since D-068), discount 40 %, net reconstruction

| Battery, kWh | Q4 2026 payment | Value, CHF a year | Added saving, points | Saving with battery, % | Break-even, CHF per kWh |
|---|---|---|---|---|---|
| 25 | at the minimum | 290 [255, 330] | 0.64 [0.48, 0.85] | 4.68 [3.78, 5.75] | 138 [122, 158] |
| 25 | at the Q1 2026 price | 258 [230, 287] | 0.58 [0.44, 0.74] | 4.23 [3.43, 5.18] | 123 [110, 137] |
| 50 | at the minimum | 539 [468, 615] | 1.19 [0.90, 1.58] | 5.22 [4.21, 6.43] | 129 [112, 147] |
| 50 | at the Q1 2026 price | 483 [426, 537] | 1.08 [0.82, 1.39] | 4.73 [3.87, 5.80] | 115 [102, 128] |
| 100 | at the minimum | 969 [835, 1109] | 2.14 [1.60, 2.86] | 6.16 [5.00, 7.71] | 116 [100, 132] |
| 100 | at the Q1 2026 price | 877 [760, 987] | 1.95 [1.47, 2.57] | 5.61 [4.59, 6.98] | 105 [91, 118] |
| 200 | at the minimum | 1640 [1360, 1900] | 3.62 [2.65, 4.85] | 7.65 [6.08, 9.66] | 98 [81, 113] |
| 200 | at the Q1 2026 price | 1498 [1257, 1708] | 3.33 [2.47, 4.39] | 6.98 [5.60, 8.77] | 89 [75, 102] |

## Export price 8 Rp/kWh, discount 40 %, reconstruction: net

Without a battery: saving 4.99 [4.02, 6.26] % of the net bill; draw covered inside the community 11.52 [9.70, 13.58] %.

| Battery, kWh | Delivered, kWh a year | Full cycles a year | Draw covered inside the community, % | Value, CHF a year | Added saving, points | Saving with battery, % | Break-even, CHF per kWh |
|---|---|---|---|---|---|---|---|
| 25 | 5933 [5363, 6495] | 237 [215, 260] | 13.7 [11.7, 16.1] | 273 [249, 298] | 0.78 [0.61, 0.99] | 5.81 [4.69, 7.19] | 130 [119, 142] |
| 50 | 11163 [10014, 12241] | 223 [200, 245] | 15.7 [13.4, 18.3] | 487 [438, 535] | 1.39 [1.09, 1.79] | 6.44 [5.22, 7.93] | 116 [105, 128] |
| 100 | 20447 [18117, 22707] | 204 [181, 227] | 19.3 [16.5, 22.5] | 822 [731, 918] | 2.34 [1.82, 3.08] | 7.36 [6.03, 9.20] | 98 [87, 110] |
| 200 | 35457 [30495, 39705] | 177 [152, 199] | 25.0 [21.0, 29.4] | 1337 [1147, 1501] | 3.79 [2.84, 5.01] | 8.81 [7.09, 11.08] | 80 [68, 90] |

## Export price 8 Rp/kWh, discount 40 %, reconstruction: shape

Without a battery: saving 5.20 [4.19, 6.49] % of the net bill; draw covered inside the community 11.99 [10.09, 14.10] %.

| Battery, kWh | Delivered, kWh a year | Full cycles a year | Draw covered inside the community, % | Value, CHF a year | Added saving, points | Saving with battery, % | Break-even, CHF per kWh |
|---|---|---|---|---|---|---|---|
| 25 | 5846 [5275, 6404] | 234 [211, 256] | 14.2 [12.1, 16.6] | 265 [241, 291] | 0.75 [0.59, 0.97] | 5.99 [4.83, 7.41] | 126 [115, 139] |
| 50 | 10975 [9801, 12059] | 219 [196, 241] | 16.1 [13.7, 18.7] | 472 [424, 521] | 1.34 [1.05, 1.75] | 6.59 [5.33, 8.13] | 113 [101, 124] |
| 100 | 20065 [17813, 22368] | 201 [178, 224] | 19.6 [16.8, 22.9] | 801 [712, 897] | 2.27 [1.76, 3.00] | 7.50 [6.12, 9.38] | 96 [85, 107] |
| 200 | 34810 [29774, 39003] | 174 [149, 195] | 25.3 [21.1, 29.6] | 1302 [1116, 1464] | 3.69 [2.75, 4.87] | 8.92 [7.17, 11.23] | 78 [67, 87] |

## Break-even battery price by export price, CHF per kWh of usable capacity (net reconstruction, discount 40 %)

| Export price | 25 kWh | 50 kWh | 100 kWh | 200 kWh |
|---|---|---|---|---|
| flat 4 Rp/kWh | 256 [232, 279] | 234 [211, 258] | 207 [183, 230] | 174 [149, 195] |
| flat 6 Rp/kWh | 193 [175, 211] | 175 [158, 193] | 152 [135, 170] | 127 [108, 142] |
| flat 8 Rp/kWh (reference) | 130 [119, 142] | 116 [105, 128] | 98 [87, 110] | 80 [68, 90] |
| flat 10 Rp/kWh | 67 [61, 74] | 57 [51, 64] | 44 [39, 50] | 33 [28, 37] |
| EKZ 2026, Q4 at the minimum | 141 [130, 154] | 127 [116, 139] | 109 [98, 120] | 90 [78, 99] |
| EKZ 2026, Q4 at the Q1 2026 price | 126 [118, 133] | 113 [105, 121] | 98 [89, 106] | 81 [72, 88] |

## Sensitivities at 50 kWh (net reconstruction, 8 Rp/kWh)

| Case | Value, CHF a year | Break-even, CHF per kWh |
|---|---|---|
| discount 40 % (reference) | 487 [438, 535] | 116 [105, 128] |
| discount 20 % | 353 [318, 388] | 84 [76, 93] |
| discount 0 % | 219 [197, 241] | 52 [47, 57] |
| discount 40 %, grid-use fee paid on the losses | 436 [393, 481] | 104 [94, 115] |

## Where the battery charges, % of its yearly charge (net reconstruction, 50 kWh)

| Q1 | Q2 | Q3 | Q4 |
|---|---|---|---|
| 16.0 [12.4, 18.1] | 35.5 [33.7, 37.2] | 38.0 [35.0, 41.5] | 10.4 [8.6, 13.4] |
