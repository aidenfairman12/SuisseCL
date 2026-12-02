"""Community LP for LEG-aware heat-pump control (Phase D, task D5; M-009).

Homes with a single-node RC building (M-005), a heat pump with time-varying COP, fixed other load, assumed PV and no battery. Hourly steps.
Per home h and step k: heat q (kW thermal, 0..qmax), indoor temperature T (soft comfort band), import and export (kWh).
  T_{k+1} = e T_k + (1-e) T_inf0_k + bq_h q_k        (exact RC step, linear in q; e = exp(-dt H/C) equal for all homes, bq_h = (1-e) 1000 / (H_m2 A_h))
  imp - exp = other + base + q / cop - pv
Community: X_k <= sum exp, X_k <= sum imp (exchange, rule A-062: min(feed, draw)); P_k >= sum (imp - exp) (coincident net import).
Objective: sum (e_k + n_k) imp - p_exp exp - g_k X_k + comfort_w (slack) + peak_w P - terminal value of stored heat,
  g_k = e_k + disc n_k - p_exp (gain per exchanged kWh at internal price p_int, which cancels in the community total).
leg_w = 0 switches the exchange term off (each home minimises its own bill); peak_w = 0 drops the peak rows.
"""
import numpy as np
import scipy.sparse as sp
from scipy.optimize import linprog

from swiss.models import rc_building as rc

P = rc.PRIORS
LOW, UP = P['comfort_lower_c'], P['comfort_upper_c']


def rc_coeffs(area, dt_s=3600.0):
    H = P['H_w_per_k_m2'] * np.asarray(area, float)
    e = float(np.exp(-dt_s * P['H_w_per_k_m2'] / P['C_j_per_k_m2']))
    return e, (1 - e) * 1000.0 / H


