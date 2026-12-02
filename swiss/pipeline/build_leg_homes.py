"""Phase D, task D4 input: gap-filled 2023 15-minute imports for every household used in a community, with reconstructed exports for PV homes.

Gap rule (A-067): a missing 15-minute import takes the mean of the same interval on the day before and after, else the median of the same
interval within 7 days, else the home's median for that interval. A missing daily export takes the mean of the neighbouring days' export,
else the nearest reported day within 7 days, else 0. Exports are then reconstructed (M-008, both methods) on the filled imports.
Writes data/interim/leg_homes.npz (float32): ids, is_pv, imports (H,365,96), exports_net, exports_shape, n_filled_cells, n_filled_days.
Run: cl/bin/python -I swiss/pipeline/build_leg_homes.py
"""
import os
import sys
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)
from swiss.models.export_reconstruction import reconstruct_year  # noqa: E402
from swiss.pipeline.leg_data import load_daily_export, load_imports, pv_shape_15min  # noqa: E402


def fill_cells(a):
    a = a.copy()
    med = np.nanmedian(a, axis=0)
    n = 0
    for d, t in zip(*np.where(np.isnan(a))):
        n += 1
        nb = [a[k, t] for k in (d - 1, d + 1) if 0 <= k < a.shape[0]]
        nb = [v for v in nb if not np.isnan(v)]
        if len(nb) == 2:
            a[d, t] = np.mean(nb)
            continue
        w = a[max(0, d - 7):d + 8, t]
        w = w[~np.isnan(w)]
        a[d, t] = np.median(w) if len(w) else med[t]
    return a, n


def fill_days(e):
    e = e.copy()
    n = 0
    for d in np.where(np.isnan(e))[0]:
        n += 1
        nb = [e[k] for k in (d - 1, d + 1) if 0 <= k < len(e) and not np.isnan(e[k])]
        if len(nb) == 2:
            e[d] = np.mean(nb)
            continue
        w = [(abs(k - d), e[k]) for k in range(max(0, d - 7), min(len(e), d + 8)) if not np.isnan(e[k])]
        e[d] = min(w)[1] if w else 0.0
    return e, n


def main():
    pool = pd.read_csv(os.path.join(ROOT, 'data', 'interim', 'leg_pools.csv')).set_index('Household_ID')
    comm = pd.read_csv(os.path.join(ROOT, 'data', 'interim', 'leg_communities.csv'))
    ids = np.array(sorted(set(comm.household_id)))
    y = pv_shape_15min()
    I, XN, XS, pv, nc, nd = [], [], [], [], [], []
    for k, h in enumerate(ids):
        is_pv = pool.loc[h, 'role'] == 'pv'
        imp, c = fill_cells(load_imports(h))
        pv.append(is_pv); nc.append(c)
        I.append(imp.astype('float32'))
        if is_pv:
            e, dd = fill_days(load_daily_export(h))
            nd.append(dd)
            XN.append(reconstruct_year(imp, y, e, 'net')[0].astype('float32'))
            XS.append(reconstruct_year(imp, y, e, 'shape')[0].astype('float32'))
        else:
            nd.append(0)
            XN.append(np.zeros((365, 96), 'float32')); XS.append(np.zeros((365, 96), 'float32'))
        if k % 50 == 0:
            print(k, len(ids), flush=True)
    np.savez_compressed(os.path.join(ROOT, 'data', 'interim', 'leg_homes.npz'), ids=ids, is_pv=np.array(pv), imports=np.array(I),
                        exports_net=np.array(XN), exports_shape=np.array(XS), n_filled_cells=np.array(nc), n_filled_days=np.array(nd))
    print('done', len(ids), 'homes; filled cells', int(sum(nc)), 'of', len(ids) * 35040, '; filled export days', int(sum(nd)))


if __name__ == '__main__':
    main()
