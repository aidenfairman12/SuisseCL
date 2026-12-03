"""Two-page PDF summary of both SuisseCL studies, for applications (Phase E, task E5).

Every number is read from the site's bundle files (web/public/bundle: leg.json, cooling.json, scenarios.json, heat_peaks.json) and derived
the same way as on the site (web/src/components/story/landing-data.ts); nothing is typed by hand. The chart is drawn from leg.json.
Fonts: Geist if --font-dir points to its TTF files (the site's typeface), otherwise Helvetica.

Writes docs/summary/suissecl_summary.pdf.
Run: cl/bin/python -I swiss/dashboard/summary_pdf.py [--font-dir web/node_modules/geist/dist/fonts/geist-sans]
"""
import argparse
import io
import json
import os
from decimal import ROUND_HALF_UP, Decimal

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from reportlab.lib import colors  # noqa: E402
from reportlab.lib.enums import TA_LEFT  # noqa: E402
from reportlab.lib.pagesizes import A4  # noqa: E402
from reportlab.lib.styles import ParagraphStyle  # noqa: E402
from reportlab.lib.units import mm  # noqa: E402
from reportlab.pdfbase import pdfmetrics  # noqa: E402
from reportlab.pdfbase.ttfonts import TTFont  # noqa: E402
from reportlab.platypus import Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BUNDLE = os.path.join(ROOT, 'web', 'public', 'bundle')
OUT = os.path.join(ROOT, 'docs', 'summary', 'suissecl_summary.pdf')
SITE, REPO = 'suisse-cl.vercel.app', 'github.com/aidenfairman12/SuisseCL'
TEAL, GREY, INK, MUTED, RULE = '#0d9488', '#a1a1aa', '#18181b', '#52525b', '#e4e4e7'
NB = ' '


def load(name):
    with open(os.path.join(BUNDLE, f'{name}.json'), encoding='utf-8') as f:
        return json.load(f)


