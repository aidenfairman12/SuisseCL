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


# D5 (docs/experiments/results/leg_control.md, naive forecast, all eight weeks, median of 6 PV assignments). PV is ASSUMED on 12 of 24 metered homes.
CONTROL = {'label': 'assumed (PV assigned to 12 of 24 metered heat-pump homes; heat-pump electricity modeled)',
           'saving_pct_of_bill_own_bill_planner': 7.1, 'saving_pct_of_bill_community_planner': 7.5, 'added_by_community_term_pct_points': 0.4,
           'highest_15min_import_change_pct': {'planners_without_peak_term': 34, 'with_peak_term': 11},
           'homes': 24, 'homes_with_assumed_pv': 12, 'test_weeks': 8,
           'source': 'docs/experiments/results/leg_control.md'}


CASES = {0.06: 'EKZ 2026 minimum for PV under 30 kW, base payment (SRC-018)', 0.08: 'reference (A-015)',
         0.09: 'EKZ 2026 minimum plus maximum HKN payment, only if guarantees of origin are sold to EKZ (SRC-018)'}


def export_price_block(d):
    """Export price x discount, reference community (A-073). Bills are linear in the export price; internal price = midpoint of export price and 10 Rp."""
    rows = []
    for pe in (0.04, 0.06, 0.08, 0.09, 0.10):
        pint = (pe + 0.10) / 2
        bill = d.baseline_import_cost - pe * d.exports_kwh
        pvbill = d.pv_base_bill + (P_EXP - pe) * d.exports_kwh
        for disc in (0.4, 0.2, 0.0):
            def gn(dc):
                pv = d.pv_ce + dc * d.pv_cn - pint * d.pv_cons_kwh + d.pv_sold_kwh * (pint - pe)
                by = d.buyer_ce + dc * d.buyer_cn - pint * d.buyer_cons_kwh
                return pv + by, pv, by
            t, pv, by = gn(disc)
            t0 = gn(0.0)[0]
            qq = lambda v: [round(float(np.quantile(v, p)), 2) for p in (0.05, 0.5, 0.95)]
            rows.append({'export_rp_kwh': round(pe * 100), 'case': CASES.get(round(pe, 2), ''), 'discount_pct': round(disc * 100), 'internal_rp_kwh': round(pint * 100, 1),
                         'saving_pct_of_net_bill': qq(100 * t / bill), 'share_from_price_spread_pct': qq(100 * t0 / t) if disc > 0 else [100.0, 100.0, 100.0],
                         'pv_home_chf_per_year': qq(pv / d.pv_homes), 'pv_home_pct_of_own_net_bill': qq(100 * pv / pvbill),
                         'buyer_chf_per_year': qq(by / d.buyer_homes), 'buyer_pct_of_own_bill': qq(100 * by / d.buyer_base_bill)})
    return {'label': 'assumed (prices); exports modeled', 'percentiles': '5th, 50th, 95th', 'rows': rows,
            'note': 'reference case is export 8 Rp/kWh, discount 40 %; EKZ 2026 sheet (SRC-018): minimum 6.00 Rp/kWh for PV under 30 kW (the 6 Rp row), plus up to 3.00 Rp for guarantees of origin (the 9 Rp row); the actual base payment is the BFE quarterly reference market price, not stated in the sheet (A-073)'}


