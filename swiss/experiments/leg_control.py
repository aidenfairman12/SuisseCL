"""Phase D, task D5: LEG-aware control of heat pumps in a community of metered HEAPO homes with ASSUMED PV (D-060).

Homes: swiss/pipeline/build_leg_hp_homes.py (measured heat-pump and household meters; derived heat M-001; RC effective area by energy closure as in Phase B, M-005).
PV: assumed on half of the homes (Phase B rule: annual yield = 1.0 x annual import, capped by a rooftop proxy), modeled with M-003; no battery. Weeks: rl.TEST_WEEKS numbers of Phase B
on the UTC year of this study. Controllers (15-minute steps, replanned every 3 h, 36 h horizon, community LP of swiss/models/leg_lp.py):
  thermostat   heat to 21 C (reference, M-005 simulate_ideal with the derived heat-pump limit)
  mpc_indiv    receding horizon, every home minimises its own bill (no exchange term)
  mpc_leg      same plus the community exchange term (value g per exchanged kWh)
  mpc_leg_peak same plus a community peak term (0.1 CHF per kW of the horizon peak, as Phase B 8c)
  opt_leg      exact optimum of the week with the exchange term (perfect foresight) = ceiling
Scoring (15 minutes, A-062): measured other load; the thermostat's hourly heat held over its four quarters; modeled PV; bill = import cost - export revenue;
LEG gain = sum over quarters of min(feed, draw) x (energy price + discount x grid price - export price), internal price cancels in the community total.
Run: cl/bin/python -I swiss/experiments/leg_control.py [--draws 5] [--workers 4] [--mode perfect|naive]
"""
import argparse
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)
from swiss.models import leg_lp, rc_building as rc  # noqa: E402
from swiss.models.pv import capacity_kwp, rooftop_cap_kwp  # noqa: E402

OUT = os.path.join(ROOT, 'swiss', 'experiments', 'leg_results')
WEEKS = [3, 10, 16, 23, 29, 36, 42, 49]
P_EXP, DISC = 0.08, 0.4
HORIZON, REPLAN, PEAK_W = 36, 3, 0.1
G = {}


def init():
    z = np.load(os.path.join(ROOT, 'data', 'interim', 'leg_hp_homes.npz'))
    w = pd.read_csv(os.path.join(ROOT, 'data', 'canonical', 'weather_klo_2023_hourly.csv'), parse_dates=['timestamp_utc']).set_index('timestamp_utc')
    w = w.reindex(pd.date_range('2023-01-01', periods=8760, freq='h', tz='UTC')).ffill().bfill()
    t = pd.read_csv(os.path.join(ROOT, 'data', 'canonical', 'tariff_ekz_standard_2023_hourly.csv'), parse_dates=['timestamp_utc']).set_index('timestamp_utc')
    t = t.reindex(w.index).ffill().bfill()
    from swiss.pipeline.leg_data import pv_shape_15min
    pv15 = pv_shape_15min().reshape(-1)                                    # kWh per kWp per quarter, (35040,)
    nh = len(z['ids'])
    heat = z['e_sh'] * z['cop_sh']                                         # derived hourly space heat (nh, 8760) kWh thermal
    ta, ghi = w.temp_c.to_numpy(), w.ghi_wm2.to_numpy()
    area = np.array([rc.calibrate_area(float(heat[h].sum()), ta, ghi) for h in range(nh)])
    qmax = np.maximum(z['qmax'], 1.0)
    qth = np.zeros((nh, 8760)); Tth = np.zeros((nh, 8760))
    for h in range(nh):
        qth[h], Tth[h] = rc.simulate_ideal(area[h], ta, ghi, q_max=np.full(8760, qmax[h]))
    other15 = z['other15'].reshape(nh, -1)
    rq = lambda a: np.repeat(a, 4, axis=-1)
    G.update(dict(z=z, ta=ta, ghi=ghi, e=t.energy_rp_kwh.to_numpy() / 100.0, n=t.grid_rp_kwh.to_numpy() / 100.0, pv15=pv15, nh=nh, area=area, qmax=qmax,
                  qth=qth, Tth=Tth, other15=other15, other=other15.reshape(nh, 8760, 4).sum(2), base=z['e_base'].astype(float), cop=z['cop_sh'].astype(float)))
    G.update(dict(ta_q=rq(ta), ghi_q=rq(ghi), e_q=rq(G['e']), n_q=rq(G['n']), cop_q=rq(G['cop']), base_q=rq(G['base'] / 4.0), Tth_q=rq(Tth)))
    # PV capacity per home from the annual import of the thermostat run (Phase B rule, ratio 1.0)
    imp = (G['other'] + G['base'] + qth / G['cop']).sum(1)
    G['kwp_full'] = np.array([capacity_kwp(imp[h], float(pv15.sum()), 1.0, rooftop_cap_kwp(float(z['area'][h]), False))[0] for h in range(nh)])


