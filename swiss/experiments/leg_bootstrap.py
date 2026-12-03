"""Phase E, task E2: how much the reference result depends on which homes are in the sample (bootstrap over homes).

Each replicate resamples, per weather station, the PV pool and the buyer pool with replacement (same sizes as the D2 pools), then
redraws the reference communities from the resampled pools the way D2 does (30 homes, 15 with PV, 200 draws per station; members
are picked without replacement from the resampled pool, so a home drawn twice in the resample can appear twice in a community) and
takes the median saving and exchange across the communities. Reported: the 90 % interval (5th to 95th percentile) of those medians
across replicates, for both stations together and per station. Two further variants resample only the PV pool or only the buyer pool
to show where the spread comes from. Prices and export reconstruction are held fixed (8 Rp/kWh, 40 % discount, A-015; net and shape,
M-008): the interval covers the sample of homes, not the assumptions. Fixed seed; runtime recorded in the report.

Writes swiss/experiments/leg_results/leg_bootstrap.csv (one row per replicate, variant and station) and docs/experiments/results/leg_bootstrap.md.
Run: cl/bin/python -I swiss/experiments/leg_bootstrap.py [--replicates 1000] [--variant-replicates 300]
"""
import argparse
import os
import sys
import time
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)
from swiss.experiments.leg_value import tariff, T  # noqa: E402
from swiss.experiments.leg_export_2026 import cases as e26cases  # noqa: E402
from swiss.models import feed_in_price as fp  # noqa: E402
from swiss.models import retail_tariff_2026 as rt  # noqa: E402

RES = os.path.join(ROOT, 'swiss', 'experiments', 'leg_results')
OUT = os.path.join(RES, 'leg_bootstrap.csv')
REPORT = os.path.join(ROOT, 'docs', 'experiments', 'results', 'leg_bootstrap.md')
STATIONS = ('8jB', 'Hg')
SIZE, N_PV, N_DRAWS = 30, 15, 200
P_EXP, DISC = 0.08, 0.4
SEED = 20261203
VARIANTS = ('both', 'pv', 'buyers')


class Homes:
    """Profiles of the 593 pooled homes in float32 for the products, prices in float64."""

    def __init__(self):
        z = np.load(os.path.join(ROOT, 'data', 'interim', 'leg_homes.npz'))
        self.ids = z['ids'].astype(int)
        self.pos = {h: i for i, h in enumerate(self.ids)}
        n = len(self.ids)
        self.I = z['imports'].reshape(n, T).astype('float32')
        self.X = {'net': z['exports_net'].reshape(n, T).astype('float32'), 'shape': z['exports_shape'].reshape(n, T).astype('float32')}
        e, nn = tariff()
        self.e, self.n = e.astype('float64'), nn.astype('float64')
        # EKZ's 2026 prices per step (D-068, A-074, A-076): energy by quarter, grid 400ST, export payment by quarter for the two Q4 cases
        q = fp.quarter_of_step() - 1
        self.e26 = np.asarray(rt.energy_by_quarter())[q]
        self.n26 = rt.GRID_2026['400ST']
        c = e26cases()
        self.p26 = {'q4min': np.asarray(c['EKZ 2026, Q4 at the 6 Rp minimum'])[q], 'q4q1': np.asarray(c['EKZ 2026, Q4 at the Q1 2026 price'])[q]}


def pools():
    p = pd.read_csv(os.path.join(ROOT, 'data', 'interim', 'leg_pools.csv'))
    return {st: {r: p[(p.Weather_ID == st) & (p.role == r)].Household_ID.to_numpy(int) for r in ('pv', 'buyer')} for st in STATIONS}


def members_matrix(homes, comms):
    """comms: list of (pv_ids, buyer_ids) per community -> counts of every home in every community (C, N) and of its PV members."""
    C, N = len(comms), len(homes.ids)
    m_all, m_pv = np.zeros((C, N), 'float32'), np.zeros((C, N), 'float32')
    for c, (a, b) in enumerate(comms):
        np.add.at(m_pv[c], [homes.pos[h] for h in a], 1)
        np.add.at(m_all[c], [homes.pos[h] for h in list(a) + list(b)], 1)
    return m_all, m_pv