def export_price_2026_block():
    """EKZ's 2026 feed-in payment, quarter by quarter (Phase E, E1; A-074), reference community, net reconstruction. Read from the
    quarterly sums of swiss/experiments/leg_export_2026.py. Q4 2026 is published on 15 January 2027; until then two stated cases."""
    from swiss.experiments import leg_export_2026 as e26
    from swiss.models import feed_in_price as fp
    a = e26.arrays(pd.read_csv(e26.QCSV), 'net')
    qq = lambda v: [round(float(np.quantile(v, p)), 2) for p in (0.05, 0.5, 0.95)]
    rows = []
    for case, prices in e26.cases().items():
        if not case.startswith('EKZ 2026'):
            continue
        t0 = e26.evaluate(a, prices, 0.0)
        for disc in (0.4, 0.2, 0.0):
            r = e26.evaluate(a, prices, disc)
            rows.append({'case': case, 'quarterly_rp_kwh': [round(100 * p, 2) for p in prices], 'discount_pct': round(disc * 100),
                         'export_weighted_rp_kwh': qq(r.export_weighted_rp), 'shared_kwh_rp_kwh': qq(r.shared_weighted_rp), 'internal_rp_kwh': qq(r.internal_rp),
                         'saving_pct_of_net_bill': qq(r.saving_pct), 'share_from_price_spread_pct': qq(100 * t0.gain_chf / r.gain_chf) if disc > 0 else [100.0, 100.0, 100.0],
                         'pv_home_chf_per_year': qq(r.pv_home_chf), 'pv_home_pct_of_own_net_bill': qq(r.pv_home_pct),
                         'buyer_chf_per_year': qq(r.buyer_chf), 'buyer_pct_of_own_bill': qq(r.buyer_pct)})
    share = lambda c: [round(float(np.median(100 * a[c][:, k] / a[c].sum(1))), 1) for k in range(4)]
    return {'label': 'assumed (prices: published 2026 quarterly prices and a stated Q4 case); exports modeled',
            'percentiles': '5th, 50th, 95th', 'rows': rows,
            'reference_market_price_chf_mwh': {f'Q{k}': v for k, v in fp.RMP_PV_2026_CHF_MWH.items()}, 'minimum_rp_kwh': round(100 * fp.MIN_PV_UNDER_30KW, 2),
            'q4_published': '2027-01-15',
            'by_quarter_pct_of_year': {'label': 'modeled', 'exports': share('exports_kwh'), 'exchanged': share('x15'), 'imports': share('imports_kwh')},
            'note': 'EKZ pays the BFE quarterly reference market price for solar, at least 6.00 Rp/kWh for PV under 30 kW (SRC-018, SRC-019, A-074); '
                    'guarantees of origin not included; Q1 to Q3 2026 published, Q4 shown at the minimum and at the Q1 2026 price; retail tariff unchanged (EKZ 2023); '
                    'internal price = midpoint of the export-weighted price and 10 Rp/kWh'}


def uncertainty_block(df):
    """Phase E, E2: 90 % interval of the median across bootstrap replicates over homes (leg_bootstrap.py), next to the reference
    median of each station. Prices fixed at 8 Rp/kWh and 40 %: the interval covers the sample of homes, not the assumptions."""
    b = pd.read_csv(os.path.join(RES, 'leg_bootstrap.csv'))
    ref = df[(df['size'] == SETTING[0]) & (df.pv_share_asked == SETTING[1])]
    gain = ref.buyer_ce + ref.pv_ce + DISC * (ref.buyer_cn + ref.pv_cn) - P_INT * (ref.buyer_cons_kwh + ref.pv_cons_kwh) + ref.pv_sold_kwh * (P_INT - P_EXP)
    ref = ref.assign(saving=100 * gain / ref.baseline_bill, exchange=100 * ref.x15 / ref.imports_kwh)
    iv = lambda v: [round(float(np.quantile(v, 0.05)), 2), round(float(np.quantile(v, 0.95)), 2)]
    rows = []
    for method in ('net', 'shape'):
        for st in ('all', '8jB', 'Hg'):
            r = ref[ref.method == method] if st == 'all' else ref[(ref.method == method) & (ref.station == st)]
            x = b[(b.variant == 'both') & (b.method == method) & (b.station == st)]
            rows.append({'reconstruction': method, 'station': st, 'communities': len(r),
                         'saving_pct_of_net_bill': round(float(r.saving.median()), 2), 'saving_interval_90': iv(x.median_saving_pct),
                         'exchange_pct_of_imports': round(float(r.exchange.median()), 2), 'exchange_interval_90': iv(x.median_exchange_pct)})
    # the same at EKZ's 2026 prices (headline basis since D-068), for both Q4 cases
    from swiss.experiments import leg_export_2026 as e26
    from swiss.experiments import leg_tariff_2026 as lt
    from swiss.models import retail_tariff_2026 as rt
    qdf = pd.read_csv(e26.QCSV)
    a = e26.arrays(qdf, 'net')
    stn = qdf[qdf.method == 'net'].sort_values(['station', 'draw', 'quarter']).station.to_numpy()[::4]
    rows_2026 = []
    for k, name in Q4_CASES:
        sav = lt.evaluate(a, e26.cases()[name], rt.energy_by_quarter(), rt.GRID_2026['400ST'], DISC).saving_pct.to_numpy()
        for st in ('all', '8jB', 'Hg'):
            sel = np.ones(len(stn), bool) if st == 'all' else stn == st
            x = b[(b.variant == 'both') & (b.method == 'net') & (b.station == st)]
            rows_2026.append({'q4': name, 'station': st, 'saving_pct_of_net_bill': round(float(np.median(sav[sel])), 2), 'saving_interval_90': iv(x[f'median_saving_2026_{k}_pct'])})
    width = lambda v: round(float(np.quantile(v, 0.95) - np.quantile(v, 0.05)), 2)
    parts = {v: width(b[(b.variant == v) & (b.method == 'net') & (b.station == 'all')].median_saving_pct) for v in ('both', 'pv', 'buyers')}
    return {'label': 'modeled (exports) and measured (draws); interval from resampling the homes', 'rows': rows, 'rows_2026': rows_2026,
            'replicates': int(b[b.variant == 'both'].replicate.nunique()),
            'interval_width_points_by_resampled_pool': {'pv homes and buyers': parts['both'], 'pv homes only': parts['pv'], 'buyers only': parts['buyers']},
            'note': 'bootstrap over homes: each replicate resamples each station\'s PV pool and buyer pool with replacement and redraws the 400 reference '
                    'communities; interval = 5th to 95th percentile of the replicate medians; prices fixed: rows at the 2023 tariff and 8 Rp/kWh, rows_2026 at EKZ 2026 prices (D-068); 40 % discount'}