def f1(v, d=1):
    """Number with d decimals, rounded half up on its decimal text (as the site's Intl formatting does), Swiss thousands separator."""
    q = Decimal(str(v)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return f'{q:,.{d}f}'.replace(',', '’')


def rng(lo, hi, d=0):
    a, b = f1(lo, d), f1(hi, d)
    return a if a == b else f'{a}–{b}'


def numbers():
    """The numbers of both studies, derived from the bundle as on the site."""
    leg, cool, scen, hp = load('leg'), load('cooling'), load('scenarios'), load('heat_peaks')
    h = leg['headline']
    sp = leg['sensitivity_export_price_2026_tariff']             # the headline basis since D-068: EKZ's 2026 tariff
    at40 = sorted([r for r in sp['rows'] if r['discount_pct'] == 40], key=lambda r: r['export_rp_kwh'])
    e26 = [r for r in sp['ekz_2026']['rows'] if r['discount_pct'] == 40]
    u26 = [r for r in leg['uncertainty_homes']['rows_2026'] if r['station'] == 'all']
    stations = sorted({r['station'] for r in leg['uncertainty_homes']['rows_2026'] if r['station'] != 'all'})
    st = sorted([sum(r['saving_pct_of_net_bill'] for r in leg['uncertainty_homes']['rows_2026'] if r['station'] == x) / 2 for x in stations], reverse=True)
    bat = leg['battery']
    b50 = next(r for r in bat['rows_2026'] if r['capacity_kwh'] == 50)
    be = [v for r in bat['rows_2026'] for v in r['breakeven_chf_per_kwh']]
    ref = bat['installed_price_reference_chf_per_kwh']
    gap = leg['phase_b_gap']
    three = next(r for r in gap['rows'] if r['kind'] == 'composite' and r['members'] > 1)
    c = h['control_assumed_pv']
    central = [x for x in cool['cells'] if x['archetype'] == 'central']
    cell = {x['id']: x for x in central}
    heat_now, heat_warm = cell['hist_none']['heating_kwh']['baseline'], cell['gwl3.0_none']['heating_kwh']['baseline']
    warm = [x for x in central if x['scenario'] == 'gwl3.0' and x['adoption'] != 'none']
    one = [x['cooling_kwh']['baseline'] for x in warm if x['adoption'] in ('low', 'medium', 'high')]
    wide = next(x['cooling_kwh']['baseline'] for x in warm if x['adoption'] == 'high_alt')
    share = lambda key: [x['controllers'][key]['share_of_ceiling_pct'] for x in central]
    peak = lambda key: [x['controllers'][key]['highest_hour_kw'] for x in central]
    return {
        'leg': leg, 'at40': at40,
        'saving': h['saving_pct_of_net_bill']['value'], 'disc_only': h['saving_pct_of_net_bill_discount_only']['value'],
        'gap_only': h['saving_pct_of_net_bill_price_gap_only']['value'], 'exchange': h['exchange_pct_of_imports']['value'],
        'e26': tuple(h['saving_pct_of_net_bill_range']), 'h23': h['headline_2023'], 'homes_chf': h['per_home_chf_per_year'],
        'e26_price': (min(r['export_weighted_rp_kwh'][1] for r in e26), max(r['export_weighted_rp_kwh'][1] for r in e26)),
        'a26': [r for r in leg['prices_2026']['rows'] if r['tariff'].startswith('2026 tariff, grid 400ST') and r['export'].startswith('EKZ 2026') and r['discount_pct'] == 40],
        'ref26': next(r for r in leg['prices_2026']['rows'] if r['tariff'] == '2023 tariff' and 'headline' in r['export'] and r['discount_pct'] == 40),
        'boot_width': max(r['saving_interval_90'][1] - r['saving_interval_90'][0] for r in u26), 'stations': st, 'replicates': leg['uncertainty_homes']['replicates'],
        'b50': b50, 'b_none': bat['without_battery'], 'bat': bat, 'years': bat['assumptions']['years'], 'rate': bat['assumptions']['interest_rate'], 'be': (min(be), max(be)), 'home_price': ref['home battery 15 kWh, 2025'], 'grid_price': ref['grid battery 50 MWh, 2025'],
        'composite': gap['path_a'][0]['from'], 'three': three['exchange_pct_of_imports'], 'real_hour': gap['path_a'][1]['to'], 'step15': gap['path_a'][2]['from'] - gap['path_a'][2]['to'],
        'control_pts': c['added_by_community_term_pct_points'], 'control_homes': c['homes'], 'control_pv': c['homes_with_assumed_pv'], 'control_base': c['saving_pct_of_bill_own_bill_planner'],
        'peak_up': c['highest_15min_import_change_pct']['planners_without_peak_term'], 'peak_up_pen': c['highest_15min_import_change_pct']['with_peak_term'],
        'heat_fall': (1 - heat_warm / heat_now) * 100, 'peak_fall': -hp['changes']['gwl3.0_none']['district']['heat_el']['peak_pct'],
        'warm_label': cool['scenario_labels']['gwl3.0'].replace(' typical year', ''), 'cool_one': (min(one), max(one)), 'cool_wide': wide,
        'heat_drop': heat_now - heat_warm, 'ladder': [r['saving_year_pct'] for r in scen['ladder']],
        'mpc': (min(share('mpc')), max(share('mpc'))), 'rule': (min(share('pv_rule')), max(share('pv_rule'))),
        'pk_th': (min(peak('thermostat')), max(peak('thermostat'))), 'pk_mpc': (min(peak('mpc')), max(peak('mpc'))), 'pk_pen': (min(peak('mpc_peak0.1')), max(peak('mpc_peak0.1'))),
    }


def chart(n, family):
    """Saving against export price at the 40 % discount (median and middle 90 %), without the discount, and EKZ's 2026 payment as a strip."""
    sp = n['leg']['sensitivity_export_price_2026_tariff']
    w = sorted([r for r in sp['rows'] if r['discount_pct'] == 40], key=lambda r: r['export_rp_kwh'])
    wo = sorted([r for r in sp['rows'] if r['discount_pct'] == 0], key=lambda r: r['export_rp_kwh'])
    x = [r['export_rp_kwh'] for r in w]
    plt.rcParams.update({'font.family': family, 'font.size': 7.5, 'axes.edgecolor': GREY, 'axes.linewidth': 0.6, 'xtick.color': MUTED, 'ytick.color': MUTED,
                         'xtick.major.size': 0, 'ytick.major.size': 0})
    fig, ax = plt.subplots(figsize=(3.35, 2.05), dpi=300)
    lo, hi = n['e26_price']
    ax.axvspan(lo, hi, color=GREY, alpha=0.25, lw=0)
    ax.text((lo + hi) / 2, 10.15, 'EKZ 2026', ha='center', va='bottom', fontsize=6.8, color=MUTED)
    ax.fill_between(x, [r['saving_pct_of_net_bill'][0] for r in w], [r['saving_pct_of_net_bill'][2] for r in w], color=TEAL, alpha=0.13, lw=0)
    ax.plot([r['export_rp_kwh'] for r in wo], [r['saving_pct_of_net_bill'][1] for r in wo], color=GREY, lw=1.1, ls=(0, (4, 3)))
    ax.plot(x, [r['saving_pct_of_net_bill'][1] for r in w], color=TEAL, lw=1.8, marker='o', ms=3.2, mfc='white', mec=TEAL, mew=1.2)
    for r in w:
        ax.annotate(f1(r['saving_pct_of_net_bill'][1]), (r['export_rp_kwh'], r['saving_pct_of_net_bill'][1]), xytext=(0, 5), textcoords='offset points',
                    ha='center', fontsize=6.8, color=INK)
    ax.text(x[-1] + 0.25, w[-1]['saving_pct_of_net_bill'][1], '40 % grid-fee\ndiscount', ha='left', va='center', fontsize=6.4, color=INK, linespacing=1.1)
    ax.text(x[-1] + 0.25, wo[-1]['saving_pct_of_net_bill'][1], 'no discount', ha='left', va='center', fontsize=6.4, color=MUTED)
    ax.set_xlim(x[0] - 0.15, x[-1] + 2.0)
    ax.set_ylim(0, 10)
    ax.set_xticks(x)
    ax.set_yticks([0, 2, 4, 6, 8, 10])
    ax.set_yticklabels(['0', '2', '4', '6', '8', '10 %'])
    ax.grid(axis='y', color=RULE, lw=0.5)
    ax.set_axisbelow(True)
    for s in ('top', 'right', 'left'):
        ax.spines[s].set_visible(False)
    ax.set_xlabel('export price, Rp/kWh', fontsize=6.8, color=MUTED, labelpad=2, loc='left')
    ax.spines['bottom'].set_bounds(x[0] - 0.15, x[-1] + 0.15)
    fig.tight_layout(pad=0.3)
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=300)
    plt.close(fig)
    buf.seek(0)
    return buf


