"""Phase E, task E3: a shared battery for the reference community (A-075).

For the 400 reference communities (30 homes, half with PV) and both export reconstructions (M-008), a community battery of 25, 50,
100 or 200 kWh usable capacity runs through the 2023 year with the greedy rule of swiss/models/leg_battery.py: it charges only from the
community's surplus in a 15-minute interval and discharges only into its deficit. The yearly sums are combined with the quarterly
sums of E1 (leg_export_2026_quarters.csv) to give the community's saving with and without the battery for any export price.

Value of the battery to the community in a year (A-075): every kWh it delivers counts as exchanged energy (the member avoids the
energy price and the discount share of the grid-use tariff), every kWh it charges is surplus that is no longer exported:
    value = sum(discharged * (e + discount * n)) - sum_q(export price_q * charged_q)
Break-even: the battery price per kWh of usable capacity at which the yearly value pays the capital back over 15 years at 3 %
(annuity factor 0.0838; no running costs, no replacement, no degradation).

Writes swiss/experiments/leg_results/leg_battery.csv and docs/experiments/results/leg_battery.md.
Run: cl/bin/python -I swiss/experiments/leg_battery.py
"""
import os
import sys
import time
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)
from swiss.models import leg_battery as lb  # noqa: E402
from swiss.models import feed_in_price as fp  # noqa: E402
from swiss.experiments import leg_export_2026 as e26  # noqa: E402
from swiss.experiments.leg_bootstrap import Homes, members_matrix  # noqa: E402

RES = os.path.join(ROOT, 'swiss', 'experiments', 'leg_results')
OUT = os.path.join(RES, 'leg_battery.csv')
REPORT = os.path.join(ROOT, 'docs', 'experiments', 'results', 'leg_battery.md')
CAPACITIES = (25.0, 50.0, 100.0, 200.0)
ETA_RT, C_RATE = 0.9, 0.5
YEARS, RATE = 15, 0.03
ANNUITY = RATE / (1 - (1 + RATE) ** -YEARS)
SUMS = ['charged_q1', 'charged_q2', 'charged_q3', 'charged_q4', 'discharged_q1', 'discharged_q2', 'discharged_q3', 'discharged_q4', 'discharged', 'discharged_e', 'discharged_n', 'charged_n', 'soc_end']


def price_cases():
    c = e26.cases()
    return {'flat 4 Rp/kWh': [0.04] * 4, 'flat 6 Rp/kWh': c['flat 6 Rp/kWh (EKZ 2026 minimum, A-073)'], 'flat 8 Rp/kWh (reference)': c['flat 8 Rp/kWh (reference, A-015)'],
            'flat 10 Rp/kWh': [0.10] * 4, 'EKZ 2026, Q4 at the minimum': c['EKZ 2026, Q4 at the 6 Rp minimum'],
            'EKZ 2026, Q4 at the Q1 2026 price': c['EKZ 2026, Q4 at the Q1 2026 price']}


def communities():
    c = pd.read_csv(os.path.join(ROOT, 'data', 'interim', 'leg_communities.csv'))
    c = c[(c['size'] == 30) & (c.pv_share_asked == 0.5)]
    keys, comms = [], []
    for (st, k), g in c.groupby(['station', 'draw']):
        keys.append((st, k))
        comms.append((g[g.role == 'pv'].household_id.to_numpy(int), g[g.role == 'buyer'].household_id.to_numpy(int)))
    return keys, comms


def simulate():
    homes = Homes()
    keys, comms = communities()
    m_all, m_pv = members_matrix(homes, comms)
    D = (m_all @ homes.I).astype('float64').T.copy()
    q = fp.quarter_of_step()
    rows = []
    for method, X in homes.X.items():
        F = (m_pv @ X).astype('float64').T.copy()
        s = lb.dispatch_sums(F, D, CAPACITIES, homes.e, homes.n, q, eta_rt=ETA_RT, c_rate=C_RATE)
        for i, (st, k) in enumerate(keys):
            for j, cap in enumerate(CAPACITIES):
                r = {'station': st, 'draw': k, 'method': method, 'capacity_kwh': cap, 'imports_kwh': D[:, i].sum(), 'exports_kwh': F[:, i].sum()}
                r.update({f'charged_q{qq + 1}': s['charged_q'][i, j, qq] for qq in range(4)})
                r.update({f'discharged_q{qq + 1}': s['discharged_q'][i, j, qq] for qq in range(4)})
                r.update({c: s[c][i, j] for c in ('discharged', 'discharged_e', 'discharged_n', 'charged_n', 'soc_end')})
                rows.append(r)
    return pd.DataFrame(rows)


def battery_arrays(bdf, method, cap):
    d = bdf[(bdf.method == method) & (bdf.capacity_kwh == cap)].sort_values(['station', 'draw'])
    return {c: d[c].to_numpy('float64') for c in SUMS}, np.stack([d[f'charged_q{k}'].to_numpy('float64') for k in (1, 2, 3, 4)], 1)


