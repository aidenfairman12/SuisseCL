"""Phase D, task D6: portfolio export of the LEG study. One question, one chart, one number, each value labelled measured / modeled / assumed.
Reads swiss/experiments/leg_results/leg_value_communities.csv and data/interim/leg_homes.npz; writes
  swiss/experiments/leg_results/leg_portfolio.json   (the portfolio file)
  web/public/bundle/leg.json                          (the same content for the dashboard page /community/)
Label rules: draws of real homes = measured; exports and every exchange built on them = modeled (M-008); tariff, prices, discount = assumed;
communities are constructed. Run: cl/bin/python -I swiss/pipeline/export_leg_portfolio.py
"""
import json
import os
import sys
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)
from swiss.models import leg_exchange as lx  # noqa: E402

RES = os.path.join(ROOT, 'swiss', 'experiments', 'leg_results')
P_EXP, P_INT, DISC = 0.08, 0.09, 0.4
SETTING = (30, 0.5)       # the community shown in the chart and headline: 30 homes, half with PV
N_PROFILE = 60            # draws averaged in the day-profile chart
SEASONS = {'summer': [6, 7, 8], 'winter': [12, 1, 2]}


def num(v, label, unit, note=''):
    return {'value': round(float(v), 3), 'label': label, 'unit': unit, 'note': note}


def day_profiles():
    z = np.load(os.path.join(ROOT, 'data', 'interim', 'leg_homes.npz'))
    pos = {int(h): i for i, h in enumerate(z['ids'])}
    comm = pd.read_csv(os.path.join(ROOT, 'data', 'interim', 'leg_communities.csv'))
    c = comm[(comm['size'] == SETTING[0]) & (comm.pv_share_asked == SETTING[1])]
    month = pd.date_range('2023-01-01', periods=365).month.to_numpy()
    acc = {s: {'feed': np.zeros(96), 'draw': np.zeros(96), 'x': np.zeros(96)} for s in SEASONS}
    n = 0
    for (st, k), g in c.groupby(['station', 'draw']):
        if k >= N_PROFILE:
            continue
        mem = np.array([pos[int(h)] for h in g.household_id])
        ispv = (g.role == 'pv').to_numpy()
        F = z['exports_net'][mem[ispv]].astype('float64').sum(0)       # (365, 96)
        D = z['imports'][mem].astype('float64').sum(0)
        X = np.minimum(F, D)
        for s, ms in SEASONS.items():
            sel = np.isin(month, ms)
            acc[s]['feed'] += F[sel].mean(0); acc[s]['draw'] += D[sel].mean(0); acc[s]['x'] += X[sel].mean(0)
        n += 1
    out = {}
    for s in SEASONS:                      # kWh per 15 min -> kW (x4); average over draws
        out[s] = {k: [round(float(v) * 4 / n, 3) for v in a] for k, a in acc[s].items()}
    return out, n


