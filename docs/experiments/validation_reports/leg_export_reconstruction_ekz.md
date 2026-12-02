# LEG export reconstruction: validation on measured 15-minute exports (D3, EKZ data SRC-002)

51 EKZ PV installations with measured 15-minute imports and exports in 2023 (days with any missing value dropped). Only imports and the daily export sum go into the reconstruction. Share of measured export intervals with a simultaneous import above 1 Wh: 0.3238. Exchange columns: 100 communities of 15 PV and 15 EKZ buyer meters, relative error of annual internal exchange.

| nmae_15min | nmae_hour | corr_15min | method | exch_share_true | exch_rel_err_mean | exch_rel_err_p5 | exch_rel_err_p95 |
|---|---|---|---|---|---|---|---|
| 0.326 | 0.23 | 0.922 | shape | 0.119 | 0.012 | -0.011 | 0.038 |
| 0.33 | 0.238 | 0.921 | net | 0.121 | -0.012 | -0.033 | 0.013 |