def battery_block():
    """Phase E, E3: a shared battery for the reference community (A-075), net reconstruction, 40 % discount (leg_battery.py)."""
    from swiss.experiments import leg_battery as lbx
    from swiss.experiments import leg_export_2026 as e26
    bdf = pd.read_csv(lbx.OUT)
    a = e26.arrays(pd.read_csv(e26.QCSV), 'net')
    pc = lbx.price_cases()
    ref = pc['flat 8 Rp/kWh (reference)']
    qq = lambda v, d=2: [round(float(np.quantile(v, p)), d) for p in (0.05, 0.5, 0.95)]
    rows, by_price = [], []
    for cap in lbx.CAPACITIES:
        b, chq = lbx.battery_arrays(bdf, 'net', cap)
        r = lbx.evaluate(a, b, chq, cap, ref, DISC)
        rows.append({'capacity_kwh': cap, 'delivered_kwh_per_year': qq(r.discharged_kwh, 0), 'full_cycles_per_year': qq(r.cycles, 0),
                     'covered_pct_of_draw': qq(r.covered_pct, 1), 'value_chf_per_year': qq(r.value_chf, 0), 'added_points': qq(r.added_points),
                     'saving_pct_of_net_bill': qq(r.saving_pct), 'breakeven_chf_per_kwh': qq(r.breakeven_chf_per_kwh, 0)})
        by_price.append({'capacity_kwh': cap, **{name: round(float(np.median(lbx.evaluate(a, b, chq, cap, p, DISC).breakeven_chf_per_kwh)), 0) for name, p in pc.items()}})
    base = e26.evaluate(a, ref, DISC)
    rows_2026 = []
    for cap in lbx.CAPACITIES:
        b, chq = lbx.battery_arrays(bdf, 'net', cap)
        rs = [lbx.evaluate_2026(a, b, chq, cap, pc[name.replace('EKZ 2026, Q4 at the 6 Rp minimum', 'EKZ 2026, Q4 at the minimum')], DISC) for _, name in Q4_CASES]
        span = lambda col, d=2: sorted(round(float(np.median(r[col])), d) for r in rs)
        rows_2026.append({'capacity_kwh': cap, 'covered_pct_of_draw': span('covered_pct', 1), 'value_chf_per_year': span('value_chf', 0),
                          'added_points': span('added_points'), 'saving_pct_of_net_bill': span('saving_pct'), 'without_battery_pct_of_net_bill': span('base_saving_pct'),
                          'breakeven_chf_per_kwh': span('breakeven_chf_per_kwh', 0)})
    return {'label': 'assumed (battery, prices); draws measured, exports modeled', 'percentiles': '5th, 50th, 95th', 'rows_2026': rows_2026,
            'rows_2026_note': 'EKZ 2026 prices (D-068), 40 % discount; each pair = medians for the two Q4 2026 cases (lower, higher)',
            'without_battery': {'saving_pct_of_net_bill': qq(base.saving_pct), 'covered_pct_of_draw': qq(100 * a['x15'].sum(1) / a['imports_kwh'].sum(1), 1)},
            'rows': rows, 'breakeven_median_by_export_price': by_price,
            'assumptions': {'power_per_hour_share_of_capacity': lbx.C_RATE, 'round_trip_efficiency': lbx.ETA_RT, 'years': lbx.YEARS, 'interest_rate': lbx.RATE,
                            'annuity_factor': round(lbx.ANNUITY, 4)},
            'installed_price_reference_chf_per_kwh': {'home battery 15 kWh, 2025': 586, 'grid battery 50 MWh, 2025': 313, 'label': 'sourced (SRC-020), not used in any computed number'},
            'note': 'one battery per community, charged only from the community surplus of a 15-minute interval and discharged only into its deficit '
                    '(StromVV art. 19h para 4, 19e para 4); greedy rule; export price 8 Rp/kWh, discount 40 %; break-even = battery price per kWh of usable '
                    'capacity that the yearly value pays back over 15 years at 3 %, no running costs, replacement or degradation (A-075)'}