def pv_of(draw):
    rng = np.random.default_rng(1000 + draw)
    has = np.zeros(G['nh'], bool); has[rng.choice(G['nh'], G['nh'] // 2, replace=False)] = True
    return has, np.where(has, G['kwp_full'], 0.0)


def score(draw, wk, q, T):
    """q, T (nh, 672) quarter-hour heat (kW thermal) and temperature over the window; returns metrics at 15-minute accounting."""
    s4 = wk * 168 * 4
    sl = slice(s4, s4 + 672)
    has, kwp = pv_of(draw)
    pv15 = kwp[:, None] * G['pv15'][None, sl]
    hp15 = q * 0.25 / G['cop_q'][:, sl] + G['base_q'][:, sl]
    net = G['other15'][:, sl] + hp15 - pv15
    imp, exp = np.clip(net, 0, None), np.clip(-net, 0, None)
    Fq, Dq = exp.sum(0), imp.sum(0)
    X = np.minimum(Fq, Dq)
    e, n = G['e_q'][sl], G['n_q'][sl]
    bill = float((imp * (e + n)).sum() - P_EXP * exp.sum())
    gain = float((X * (e + DISC * n - P_EXP)).sum())
    lo, up = rc.PRIORS['comfort_lower_c'], rc.PRIORS['comfort_upper_c']
    # state-neutral accounting: heat stored in the building at the end of the window relative to the thermostat's end state, valued at the window's mean price per kWh heat
    hs = slice(wk * 168, wk * 168 + 168)
    stored_kwh_th = rc.PRIORS['C_j_per_k_m2'] * G['area'] * (T[:, -1] - G['Tth'][:, wk * 168 + 167]) / 3.6e6
    adj_el = stored_kwh_th / G['cop'][:, hs].mean(1)
    adj_chf = float(adj_el.sum() * (G['e'][hs] + G['n'][hs]).mean())
    bill = bill - adj_chf
    return dict(bill=bill, leg_gain=gain, bill_leg=bill - gain, state_adj_chf=adj_chf, state_adj_kwh_el=float(adj_el.sum()), exchange_kwh=float(X.sum()), imports_kwh=float(Dq.sum()), exports_kwh=float(Fq.sum()),
                peak_kw=float(4 * (Dq - Fq).max()), cold_kh=float(np.clip(lo - T, 0, None).sum() * 0.25 / G['nh']), hot_kh=float(np.clip(T - up, 0, None).sum() * 0.25 / G['nh']),
                hp_kwh=float(hp15.sum() - adj_el.sum()))


def forecast_other(g4, K, mode):
    """Forecast of the other load for steps [g4, g4+K): perfect, or the same quarter one week earlier (naive; weather and PV known, ASSUMPTION as A-M1/A-M3)."""
    if mode == 'naive' and g4 - 672 >= 0:
        return G['other15'][:, g4 - 672:g4 - 672 + K]
    return G['other15'][:, g4:g4 + K]


def run_task(args):
    draw, wk, ctrl, mode = args
    has, kwp = pv_of(draw)
    nh = G['nh']
    s = wk * 168
    s4 = s * 4
    pvq = kwp[:, None] * G['pv15'][None, :]
    T0 = G['Tth'][:, s - 1].copy()
    qth_q = np.repeat(G['qth'][:, s:s + 168], 4, axis=1)
    Tth_q = np.repeat(G['Tth'][:, s:s + 168], 4, axis=1)
    if ctrl == 'thermostat':
        return dict(draw=draw, week=wk, ctrl=ctrl, mode=mode, **score(draw, wk, qth_q, Tth_q))
    upcap = lambda sl: np.maximum(rc.PRIORS['comfort_upper_c'], G['Tth_q'][:, sl])      # never stricter than the thermostat itself reaches
    kw = dict(p_exp=P_EXP, disc=DISC, dt_s=900.0)
    if ctrl == 'opt_leg':
        sl = slice(s4, s4 + 672)
        q, T = leg_lp.solve(G['ta_q'][sl], G['ghi_q'][sl], G['e_q'][sl], G['n_q'][sl], G['cop_q'][:, sl], G['base_q'][:, sl], G['other15'][:, sl], pvq[:, sl],
                            G['area'], G['qmax'], T0, leg_w=1.0, peak_w=0.0, up=upcap(sl), tv=0.0, t_end=G['Tth'][:, s + 167], **kw)
        return dict(draw=draw, week=wk, ctrl=ctrl, mode='perfect', **score(draw, wk, q, T))
    leg_w, peak_w = {'mpc_indiv': (0.0, 0.0), 'mpc_leg': (1.0, 0.0), 'mpc_leg_peak': (1.0, PEAK_W)}[ctrl]
    q = np.zeros((nh, 672)); T = np.zeros((nh, 672)); Tc = T0.copy()
    H4, R4 = HORIZON * 4, REPLAN * 4
    t = 0
    while t < 672:
        g = s4 + t
        K = min(H4, 35040 - g)
        sl = slice(g, g + K)
        res = leg_lp.solve(G['ta_q'][sl], G['ghi_q'][sl], G['e_q'][sl], G['n_q'][sl], G['cop_q'][:, sl], G['base_q'][:, sl], forecast_other(g, K, mode), pvq[:, sl],
                           G['area'], G['qmax'], Tc, leg_w=leg_w, peak_w=peak_w, up=upcap(sl), **kw)
        if res is None:
            raise RuntimeError(f'LP failed {args} t={t}')
        qp = res[0]
        for j in range(min(R4, 672 - t)):
            q[:, t + j] = qp[:, j]
            Tc = leg_lp.step(Tc, G['ta_q'][g + j], G['ghi_q'][g + j], qp[:, j], G['area'], 900.0)
            T[:, t + j] = Tc
        t += R4
    return dict(draw=draw, week=wk, ctrl=ctrl, mode=mode, **score(draw, wk, q, T))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--draws', type=int, default=5)
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--mode', default='naive', choices=['perfect', 'naive'])
    ap.add_argument('--weeks', type=int, nargs='*', default=WEEKS)
    ap.add_argument('--out', default='leg_control_runs.csv')
    a = ap.parse_args()
    tasks = [(d, w, c, a.mode) for d in range(a.draws) for w in a.weeks for c in ('thermostat', 'mpc_indiv', 'mpc_leg', 'mpc_leg_peak', 'opt_leg')]
    rows = []
    with ProcessPoolExecutor(a.workers, initializer=init) as ex:
        for i, r in enumerate(ex.map(run_task, tasks, chunksize=1)):
            rows.append(r)
            if i % 10 == 0:
                print(i, len(tasks), flush=True)
                pd.DataFrame(rows).to_csv(os.path.join(OUT, a.out), index=False)
    pd.DataFrame(rows).to_csv(os.path.join(OUT, a.out), index=False)
    print('done', len(rows))


if __name__ == '__main__':
    main()
