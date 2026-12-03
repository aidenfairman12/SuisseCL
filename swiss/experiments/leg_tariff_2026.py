"""Phase E follow-up: the reference community at EKZ's 2026 prices on both sides of the meter (A-076, D-067).

What the homes draw is priced with EKZ's 2026 household tariff (swiss/models/retail_tariff_2026.py), what they export with EKZ's 2026
feed-in payment (E1). The 2026 tariff has no daily time windows, one energy price per quarter and one grid-use price, so the community's
bill and saving follow from the kWh per quarter of swiss/experiments/leg_export_2026.py:
    bill = sum_q [(e_q + n + s) * imports_q - p_q * exports_q]
    gain = sum_q [(e_q + discount * n - p_q) * exchanged_q]
e_q energy price, n grid-use price, s surcharges (zero unless the variant counts them), p_q export price of the quarter.
Internal price per quarter = midpoint of that quarter's export price and energy price (A-076); the community total does not depend on it.
For comparison the 2023-tariff cases (headline, D-065; E1) come from leg_export_2026.evaluate on the same communities.

Writes docs/experiments/results/leg_tariff_2026.md.
Run: cl/bin/python -I swiss/experiments/leg_tariff_2026.py
"""
import os
import sys
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)
from swiss.experiments import leg_export_2026 as e26  # noqa: E402
from swiss.models import feed_in_price as fp  # noqa: E402
from swiss.models import retail_tariff_2026 as rt  # noqa: E402

REPORT = os.path.join(ROOT, 'docs', 'experiments', 'results', 'leg_tariff_2026.md')


def evaluate(a, prices, energy, grid, disc, surcharge=0.0):
    """Per-community results with quarterly prices (CHF/kWh): export prices (4,), energy prices (4,), one grid-use price."""
    p, e = np.asarray(prices, dtype='float64'), np.asarray(energy, dtype='float64')
    X, D, F = a['x15'], a['imports_kwh'], a['exports_kwh']
    bill = ((e + grid + surcharge) * D - p * F).sum(1)
    gain = ((e + disc * grid - p) * X).sum(1)
    pint = (p + e) / 2
    pv = ((e + disc * grid - pint) * a['pv_cons_kwh'] + (pint - p) * X).sum(1)
    by = ((e + disc * grid - pint) * a['buyer_cons_kwh']).sum(1)
    assert np.allclose(pv + by, gain), 'the internal price must cancel in the community total'
    pvbill = ((e + grid + surcharge) * a['pv_imports_kwh'] - p * F).sum(1)
    return pd.DataFrame({'saving_pct': 100 * gain / bill, 'gain_chf': gain, 'value_per_shared_rp': 100 * gain / X.sum(1),
                         'export_weighted_rp': 100 * fp.weighted(p, F), 'internal_rp': 100 * fp.weighted(pint, X),
                         'pv_home_chf': pv / a['pv_homes'], 'pv_home_pct': 100 * pv / pvbill,
                         'buyer_chf': by / a['buyer_homes'], 'buyer_pct': 100 * by / ((e + grid + surcharge) * a['buyer_imports_kwh']).sum(1)})


def evaluate_2023(a, prices, disc):
    """The 2023 hourly tariff (A-068) through E1's evaluation, with the same output columns."""
    r = e26.evaluate(a, prices, disc)
    return r.assign(value_per_shared_rp=100 * r.gain_chf / a['x15'].sum(1))


def cases():
    c = e26.cases()
    p26 = {'Q4 at the minimum': c['EKZ 2026, Q4 at the 6 Rp minimum'], 'Q4 at the Q1 2026 price': c['EKZ 2026, Q4 at the Q1 2026 price']}
    e = rt.energy_by_quarter()
    out = [('2023 tariff', '8 Rp/kWh (headline)', lambda a, d: evaluate_2023(a, [0.08] * 4, d))]
    out += [('2023 tariff', f'EKZ 2026, {k}', (lambda pp: lambda a, d: evaluate_2023(a, pp, d))(v)) for k, v in p26.items()]
    out += [('2026 tariff, grid 400ST', '8 Rp/kWh', lambda a, d: evaluate(a, [0.08] * 4, e, rt.GRID_2026['400ST'], d))]
    out += [('2026 tariff, grid 400ST', f'EKZ 2026, {k}', (lambda pp: lambda a, d: evaluate(a, pp, e, rt.GRID_2026['400ST'], d))(v)) for k, v in p26.items()]
    out += [('2026 tariff, grid 400WP', f'EKZ 2026, {k}', (lambda pp: lambda a, d: evaluate(a, pp, e, rt.GRID_2026['400WP'], d))(v)) for k, v in p26.items()]
    return out, p26


