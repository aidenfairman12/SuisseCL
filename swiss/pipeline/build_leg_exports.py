"""Phase D, task D3: reconstruct 15-minute exports (MODELED) for every PV home of the D2 pool.
Reads leg_pools.csv; writes data/interim/leg_exports_modeled.npz (float32): ids, imports (H,365,96), exports (H,365,96) for
method 'net' and exports_shape for method 'shape', flags (H,365), daily_export (H,365), y (365,96).
Run: cl/bin/python -I swiss/pipeline/build_leg_exports.py
"""
import os
import sys
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)
from swiss.models.export_reconstruction import reconstruct_year  # noqa: E402
from swiss.pipeline.leg_data import load_daily_export, load_imports, pv_shape_15min  # noqa: E402


def main():
    pool = pd.read_csv(os.path.join(ROOT, 'data', 'interim', 'leg_pools.csv'))
    ids = pool[pool.role == 'pv'].Household_ID.to_numpy()
    y = pv_shape_15min()
    I, XN, XS, F, E = [], [], [], [], []
    for h in ids:
        imp, e = load_imports(h), load_daily_export(h)
        xn, f = reconstruct_year(imp, y, e, 'net')
        xs, _ = reconstruct_year(imp, y, e, 'shape')
        I.append(imp); XN.append(xn); XS.append(xs); F.append(f); E.append(e)
    F = np.array(F)
    ok = ~np.isnan(np.array(E))
    chk = np.nansum(np.array(XN), axis=2) - np.nan_to_num(np.array(E))
    print(len(ids), 'PV homes;', 'max daily-sum error', float(np.abs(chk).max()))
    print('days with reported export', int(ok.sum()), 'of', ok.size, '; flags', {int(k): int(((F == k) & ok).sum()) for k in np.unique(F)})
    np.savez_compressed(os.path.join(ROOT, 'data', 'interim', 'leg_exports_modeled.npz'), ids=ids, imports=np.array(I, 'float32'),
                        exports=np.array(XN, 'float32'), exports_shape=np.array(XS, 'float32'), flags=F, daily_export=np.array(E, 'float32'), y=y)


if __name__ == '__main__':
    main()
