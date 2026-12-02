"""Phase D, task D5: validation of M-010 on homes with a separate heat-pump meter (D-060). ACCEPTANCE RULE FIXED BEFORE THE RUN (A-071):
the method is acceptable for the extension to the real PV homes if the median absolute annual error of space-heating electricity is at most 15 % and the pooled hourly
NMAE (sum |estimate - truth| / sum truth) is at most 0.6. Truth = measured heat-pump electricity after the baseline/space-heating split of M-001 (split_baseline).
Homes: all 47 clean metered homes (treatment homes included; visits do not change what the method sees) and the 24 homes of the D5 community.
Run: cl/bin/python -I swiss/validation/hp_disaggregation_validation.py"""
import os
import sys
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)
from swiss.models.heat_pump import split_baseline  # noqa: E402
from swiss.models.hp_disaggregation import disaggregate  # noqa: E402
from swiss.pipeline.build_leg_homes import fill_cells  # noqa: E402
from swiss.pipeline.build_leg_hp_homes import load_pair  # noqa: E402

REPORT = os.path.join(ROOT, 'docs', 'experiments', 'validation_reports', 'hp_disaggregation.md')


def main():
    s = pd.read_csv(os.path.join(ROOT, 'data', 'interim', 'leg_households.csv'))
    sel = s[(s.cov_2023 >= 0.95) & (s.n_dup_ts == 0) & (s.n_neg == 0) & s.has_hp_submeter]
    hidx = pd.date_range('2023-01-01', periods=8760, freq='h', tz='UTC')
    w = pd.read_csv(os.path.join(ROOT, 'data', 'canonical', 'weather_klo_2023_hourly.csv'), parse_dates=['timestamp_utc']).set_index('timestamp_utc').reindex(hidx).ffill().bfill()
    temp = w.temp_c
    d5 = set(np.load(os.path.join(ROOT, 'data', 'interim', 'leg_hp_homes.npz'))['ids'].tolist())
    rows = []
    for _, r in sel.iterrows():
        tot, hp = load_pair(r.Household_ID)
        tot, _ = fill_cells(tot); hp, _ = fill_cells(hp)
        hp = np.minimum(hp, tot)
        tH = pd.Series(tot.reshape(-1, 4).sum(1), index=hidx)
        hH = pd.Series(hp.reshape(-1, 4).sum(1), index=hidx)
        _, sh_true, _ = split_baseline(hH, None, temp)
        for m in ('regress', 'subtract'):
            est = disaggregate(tH, temp, m)
            T = sh_true.to_numpy(); E = est.to_numpy()
            dT = pd.Series(T, index=hidx).resample('D').sum(); dE = pd.Series(E, index=hidx).resample('D').sum()
            rows.append(dict(home=int(r.Household_ID), method=m, d5=int(r.Household_ID) in d5, true_kwh=T.sum(), est_kwh=E.sum(), annual_err=E.sum() / T.sum() - 1 if T.sum() > 0 else np.nan,
                             nmae_h=np.abs(E - T).sum() / max(T.sum(), 1e-9), corr_daily=float(np.corrcoef(dT, dE)[0, 1]),
                             hp_share_total=float(hp.sum() / tot.sum())))
    df = pd.DataFrame(rows)
    out = []
    for lab, d in (('all clean metered homes', df), ('the 24 homes of the D5 community', df[df.d5])):
        for m, g in d.groupby('method'):
            pooled = (g.nmae_h * g.true_kwh).sum() / g.true_kwh.sum()
            out.append({'homes': lab, 'method': m, 'n': len(g), 'median |annual error|': round(g.annual_err.abs().median(), 3), 'median annual error': round(g.annual_err.median(), 3),
                        'pooled hourly NMAE': round(pooled, 3), 'median daily r': round(g.corr_daily.median(), 3),
                        'acceptable (rule A-071)': bool(g.annual_err.abs().median() <= 0.15 and pooled <= 0.6)})
    res = pd.DataFrame(out)
    print(res.to_string())
    md = '| ' + ' | '.join(res.columns) + ' |\n|' + '---|' * len(res.columns) + '\n' + '\n'.join('| ' + ' | '.join(map(str, r)) + ' |' for r in res.itertuples(index=False))
    with open(REPORT, 'w') as f:
        f.write('# Heat-pump disaggregation (M-010): validation on metered homes (D5)\n\nTruth: measured heat-pump electricity after the M-001 split into baseline and space heating, hourly. '
                'Acceptance rule fixed before the run (A-071): median absolute annual error <= 15 % and pooled hourly NMAE <= 0.6. `regress` = degree-day regression plus intraday shape; '
                '`subtract` = total minus mean warm-day profile. Hourly totals from 15-minute meters, Kloten temperature.\n\n' + md + '\n')
    df.to_csv(os.path.join(ROOT, 'swiss', 'experiments', 'leg_results', 'hp_disaggregation_homes.csv'), index=False)


if __name__ == '__main__':
    main()