def evaluate(homes, m_all, m_pv):
    """Saving (% of the community net bill) and exchange (% of imports) per community and reconstruction, D4 formulas at 8 Rp, 40 %."""
    D = (m_all @ homes.I).astype('float64')
    out = {}
    for method, X in homes.X.items():
        F = (m_pv @ X).astype('float64')
        Xt = np.minimum(D, F)
        gain = Xt @ homes.e + DISC * (Xt @ homes.n) - P_EXP * Xt.sum(1)
        bill = D @ (homes.e + homes.n) - P_EXP * F.sum(1)
        out[method] = {'saving_pct': 100 * gain / bill, 'exchange_pct': 100 * Xt.sum(1) / D.sum(1)}
        for k, p in homes.p26.items():                      # EKZ's 2026 prices, 40 % discount (D-068)
            g26 = Xt @ (homes.e26 + DISC * homes.n26 - p)
            b26 = D @ (homes.e26 + homes.n26) - F @ p
            out[method][f'saving_2026_{k}_pct'] = 100 * g26 / b26
    return out


def draw(rng, pv, by):
    """N_DRAWS communities from one station's pools: 15 PV homes and 15 buyers each, without replacement within a community."""
    kp = np.argpartition(rng.random((N_DRAWS, len(pv))), N_PV, axis=1)[:, :N_PV]
    kb = np.argpartition(rng.random((N_DRAWS, len(by))), SIZE - N_PV, axis=1)[:, :SIZE - N_PV]
    return [(pv[kp[k]], by[kb[k]]) for k in range(N_DRAWS)]


def replicate(homes, P, rng, variant):
    comms, station = [], []
    for st in STATIONS:
        pv, by = P[st]['pv'], P[st]['buyer']
        if variant in ('both', 'pv'):
            pv = rng.choice(pv, len(pv), replace=True)
        if variant in ('both', 'buyers'):
            by = rng.choice(by, len(by), replace=True)
        comms += draw(rng, pv, by)
        station += [st] * N_DRAWS
    res = evaluate(homes, *members_matrix(homes, comms))
    return res, np.array(station)


def check(homes):
    """The matrix path reproduces the D4 reference communities (leg_value_communities.csv)."""
    c = pd.read_csv(os.path.join(ROOT, 'data', 'interim', 'leg_communities.csv'))
    c = c[(c['size'] == SIZE) & (c.pv_share_asked == 0.5)]
    keys, comms = [], []
    for (st, k), g in c.groupby(['station', 'draw']):
        keys.append((st, k))
        comms.append((g[g.role == 'pv'].household_id.to_numpy(int), g[g.role == 'buyer'].household_id.to_numpy(int)))
    res = evaluate(homes, *members_matrix(homes, comms))
    ann = pd.read_csv(os.path.join(RES, 'leg_value_communities.csv'))
    ann = ann[(ann['size'] == SIZE) & (ann.pv_share_asked == 0.5)].set_index(['station', 'draw', 'method'])
    for method in ('net', 'shape'):
        d = ann.xs(method, level='method').loc[keys]
        g = d.buyer_ce + d.pv_ce + DISC * (d.buyer_cn + d.pv_cn) - 0.09 * (d.buyer_cons_kwh + d.pv_cons_kwh) + d.pv_sold_kwh * (0.09 - P_EXP)
        assert np.allclose(res[method]['saving_pct'], 100 * g / d.baseline_bill, rtol=1e-5), method
        assert np.allclose(res[method]['exchange_pct'], 100 * d.x15 / d.imports_kwh, rtol=1e-5), method
        from swiss.experiments import leg_export_2026 as e26m, leg_tariff_2026 as ltm
        a = e26m.arrays(pd.read_csv(e26m.QCSV), method)            # communities in (station, draw) order, as keys
        for k, p in (('q4min', 'EKZ 2026, Q4 at the 6 Rp minimum'), ('q4q1', 'EKZ 2026, Q4 at the Q1 2026 price')):
            ref = ltm.evaluate(a, e26cases()[p], rt.energy_by_quarter(), rt.GRID_2026['400ST'], DISC).saving_pct.to_numpy()
            assert np.allclose(res[method][f'saving_2026_{k}_pct'], ref, rtol=1e-5), (method, k)
    return res, np.array([k[0] for k in keys])


def rows_of(res, station, rep, variant):
    out = []
    for method in ('net', 'shape'):
        for st in ('all',) + STATIONS:
            sel = np.ones(len(station), bool) if st == 'all' else station == st
            out.append({'variant': variant, 'replicate': rep, 'method': method, 'station': st,
                        'median_saving_pct': float(np.median(res[method]['saving_pct'][sel])),
                        'median_exchange_pct': float(np.median(res[method]['exchange_pct'][sel])),
                        'median_saving_2026_q4min_pct': float(np.median(res[method]['saving_2026_q4min_pct'][sel])),
                        'median_saving_2026_q4q1_pct': float(np.median(res[method]['saving_2026_q4q1_pct'][sel]))})
    return out


