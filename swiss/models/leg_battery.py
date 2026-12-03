"""Shared community battery for a LEG (Phase E, task E3). Rules and assumptions: A-075, docs/data/leg_rules.md.

The battery belongs to the community and works inside the 15-minute exchange of StromVV art. 19g para 4: in an interval where the
PV homes feed in more than the community draws, it charges from that surplus; in an interval where the community draws more than
the PV homes feed in, it discharges into that deficit. It never charges from the grid and never exports, so it feeds into the
community less than it drew from it (losses), as art. 19h para 4 requires, and it serves one community only (art. 19e para 4).
Greedy rule: charge as much as the surplus, power and free capacity allow; discharge as much as the deficit, power and stored energy
allow. Power is c_rate times the usable capacity per hour; the round-trip efficiency is split equally between charging and discharging.
Energies in kWh per interval; arrays are (T, R): T intervals, R communities.
"""
import numpy as np


def _steps(F, D, capacity, eta_rt, c_rate, dt, soc0):
    """Yield (t, charged, discharged) per interval; charged/discharged have shape (R, K) for K capacities."""
    F, D = np.asarray(F, dtype='float64'), np.asarray(D, dtype='float64')
    cap = np.atleast_1d(np.asarray(capacity, dtype='float64'))[None, :]
    eta = np.sqrt(eta_rt)
    pmax = c_rate * cap * dt
    surplus = np.maximum(F - D, 0.0)
    deficit = np.maximum(D - F, 0.0)
    soc = np.full((F.shape[1], cap.shape[1]), float(soc0)) * cap
    for t in range(F.shape[0]):
        c = np.minimum(np.minimum(surplus[t][:, None], pmax), (cap - soc) / eta)
        soc = soc + eta * c
        d = np.minimum(np.minimum(deficit[t][:, None], pmax), soc * eta)
        soc = soc - d / eta
        yield t, c, d, soc


def dispatch(F, D, capacity, eta_rt=0.9, c_rate=0.5, dt=0.25, soc0=0.0):
    """Full series: charged (T, R, K), discharged (T, R, K) and the state of charge at the end (R, K). For tests and small cases."""
    T, R = np.shape(F)
    K = np.atleast_1d(capacity).size
    ch, dis = np.zeros((T, R, K)), np.zeros((T, R, K))
    soc = None
    for t, c, d, soc in _steps(F, D, capacity, eta_rt, c_rate, dt, soc0):
        ch[t], dis[t] = c, d
    return ch, dis, soc


def dispatch_sums(F, D, capacity, e, n, quarter, eta_rt=0.9, c_rate=0.5, dt=0.25, soc0=0.0):
    """Yearly sums without storing the series. e, n: energy and grid-use price per interval (CHF/kWh); quarter: 1 to 4 per interval.
    Returns arrays of shape (R, K) and (R, K, 4):
      charged_q    kWh taken from the community surplus, per quarter (it would otherwise be exported)
      discharged   kWh delivered to the community's draw; discharged_q the same per quarter
      discharged_e sum of discharged kWh times the energy price;  discharged_n  the same with the grid-use price
      charged_n    sum of charged kWh times the grid-use price (to bound a fee on losses)
      soc_end      energy left at the end of the year"""
    R, K = np.shape(F)[1], np.atleast_1d(capacity).size
    out = {'charged_q': np.zeros((R, K, 4)), 'discharged_q': np.zeros((R, K, 4)), 'discharged': np.zeros((R, K)), 'discharged_e': np.zeros((R, K)),
           'discharged_n': np.zeros((R, K)), 'charged_n': np.zeros((R, K))}
    soc = None
    for t, c, d, soc in _steps(F, D, capacity, eta_rt, c_rate, dt, soc0):
        out['charged_q'][:, :, quarter[t] - 1] += c
        out['charged_n'] += c * n[t]
        out['discharged'] += d
        out['discharged_q'][:, :, quarter[t] - 1] += d
        out['discharged_e'] += d * e[t]
        out['discharged_n'] += d * n[t]
    out['soc_end'] = soc
    return out