def evaluate_2026(a, b, chq, cap, prices, disc):
    """The same at EKZ's 2026 prices (D-068): energy by quarter and grid 400ST for what the battery delivers, export price by quarter for what it charges."""
    from swiss.experiments import leg_tariff_2026 as lt
    from swiss.models import retail_tariff_2026 as rt
    e, n, p = np.asarray(rt.energy_by_quarter()), rt.GRID_2026['400ST'], np.asarray(prices, dtype='float64')
    dq = np.stack([b[f'discharged_q{k}'] for k in (1, 2, 3, 4)], 1)
    base = lt.evaluate(a, p, e, n, disc)
    bill = ((e + n) * a['imports_kwh'] - p * a['exports_kwh']).sum(1)
    value = (dq * (e + disc * n)).sum(1) - (chq * p).sum(1)
    imports = a['imports_kwh'].sum(1)
    return pd.DataFrame({'value_chf': value, 'added_points': 100 * value / bill, 'saving_pct': base.saving_pct + 100 * value / bill,
                         'base_saving_pct': base.saving_pct, 'discharged_kwh': b['discharged'], 'cycles': b['discharged'] / cap,
                         'covered_pct': 100 * (a['x15'].sum(1) + b['discharged']) / imports, 'base_covered_pct': 100 * a['x15'].sum(1) / imports,
                         'breakeven_chf_per_kwh': value / (cap * ANNUITY)})


def evaluate(a, b, chq, cap, prices, disc, loss_fee=False):
    """Per-community results with a battery of usable capacity cap (kWh). a: E1 quarterly sums (N, 4); b, chq: battery sums."""
    p = np.asarray(prices, dtype='float64')
    base = e26.evaluate(a, p, disc)
    bill = (a['import_cost'] - p * a['exports_kwh']).sum(1)
    value = b['discharged_e'] + disc * b['discharged_n'] - (chq * p).sum(1)
    if loss_fee:                                   # grid-use fee at the reduced tariff on the 10 % losses (upper bound, A-075)
        value = value - (1 - disc) * (1 - ETA_RT) * b['charged_n']
    imports = a['imports_kwh'].sum(1)
    return pd.DataFrame({'value_chf': value, 'added_points': 100 * value / bill, 'saving_pct': base.saving_pct + 100 * value / bill,
                         'base_saving_pct': base.saving_pct, 'discharged_kwh': b['discharged'], 'cycles': b['discharged'] / cap,
                         'covered_pct': 100 * (a['x15'].sum(1) + b['discharged']) / imports, 'base_covered_pct': 100 * a['x15'].sum(1) / imports,
                         'breakeven_chf_per_kwh': value / (cap * ANNUITY)})


def check(bdf):
    """Physical bounds: never more out than in, charged within the surplus that the exchange leaves (E1 sums), energy balance."""
    qdf = pd.read_csv(e26.QCSV)
    for method in ('net', 'shape'):
        a = e26.arrays(qdf, method)
        surplus = a['exports_kwh'].sum(1) - a['x15'].sum(1)
        for cap in CAPACITIES:
            b, chq = battery_arrays(bdf, method, cap)
            d = bdf[(bdf.method == method) & (bdf.capacity_kwh == cap)].sort_values(['station', 'draw'])
            assert np.allclose(d.imports_kwh, a['imports_kwh'].sum(1), rtol=1e-5) and np.allclose(d.exports_kwh, a['exports_kwh'].sum(1), rtol=1e-5)
            assert (b['discharged'] <= ETA_RT * chq.sum(1) + 1e-4).all()
            assert (chq.sum(1) <= surplus + 1e-4).all()
            assert np.allclose(np.sqrt(ETA_RT) * chq.sum(1) - b['discharged'] / np.sqrt(ETA_RT), b['soc_end'], atol=1e-4)
            assert (b['soc_end'] <= cap + 1e-9).all()
            assert np.allclose(sum(b[f'discharged_q{k}'] for k in (1, 2, 3, 4)), b['discharged'], atol=1e-4)


def q3(v, d=2):
    return f'{np.median(v):.{d}f} [{np.quantile(v, .05):.{d}f}, {np.quantile(v, .95):.{d}f}]'


