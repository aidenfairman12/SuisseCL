"""Phase E, task E1: the reference community priced with EKZ's 2026 feed-in payment, quarter by quarter (A-074).

For every reference community (30 homes, half with PV; data/interim/leg_communities.csv) and both export reconstructions (M-008):
sums per quarter of the 2023 data year of imports, exports, exchange under the 15-minute rule, import cost, and the group sums of
leg_value.py. Bills and savings are linear in the price of each quarter, so any set of quarterly prices follows from these sums.
The quarters must add up to leg_value_communities.csv (checked). Writes
  swiss/experiments/leg_results/leg_export_2026_quarters.csv
  docs/experiments/results/leg_export_2026.md
Run: cl/bin/python -I swiss/experiments/leg_export_2026.py
"""
import os
import sys
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)
from swiss.models import leg_exchange as lx  # noqa: E402
from swiss.models import feed_in_price as fp  # noqa: E402
from swiss.experiments.leg_value import tariff, T  # noqa: E402

RES = os.path.join(ROOT, 'swiss', 'experiments', 'leg_results')
QCSV = os.path.join(RES, 'leg_export_2026_quarters.csv')
REPORT = os.path.join(ROOT, 'docs', 'experiments', 'results', 'leg_export_2026.md')
SETTING = (30, 0.5)
SUMS = ['imports_kwh', 'exports_kwh', 'x15', 'import_cost', 'pv_cons_kwh', 'pv_ce', 'pv_cn', 'pv_import_cost',
        'buyer_cons_kwh', 'buyer_ce', 'buyer_cn', 'buyer_import_cost', 'pv_imports_kwh', 'buyer_imports_kwh']
KEYS = ['station', 'draw', 'method']


def cases():
    """Quarterly export prices (CHF/kWh) of each case. Q4 2026 is not published yet: two stated cases (A-074)."""
    p = {k: fp.payment(v) for k, v in fp.RMP_PV_2026_CHF_MWH.items()}
    return {
        'flat 8 Rp/kWh (reference, A-015)': [0.08] * 4,
        'flat 6 Rp/kWh (EKZ 2026 minimum, A-073)': [0.06] * 4,
        'EKZ 2026, Q4 at the 6 Rp minimum': [p[1], p[2], p[3], fp.MIN_PV_UNDER_30KW],
        'EKZ 2026, Q4 at the Q1 2026 price': [p[1], p[2], p[3], p[1]],
    }


def quarter_sums():
    z = np.load(os.path.join(ROOT, 'data', 'interim', 'leg_homes.npz'))
    pos = {int(h): i for i, h in enumerate(z['ids'])}
    I = z['imports'].reshape(len(z['ids']), T)
    X = {'net': z['exports_net'].reshape(len(z['ids']), T), 'shape': z['exports_shape'].reshape(len(z['ids']), T)}
    e, n = tariff()
    qs = fp.quarter_of_step()
    comm = pd.read_csv(os.path.join(ROOT, 'data', 'interim', 'leg_communities.csv'))
    comm = comm[(comm['size'] == SETTING[0]) & (comm.pv_share_asked == SETTING[1])]
    rows = []
    for (st, k), g in comm.groupby(['station', 'draw']):
        mem = np.array([pos[int(h)] for h in g.household_id])
        ispv = (g.role == 'pv').to_numpy()
        D = I[mem].astype('float64')
        Dr = D.sum(0)
        for method in ('net', 'shape'):
            Fm = X[method][mem[ispv]].astype('float64')
            F = Fm.sum(0)
            Xt, r, _ = lx.shares(F, Dr)
            s = {'imports_kwh': Dr, 'exports_kwh': F, 'x15': Xt, 'import_cost': Dr * (e + n)}
            for grp, sel in (('pv', ispv), ('buyer', ~ispv)):
                Dg = D[sel].sum(0)
                s.update({f'{grp}_cons_kwh': Dg * r, f'{grp}_ce': Dg * r * e, f'{grp}_cn': Dg * r * n, f'{grp}_import_cost': Dg * (e + n),
                          f'{grp}_imports_kwh': Dg})
            sq = {c: fp.by_quarter(v, qs) for c, v in s.items()}
            for qi in range(4):
                rows.append({'station': st, 'draw': k, 'method': method, 'quarter': qi + 1, 'pv_homes': int(ispv.sum()),
                             'buyer_homes': int((~ispv).sum()), **{c: sq[c][qi] for c in SUMS}})
    return pd.DataFrame(rows)


