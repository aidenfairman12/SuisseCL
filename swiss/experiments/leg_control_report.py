"""Phase D, task D5: summary of leg_control_naive.csv / leg_control_perfect.csv -> docs/experiments/results/leg_control.md.
Every saving is shown with its comfort change and community-peak change beside it (criterion 7). Totals over the 8 test weeks per PV assignment (draw);
median [min, max] over the 6 draws. Run: cl/bin/python -I swiss/experiments/leg_control_report.py"""
import os
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
R = os.path.join(ROOT, 'swiss', 'experiments', 'leg_results')
LABEL = {'thermostat': 'Thermostat (reference)', 'mpc_indiv': 'Planner, own bill only', 'mpc_leg': 'Planner with community exchange term',
         'mpc_leg_peak': 'Planner with exchange term and peak term', 'opt_leg': 'Exact optimum with exchange term (ceiling, perfect foresight)'}
ORDER = list(LABEL)


def q(s, d=1):
    return f'{s.median():.{d}f} [{s.min():.{d}f}, {s.max():.{d}f}]'


def md(t):
    t = t.reset_index()
    return '| ' + ' | '.join(map(str, t.columns)) + ' |\n|' + '---|' * len(t.columns) + '\n' + '\n'.join('| ' + ' | '.join(map(str, r)) + ' |' for r in t.itertuples(index=False))


def table(df, weeks=None):
    d = df if weeks is None else df[df.week.isin(weeks)]
    agg = d.groupby(['draw', 'ctrl']).agg(bill=('bill', 'sum'), bill_leg=('bill_leg', 'sum'), x=('exchange_kwh', 'sum'), imp=('imports_kwh', 'sum'), cold=('cold_kh', 'sum'),
                                          hot=('hot_kh', 'sum'), hp=('hp_kwh', 'sum'), peak=('peak_kw', 'max')).reset_index()
    ref = agg[agg.ctrl == 'thermostat'].set_index('draw')
    ceil = agg[agg.ctrl == 'opt_leg'].set_index('draw')
    rows = []
    for c in ORDER:
        a = agg[agg.ctrl == c].set_index('draw')
        sav = 100 * (ref.bill_leg - a.bill_leg) / ref.bill_leg
        sav_nl = 100 * (ref.bill - a.bill) / ref.bill
        share = 100 * (ref.bill_leg - a.bill_leg) / (ref.bill_leg - ceil.bill_leg)
        rows.append({'controller': LABEL[c], 'saving, % of bill with LEG': q(sav), 'saving, % of bill without LEG': q(sav_nl),
                     'exchange, % of imports': q(100 * a.x / a.imp), 'exchange change vs thermostat, kWh': q(a.x - ref.x, 0),
                     'highest community 15-min import, kW (change %)': q(a.peak, 0) + ' (' + q(100 * (a.peak / ref.peak - 1), 0) + ')',
                     'cold K h per home': q(a.cold, 1), 'hot K h per home (thermostat itself exceeds the band)': q(a.hot, 0), 'heat-pump electricity change, %': q(100 * (a.hp / ref.hp - 1), 1),
                     'share of ceiling, %': q(share, 0) if c != 'thermostat' else '-'})
    return md(pd.DataFrame(rows).set_index('controller'))


out = ['# D5: LEG-aware heat-pump control in a community of metered homes with assumed PV\n']
out.append('24 HEAPO control homes with a measured heat-pump meter (air-source, house), PV ASSUMED on 12 of them (Phase B rule, 6 random assignments), one community, no battery, tariff EKZ two-tier, '
           'export 8 Rp/kWh, discount 40 % (A-062, A-068). Eight Phase B test weeks on the UTC year. 15-minute steps, 36 h horizon, replanned every 3 h; the plant is the RC model (M-005), so '
           'results isolate forecast error and the objective, not model mismatch. Heat-pump electricity is MODELED from derived heat (M-001); other load measured; PV assumed. '
           'Totals over the 8 weeks; median [min, max] over the 6 assignments. Weeks without heating (June to September) change nothing: the planners have no flexibility there.\n')
for mode, lab in (('naive', 'Forecast: other load = same quarter one week earlier (naive); weather and PV known'), ('perfect', 'Forecast: perfect')):
    df = pd.read_csv(os.path.join(R, f'leg_control_{mode}.csv'))
    out.append(f'\n## {lab}\n')
    out.append('All eight weeks:\n')
    out.append(table(df))
    out.append('\nHeating weeks only (weeks 3, 10, 16, 49):\n')
    out.append(table(df, [3, 10, 16, 49]))
text = '\n'.join(out) + '\n'
open(os.path.join(ROOT, 'docs', 'experiments', 'results', 'leg_control.md'), 'w').write(text)
print(text)