def phase_b_gap_block():
    """Phase E, E4: the exchange gap between the Phase B composite and the real homes, one change at a time (leg_gap.py, zero action, same rule)."""
    g = pd.read_csv(os.path.join(RES, 'leg_gap.csv'))
    rows = []
    for case in ('Composite, PV on all six (Phase B)', 'Composite, PV on all six at ratio 0.5', 'Composite, PV on three of six',
                 'Real homes, all with PV (net)', 'Real homes, half with PV (net)'):
        for step in ('hour', '15 min'):
            x = g[(g.case == case) & (g.step == step)]
            if len(x):
                v = x.exchange_pct_of_imports
                rows.append({'case': case, 'step': step, 'members': len(x), 'kind': x.kind.iloc[0],
                             'exchange_pct_of_imports': [round(float(v.min() if len(x) <= 20 else v.quantile(0.05)), 2), round(float(v.median()), 2),
                                                         round(float(v.max() if len(x) <= 20 else v.quantile(0.95)), 2)],
                             'exports_pct_of_imports': round(float(x.exports_pct_of_imports.median()), 1)})
    med = lambda case, step: round(float(g[(g.case == case) & (g.step == step)].exchange_pct_of_imports.median()), 2)
    a0, a1 = med('Composite, PV on all six (Phase B)', 'hour'), med('Composite, PV on three of six', 'hour')
    rh, rq, b1 = med('Real homes, half with PV (net)', 'hour'), med('Real homes, half with PV (net)', '15 min'), med('Real homes, all with PV (net)', 'hour')
    return {'label': 'modeled (composite loads and all PV; real-home exports); real-home draws measured', 'rows': rows,
            'ranges': 'composite with PV on three of six: lowest, median and highest of the 20 choices; real homes: 5th, 50th and 95th percentile of 400 communities',
            'path_a': [{'step': 'PV on three of the six buildings instead of all six', 'from': a0, 'to': a1},
                       {'step': 'real homes instead of the composite, half with PV', 'from': a1, 'to': rh},
                       {'step': '15 minutes instead of hours', 'from': rh, 'to': rq}],
            'path_b': [{'step': 'real homes instead of the composite, all with PV', 'from': a0, 'to': b1},
                       {'step': 'half the homes with PV instead of all', 'from': b1, 'to': rh},
                       {'step': '15 minutes instead of hours', 'from': rh, 'to': rq}],
            'not_built': 'the composite at 15 minutes (needs the CityLearn 15-minute datasets, not committed)',
            'note': 'zero action everywhere; exchange = min(community feed-in, community draw) per step, % of community draw; the composite with PV on all six '
                    'reproduces Phase B (4,607 of 157,880 kWh); the two paths split the gap differently because the steps interact'}


def tariff_2023_levels():
    """Low and high levels of the 2023 tariff (DER-008, A-068), read from the canonical file."""
    t = pd.read_csv(os.path.join(ROOT, 'data', 'canonical', 'tariff_ekz_standard_2023_hourly.csv'))
    lv = lambda c: [round(float(v), 2) for v in sorted(t[c].unique())]
    return {'energy_low_high': lv('energy_rp_kwh'), 'grid_low_high': lv('grid_rp_kwh')}