def arrays(qdf, method):
    """(N, 4) arrays per sum for one reconstruction, communities in KEYS order."""
    d = qdf[qdf.method == method].sort_values(KEYS + ['quarter'])
    n = len(d) // 4
    out = {c: d[c].to_numpy('float64').reshape(n, 4) for c in SUMS}
    out['pv_homes'] = d.pv_homes.to_numpy()[::4]
    out['buyer_homes'] = d.buyer_homes.to_numpy()[::4]
    return out


def evaluate(a, prices, disc):
    """Per-community results for quarterly prices (4,) CHF/kWh and a grid-fee discount. Internal price = midpoint of the
    community's export-weighted price and 10 Rp/kWh (A-073 rule with the weighted price; the community total does not depend on it)."""
    p = np.asarray(prices, dtype='float64')
    pe = fp.weighted(p, a['exports_kwh'])
    pint = (pe + 0.10) / 2
    bill = (a['import_cost'] - p * a['exports_kwh']).sum(1)
    pvbill = (a['pv_import_cost'] - p * a['exports_kwh']).sum(1)
    pv = (a['pv_ce'] + disc * a['pv_cn']).sum(1) - pint * a['pv_cons_kwh'].sum(1) + (a['x15'] * (pint[:, None] - p)).sum(1)
    by = (a['buyer_ce'] + disc * a['buyer_cn']).sum(1) - pint * a['buyer_cons_kwh'].sum(1)
    return pd.DataFrame({'export_weighted_rp': 100 * pe, 'shared_weighted_rp': 100 * fp.weighted(p, a['x15']), 'internal_rp': 100 * pint,
                         'saving_pct': 100 * (pv + by) / bill, 'gain_chf': pv + by,
                         'pv_home_chf': pv / a['pv_homes'], 'pv_home_pct': 100 * pv / pvbill,
                         'buyer_chf': by / a['buyer_homes'], 'buyer_pct': 100 * by / a['buyer_import_cost'].sum(1)})


def check(qdf):
    """The quarters add up to the annual sums of D4, and the flat 8 Rp case reproduces the D4 saving."""
    ann = pd.read_csv(os.path.join(RES, 'leg_value_communities.csv'))
    ann = ann[(ann['size'] == SETTING[0]) & (ann.pv_share_asked == SETTING[1])].sort_values(KEYS).reset_index(drop=True)
    tot = qdf.groupby(KEYS)[SUMS].sum().reset_index().sort_values(KEYS).reset_index(drop=True)
    pairs = [('imports_kwh', 'imports_kwh'), ('exports_kwh', 'exports_kwh'), ('x15', 'x15'), ('x15', 'pv_sold_kwh'),
             ('import_cost', 'baseline_import_cost'), ('pv_cons_kwh', 'pv_cons_kwh'), ('pv_ce', 'pv_ce'), ('pv_cn', 'pv_cn'),
             ('buyer_cons_kwh', 'buyer_cons_kwh'), ('buyer_ce', 'buyer_ce'), ('buyer_cn', 'buyer_cn')]
    for mine, theirs in pairs:
        assert np.allclose(tot[mine], ann[theirs], rtol=1e-7, atol=1e-4), (mine, theirs)
    for method in ('net', 'shape'):
        a = arrays(qdf, method)
        d = ann[ann.method == method]
        g = d.buyer_ce + d.pv_ce + 0.4 * (d.buyer_cn + d.pv_cn) - 0.09 * (d.buyer_cons_kwh + d.pv_cons_kwh) + d.pv_sold_kwh * (0.09 - 0.08)
        assert np.allclose(evaluate(a, [0.08] * 4, 0.4).saving_pct.to_numpy(), (100 * g / d.baseline_bill).to_numpy(), rtol=1e-6)