def solve(ta, ghi, e_tar, n_tar, cop, base, other, pv, area, qmax, T0, p_exp=0.08, disc=0.4, leg_w=1.0, peak_w=0.0,
          comfort_w=3.0, tv=1.0, return_all=False, dt_s=3600.0, up=None, t_end=None):
    """dt_s: step length (3600 or 900 s); energies (base, other, pv, imp, exp) are kWh per step; q is kW thermal; up: upper comfort limit (nh, K), default the band; t_end: (nh,) lower bound of the temperature at the last step (state-neutral ceiling, use with tv=0). cop, base, other, pv: (nh, K); ta, ghi, e_tar, n_tar: (K,); area, qmax, T0: (nh,). Returns q (nh,K), T (nh,K) after each step, status."""
    nh, K = cop.shape
    dth = dt_s / 3600.0
    e, bq = rc_coeffs(area, dt_s)
    up = np.full((nh, K), UP) if up is None else up
    tinf0 = ta + (P['g'] * ghi + P['L_internal_w_m2']) / P['H_w_per_k_m2']
    # variable index: per (h,k) blocks of q, T, slo, shi, imp, exp, then X(K), P(1)
    def ix(block, h, k):
        return block * nh * K + h * K + k
    nB = 6
    nX = nB * nh * K
    nvar = nX + K + 1
    iXk = lambda k: nX + k
    iP = nX + K
    c = np.zeros(nvar)
    kk = np.arange(K)
    for h in range(nh):
        c[ix(2, h, 0):ix(2, h, 0) + K] = comfort_w
        c[ix(3, h, 0):ix(3, h, 0) + K] = comfort_w
        c[ix(4, h, 0):ix(4, h, 0) + K] = e_tar + n_tar
        c[ix(5, h, 0):ix(5, h, 0) + K] = -p_exp
    g = e_tar + disc * n_tar - p_exp
    c[nX:nX + K] = -leg_w * g
    c[iP] = peak_w / dth                                       # P in kWh per step; peak_w is CHF per kW of the horizon peak
    pmin = float((e_tar + n_tar).min())
    for h in range(nh):                                         # terminal value of stored heat (A-M2 as in mpc.py): credit above the lower comfort limit
        cavg = float(cop[h].mean())
        c[ix(1, h, K - 1)] += -tv * pmin * (P['C_j_per_k_m2'] * area[h] / 3.6e6) / cavg
    # equalities
    rows, cols, vals, rhs = [], [], [], []
    r = 0
    for h in range(nh):
        for k in range(K):
            rows += [r, r]; cols += [ix(1, h, k), ix(0, h, k)]; vals += [1.0, -bq[h]]
            if k == 0:
                rhs.append(e * T0[h] + (1 - e) * tinf0[0])
            else:
                rows.append(r); cols.append(ix(1, h, k - 1)); vals.append(-e)
                rhs.append((1 - e) * tinf0[k])
            r += 1
            rows += [r, r, r]; cols += [ix(4, h, k), ix(5, h, k), ix(0, h, k)]; vals += [1.0, -1.0, -dth / cop[h, k]]
            rhs.append(other[h, k] + base[h, k] - pv[h, k])
            r += 1
    Aeq = sp.csr_matrix((vals, (rows, cols)), shape=(r, nvar)); beq = np.array(rhs)
    # inequalities
    rows, cols, vals, ub = [], [], [], []
    r = 0
    for h in range(nh):
        for k in range(K):
            rows += [r, r]; cols += [ix(1, h, k), ix(2, h, k)]; vals += [-1.0, -1.0]; ub.append(-LOW); r += 1
            rows += [r, r]; cols += [ix(1, h, k), ix(3, h, k)]; vals += [1.0, -1.0]; ub.append(up[h, k]); r += 1
    for k in range(K):
        rows.append(r); cols.append(iXk(k)); vals.append(1.0)
        for h in range(nh):
            rows.append(r); cols.append(ix(5, h, k)); vals.append(-1.0)
        ub.append(0.0); r += 1
        rows.append(r); cols.append(iXk(k)); vals.append(1.0)
        for h in range(nh):
            rows.append(r); cols.append(ix(4, h, k)); vals.append(-1.0)
        ub.append(0.0); r += 1
        if peak_w > 0:
            rows.append(r); cols.append(iP); vals.append(-1.0)
            for h in range(nh):
                rows += [r, r]; cols += [ix(4, h, k), ix(5, h, k)]; vals += [1.0, -1.0]
            ub.append(0.0); r += 1
    Aub = sp.csr_matrix((vals, (rows, cols)), shape=(r, nvar)); bub = np.array(ub)
    lb = np.zeros(nvar); hb = np.full(nvar, np.inf)
    for h in range(nh):
        hb[ix(0, h, 0):ix(0, h, 0) + K] = qmax[h]
        lb[ix(1, h, 0):ix(1, h, 0) + K] = -50.0; hb[ix(1, h, 0):ix(1, h, 0) + K] = 80.0
    if t_end is not None:
        for h in range(nh):
            lb[ix(1, h, K - 1)] = max(lb[ix(1, h, K - 1)], float(t_end[h]))
    res = linprog(c, A_ub=Aub, b_ub=bub, A_eq=Aeq, b_eq=beq, bounds=np.c_[lb, hb], method='highs')
    if res.status != 0:
        return None
    x = res.x
    q = np.array([x[ix(0, h, 0):ix(0, h, 0) + K] for h in range(nh)])
    T = np.array([x[ix(1, h, 0):ix(1, h, 0) + K] for h in range(nh)])
    return (q, T, res) if return_all else (q, T)


def step(T, ta, ghi, q, area, dt_s=3600.0):
    """Exact RC step for all homes with heat q (kW thermal); returns the new temperature."""
    e, bq = rc_coeffs(area, dt_s)
    return e * T + (1 - e) * (ta + (P['g'] * ghi + P['L_internal_w_m2']) / P['H_w_per_k_m2']) + bq * q
