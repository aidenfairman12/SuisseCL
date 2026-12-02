"""Phase D, task D4: summary tables from leg_value_communities.csv -> docs/experiments/results/leg_value.md (and stdout).
Run: cl/bin/python -I swiss/experiments/leg_value_report.py"""
import os
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
df = pd.read_csv(os.path.join(ROOT, 'swiss', 'experiments', 'leg_results', 'leg_value_communities.csv'))
P_EXP = 0.08


def gain(d, disc=0.4, scope=1.0, p_int=0.09):
    """Community, PV-group and buyer-group CHF gain and the PV home count."""
    buy_b = d.buyer_ce + disc * scope * d.buyer_cn - p_int * d.buyer_cons_kwh
    buy_p = d.pv_ce + disc * scope * d.pv_cn - p_int * d.pv_cons_kwh
    sell = d.pv_sold_kwh * (p_int - P_EXP)
    return buy_b + buy_p + sell, buy_p + sell, buy_b


def q(s):
    return f'{s.median():.2f} [{s.quantile(.05):.2f}, {s.quantile(.95):.2f}]'


def md(t):
    t = t.reset_index()
    return '| ' + ' | '.join(map(str, t.columns)) + ' |\n|' + '---|' * len(t.columns) + '\n' + '\n'.join(
        '| ' + ' | '.join(map(str, r)) + ' |' for r in t.itertuples(index=False))


def table(d, by, cols):
    return md(d.groupby(by).agg(**{k: (k, v) for k, v in cols.items()}) if False else d.groupby(by).apply(
        lambda g: pd.Series({k: q(f(g)) for k, f in cols.items()}), include_groups=False))


out = []
base = df[df.method == 'net'].copy()
tot, pvg, byg = gain(base)
base['imp_share'] = 100 * base.x15 / base.imports_kwh
base['feed_share'] = 100 * base.x15 / base.exports_kwh
base['saving_pct_gross'] = 100 * tot / base.baseline_import_cost
base['saving_pct_bill'] = np.where(base.baseline_bill > 0, 100 * tot / base.baseline_bill.where(base.baseline_bill > 0), np.nan)
base['spread_share'] = 100 * gain(base, disc=0.0)[0] / tot
base['pv_per_home'] = pvg / base.pv_homes
base['buyer_per_home'] = byg / base.buyer_homes.replace(0, np.nan)
base['buyer_pct'] = 100 * byg / base.buyer_base_bill.replace(0, np.nan)
base['exp_share_of_gen'] = 100 * base.exports_kwh / base.imports_kwh
for c, k in (('x_day', 'day'), ('x_month', 'month'), ('x_year', 'year')):
    base[f'{k}_pct_imp'] = 100 * base[c] / base.imports_kwh
base['mismatch_intraday_pct'] = 100 * (base.x_day - base.x15) / base.exports_kwh
base['mismatch_daytoday_pct'] = 100 * (base.x_month - base.x_day) / base.exports_kwh
base['mismatch_seasonal_pct'] = 100 * (base.x_year - base.x_month) / base.exports_kwh
base['setting'] = base['size'].astype(str) + ' homes, PV share asked ' + base.pv_share_asked.astype(str)
S = ['setting', 'station']

out.append('# D4: LEG value at zero action, real HEAPO homes (constructed communities)\n')
out.append('Median [5th, 95th percentile] over 200 draws per setting and station. Reconstruction method `net`, discount 40 % on the whole grid-use '
           'tariff of exchanged energy, internal price 9 Rp/kWh, export price 8 Rp/kWh, EKZ standard two-tier tariff (as Phase B). Exports are MODELED (M-008), '
           'communities are CONSTRUCTED (same weather station), the tariff and prices are ASSUMED.\n')
out.append('## Headline: exchange and bill\n')
out.append(table(base, S, {'exports as % of imports': lambda g: g.exp_share_of_gen, 'exchange, % of imports': lambda g: g.imp_share,
                           'exchange, % of exported energy': lambda g: g.feed_share, 'community saving, % of gross import cost': lambda g: g.saving_pct_gross,
                           'saving, % of net bill (Phase B basis)': lambda g: g.saving_pct_bill, 'share of saving from energy-price spread, %': lambda g: g.spread_share}))
out.append('\n## Mismatch split (share of exported energy that finds no demand at the timescale)\n')
out.append('Exchange under netting over a day, a month and a year against the 15-minute rule. Intraday = day netting minus 15-minute; day-to-day = month minus day; seasonal = year minus month. Percent of exported energy.\n')
out.append(table(base, S, {'exchanged at 15 min, % of exports': lambda g: g.feed_share, 'intraday loss': lambda g: g.mismatch_intraday_pct,
                           'day-to-day loss': lambda g: g.mismatch_daytoday_pct, 'seasonal loss': lambda g: g.mismatch_seasonal_pct}))
out.append('\n## Who gains (CHF per home and year; internal price 9 Rp/kWh)\n')
out.append(table(base[base.buyer_homes > 0], S, {'PV home, CHF': lambda g: g.pv_per_home, 'buyer, CHF': lambda g: g.buyer_per_home,
                                                'buyer, % of own bill': lambda g: g.buyer_pct}))
# sensitivities on size 30, share 0.5, both stations
ref = df[(df['size'] == 30) & (df.pv_share_asked == 0.5)]
out.append('\n## Sensitivities (communities of 30 homes, 50 % PV, both stations pooled)\n')
rows = []
for method in ('net', 'shape'):
    d = ref[ref.method == method]
    t, p, b = gain(d)
    rows.append((f'reconstruction {method}', q(100 * d.x15 / d.imports_kwh), q(100 * t / d.baseline_import_cost), q(p / d.pv_homes), q(b / d.buyer_homes)))
d = ref[ref.method == 'net']
for lab, kw in (('discount 40 %', {}), ('discount 20 %', dict(disc=0.2)), ('discount 0 %', dict(disc=0.0)),
                ('discount 40 % on half of the grid tariff', dict(scope=0.5)),
                ('internal price 6 Rp', dict(p_int=0.06)), ('internal price 12 Rp', dict(p_int=0.12))):
    t, p, b = gain(d, **kw)
    rows.append((lab, q(100 * d.x15 / d.imports_kwh), q(100 * t / d.baseline_import_cost), q(p / d.pv_homes), q(b / d.buyer_homes)))
out.append(md(pd.DataFrame(rows, columns=['case', 'exchange, % of imports', 'community saving, % of gross import cost', 'PV home CHF', 'buyer CHF']).set_index('case')))
open(os.path.join(ROOT, 'docs', 'experiments', 'results', 'leg_value.md'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
