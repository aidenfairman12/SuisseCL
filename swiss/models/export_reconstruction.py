"""M-008 15-minute export reconstruction for HEAPO PV homes (Phase D, task D3).

HEAPO gives, per PV home, 15-minute imports (net of self-consumption) and DAILY exports only. The reconstruction allocates each
day's measured export to 15-minute intervals under two hard constraints:
  (1) the day's reconstructed exports sum exactly to the measured daily export;
  (2) exports occur only in intervals where the measured import is at or below EPS (a home cannot import and export in one interval).
Weights come from a modeled PV shape y_t (kWh per kWp per interval, from swiss/models/pv.py with Kloten irradiance).
  method 'shape': x_t proportional to y_t on the allowed intervals.
  method 'net'  : x_t = max(c*y_t - Lhat, 0) on the allowed intervals, c solved per day so the sum equals the daily export, Lhat a
                  daily load estimate (median positive import of the day's night intervals, else of all positive imports, else 0).
Fallbacks (flag): 1 no interval with zero import: the lowest-import quartile of daylight intervals is used; 2 all imports of the day
missing: daylight intervals; 3 no daylight shape: uniform over 08:00-16:00 UTC. Result is MODELED (no measured 15-minute export exists).
"""
import numpy as np

EPS = 1e-3


def _allocate(w, E):
    s = w.sum()
    return w * (E / s) if s > 0 else None


def reconstruct_day(imp, y, E, method='net', eps=EPS):
    """imp: (96,) kWh, NaN allowed; y: (96,) kWh/kWp; E: daily export kWh. Returns (x (96,), flag)."""
    x = np.zeros(96)
    if not np.isfinite(E):
        return np.full(96, np.nan), 9
    if E <= 0:
        return x, 0
    miss = np.isnan(imp)
    flag = 0
    day = y > 0
    if miss.all():
        cand, flag = day.copy(), 2
    else:
        cand = (~miss) & (imp <= eps)
        if not cand.any():
            flag = 1
            idx = np.where(day & ~miss)[0]
            if len(idx) == 0:
                cand, flag = day.copy(), 2
            else:
                thr = np.quantile(imp[idx], 0.25)
                cand = np.zeros(96, bool)
                cand[idx[imp[idx] <= thr]] = True
    if not (cand & day).any():
        cand = np.zeros(96, bool)
        cand[32:64] = True  # 08:00-16:00 UTC
        x[cand] = E / cand.sum()
        return x, 3
    if method == 'shape' or flag in (1, 2):
        w = np.where(cand, y, 0.0)
        return _allocate(w, E), flag
    pos = imp[(~miss) & (imp > eps)]
    night = imp[(~miss) & (imp > eps) & (~day)]
    L = np.median(night) if len(night) >= 4 else (np.median(pos) if len(pos) else 0.0)
    lo, hi = 0.0, 1.0
    f = lambda c: np.clip(c * y[cand] - L, 0, None).sum()
    while f(hi) < E and hi < 1e6:
        hi *= 2
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if f(mid) < E else (lo, mid)
    c = 0.5 * (lo + hi)
    w = np.where(cand, np.clip(c * y - L, 0, None), 0.0)
    r = _allocate(w, E)
    return (r if r is not None else _allocate(np.where(cand, y, 0.0), E)), flag


def reconstruct_year(imp, y, E, method='net'):
    """imp, y: (D, 96); E: (D,). Returns x (D, 96) and flags (D,)."""
    x = np.zeros_like(imp, dtype=float)
    fl = np.zeros(len(E), int)
    for d in range(len(E)):
        x[d], fl[d] = reconstruct_day(imp[d], y[d], E[d], method)
    return x, fl