def report(df, ref, ref_station, n_rep, n_var, seconds):
    f = lambda v: f'{np.quantile(v, .05):.2f} to {np.quantile(v, .95):.2f}'
    L = ['# E2: how much the result depends on which homes are in the sample', '',
         f'Written by `swiss/experiments/leg_bootstrap.py` (EXP-031). Bootstrap over homes: each replicate resamples each station\'s PV pool and buyer pool '
         f'with replacement and redraws the reference communities (30 homes, half with PV, {N_DRAWS} per station). {n_rep} replicates; {n_var} for each one-pool variant; '
         f'seed {SEED}; {seconds / 60:.0f} minutes on 2 CPU cores. Prices held fixed (8 Rp/kWh and the 2023 tariff, A-015; and EKZ\'s 2026 prices, D-068) with a 40 % discount, so the interval covers the sample of homes, '
         'not the assumptions. Draws measured, exports modeled (M-008), communities constructed.', '',
         '## Reference result and its interval', '',
         '| Reconstruction | Stations | Median saving, % of net bill | 90 % interval of the median | Median exchange, % of imports | 90 % interval of the median |',
         '|---|---|---|---|---|---|']
    b = df[df.variant == 'both']
    for method in ('net', 'shape'):
        for st in ('all',) + STATIONS:
            sel = np.ones(len(ref_station), bool) if st == 'all' else ref_station == st
            x = b[(b.method == method) & (b.station == st)]
            L.append(f'| {method} | {"both" if st == "all" else st} | {np.median(ref[method]["saving_pct"][sel]):.2f} | {f(x.median_saving_pct)} | '
                     f'{np.median(ref[method]["exchange_pct"][sel]):.2f} | {f(x.median_exchange_pct)} |')
    L += ['', '## Where the spread comes from (net reconstruction, both stations)', '',
          '| Resampled | Replicates | 90 % interval of the median saving | Width, points | 90 % interval of the median exchange |', '|---|---|---|---|---|']
    names = {'both': 'PV homes and buyers', 'pv': 'PV homes only', 'buyers': 'buyers only'}
    for v in VARIANTS:
        x = df[(df.variant == v) & (df.method == 'net') & (df.station == 'all')]
        L.append(f'| {names[v]} | {x.replicate.nunique()} | {f(x.median_saving_pct)} | {np.quantile(x.median_saving_pct, .95) - np.quantile(x.median_saving_pct, .05):.2f} | {f(x.median_exchange_pct)} |')
    L += ['', '## At EKZ\'s 2026 prices (headline basis since D-068; 2026 tariff 400ST and 2026 feed-in payment, 40 % discount)', '',
          '| Reconstruction | Stations | Q4 2026 payment | Median saving, % of net bill | 90 % interval of the median |', '|---|---|---|---|---|']
    for method in ('net', 'shape'):
        for st in ('all',) + STATIONS:
            sel = np.ones(len(ref_station), bool) if st == 'all' else ref_station == st
            x = b[(b.method == method) & (b.station == st)]
            for k, lab in (('q4min', 'at the minimum'), ('q4q1', 'at the Q1 2026 price')):
                L.append(f'| {method} | {"both" if st == "all" else st} | {lab} | {np.median(ref[method][f"saving_2026_{k}_pct"][sel]):.2f} | {f(x[f"median_saving_2026_{k}_pct"])} |')
    L += ['', 'Pools (D2): 8jB 46 PV homes and 331 buyers, Hg 49 PV homes and 167 buyers.']
    with open(REPORT, 'w') as fh:
        fh.write('\n'.join(L) + '\n')
    print('\n'.join(L))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--replicates', type=int, default=1000)
    ap.add_argument('--variant-replicates', type=int, default=300)
    a = ap.parse_args()
    t0 = time.time()
    homes, P = Homes(), pools()
    assert {st: {r: len(v) for r, v in d.items()} for st, d in P.items()} == {'8jB': {'pv': 46, 'buyer': 331}, 'Hg': {'pv': 49, 'buyer': 167}}
    ref, ref_station = check(homes)
    seeds = np.random.SeedSequence(SEED).spawn(len(VARIANTS))
    rows = []
    for v, ss in zip(VARIANTS, seeds):
        rng = np.random.default_rng(ss)
        for r in range(a.replicates if v == 'both' else a.variant_replicates):
            res, station = replicate(homes, P, rng, v)
            rows += rows_of(res, station, r, v)
        print(v, 'done', f'{time.time() - t0:.0f} s', flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT, index=False, float_format='%.6f')
    report(df, ref, ref_station, a.replicates, a.variant_replicates, time.time() - t0)


if __name__ == '__main__':
    main()