def battery_chart(n, family):
    """Battery price per kWh of capacity that pays back over the stated years (medians, by size) against reported installed prices."""
    bat = n['bat']
    refs = [(k, v) for k, v in bat['installed_price_reference_chf_per_kwh'].items() if isinstance(v, (int, float))]
    rows = [(f"Shared battery, {f1(r['capacity_kwh'], 0)} kWh", r['breakeven_chf_per_kwh'], TEAL) for r in bat['rows_2026']]
    rows += [(('Home battery, installed' if k.startswith('home') else 'Grid-scale battery, 50 MWh'), [v, v], GREY) for k, v in refs]
    plt.rcParams.update({'font.family': family, 'font.size': 7.2})
    fig, ax = plt.subplots(figsize=(3.6, 1.75), dpi=300)
    ys = list(range(len(rows)))[::-1]
    ax.barh(ys, [r[1][1] for r in rows], color=[r[2] for r in rows], alpha=0.4, height=0.56, lw=0)
    ax.barh(ys, [r[1][0] for r in rows], color=[r[2] for r in rows], height=0.56, lw=0)
    for y, (lab, v, c) in zip(ys, rows):
        ax.text(v[1] + 8, y, rng(v[0], v[1]), va='center', ha='left', fontsize=6.8, color=INK)
    ax.set_yticks(ys)
    ax.set_yticklabels([r[0] for r in rows], fontsize=6.8, color=INK)
    ax.set_xlim(0, max(r[1][1] for r in rows) * 1.12)
    ax.xaxis.set_visible(False)
    for sp in ('top', 'right', 'bottom'):
        ax.spines[sp].set_visible(False)
    ax.spines['left'].set_color(GREY)
    ax.tick_params(axis='y', length=0, pad=3)
    fig.tight_layout(pad=0.3)
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=300)
    plt.close(fig)
    buf.seek(0)
    return buf


