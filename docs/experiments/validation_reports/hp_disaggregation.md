# Heat-pump disaggregation (M-010): validation on metered homes (D5)

Truth: measured heat-pump electricity after the M-001 split into baseline and space heating, hourly. Acceptance rule fixed before the run (A-071): median absolute annual error <= 15 % and pooled hourly NMAE <= 0.6. `regress` = degree-day regression plus intraday shape; `subtract` = total minus mean warm-day profile. Hourly totals from 15-minute meters, Kloten temperature.

| homes | method | n | median |annual error| | median annual error | pooled hourly NMAE | median daily r | acceptable (rule A-071) |
|---|---|---|---|---|---|---|---|
| all clean metered homes | regress | 47 | 0.103 | 0.058 | 0.389 | 0.962 | True |
| all clean metered homes | subtract | 47 | 0.167 | 0.165 | 0.363 | 0.971 | False |
| the 24 homes of the D5 community | regress | 24 | 0.088 | 0.062 | 0.369 | 0.968 | True |
| the 24 homes of the D5 community | subtract | 24 | 0.213 | 0.189 | 0.391 | 0.97 | False |
