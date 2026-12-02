"""Phase D, task D3 validation (b): measured 15-minute exports (EKZ/ETH dataset SRC-002, already in data/raw/ekz).

Installations with 15-minute imports AND exports (kWh_to_grid) play the HEAPO role: only imports and the daily export sum are given
to the reconstruction, which is then compared with the measured 15-minute exports. Buyers for the community test are EKZ meters
without any export. Shape input is the same Kloten model as for HEAPO homes.
Run: cl/bin/python -I swiss/validation/leg_export_validation_ekz.py
"""
import os
import sys
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)
from swiss.models.export_reconstruction import reconstruct_year  # noqa: E402
from swiss.pipeline.leg_data import IDX, pv_shape_15min  # noqa: E402
from swiss.validation.leg_export_validation import md, metrics  # noqa: E402

REPORT = os.path.join(ROOT, 'docs', 'experiments', 'validation_reports', 'leg_export_reconstruction_ekz.md')
E = os.path.join(ROOT, 'data', 'raw', 'ekz', 'extracted', 'smart_meter_data')


def load(mid):
    q = pd.read_csv(os.path.join(E, f'{mid}.csv'), sep=';', usecols=['timestamp_utc', 'kWh_to_installation', 'kWh_to_grid'])
    q['timestamp_utc'] = pd.to_datetime(q.timestamp_utc, utc=True)
    q = q.drop_duplicates('timestamp_utc').set_index('timestamp_utc').reindex(IDX)
    return q.kWh_to_installation.to_numpy().reshape(365, 96), q.kWh_to_grid.to_numpy().reshape(365, 96)


def main():
    m = pd.read_csv(os.path.join(ROOT, 'data', 'interim', 'ekz_meters.csv'))
    ok = (m.cov_2023 >= 0.95) & (m.n_dup_ts == 0)
    pvm = m[ok & (m.kwh_export_2023 > 50)]['0_meter_id'].tolist()
    byr = m[ok & (m.kwh_export_2023 == 0) & (m['0_object_type'] == 'Single-family house')]['0_meter_id'].tolist()
    y = pv_shape_15min()
    out, T, R = {}, {'net': [], 'shape': []}, {'net': [], 'shape': []}
    simul, used = [], []
    for mid in pvm:
        imp, x = load(mid)
        full = ~np.isnan(imp).any(axis=1) & ~np.isnan(x).any(axis=1)
        if full.sum() < 300:
            continue
        used.append(mid)
        xz = np.where(full[:, None], x, 0.0)
        iz = np.where(full[:, None], imp, np.nan)
        simul.append(((imp > 1e-3) & (x > 1e-3))[full].sum() / max((x > 1e-3)[full].sum(), 1))
        Ed = np.where(full, xz.sum(1), np.nan)
        for meth in ['shape', 'net']:
            r, _ = reconstruct_year(iz, y, Ed, meth)
            T[meth].append(xz[full]); R[meth].append(r[full])
    print(len(used), 'EKZ PV installations used; share of export intervals with simultaneous import', round(float(np.mean(simul)), 4))
    rows = []
    for meth in ['shape', 'net']:
        mm = metrics(np.concatenate(T[meth]), np.concatenate(R[meth]))
        mm['method'] = meth
        rows.append(mm)
    # communities: 15 PV installations + 15 buyers, 100 draws
    rg = np.random.default_rng(5)
    buy = {b: load(b)[0] for b in rg.choice(byr, 40, replace=False)}
    buy = {k: np.where(np.isnan(v), np.nanmedian(v, axis=0), v) for k, v in buy.items()}
    pvd = {}
    for i, mid in enumerate(used):
        imp, x = load(mid)
        full = ~np.isnan(imp).any(axis=1) & ~np.isnan(x).any(axis=1)
        pvd[mid] = (np.where(full[:, None], imp, 0.0), np.where(full[:, None], x, 0.0), full)
    comm = {'shape': [], 'net': []}
    for meth in comm:
        rec = {mid: reconstruct_year(np.where(f[:, None], i, np.nan), y, np.where(f, x.sum(1), np.nan), meth)[0] for mid, (i, x, f) in pvd.items()}
        for k in range(100):
            pv_ids = rg.choice(used, 15, replace=False)
            by_ids = rg.choice(list(buy), 15, replace=False)
            draw = sum(pvd[i][0] for i in pv_ids) + sum(buy[b] for b in by_ids)
            ft = sum(pvd[i][1] for i in pv_ids)
            fr = sum(np.nan_to_num(rec[i]) for i in pv_ids)
            et, er = np.minimum(ft, draw).sum(), np.minimum(fr, draw).sum()
            comm[meth].append((er / et - 1, et / draw.sum()))
    for r in rows:
        c = np.array(comm[r['method']])
        r.update(exch_share_true=c[:, 1].mean(), exch_rel_err_mean=c[:, 0].mean(), exch_rel_err_p5=np.quantile(c[:, 0], .05),
                 exch_rel_err_p95=np.quantile(c[:, 0], .95))
    df = pd.DataFrame(rows)
    print(df.round(3).to_string())
    with open(REPORT, 'w') as f:
        f.write('# LEG export reconstruction: validation on measured 15-minute exports (D3, EKZ data SRC-002)\n\n')
        f.write(f'{len(used)} EKZ PV installations with measured 15-minute imports and exports in 2023 (days with any missing value '
                'dropped). Only imports and the daily export sum go into the reconstruction. Share of measured export intervals with '
                f'a simultaneous import above 1 Wh: {np.mean(simul):.4f}. Exchange columns: 100 communities of 15 PV and 15 EKZ '
                'buyer meters, relative error of annual internal exchange.\n\n')
        f.write(md(df.round(3)) + '\n')


if __name__ == '__main__':
    main()