def fonts(font_dir):
    names = {'regular': 'Geist-Regular.ttf', 'medium': 'Geist-Medium.ttf', 'semibold': 'Geist-SemiBold.ttf'}
    if font_dir and all(os.path.exists(os.path.join(font_dir, v)) for v in names.values()):
        for k, v in names.items():
            pdfmetrics.registerFont(TTFont(f'Geist-{k}', os.path.join(font_dir, v)))
            font_manager.fontManager.addfont(os.path.join(font_dir, v))
        return {'body': 'Geist-regular', 'medium': 'Geist-medium', 'bold': 'Geist-semibold', 'mpl': 'Geist'}
    return {'body': 'Helvetica', 'medium': 'Helvetica-Bold', 'bold': 'Helvetica-Bold', 'mpl': 'DejaVu Sans'}


def build(font_dir):
    F = fonts(font_dir)
    n = numbers()
    st = {
        'title': ParagraphStyle('title', fontName=F['bold'], fontSize=19, leading=23, textColor=INK, spaceAfter=2),
        'sub': ParagraphStyle('sub', fontName=F['body'], fontSize=11.5, leading=15, textColor=MUTED, spaceAfter=3),
        'meta': ParagraphStyle('meta', fontName=F['body'], fontSize=8, leading=11, textColor=MUTED, spaceAfter=8),
        'h2': ParagraphStyle('h2', fontName=F['bold'], fontSize=11.5, leading=14.5, textColor=INK, spaceBefore=9, spaceAfter=3),
        'lead': ParagraphStyle('lead', fontName=F['medium'], fontSize=11.5, leading=15.5, textColor=INK, spaceAfter=5),
        'body': ParagraphStyle('body', fontName=F['body'], fontSize=9.3, leading=13.2, textColor='#27272a', spaceAfter=4, alignment=TA_LEFT),
        'li': ParagraphStyle('li', fontName=F['body'], fontSize=9.3, leading=13.2, textColor='#27272a', leftIndent=9, bulletIndent=0, spaceAfter=2.5),
        'small': ParagraphStyle('small', fontName=F['body'], fontSize=7.6, leading=10.2, textColor=MUTED, spaceAfter=2),
        'cap': ParagraphStyle('cap', fontName=F['body'], fontSize=7.4, leading=9.8, textColor=MUTED),
    }
    P = lambda t, s='body': Paragraph(t, st[s])
    B = lambda t: Paragraph(t, st['li'], bulletText='•')
    b = lambda t: f'<font name="{F["bold"]}">{t}</font>'
    pct = lambda v, d=1: f'{f1(v, d)}{NB}%'
    sav, lo40, hi40 = n['saving'], n['at40'][0], n['at40'][-1]

    story = [
        P('SuisseCL', 'title'),
        P('What sharing solar is worth to Swiss heat-pump homes', 'sub'),
        P(f'Project summary, December 2026  |  {SITE}  |  {REPO}', 'meta'),
        P('The question', 'h2'),
        P('Since January 2026, neighbours in Switzerland can form a local electricity community (LEG): solar fed into the grid by one home and drawn by another '
          'in the same quarter-hour is billed as shared, with 40 % off the grid-use fee. I asked what that is worth to homes heated by heat pumps, using real household meter data.'),
        P('The answer', 'h2'),
        P(f'About {pct(sav, 0)} of the community’s electricity bill at EKZ’s 2026 prices ({f1(n["e26"][0])} to {pct(n["e26"][1])}, depending on the last quarter’s export price); '
          f'at the 2023 tariff it was about {pct(n["h23"]["saving_pct_of_net_bill"]["value"], 0)}, about the same in francs of a smaller bill. '
          f'Neighbours’ solar covers {pct(n["exchange"])} of what the community draws from the grid.', 'lead'),
    ]
    cap = P(f'Saving in % of the community’s net bill against the price paid for exported solar: median of {f1(n["leg"]["homes"]["communities"], 0)} communities of {n["leg"]["setting"]["homes"]} homes, half with solar, and its middle 90 %. '
            f'Imports at EKZ’s 2026 tariff. Grey strip: EKZ’s 2026 payment, {f1(n["e26_price"][0])} to {f1(n["e26_price"][1])} Rp/kWh averaged over the year’s exports.', 'cap')
    img = Image(chart(n, F['mpl']), width=85 * mm, height=85 * mm * 2.05 / 3.35)
    g26 = [r['gain_chf_per_year'][1] for r in n['a26']]
    b26 = min(r['net_bill_chf_per_year'][1] for r in n['a26'])
    side = [
        P(f'{b(pct(n["disc_only"]))} of the {pct(sav)} comes from the new grid-fee discount; the other {pct(n["gap_only"])} from the gap between the retail price and the export price. '
          f'In francs: {rng(min(g26), max(g26))}{NB}CHF a year for the community, about the same as at the 2023 tariff ({f1(n["ref26"]["gain_chf_per_year"][1], 0)}{NB}CHF), '
          f'of a bill about {f1(100 * (b26 / n["ref26"]["net_bill_chf_per_year"][1] - 1), 0)}{NB}% larger: heat-pump homes draw most in winter, when the 2026 energy price is highest.'),
        P(f'{b("The export price moves it most:")} {pct(lo40["saving_pct_of_net_bill"][1])} at {lo40["export_rp_kwh"]} Rp/kWh, {pct(hi40["saving_pct_of_net_bill"][1])} at {hi40["export_rp_kwh"]} Rp/kWh.'),
        P(f'{b("Most of the solar comes at the wrong time:")} '
          f'{pct(n["leg"]["chart_mismatch"]["bars"][0]["median"], 0)} of what is fed in is used by neighbours within the quarter-hour; the rest arrives mostly at the wrong time of day.'),
    ]
    t = Table([[[img, Spacer(1, 2), cap], side]], colWidths=[89 * mm, None])
    t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (0, 0), 7 * mm), ('RIGHTPADDING', (1, 0), (1, 0), 0)]))
    story += [Spacer(1, 3), t]
    bimg = Image(battery_chart(n, F['mpl']), width=92 * mm, height=92 * mm * 1.75 / 3.6)
    bcap = P(f'Battery price per kWh of capacity at which the yearly saving pays a shared battery back over {n["years"]} years at {f1(n["rate"] * 100, 0)}{NB}% interest, '
             f'without running costs (median of {f1(n["leg"]["homes"]["communities"], 0)} communities at EKZ’s 2026 prices; pale: the range over the two cases for the last quarter’s export price), '
             'against prices for 2025 reported by Swissolar (grey, CHF/kWh).', 'cap')
    battery_table = Table([[bimg, bcap]], colWidths=[96 * mm, None])
    battery_table.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 0)]))
    story += [
        P('How I did it', 'h2'),
        B(f'{b("Data:")} 15-minute smart-meter readings of {f1(n["leg"]["homes"]["total"], 0)} heat-pump homes in canton Zurich for 2023 ({f1(n["leg"]["homes"]["with_pv"], 0)} with solar), '
          'from the open HEAPO dataset of ETH Zurich.'),
        B(f'{b("Communities:")} {f1(n["leg"]["homes"]["communities"], 0)} constructed communities of 30 homes, half with solar, drawn from homes near the same weather station.'),
        B(f'{b("Solar exports:")} the homes report them only as daily totals, so I spread each day over the quarter-hours with a solar model and checked the method on installations with measured 15-minute exports.'),
        B(f'{b("Rules and prices:")} the sharing rule of the electricity ordinance (smaller of community feed-in and draw in each quarter-hour), EKZ’s household tariffs of 2023 and 2026, '
          'and EKZ’s 2026 feed-in payment built from the federal quarterly reference market prices.'),
        P('How far to trust it', 'h2'),
        B(f'Resampling the homes {f1(n["replicates"], 0)} times keeps the median saving within a band {f1(n["boot_width"])} points wide in nine runs out of ten; '
          f'the two weather-station areas give {pct(n["stations"][0])} and {pct(n["stations"][1])}.'),
        B('The communities are constructed, not real streets; the exports are modeled; the metered year 2023 is priced as if it happened in 2026; the price neighbours pay each other and the last quarter’s export price are assumed. Nobody changes their habits.'),
        PageBreak(),
        P('What else I tested', 'h2'),
        B(f'{b("A shared battery")} that charges only from the community’s own surplus: {f1(n["b50"]["capacity_kwh"], 0)}{NB}kWh raises the covered share of the draw from '
          f'{pct(n["b_none"]["covered_pct_of_draw"][1])} to {pct(n["b50"]["covered_pct_of_draw"][1])} and, at 2026 prices, the saving to {f1(n["b50"]["saving_pct_of_net_bill"][0])} to {pct(n["b50"]["saving_pct_of_net_bill"][1])}, '
          f'about {rng(*n["b50"]["value_chf_per_year"])}{NB}CHF a year for the community. It pays back over {n["years"]} years only at {rng(*n["be"])}{NB}CHF per kWh of capacity; '
          f'Swissolar reports {f1(n["home_price"], 0)}{NB}CHF/kWh for installed home batteries and {f1(n["grid_price"], 0)}{NB}CHF/kWh for a 50{NB}MWh grid battery.'),
        Spacer(1, 2),
        battery_table,
        Spacer(1, 4),
        B(f'{b("Smart heat-pump control")} (tested at the 2023 tariff): steering the heat pumps toward the neighbours’ solar adds only {f1(n["control_pts"])} points to the {pct(n["control_base"])} '
          f'that following the tariff already saves, and every price-following planner raises the community’s highest 15-minute import, by {n["peak_up"]}{NB}% '
          f'or by {n["peak_up_pen"]}{NB}% with a peak penalty. (Tested on {n["control_homes"]} homes with separate heat-pump meters, with solar assumed on {n["control_pv"]}.)'),
        B(f'{b("Why an earlier six-building model shared much less")} ({pct(n["composite"])} of its imports): it had solar on every building, so all exported at the same hours. '
          f'With solar on three of the six it would share {pct(n["three"][1])}, and real homes share more again ({pct(n["real_hour"])} counted per hour). '
          f'Counting per quarter-hour instead of per hour costs only {f1(n["step15"])} points.'),
        P('The earlier study: a district of six buildings', 'h2'),
        P('Before the real-home study I built a district of three houses and three apartment buildings on the CityLearn simulation framework, each modeled from real heat-pump '
          'meter data, and asked what such a district needs from the grid, today and in a warmer climate, and what smart operation can save.'),
        B(f'{b("Warmer climate:")} at {n["warm_label"]}, heating electricity falls {pct(n["heat_fall"])} ({f1(n["heat_drop"], 0)}{NB}kWh a year), far more than cooling adds '
          f'({rng(*n["cool_one"])}{NB}kWh with one apartment building cooled, {f1(n["cool_wide"], 0)}{NB}kWh with five buildings cooled). '
          f'The highest hour falls only {pct(n["peak_fall"])}, so heat pumps and connections still have to be sized for the cold days.'),
        B(f'{b("Flexibility:")} an ideal controller saves {pct(n["ladder"][0])} of the bill with today’s heat-pump tanks alone, {pct(n["ladder"][1])} with solar, '
          f'{pct(n["ladder"][2])} with solar and a battery, and {pct(n["ladder"][3])} once the building’s thermal mass is used.'),
        B(f'{b("Controllers:")} a planner with forecasts (model predictive control) reaches {rng(*n["mpc"])}{NB}% of the ideal saving, a simple solar rule {rng(*n["rule"])}{NB}%, '
          f'and learning controllers did not beat their reference. Aiming only at the bill, the planner raises the district’s highest hour from {rng(*n["pk_th"])}{NB}kW to '
          f'{rng(*n["pk_mpc"])}{NB}kW; a small peak penalty brings it back to {rng(*n["pk_pen"])}{NB}kW.'),
        P('How it is built', 'h2'),
        P('Python (NumPy, pandas, SciPy with the HiGHS solver for the exact optima), CityLearn for the district simulation, and a Next.js site where every number is generated '
          'from the result files and traced in an audit to its sources. The work ran under a decision log and registers for assumptions, open issues, experiments and data '
          'sources, with my approval at each phase gate. I built it mainly with Claude Code agents, reviewing each step.'),
        Spacer(1, 6),
        P('Data: HEAPO (ETH Zurich, CC BY 4.0); MeteoSwiss (CC BY 4.0); EKZ tariff sheets; BFE reference market prices (open use, source required); Swissolar Batteriemonitor 2026. '
          'The project changed the data: it cleaned, resampled and aggregated the series and combined them with its own models.', 'small'),
    ]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=15 * mm, bottomMargin=14 * mm,
                            title='SuisseCL: what sharing solar is worth to Swiss heat-pump homes', author='SuisseCL project', subject='Two-page project summary')
    doc.build(story)
    return OUT


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--font-dir', default=os.path.join(ROOT, 'web', 'node_modules', 'geist', 'dist', 'fonts', 'geist-sans'))
    a = ap.parse_args()
    print(build(a.font_dir))


if __name__ == '__main__':
    main()