def q3(v):
    return f'{np.median(v):.2f} [{np.quantile(v, .05):.2f}, {np.quantile(v, .95):.2f}]'


def report(qdf):
    cs = cases()
    a = {m: arrays(qdf, m) for m in ('net', 'shape')}
    L = ['# E1: the reference community priced with EKZ\'s 2026 feed-in payment', '',
         'Written by `swiss/experiments/leg_export_2026.py` (EXP-030). Reference community: 30 homes, half with PV, 400 constructed communities '
         '(two weather stations, 200 draws each). Exports modeled (M-008), draws measured, prices assumed. Median [5th, 95th percentile] across communities. '
         'Retail tariff unchanged (EKZ standard 2023, A-015).', '',
         '## Quarterly export price, Rp/kWh', '',
         '| Case | Q1 | Q2 | Q3 | Q4 |', '|---|---|---|---|---|']
    L += [f'| {c} | ' + ' | '.join(f'{100 * v:.2f}' for v in p) + ' |' for c, p in cs.items()]
    L += ['', 'BFE reference market price for solar 2026 (SRC-019): Q1 102.66, Q2 38.96, Q3 85.40 CHF/MWh; Q4 is published on 15 January 2027. '
          'EKZ pays the quarterly price, at least 6.00 Rp/kWh for PV under 30 kW (SRC-018, A-074).', '',
          '## Where the exports and the exchange fall, % of the year (net reconstruction)', '',
          '| Quarter | Exports | Exchanged at 15 min | Imports |', '|---|---|---|---|']
    an = a['net']
    for qi in range(4):
        L.append(f'| Q{qi + 1} | ' + ' | '.join(q3(100 * an[c][:, qi] / an[c].sum(1)) for c in ('exports_kwh', 'x15', 'imports_kwh')) + ' |')
    L += ['', '## Saving, % of the community net bill', '']
    for m in ('net', 'shape'):
        L += [f'### Reconstruction: {m}', '', '| Case | Export-weighted price, Rp/kWh | Price of the shared kWh, Rp/kWh | Discount 40 % | Discount 20 % | Discount 0 % |',
              '|---|---|---|---|---|---|']
        for c, p in cs.items():
            r = {dc: evaluate(a[m], p, dc) for dc in (0.4, 0.2, 0.0)}
            L.append(f'| {c} | {q3(r[0.4].export_weighted_rp)} | {q3(r[0.4].shared_weighted_rp)} | ' + ' | '.join(q3(r[dc].saving_pct) for dc in (0.4, 0.2, 0.0)) + ' |')
        L.append('')
    L += ['## Per home at a 40 % discount (net reconstruction)', '', '| Case | Internal price, Rp/kWh | PV home, CHF a year | PV home, % of own net bill | Buyer, CHF a year | Buyer, % of own bill |',
          '|---|---|---|---|---|---|']
    for c, p in cs.items():
        r = evaluate(an, p, 0.4)
        L.append(f'| {c} | {q3(r.internal_rp)} | {q3(r.pv_home_chf)} | {q3(r.pv_home_pct)} | {q3(r.buyer_chf)} | {q3(r.buyer_pct)} |')
    with open(REPORT, 'w') as f:
        f.write('\n'.join(L) + '\n')
    print('\n'.join(L))


def main():
    qdf = quarter_sums()
    qdf.to_csv(QCSV, index=False, float_format='%.6f')
    qdf = pd.read_csv(QCSV)                      # check what was written, rounding included
    check(qdf)
    report(qdf)


if __name__ == '__main__':
    main()