def main():
    df = pd.read_csv(os.path.join(RES, 'leg_value_communities.csv'))
    d = df[(df['size'] == SETTING[0]) & (df.pv_share_asked == SETTING[1]) & (df.method == 'net')]
    s = df[(df['size'] == SETTING[0]) & (df.pv_share_asked == SETTING[1]) & (df.method == 'shape')]
    ex = 100 * d.x15 / d.imports_kwh
    ex_s = 100 * s.x15 / s.imports_kwh

    def gain(x, disc):
        return (x.buyer_ce + x.pv_ce + disc * (x.buyer_cn + x.pv_cn) - P_INT * (x.buyer_cons_kwh + x.pv_cons_kwh)) + x.pv_sold_kwh * (P_INT - P_EXP)
    g, g0 = gain(d, DISC), gain(d, 0.0)
    sav_bill = 100 * g / d.baseline_bill
    spread = 100 * g0 / g
    allpv = df[(df['size'] == 30) & (df.pv_share_asked == 1.0) & (df.method == 'net')]
    ga = (allpv.buyer_ce + allpv.pv_ce + DISC * (allpv.buyer_cn + allpv.pv_cn) - P_INT * (allpv.buyer_cons_kwh + allpv.pv_cons_kwh)) + allpv.pv_sold_kwh * (P_INT - P_EXP)
    # mismatch split for the same setting
    mm = {'exchanged at 15 min': 100 * d.x15 / d.exports_kwh, 'lost within the day': 100 * (d.x_day - d.x15) / d.exports_kwh,
          'lost between days of a month': 100 * (d.x_month - d.x_day) / d.exports_kwh, 'lost between seasons': 100 * (d.x_year - d.x_month) / d.exports_kwh,
          'exchanged at 15 min, all homes with PV': 100 * allpv.x15 / allpv.exports_kwh}
    prof, n = day_profiles()
    q = lambda v: [round(float(np.quantile(v, p)), 2) for p in (0.05, 0.5, 0.95)]
    out = {
        'question': 'What is a local electricity community worth to heat-pump homes with solar, measured with real households instead of a six-building composite?',
        'setting': {'homes': SETTING[0], 'pv_share': SETTING[1], 'draws_per_station': 200, 'stations': ['8jB', 'Hg'],
                    'label': 'constructed: homes drawn from one weather station, not one street'},
        'headline': {
            'text': 'On real homes the community is worth several times more than the six-building composite suggested, but about half of that comes from the assumed gap between retail and feed-in price, not from the grid-fee discount.',
            'verdict_vs_phase_b': 'larger',
            'exchange_pct_of_imports': num(np.median(ex), 'modeled', '% of community imports', 'exports reconstructed from daily totals (M-008); 5th, 50th and 95th percentile ' + str(q(ex))),
            'exchange_pct_of_imports_all_pv': num(100 * (allpv.x15 / allpv.imports_kwh).median(), 'modeled', '% of community imports', 'every home has PV; Phase B composite: 3 to 4'),
            'saving_pct_of_net_bill': num(np.median(sav_bill), 'assumed', '% of the community net bill', 'tariff, 9 Rp internal price, 8 Rp export price and 40 % discount are assumptions; 5th, 50th and 95th percentile ' + str(q(sav_bill))),
            'saving_pct_of_net_bill_all_pv': num(100 * (ga / allpv.baseline_bill).median(), 'assumed', '% of the community net bill', 'Phase B composite: 0.7 to 1.4'),
            'share_from_price_spread': num(np.median(spread), 'assumed', '% of the saving', 'saving that remains with a 0 % grid-fee discount'),
            'reconstruction_range_pct_of_imports': [round(float(np.median(ex)), 2), round(float(np.median(ex_s)), 2)],
        },
        'chart_day_profile': {
            'title': 'A typical day in a community of 30 homes, half with solar',
            'unit': 'kW, community total', 'step_minutes': 15, 'n_draws': n,
            'series_labels': {'draw': ['Drawn from the grid', 'measured'], 'feed': ['Fed into the grid', 'modeled'], 'x': ['Exchanged inside the community', 'modeled']},
            'seasons': prof, 'time_axis': 'UTC; local time is UTC+1 in winter and UTC+2 in summer',
        },
        'chart_mismatch': {
            'title': 'Where the surplus is lost', 'unit': '% of exported energy', 'label': 'modeled',
            'bars': [{'name': k, 'median': round(float(v.median()), 1), 'p5': round(float(v.quantile(.05)), 1), 'p95': round(float(v.quantile(.95)), 1)} for k, v in mm.items()],
        },
        'sensitivity_saving_pct_gross_import_cost': {f'discount {int(dc * 100)} %': q(100 * gain(d, dc) / d.baseline_import_cost) for dc in (0.4, 0.2, 0.0)},
        'phase_b_comparison': {'exchange_pct_of_imports': [3, 4], 'saving_pct_of_net_bill': [0.7, 1.4], 'label': 'modeled, composite of six buildings (Phase B section 7)'},
        'labels': {'measured': 'real household meter readings', 'modeled': 'built by the reconstruction from measured readings and a PV model',
                   'assumed': 'depends on a stated assumption (A-062, A-067, A-068)'},
    }
    txt = json.dumps(out, indent=1)
    for p in (os.path.join(RES, 'leg_portfolio.json'), os.path.join(ROOT, 'web', 'public', 'bundle', 'leg.json')):
        with open(p, 'w') as f:
            f.write(txt + '\n')
    print(txt[:1800])


if __name__ == '__main__':
    main()