def prices_2026_block():
    """All-2026 case (D-067, A-076): the reference community with EKZ's 2026 household tariff and 2026 feed-in payment, next to the 2023-tariff
    cases; net reconstruction. From leg_tariff_2026.py on the quarterly sums of leg_export_2026.py."""
    from swiss.experiments import leg_export_2026 as e26
    from swiss.experiments import leg_tariff_2026 as lt
    from swiss.models import retail_tariff_2026 as rt
    a = e26.arrays(pd.read_csv(e26.QCSV), 'net')
    qq = lambda v, d=2: [round(float(np.quantile(v, p)), d) for p in (0.05, 0.5, 0.95)]
    cs, p26 = lt.cases()
    rows = []
    for tariff, exp, f in cs:
        for disc in (0.4, 0.2, 0.0):
            r = f(a, disc)
            rows.append({'tariff': tariff, 'export': exp, 'discount_pct': round(disc * 100), 'saving_pct_of_net_bill': qq(r.saving_pct),
                         'gain_chf_per_year': qq(r.gain_chf, 0), 'net_bill_chf_per_year': qq(100 * r.gain_chf / r.saving_pct, 0),
                         'value_per_shared_kwh_rp': qq(r.value_per_shared_rp), 'export_weighted_rp_kwh': qq(r.export_weighted_rp),
                         'pv_home_chf_per_year': qq(r.pv_home_chf, 0), 'buyer_chf_per_year': qq(r.buyer_chf, 0)})
    e = rt.energy_by_quarter()
    with_s = [{'export': f'EKZ 2026, {k}', 'saving_pct_of_bill_with_surcharges': qq(lt.evaluate(a, v, e, rt.GRID_2026['400ST'], DISC, surcharge=rt.SURCHARGES_2026).saving_pct)}
              for k, v in p26.items()]
    return {'label': 'assumed prices (EKZ 2026 tariff and payment; Q4 2026 payment as two stated cases); exports modeled, draws measured',
            'percentiles': '5th, 50th, 95th', 'rows': rows, 'with_surcharges_400ST_40pct': with_s,
            'tariff_2026_rp_kwh': {'energy_by_quarter': [round(100 * v, 2) for v in e], 'grid': {k: round(100 * v, 2) for k, v in rt.GRID_2026.items()},
                                   'surcharges': round(100 * rt.SURCHARGES_2026, 2)},
            'tariff_2023_rp_kwh': tariff_2023_levels(),
            'note': 'the bill counts energy and grid use (A-068); grid 400ST for every home, 400WP as a sensitivity; internal price per quarter = midpoint of '
                    'the export price and the energy price; the draws of 2023 priced as if in 2026'}


CASES_2026_TARIFF = {0.06: CASES[0.06], 0.08: 'earlier reference export price (A-015)', 0.09: CASES[0.09]}
Q4_CASES = (('q4min', 'EKZ 2026, Q4 at the 6 Rp minimum'), ('q4q1', 'EKZ 2026, Q4 at the Q1 2026 price'))


def basis_2026():
    """Headline basis since D-068: EKZ's 2026 prices (household tariff with grid 400ST, A-076; 2026 feed-in payment, A-074), reference community,
    net reconstruction. Two cases for the unpublished Q4 2026 payment; per-community results for each."""
    from swiss.experiments import leg_export_2026 as e26
    from swiss.experiments import leg_tariff_2026 as lt
    from swiss.models import retail_tariff_2026 as rt
    a = e26.arrays(pd.read_csv(e26.QCSV), 'net')
    c = e26.cases()
    e, n = rt.energy_by_quarter(), rt.GRID_2026['400ST']
    out = {}
    for k, name in Q4_CASES:
        r40, r0 = lt.evaluate(a, c[name], e, n, DISC), lt.evaluate(a, c[name], e, n, 0.0)
        out[k] = {'sav': r40.saving_pct, 'disc_only': r40.saving_pct - r0.saving_pct, 'gap_only': r0.saving_pct, 'spread': 100 * r0.gain_chf / r40.gain_chf,
                  'gain': r40.gain_chf, 'pv': r40.pv_home_chf, 'buyer': r40.buyer_chf}
    return out


