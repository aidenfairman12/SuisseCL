"""Phase D, task D3 validation (a): synthetic PV homes with known 15-minute exports.

True load = measured 15-minute imports of HEAPO homes without PV (buyer role, stations 8jB and Hg). A PV system is added with
capacity set from an annual PV/load ratio and a true output = modeled shape x day cloud factor x interval noise (the reconstruction
only sees the UNPERTURBED shape). Net = load - PV gives imports and exports; the daily export is the only export information handed
to the reconstruction (the HEAPO format). Compared: per-interval error, hourly error, and the community internal exchange.
Run: cl/bin/python -I swiss/validation/leg_export_validation.py [n_homes]
"""
import os
import sys
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)
from swiss.models.export_reconstruction import reconstruct_year  # noqa: E402
from swiss.pipeline.leg_data import load_imports, pv_shape_15min  # noqa: E402

REPORT = os.path.join(ROOT, 'docs', 'experiments', 'validation_reports', 'leg_export_reconstruction.md')


def perturb(rng, y, level):
    if level == 'exact':
        return y.copy()
    sd_day, sd_q = {'moderate': (0.25, 0.15), 'strong': (0.45, 0.30)}[level]
    day = np.clip(rng.lognormal(-sd_day ** 2 / 2, sd_day, (365, 1)), 0.2, 1.6)
    noise = np.clip(rng.lognormal(-sd_q ** 2 / 2, sd_q, y.shape), 0.3, 1.8)
    return y * day * noise


def make_home(rng, load, y, level):
    ratio = rng.uniform(0.5, 1.5)
    cap = ratio * np.nansum(load) / y.sum()
    pv = cap * perturb(rng, y, level)
    net = load - pv
    imp = np.clip(net, 0, None)
    exp = np.clip(-net, 0, None)
    return imp, exp, cap


def metrics(true_x, rec_x):
    a, b = true_x.ravel(), rec_x.ravel()
    ah, bh = true_x.reshape(-1, 24, 4).sum(2).ravel(), rec_x.reshape(-1, 24, 4).sum(2).ravel()
    return {'nmae_15min': np.abs(a - b).sum() / a.sum(), 'nmae_hour': np.abs(ah - bh).sum() / ah.sum(),
            'corr_15min': float(np.corrcoef(a, b)[0, 1])}


def md(df):
    h = '| ' + ' | '.join(df.columns) + ' |\n|' + '---|' * len(df.columns) + '\n'
    return h + '\n'.join('| ' + ' | '.join(str(v) for v in r) + ' |' for r in df.itertuples(index=False))


def main(n_homes=60):
    pool = pd.read_csv(os.path.join(ROOT, 'data', 'interim', 'leg_pools.csv'))
    ids = pool[(pool.role == 'buyer') & pool.Weather_ID.isin(['8jB', 'Hg'])].Household_ID.sample(n_homes, random_state=7).tolist()
    y = pv_shape_15min()
    loads = []
    for h in ids:
        l = load_imports(h)
        med = np.nanmedian(l, axis=0)
        loads.append(np.where(np.isnan(l), med, l))
    rows, comm = [], []
    for level in ['exact', 'moderate', 'strong']:
        rng = np.random.default_rng({'exact': 1, 'moderate': 2, 'strong': 3}[level])
        homes = [make_home(rng, l, y, level) for l in loads]
        for method in ['shape', 'net']:
            T, R, flags = [], [], []
            for imp, exp, cap in homes:
                E = exp.sum(1)
                r, fl = reconstruct_year(imp, y, E, method)
                assert np.allclose(r.sum(1), E, atol=1e-6), 'daily constraint violated'
                T.append(exp); R.append(r); flags.append(fl)
            m = metrics(np.concatenate(T), np.concatenate(R))
            fl = np.concatenate(flags)
            m.update(level=level, method=method, share_fallback=float((fl[np.concatenate([t.sum(1) for t in T]) > 0] > 0).mean()))
            rows.append(m)
            # community exchange: groups of 30 with 15 PV homes (random subsets of the synthetic homes), buyers = remaining loads
            rg = np.random.default_rng(11)
            for k in range(100):
                sel = rg.choice(len(homes), 30, replace=False)
                pvh, by = sel[:15], sel[15:]
                imp_t = sum(homes[i][0] for i in pvh) + sum(loads[i] for i in by)
                feed_t = sum(homes[i][1] for i in pvh)
                feed_r = sum(R[i] for i in pvh)
                # draw = total imports including those of PV homes' residual; internal exchange per interval = min(feed, draw)
                ex_t = np.minimum(feed_t, imp_t).sum()
                ex_r = np.minimum(feed_r, imp_t).sum()
                comm.append({'level': level, 'method': method, 'rel_err': ex_r / ex_t - 1,
                             'exch_share_true': ex_t / imp_t.sum()})
    res = pd.DataFrame(rows)
    cm = pd.DataFrame(comm).groupby(['level', 'method']).agg(
        exch_share_true=('exch_share_true', 'mean'), exch_rel_err_mean=('rel_err', 'mean'),
        exch_rel_err_p5=('rel_err', lambda s: s.quantile(.05)), exch_rel_err_p95=('rel_err', lambda s: s.quantile(.95))).reset_index()
    out = res.merge(cm, on=['level', 'method'])
    pd.set_option('display.width', 200)
    print(out.round(3).to_string())
    with open(REPORT, 'w') as f:
        f.write('# LEG export reconstruction: validation on synthetic homes (D3)\n\n')
        f.write(f'{n_homes} HEAPO buyer homes (measured load, no PV) with synthetic PV; daily exports are the only export input. '
                'Shape perturbation: exact = true output equals the modeled shape; moderate / strong = day cloud factor and 15-minute '
                'noise (sd 0.25 / 0.15 and 0.45 / 0.30). Metrics are energy-weighted over all home-days; exchange columns are for '
                '100 random communities of 30 homes (15 with PV), relative error of the annual internal exchange against truth.\n\n')
        f.write(md(out.round(3)) + '\n')


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 60)
