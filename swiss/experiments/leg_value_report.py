"""Phase D, task D4: summary tables from leg_value_communities.csv -> docs/experiments/results/leg_value.md (and stdout).
Run: cl/bin/python -I swiss/experiments/leg_value_report.py"""
import os
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
df = pd.read_csv(os.path.join(ROOT, 'swiss', 'experiments', 'leg_results', 'leg_value_communities.csv'))
P_EXP = 0.08


def gain(d, disc=0.4, scope=1.0, p_int=0.09, p_exp=P_EXP):
    """Community, PV-group and buyer-group CHF gain. P_EXP is the export price the base bills were built with."""
    buy_b = d.buyer_ce + disc * scope * d.buyer_cn - p_int * d.buyer_cons_kwh
    buy_p = d.pv_ce + disc * scope * d.pv_cn - p_int * d.pv_cons_kwh
    sell = d.pv_sold_kwh * (p_int - p_exp)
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


EXPORT_PRICES = (0.04, 0.06, 0.08, 0.09, 0.10)
# Labelled cases from SRC-018 (EKZ Rückliefertarife 2026, valid 2026-01-01 to 2026-12-31, excl. VAT)
CASE = {0.06: 'EKZ 2026 minimum for PV under 30 kW, base payment (SRC-018)', 0.08: 'reference (A-015)',
        0.09: 'EKZ 2026 minimum plus the maximum HKN payment of 3.00 Rp, only if guarantees of origin are sold to EKZ (SRC-018)'}


def export_price_grid(d):
    """Export price x discount on a set of communities (A-073). All bills are linear in the export price, so the base bills built at
    P_EXP are shifted: net bill = import cost - p_exp * exports; PV group bill shifts the same way. Internal price = midpoint of the
    export price and 10 Rp/kWh (gives 9 Rp at the reference 8 Rp), so it stays between the export price and the energy price."""
    rows = []
    for pe in EXPORT_PRICES:
        pint = (pe + 0.10) / 2
        bill = d.baseline_import_cost - pe * d.exports_kwh
        pvbill = d.pv_base_bill + (P_EXP - pe) * d.exports_kwh
        for disc in (0.4, 0.2, 0.0):
            t, p, b = gain(d, disc=disc, p_int=pint, p_exp=pe)
            t0 = gain(d, disc=0.0, p_int=pint, p_exp=pe)[0]
            rows.append({'export price, Rp/kWh': round(pe * 100), 'case': CASE.get(round(pe, 2), ''), 'discount, %': round(disc * 100), 'internal price, Rp/kWh': round(pint * 100, 1),
                         'saving, % of net bill': q(100 * t / bill), 'share from price spread, %': q(100 * t0 / t) if disc > 0 else '100',
                         'PV home, CHF/yr': q(p / d.pv_homes), 'PV home, % of own net bill': q(100 * p / pvbill),
                         'buyer, CHF/yr': q(b / d.buyer_homes), 'buyer, % of own bill': q(100 * b / d.buyer_base_bill)})
    return pd.DataFrame(rows)


refn = ref[ref.method == 'net']
out.append('\n## Export-price sensitivity (communities of 30 homes, 50 % PV, both stations pooled; A-073)\n')
out.append('Net bill = import cost minus export price times exports, so the denominator falls as the export price rises. Internal price = midpoint of the export '
           'price and 10 Rp/kWh. The community total does not depend on the internal price; only the PV/buyer split does. Exports MODELED, prices ASSUMED. '
           'No registered source gives a 2026 EKZ feed-in rate, so no such case is shown (A-073).\n')
out.append(md(export_price_grid(refn).set_index(['export price, Rp/kWh', 'discount, %'])))
eg = export_price_grid(refn).set_index(['export price, Rp/kWh', 'discount, %'])
out.append('\n### Where the EKZ 2026 feed-in rate falls (SRC-018)\n')
out.append('EKZ publishes for 2026 (tariff sheet valid 1 January to 31 December 2026, excl. VAT) a base payment equal to the quarterly BFE reference market price, with a minimum of '
           '**6.00 Rp/kWh for PV plants under 30 kW** (the case of a small residential plant), plus up to 3.00 Rp/kWh for guarantees of origin (HKN) if they are sold to EKZ; '
           'base plus HKN is capped at 10.96 Rp/kWh for plants under 100 kW with self-consumption, and plants under 2 kVA get no HKN payment. The sheet does not state the 2026 '
           'reference market price, so the 6.00 Rp is the only fixed published figure: the base payment can only be at or above it. The 8 Rp reference is kept (A-015).\n')
a, b, c = eg.loc[(6, 40)], eg.loc[(9, 40)], eg.loc[(8, 40)]
out.append(f"- At **6 Rp/kWh** (minimum, no HKN): saving {a['saving, % of net bill']} % of the net bill at a 40 % discount, of which {a['share from price spread, %']} % comes from the price spread (so the discount's share is the remainder, about {100 - float(a['share from price spread, %'].split()[0]):.0f} %); "
           f"at 20 % discount {eg.loc[(6, 20)]['saving, % of net bill']} %, at 0 % {eg.loc[(6, 0)]['saving, % of net bill']} %. Buyer {a['buyer, CHF/yr']} CHF, PV home {a['PV home, CHF/yr']} CHF a year. This is 1.4 points of the bill above the 8 Rp reference ({c['saving, % of net bill']} %).")
out.append(f"- At **9 Rp/kWh** (minimum plus the maximum HKN payment, for a plant that sells its guarantees of origin to EKZ while the base stays at the minimum): saving {b['saving, % of net bill']} %, spread share {b['share from price spread, %']} % (discount's share about {100 - float(b['share from price spread, %'].split()[0]):.0f} %).")
out.append('- Not covered: a base payment above 6 Rp when the reference market price is higher; the actual 2026 quarterly prices are not in this document and were not downloaded.\n')
open(os.path.join(ROOT, 'docs', 'experiments', 'results', 'leg_value.md'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