def export_price_2026_tariff_block():
    """Export price x discount at EKZ's 2026 household tariff (D-068), flat export prices as in A-073; internal price per quarter = midpoint of the
    export price and the energy price (A-076). ekz_2026 holds EKZ's 2026 payment at the same tariff (the strip of the chart)."""
    from swiss.experiments import leg_export_2026 as e26
    from swiss.experiments import leg_tariff_2026 as lt
    from swiss.models import retail_tariff_2026 as rt
    a = e26.arrays(pd.read_csv(e26.QCSV), 'net')
    e, n = rt.energy_by_quarter(), rt.GRID_2026['400ST']
    qq = lambda v: [round(float(np.quantile(v, p)), 2) for p in (0.05, 0.5, 0.95)]
    rows = []
    for pe in (0.04, 0.06, 0.08, 0.09, 0.10):
        r0 = lt.evaluate(a, [pe] * 4, e, n, 0.0)
        for disc in (0.4, 0.2, 0.0):
            r = lt.evaluate(a, [pe] * 4, e, n, disc)
            rows.append({'export_rp_kwh': round(pe * 100), 'case': CASES_2026_TARIFF.get(round(pe, 2), ''), 'discount_pct': round(disc * 100),
                         'internal_rp_kwh': round(float(np.median(r.internal_rp)), 1), 'saving_pct_of_net_bill': qq(r.saving_pct),
                         'share_from_price_spread_pct': qq(100 * r0.gain_chf / r.gain_chf) if disc > 0 else [100.0, 100.0, 100.0],
                         'pv_home_chf_per_year': qq(r.pv_home_chf), 'pv_home_pct_of_own_net_bill': qq(r.pv_home_pct),
                         'buyer_chf_per_year': qq(r.buyer_chf), 'buyer_pct_of_own_bill': qq(r.buyer_pct)})
    c = e26.cases()
    ekz = []
    for k, name in Q4_CASES:
        for disc in (0.4, 0.2, 0.0):
            r = lt.evaluate(a, c[name], e, n, disc)
            ekz.append({'case': name, 'quarterly_rp_kwh': [round(100 * p, 2) for p in c[name]], 'discount_pct': round(disc * 100),
                        'export_weighted_rp_kwh': qq(r.export_weighted_rp), 'internal_rp_kwh': qq(r.internal_rp), 'saving_pct_of_net_bill': qq(r.saving_pct),
                        'pv_home_chf_per_year': qq(r.pv_home_chf), 'buyer_chf_per_year': qq(r.buyer_chf)})
    return {'label': 'assumed (prices: EKZ 2026 household tariff; flat export prices, and EKZ\'s 2026 payment with two Q4 cases); exports modeled',
            'percentiles': '5th, 50th, 95th', 'rows': rows, 'ekz_2026': {'rows': ekz, 'q4_published': '2027-01-15'},
            'note': 'EKZ Energie Erneuerbar by quarter and EKZ Netz 400ST (A-076); flat export prices 4 to 10 Rp/kWh as in A-073; the headline is EKZ\'s 2026 payment (D-068)'}


def stop_block(sav, disc_only, blk):
    """The portfolio-walk stop, at the headline basis (EKZ 2026 prices since D-068). blk: the export-price block at the 2026 tariff."""
    r40 = {r['export_rp_kwh']: r['saving_pct_of_net_bill'][1] for r in blk['rows'] if r['discount_pct'] == 40}
    answer = (f'Sharing solar with neighbours saves a heat-pump street about {sav:.0f} % of its bill at 2026 prices; just over half of that is the new grid-fee '
              f'discount. Export prices of 10 to 4 Rp/kWh give {r40[10]:.1f} to {r40[4]:.1f} %.')
    assert len(answer.split()) < 40, len(answer.split())
    assert 0.5 < disc_only / sav < 0.62, 'the "just over half" wording no longer fits the data'
    return {'question': 'What is sharing solar in a local electricity community worth to heat-pump homes?', 'answer': answer,
            'numbers': [num(sav, 'assumed', '% of the community net bill', 'community of 30 homes, half with solar; modeled exports; EKZ 2026 prices (household tariff and feed-in payment, midpoint of the two Q4 cases), 40 % discount'),
                        num(disc_only, 'assumed', '% of the community net bill', 'the part from the 40 % grid-fee discount alone'),
                        num(r40[4] - r40[10], 'assumed', 'percentage points of the net bill', f'swing of the saving between a 10 and a 4 Rp/kWh export price at the 2026 tariff ({r40[10]:.1f} and {r40[4]:.1f} %)')]}