def q3(v, d=2):
    return f'{np.median(v):.{d}f} [{np.quantile(v, .05):.{d}f}, {np.quantile(v, .95):.{d}f}]'


def report():
    qdf = pd.read_csv(e26.QCSV)
    cs, p26 = cases()
    e = rt.energy_by_quarter()
    L = ['# The reference community at EKZ\'s 2026 prices', '',
         'Written by `swiss/experiments/leg_tariff_2026.py` (EXP-034). Reference community: 30 homes, half with PV, 400 constructed communities. '
         'Draws measured, exports modeled (M-008), prices from EKZ\'s 2026 tariff sheets (SRC-021) and the BFE reference prices (SRC-019), with the stated Q4 cases of A-074. '
         'Median [5th, 95th percentile] across communities. The bill counts energy and grid use, as in A-068; surcharges and fixed charges are left out except in the last table.', '',
         '## 2026 prices, Rp/kWh excluding VAT', '',
         '| Quarter | Energy (EKZ Energie Erneuerbar) | Grid use 400ST | Grid use 400WP | Export payment |', '|---|---|---|---|---|']
    for k in range(4):
        ex = ' or '.join(sorted({f'{100 * v[k]:.2f}' for v in p26.values()}))
        L.append(f'| Q{k + 1} | {100 * e[k]:.2f} | {100 * rt.GRID_2026["400ST"]:.2f} | {100 * rt.GRID_2026["400WP"]:.2f} | {ex} |')
    L += ['', 'The 2023 tariff (A-068): energy 10.35 / 11.45, grid use 4.70 / 7.60 Rp/kWh in low / high tariff hours.', '']
    for m in ('net', 'shape'):
        a = e26.arrays(qdf, m)
        L += [f'## Saving, % of the community net bill (reconstruction: {m})', '',
              '| Tariff | Export price | Discount 40 % | Discount 20 % | Discount 0 % | Value per shared kWh at 40 %, Rp | Export-weighted price, Rp/kWh |',
              '|---|---|---|---|---|---|---|']
        for tariff, exp, f in cs:
            r = {dc: f(a, dc) for dc in (0.4, 0.2, 0.0)}
            L.append(f'| {tariff} | {exp} | ' + ' | '.join(q3(r[dc].saving_pct) for dc in (0.4, 0.2, 0.0)) +
                     f' | {q3(r[0.4].value_per_shared_rp)} | {q3(r[0.4].export_weighted_rp)} |')
        L.append('')
    a = e26.arrays(qdf, 'net')
    L += ['## Per home at a 40 % discount (net reconstruction)', '',
          '| Tariff | Export price | Internal price, Rp/kWh | PV home, CHF a year | PV home, % of own net bill | Buyer, CHF a year | Buyer, % of own bill |',
          '|---|---|---|---|---|---|---|']
    for tariff, exp, f in cs:
        r = f(a, 0.4)
        L.append(f'| {tariff} | {exp} | {q3(r.internal_rp)} | {q3(r.pv_home_chf, 0)} | {q3(r.pv_home_pct)} | {q3(r.buyer_chf, 0)} | {q3(r.buyer_pct)} |')
    L += ['', '## Counting the surcharges in the bill (2026 tariff, grid 400ST, net reconstruction, discount 40 %)', '',
          f'Surcharges of {100 * rt.SURCHARGES_2026:.2f} Rp/kWh are paid on every imported kWh with or without a community, so they change the bill, not the saving.', '',
          '| Export price | Saving, % of energy and grid use | Saving, % of energy, grid use and surcharges |', '|---|---|---|']
    for k, v in p26.items():
        r0 = evaluate(a, v, e, rt.GRID_2026['400ST'], 0.4)
        r1 = evaluate(a, v, e, rt.GRID_2026['400ST'], 0.4, surcharge=rt.SURCHARGES_2026)
        L.append(f'| EKZ 2026, {k} | {q3(r0.saving_pct)} | {q3(r1.saving_pct)} |')
    with open(REPORT, 'w') as fh:
        fh.write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    report()
