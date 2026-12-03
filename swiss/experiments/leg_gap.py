"""Phase E, task E4: why real homes exchange about three times more than the six-building composite (ISS-058).

Every case uses zero action and the same rule, exchange = min(community feed-in, community draw) in each step, and reports it as a share
of the community draw (imports). The cases change one thing at a time between the Phase B composite and the Phase D reference community:
  composite: the six buildings of Phase B at zero action (trace ALG-001, hourly, no PV) minus PV of the Phase B sizing (ratio 1.0: annual yield
             equal to annual demand, capped by the usable roof, so the apartment buildings reach 39 to 78 %) on all six buildings; on all six at
             ratio 0.5 (half the demand, same roof caps); on three of the six (all 20 choices).
  real homes: the constructed communities of D2 (30 homes; all with PV, or half with PV = reference), 15-minute meter values, and the same
             values summed to hours (meters count import and export separately, so the hourly sums do not net within a home).
The composite reproduces Phase B (ev_leg.json: 4,607 kWh exchanged of 157,880 kWh imports) before anything changes. The composite at
15 minutes is not built: its zero-action run needs the CityLearn 15-minute datasets, which are not committed.

Writes swiss/experiments/leg_results/leg_gap.csv and docs/experiments/results/leg_gap.md.
Run: cl/bin/python -I swiss/experiments/leg_gap.py
"""
import itertools
import json
import os
import sys
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)
from swiss.experiments.leg_bootstrap import Homes, members_matrix  # noqa: E402

RES = os.path.join(ROOT, 'swiss', 'experiments', 'leg_results')
OUT = os.path.join(RES, 'leg_gap.csv')
REPORT = os.path.join(ROOT, 'docs', 'experiments', 'results', 'leg_gap.md')
ROLES = ['SFH-low', 'SFH-mid', 'SFH-high', 'MFH-small', 'MFH-medium', 'MFH-large']
PHASE_B = {'zero_internal_kwh': 4607.472238600097, 'zero_import_kwh': 157879.6377031951}      # oracle_results/ev_leg.json, S2, delta 0.4


def composite():
    """Zero-action hourly net consumption of the six buildings (kWh, no PV) and the hourly PV yield per kWp; kWp per building by ratio."""
    t = json.load(open(os.path.join(ROOT, 'web', 'public', 'bundle', 'trace_ALG-001_zero_action.json')))
    net = np.array([t['arrays'][f'b{i}_net_kwh'] for i in range(1, 7)], dtype='float64')
    pv = pd.read_csv(os.path.join(ROOT, 'data', 'canonical', 'pv', 'pv_ac_w_per_kwp_2023_hourly.csv')).pv_ac_w_per_kwp.to_numpy()[:t['n']] / 1000.0
    meta = json.load(open(os.path.join(ROOT, 'data', 'canonical', 'pv', 'pv_capacity_2023.json')))
    kwp = {r: np.array([meta['buildings'][role]['ratios'][r]['kwp'] for role in ROLES]) for r in ('0.5', '1.0')}
    return net, pv, kwp


def exchange(F, D):
    """F, D: community feed-in and draw per step, (..., T). Returns exchanged, imports, exports (kWh)."""
    return np.minimum(F, D).sum(-1), D.sum(-1), F.sum(-1)


def composite_case(net, pv, kwp_vec):
    z = net - kwp_vec[:, None] * pv[None, :]
    return exchange(np.maximum(-z, 0).sum(0), np.maximum(z, 0).sum(0))


def real_cases(homes):
    c = pd.read_csv(os.path.join(ROOT, 'data', 'interim', 'leg_communities.csv'))
    out = {}
    for share in (0.5, 1.0):
        cc = c[(c['size'] == 30) & (c.pv_share_asked == share)]
        comms = [(g[g.role == 'pv'].household_id.to_numpy(int), g[g.role == 'buyer'].household_id.to_numpy(int)) for _, g in cc.groupby(['station', 'draw'])]
        m_all, m_pv = members_matrix(homes, comms)
        D = (m_all @ homes.I).astype('float64')
        for method, X in homes.X.items():
            F = (m_pv @ X).astype('float64')
            out[(share, method, '15 min')] = exchange(F, D)
            out[(share, method, 'hour')] = exchange(F.reshape(len(F), -1, 4).sum(2), D.reshape(len(D), -1, 4).sum(2))
    return out


def check(real):
    """The 15-minute real-home cases reproduce D4 (leg_value_communities.csv)."""
    ann = pd.read_csv(os.path.join(RES, 'leg_value_communities.csv'))
    for share in (0.5, 1.0):
        for method in ('net', 'shape'):
            d = ann[(ann['size'] == 30) & (ann.pv_share_asked == share) & (ann.method == method)].sort_values(['station', 'draw'])
            x, i, e = real[(share, method, '15 min')]
            assert np.allclose(x, d.x15, rtol=1e-5) and np.allclose(i, d.imports_kwh, rtol=1e-5) and np.allclose(e, d.exports_kwh, rtol=1e-5)