def headline_text(sav, rng, sav_q, disc_only, gap_only, sav23, ex, n):
    return (f'A community of 30 heat-pump homes, half of them with solar, saves about {sav:.1f} % of its net electricity bill by sharing the solar at EKZ\'s 2026 prices '
            f'({rng[0]:.1f} to {rng[1]:.1f} % for the two cases of the unpublished Q4 2026 feed-in payment; {sav_q[0]:.1f} to {sav_q[1]:.1f} % across {n} constructed communities; '
            f'ASSUMED prices, MODELED exports). The new 40 % grid-fee discount accounts for {disc_only:.1f} % of the bill (assumed); the other {gap_only:.1f} % comes from the gap '
            f'between the retail energy price and the export payment. At EKZ\'s 2023 tariff and an assumed 8 Rp/kWh export price the same communities saved {sav23:.1f} %, '
            f'about the same in francs of a smaller bill. {ex:.1f} % of the community\'s grid imports are covered by neighbours\' solar (modeled). '
            f'With ASSUMED solar on 12 of 24 metered homes and the 2023 tariff, steering heat pumps to the community adds only {CONTROL["added_by_community_term_pct_points"]} percentage points of the bill '
            f'beyond tariff-only steering and raises the community\'s highest 15-minute import by {CONTROL["highest_15min_import_change_pct"]["planners_without_peak_term"]} %, '
            f'or {CONTROL["highest_15min_import_change_pct"]["with_peak_term"]} % with a peak term.')


def num(v, label, unit, note=''):
    return {'value': round(float(v), 3), 'label': label, 'unit': unit, 'note': note}


