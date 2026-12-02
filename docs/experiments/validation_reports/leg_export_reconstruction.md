# LEG export reconstruction: validation on synthetic homes (D3)

60 HEAPO buyer homes (measured load, no PV) with synthetic PV; daily exports are the only export input. Shape perturbation: exact = true output equals the modeled shape; moderate / strong = day cloud factor and 15-minute noise (sd 0.25 / 0.15 and 0.45 / 0.30). Metrics are energy-weighted over all home-days; exchange columns are for 100 random communities of 30 homes (15 with PV), relative error of the annual internal exchange against truth.

| nmae_15min | nmae_hour | corr_15min | level | method | share_fallback | exch_share_true | exch_rel_err_mean | exch_rel_err_p5 | exch_rel_err_p95 |
|---|---|---|---|---|---|---|---|---|---|
| 0.116 | 0.095 | 0.992 | exact | shape | 0.0 | 0.116 | 0.056 | 0.044 | 0.071 |
| 0.103 | 0.083 | 0.993 | exact | net | 0.0 | 0.116 | -0.035 | -0.047 | -0.023 |
| 0.19 | 0.12 | 0.975 | moderate | shape | 0.0 | 0.114 | 0.053 | 0.044 | 0.064 |
| 0.189 | 0.116 | 0.976 | moderate | net | 0.0 | 0.114 | -0.037 | -0.049 | -0.022 |
| 0.3 | 0.163 | 0.936 | strong | shape | 0.0 | 0.115 | 0.049 | 0.04 | 0.059 |
| 0.302 | 0.164 | 0.936 | strong | net | 0.0 | 0.115 | -0.034 | -0.046 | -0.021 |