def rows():
    net, pv, kwp = composite()
    x, i, e = composite_case(net, pv, kwp['1.0'])
    assert np.isclose(x, PHASE_B['zero_internal_kwh'], rtol=1e-6) and np.isclose(i, PHASE_B['zero_import_kwh'], rtol=1e-6)
    R = []

    def add(case, step, kind, x, i, e, n=1):
        x, i, e = np.atleast_1d(x), np.atleast_1d(i), np.atleast_1d(e)
        for k in range(len(x)):
            R.append({'case': case, 'step': step, 'kind': kind, 'member': k, 'n': n, 'exchanged_kwh': x[k], 'imports_kwh': i[k], 'exports_kwh': e[k],
                      'exchange_pct_of_imports': 100 * x[k] / i[k], 'exports_pct_of_imports': 100 * e[k] / i[k], 'exchange_pct_of_exports': 100 * x[k] / e[k]})
    add('Composite, PV on all six (Phase B)', 'hour', 'composite', x, i, e)
    add('Composite, PV on all six at ratio 0.5', 'hour', 'composite', *composite_case(net, pv, kwp['0.5']))
    for k, sel in enumerate(itertools.combinations(range(6), 3)):
        v = np.zeros(6)
        v[list(sel)] = kwp['1.0'][list(sel)]
        x, i, e = composite_case(net, pv, v)
        R.append({'case': 'Composite, PV on three of six', 'step': 'hour', 'kind': 'composite', 'member': k, 'n': 20, 'with_pv': '+'.join(ROLES[j] for j in sel),
                  'exchanged_kwh': x, 'imports_kwh': i, 'exports_kwh': e, 'exchange_pct_of_imports': 100 * x / i, 'exports_pct_of_imports': 100 * e / i,
                  'exchange_pct_of_exports': 100 * x / e})
    homes = Homes()
    real = real_cases(homes)
    check(real)
    for (share, method, step), (x, i, e) in real.items():
        add(f'Real homes, {"all" if share == 1.0 else "half"} with PV ({method})', step, 'real homes', x, i, e, n=len(x))
    return pd.DataFrame(R)


def report(df):
    f = lambda v: f'{np.median(v):.2f} [{np.quantile(v, .05):.2f}, {np.quantile(v, .95):.2f}]' if len(v) > 1 else f'{float(v.iloc[0]):.2f}'
    L = ['# E4: why real homes exchange more than the six-building composite', '',
         'Written by `swiss/experiments/leg_gap.py` (EXP-033). Zero action everywhere; exchange = min(community feed-in, community draw) in each step, as a share of '
         'the community draw. Composite: the six Phase B buildings (modeled loads, PV modeled with assumed sizes); real homes: the D2 communities of 30 homes '
         '(draws measured, exports modeled, M-008). For several members: median [5th, 95th percentile] across communities or choices. '
         'The composite with PV on all six reproduces Phase B exactly (4,607 kWh of 157,880 kWh). The composite at 15 minutes is not built '
         '(its zero-action run needs the CityLearn 15-minute datasets, which are not committed).', '',
         '| Case | Step | Members | Exchange, % of imports | Exports, % of imports | Exchange, % of exports |', '|---|---|---|---|---|---|']
    order = ['Composite, PV on all six (Phase B)', 'Composite, PV on all six at ratio 0.5', 'Composite, PV on three of six',
             'Real homes, all with PV (net)', 'Real homes, half with PV (net)', 'Real homes, all with PV (shape)', 'Real homes, half with PV (shape)']
    for case in order:
        for step in ('hour', '15 min'):
            g = df[(df.case == case) & (df.step == step)]
            if len(g):
                L.append(f'| {case} | {step} | {len(g)} | {f(g.exchange_pct_of_imports)} | {f(g.exports_pct_of_imports)} | {f(g.exchange_pct_of_exports)} |')
    g = df[df.case == 'Composite, PV on three of six'].sort_values('exchange_pct_of_imports')
    L += ['', 'Composite with PV on three of six, lowest and highest choice: '
          f'{g.iloc[0].with_pv} {g.iloc[0].exchange_pct_of_imports:.2f} %, {g.iloc[-1].with_pv} {g.iloc[-1].exchange_pct_of_imports:.2f} %.']
    med = lambda case, step: float(df[(df.case == case) & (df.step == step)].exchange_pct_of_imports.median())
    a0, a1 = med('Composite, PV on all six (Phase B)', 'hour'), med('Composite, PV on three of six', 'hour')
    rh, rq = med('Real homes, half with PV (net)', 'hour'), med('Real homes, half with PV (net)', '15 min')
    b1 = med('Real homes, all with PV (net)', 'hour')
    L += ['', '## The gap step by step (net reconstruction, medians, % of imports)', '',
          '| Path | Step | From | To | Change, points |', '|---|---|---|---|---|',
          f'| A | PV on three of the six buildings instead of all six | {a0:.2f} | {a1:.2f} | {a1 - a0:+.2f} |',
          f'| A | real homes instead of the composite, half with PV | {a1:.2f} | {rh:.2f} | {rh - a1:+.2f} |',
          f'| A, B | 15 minutes instead of hours | {rh:.2f} | {rq:.2f} | {rq - rh:+.2f} |',
          f'| B | real homes instead of the composite, all with PV | {a0:.2f} | {b1:.2f} | {b1 - a0:+.2f} |',
          f'| B | half the homes with PV instead of all | {b1:.2f} | {rh:.2f} | {rh - b1:+.2f} |', '',
          'The two paths split the gap differently because the steps interact. Both show that it matters a lot whether every building has panels or only half of them, '
          'that real homes exchange more than the composite at the same PV share, and that the 15-minute rule takes away little. '
          'For given building series, a longer step can only raise the community exchange (the minimum of sums is at least the sum of minimums), so the hourly step '
          'of Phase B does not by itself explain why it exchanged less; how the composite would behave at 15 minutes is not built.']
    with open(REPORT, 'w') as fh:
        fh.write('\n'.join(L) + '\n')
    print('\n'.join(L))


def main():
    df = rows()
    df.to_csv(OUT, index=False, float_format='%.6f')
    report(pd.read_csv(OUT))


if __name__ == '__main__':
    main()