def homes_block():
    """The real homes behind the communities (D2), counted from the drawn members so the counts match what the results use."""
    comm = pd.read_csv(os.path.join(ROOT, 'data', 'interim', 'leg_communities.csv'))
    n = comm.groupby(['station', 'role']).household_id.nunique()
    by = {st: {'pv': int(n.get((st, 'pv'), 0)), 'buyer': int(n.get((st, 'buyer'), 0))} for st in sorted(comm.station.unique())}
    pv, buyers = sum(v['pv'] for v in by.values()), sum(v['buyer'] for v in by.values())
    ref = comm[(comm['size'] == SETTING[0]) & (comm.pv_share_asked == SETTING[1])]
    return {'total': pv + buyers, 'with_pv': pv, 'buyers': buyers, 'by_station': by,
            'communities': int(ref.groupby(['station', 'draw']).ngroups), 'label': 'measured',
            'note': 'HEAPO heat-pump homes, control group only; homes with solar have clean 2023 data and exports on 300 or more days, '
                    'buyers report no export; every community draws its members from one weather station\'s pool (docs/data/leg_household_selection.md)'}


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
    # headline basis since D-068: EKZ 2026 prices; midpoint of the two Q4 cases, ranges over both
    b26 = basis_2026()
    med = lambda key: [float(np.median(b26[k][key])) for k, _ in Q4_CASES]
    h26 = {key: float(np.mean(med(key))) for key in ('sav', 'disc_only', 'gap_only', 'spread')}
    h26['sav_range'] = sorted(round(v, 2) for v in med('sav'))
    h26['sav_q'] = [round(min(float(np.quantile(b26[k]['sav'], 0.05)) for k, _ in Q4_CASES), 2), round(max(float(np.quantile(b26[k]['sav'], 0.95)) for k, _ in Q4_CASES), 2)]
    h26['gain_range'] = sorted(round(v) for v in med('gain'))
    h26['pv_range'], h26['buyer_range'] = sorted(round(v) for v in med('pv')), sorted(round(v) for v in med('buyer'))
    tariff26_blk = export_price_2026_tariff_block()
    q = lambda v: [round(float(np.quantile(v, p)), 2) for p in (0.05, 0.5, 0.95)]
    out = {
        'question': 'What is a local electricity community worth to heat-pump homes with solar, measured with real households instead of a six-building composite?',
        'setting': {'homes': SETTING[0], 'pv_share': SETTING[1], 'draws_per_station': 200, 'stations': ['8jB', 'Hg'],
                    'label': 'constructed: homes drawn from one weather station, not one street'},
        'homes': homes_block(),
        'headline': {
            'text': headline_text(h26['sav'], h26['sav_range'], h26['sav_q'], h26['disc_only'], h26['gap_only'], np.median(sav_bill), np.median(ex), len(d)),
            'basis': 'EKZ 2026 prices (D-068): household tariff EKZ Energie Erneuerbar with grid EKZ Netz 400ST (A-076) and the 2026 feed-in payment (A-074), 40 % discount; '
                     'value = midpoint of the medians for the two cases of the unpublished Q4 2026 payment',
            'verdict_vs_phase_b': 'explained by E4 (phase_b_gap): mostly PV on every Phase B building and real homes exchanging more at the same PV share; absolute numbers only',
            'exchange_pct_of_imports': num(np.median(ex), 'modeled', '% of community imports', 'exports reconstructed from daily totals (M-008); 5th, 50th and 95th percentile ' + str(q(ex))),
            'exchange_pct_of_imports_all_pv': num(100 * (allpv.x15 / allpv.imports_kwh).median(), 'modeled', '% of community imports', 'every home has PV'),
            'saving_pct_of_net_bill': num(h26['sav'], 'assumed', '% of the community net bill',
                                          f'EKZ 2026 prices; midpoint of {h26["sav_range"][0]:.2f} and {h26["sav_range"][1]:.2f} % (Q4 2026 payment at the Q1 2026 price or at the 6 Rp minimum); '
                                          f'5th to 95th percentile across communities {h26["sav_q"][0]:.2f} to {h26["sav_q"][1]:.2f}'),
            'saving_pct_of_net_bill_range': h26['sav_range'],
            'saving_pct_of_net_bill_discount_only': num(h26['disc_only'], 'assumed', '% of the community net bill', 'the part that exists only because of the 40 % grid-fee discount (total minus the saving at a 0 % discount), EKZ 2026 prices'),
            'saving_pct_of_net_bill_price_gap_only': num(h26['gap_only'], 'assumed', '% of the community net bill', 'the saving at a 0 % discount: the gap between the retail energy price and the export payment, EKZ 2026 prices'),
            'saving_chf_per_year_range': h26['gain_range'],
            'per_home_chf_per_year': {'pv_home': h26['pv_range'], 'buyer': h26['buyer_range']},
            'saving_pct_of_net_bill_all_pv': num(100 * (ga / allpv.baseline_bill).median(), 'assumed', '% of the community net bill', 'every home has PV; EKZ 2023 tariff and 8 Rp/kWh (not repriced)'),
            'share_from_price_spread': num(h26['spread'], 'assumed', '% of the saving', 'saving that remains with a 0 % grid-fee discount, EKZ 2026 prices'),
            'reconstruction_range_pct_of_imports': [round(float(np.median(ex)), 2), round(float(np.median(ex_s)), 2)],
            'control_assumed_pv': CONTROL,
            'headline_2023': {'saving_pct_of_net_bill': num(np.median(sav_bill), 'assumed', '% of the community net bill', 'EKZ 2023 tariff, 8 Rp/kWh export, 9 Rp internal, 40 % discount; the headline until D-068; 5th, 50th and 95th percentile ' + str(q(sav_bill))),
                              'saving_pct_of_net_bill_discount_only': num(np.median(100 * (g - g0) / d.baseline_bill), 'assumed', '% of the community net bill', 'EKZ 2023 tariff, 8 Rp/kWh'),
                              'saving_pct_of_net_bill_price_gap_only': num(np.median(100 * g0 / d.baseline_bill), 'assumed', '% of the community net bill', 'EKZ 2023 tariff, 8 Rp/kWh'),
                              'share_from_price_spread': num(np.median(spread), 'assumed', '% of the saving', 'EKZ 2023 tariff, 8 Rp/kWh')},
        },
        'stop': stop_block(h26['sav'], h26['disc_only'], tariff26_blk),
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
        'sensitivity_export_price': {**export_price_block(d), 'ekz_2026': export_price_2026_block()},
        'sensitivity_export_price_2026_tariff': tariff26_blk,
        'uncertainty_homes': uncertainty_block(df),
        'battery': battery_block(),
        'prices_2026': prices_2026_block(),
        'phase_b_comparison': {'exchange_pct_of_imports': [3, 4], 'saving_pct_of_net_bill': [0.7, 1.4], 'label': 'modeled, composite of six buildings (Phase B section 7)',
                               'note': 'kept for the record; the gap to the real-home result is decomposed in phase_b_gap (E4, ISS-058); not used in the headline'},
        'phase_b_gap': phase_b_gap_block(),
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