def report(bdf, seconds):
    qdf = pd.read_csv(e26.QCSV)
    pc = price_cases()
    ref = pc['flat 8 Rp/kWh (reference)']
    L = ['# E3: a shared battery for the reference community', '',
         f'Written by `swiss/experiments/leg_battery.py` (EXP-032). 400 reference communities (30 homes, half with PV). Battery owned by the community, '
         f'charged only from the community surplus in a 15-minute interval and discharged only into its deficit (StromVV art. 19h para 4, 19e para 4); usable capacity '
         f'{", ".join(f"{c:.0f}" for c in CAPACITIES)} kWh, power half the capacity per hour, round trip {ETA_RT * 100:.0f} %, empty on 1 January, greedy rule (A-075). '
         'Draws measured, exports modeled (M-008), battery and prices assumed, communities constructed. Median [5th, 95th percentile] across communities. '
         f'Break-even: battery price per kWh of usable capacity that the yearly value pays back over {YEARS} years at {RATE * 100:.0f} % (annuity factor {ANNUITY:.4f}), '
         f'no running costs, replacement or degradation. Runtime {seconds:.0f} s.', '']
    a = e26.arrays(qdf, 'net')
    L += ['## At EKZ\'s 2026 prices (headline basis since D-068), discount 40 %, net reconstruction', '',
          '| Battery, kWh | Q4 2026 payment | Value, CHF a year | Added saving, points | Saving with battery, % | Break-even, CHF per kWh |', '|---|---|---|---|---|---|']
    for cap in CAPACITIES:
        b, chq = battery_arrays(bdf, 'net', cap)
        for k, lab in (('EKZ 2026, Q4 at the minimum', 'at the minimum'), ('EKZ 2026, Q4 at the Q1 2026 price', 'at the Q1 2026 price')):
            r = evaluate_2026(a, b, chq, cap, pc[k], 0.4)
            L.append(f'| {cap:.0f} | {lab} | {q3(r.value_chf, 0)} | {q3(r.added_points)} | {q3(r.saving_pct)} | {q3(r.breakeven_chf_per_kwh, 0)} |')
    L.append('')
    for method in ('net', 'shape'):
        a = e26.arrays(qdf, method)
        base = e26.evaluate(a, ref, 0.4)
        L += [f'## Export price 8 Rp/kWh, discount 40 %, reconstruction: {method}', '',
              f'Without a battery: saving {q3(base.saving_pct)} % of the net bill; draw covered inside the community {q3(100 * a["x15"].sum(1) / a["imports_kwh"].sum(1))} %.', '',
              '| Battery, kWh | Delivered, kWh a year | Full cycles a year | Draw covered inside the community, % | Value, CHF a year | Added saving, points | Saving with battery, % | Break-even, CHF per kWh |',
              '|---|---|---|---|---|---|---|---|']
        for cap in CAPACITIES:
            b, chq = battery_arrays(bdf, method, cap)
            r = evaluate(a, b, chq, cap, ref, 0.4)
            L.append(f'| {cap:.0f} | {q3(r.discharged_kwh, 0)} | {q3(r.cycles, 0)} | {q3(r.covered_pct, 1)} | {q3(r.value_chf, 0)} | {q3(r.added_points)} | {q3(r.saving_pct)} | {q3(r.breakeven_chf_per_kwh, 0)} |')
        L.append('')
    a = e26.arrays(qdf, 'net')
    L += ['## Break-even battery price by export price, CHF per kWh of usable capacity (net reconstruction, discount 40 %)', '',
          '| Export price | ' + ' | '.join(f'{c:.0f} kWh' for c in CAPACITIES) + ' |', '|---' * (len(CAPACITIES) + 1) + '|']
    for name, p in pc.items():
        cells = []
        for cap in CAPACITIES:
            b, chq = battery_arrays(bdf, 'net', cap)
            cells.append(q3(evaluate(a, b, chq, cap, p, 0.4).breakeven_chf_per_kwh, 0))
        L.append(f'| {name} | ' + ' | '.join(cells) + ' |')
    L += ['', '## Sensitivities at 50 kWh (net reconstruction, 8 Rp/kWh)', '', '| Case | Value, CHF a year | Break-even, CHF per kWh |', '|---|---|---|']
    b, chq = battery_arrays(bdf, 'net', 50.0)
    for label, disc, lf in (('discount 40 % (reference)', 0.4, False), ('discount 20 %', 0.2, False), ('discount 0 %', 0.0, False),
                            ('discount 40 %, grid-use fee paid on the losses', 0.4, True)):
        r = evaluate(a, b, chq, 50.0, ref, disc, loss_fee=lf)
        L.append(f'| {label} | {q3(r.value_chf, 0)} | {q3(r.breakeven_chf_per_kwh, 0)} |')
    L += ['', '## Where the battery charges, % of its yearly charge (net reconstruction, 50 kWh)', '', '| Q1 | Q2 | Q3 | Q4 |', '|---|---|---|---|',
          '| ' + ' | '.join(q3(100 * chq[:, k] / chq.sum(1), 1) for k in range(4)) + ' |']
    with open(REPORT, 'w') as fh:
        fh.write('\n'.join(L) + '\n')
    print('\n'.join(L))


def main():
    t0 = time.time()
    bdf = simulate()
    bdf.to_csv(OUT, index=False, float_format='%.6f')
    bdf = pd.read_csv(OUT)
    check(bdf)
    report(bdf, time.time() - t0)


if __name__ == '__main__':
    main()
