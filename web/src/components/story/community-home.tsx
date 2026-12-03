"use client";
// The home page: the energy-community study with real homes (Phase D). Every number comes from bundle/leg.json, written by
// swiss/pipeline/export_leg_portfolio.py; nothing is typed by hand. Registry IDs stay off this page (lint: story prose).
import Link from "next/link";
import { useMemo, useState, type ReactNode } from "react";
import type { EChartsOption } from "echarts";
import { Chart } from "@/components/charts/echarts";
import { Fold, Table, fmt } from "@/components/phase-b/shared";
import { useBundle, useBundleFile } from "@/lib/bundle";
import { PALETTE } from "@/lib/palette";
import type { LegData } from "@/lib/types";
import { cn } from "@/lib/utils";

type PriceRow = LegData["sensitivity_export_price"]["rows"][number];
type Kind = "measured" | "modeled" | "assumed";
const CLASS: Record<Kind, string> = { measured: "measured", modeled: "modeled", assumed: "assumption" };

/** Short name of a priced case, read from the case text in the data. */
const caseName = (c: string) => (c.startsWith("reference") ? "reference" : c.includes("HKN") ? "EKZ minimum + full origin bonus" : c.startsWith("EKZ 2026 minimum") ? "EKZ 2026 minimum" : "");
/** Plain names for the bars of the mismatch chart, keyed by the names in the data. */
const LOSS: Record<string, string> = {
  "exchanged at 15 min": "used by neighbours within the same 15 minutes",
  "lost within the day": "at the wrong time of day",
  "lost between days of a month": "on the wrong day",
  "lost between seasons": "in the wrong season",
};

function Tag({ kind, children }: { kind: Kind; children: ReactNode }) {
  const { colours } = useBundle();
  return (
    <span className="inline-flex items-center gap-1.5 rounded-full border border-zinc-200 bg-white px-2.5 py-0.5 text-xs text-zinc-700">
      <span aria-hidden className="size-1.5 shrink-0 rounded-full" style={{ background: colours[CLASS[kind]] ?? PALETTE.muted }} />
      {children}
    </span>
  );
}

const Tags = ({ children }: { children: ReactNode }) => <p className="flex flex-wrap gap-1.5">{children}</p>;
const H2 = ({ children }: { children: ReactNode }) => <h2 className="max-w-3xl text-2xl font-semibold leading-snug tracking-tight">{children}</h2>;
const P = ({ children, className }: { children: ReactNode; className?: string }) => <p className={cn("max-w-2xl text-[17px] leading-relaxed text-zinc-700", className)}>{children}</p>;
const Small = ({ children }: { children: ReactNode }) => <p className="max-w-2xl text-sm leading-relaxed text-zinc-500">{children}</p>;
const Placeholder = ({ h = "h-40" }: { h?: string }) => <div className={cn("max-w-3xl rounded-xl bg-zinc-100", h)} aria-hidden />;

/** One horizontal bar per row, scaled to `max`; `strong` marks the row the text refers to. */
function Bars({ rows, max, unit, colour, soft }: { rows: { label: ReactNode; value: number; strong?: boolean }[]; max: number; unit: string; colour: string; soft: string }) {
  return (
    <ul className="space-y-2.5">
      {rows.map((r, i) => (
        <li key={i} className="grid grid-cols-[1fr_auto] items-center gap-x-3 gap-y-1 sm:grid-cols-[15rem_1fr_3.5rem]">
          <span className={cn("text-sm leading-tight text-zinc-700", r.strong && "font-semibold text-zinc-900")}>{r.label}</span>
          <span className="order-3 col-span-2 h-3 overflow-hidden rounded-sm bg-zinc-100 sm:order-none sm:col-span-1" aria-hidden>
            <span className="block h-full rounded-sm" style={{ width: `${Math.max(1, (100 * r.value) / max)}%`, background: r.strong ? colour : soft }} />
          </span>
          <span className={cn("text-right text-sm tabular-nums text-zinc-700", r.strong && "font-semibold text-zinc-900")}>{fmt(r.value, 1)} {unit}</span>
        </li>
      ))}
    </ul>
  );
}

function Hero({ d }: { d: LegData | null }) {
  const at40 = d ? d.sensitivity_export_price.rows.filter((r) => r.discount_pct === 40).sort((a, b) => a.export_rp_kwh - b.export_rp_kwh) : [];
  const [lo, hi] = [at40[0], at40[at40.length - 1]];
  return (
    <section className="space-y-6 pt-4">
      <h1 className="max-w-3xl text-[2rem] font-semibold leading-[1.15] tracking-tight sm:text-[2.6rem]">What is sharing solar with neighbours worth to heat-pump homes?</h1>
      {!d || !lo ? <Placeholder h="h-24" /> : (
        <>
          <p className="max-w-3xl text-xl leading-snug text-zinc-900 sm:text-2xl">
            About {fmt(d.headline.saving_pct_of_net_bill.value, 0)} % of the electricity bill. How much depends on the price paid for exported solar: {fmt(lo.saving_pct_of_net_bill[1], 1)} % at {lo.export_rp_kwh} Rp/kWh, {fmt(hi.saving_pct_of_net_bill[1], 1)} % at {hi.export_rp_kwh} Rp/kWh.
          </p>
          <P>
            I simulated {fmt(d.homes.communities, 0)} local electricity communities of {d.setting.homes} homes each, drawn from {fmt(d.homes.total, 0)} real heat-pump homes in canton Zurich ({fmt(d.homes.with_pv, 0)} of them with solar), in {d.chart_day_profile.step_minutes}-minute steps over 2023, under the sharing rules in force since January 2026.
          </P>
          <div className="space-y-1.5">
            <p className="text-sm text-zinc-500">Each number is labelled by how it is known:</p>
            <Tags>
              <Tag kind="measured">measured: what the homes drew from the grid</Tag>
              <Tag kind="modeled">modeled: the solar they fed in, per quarter-hour</Tag>
              <Tag kind="assumed">assumed: prices and the grid-fee discount</Tag>
            </Tags>
          </div>
        </>
      )}
    </section>
  );
}

function PriceFigure({ d }: { d: LegData | null }) {
  if (!d) return <Placeholder h="h-56" />;
  const at40 = d.sensitivity_export_price.rows.filter((r) => r.discount_pct === 40).sort((a, b) => a.export_rp_kwh - b.export_rp_kwh);
  const ref = at40.find((r) => r.case.startsWith("reference"));
  if (!ref) return null;
  const h = d.headline;
  const max = Math.max(...at40.map((r) => r.saving_pct_of_net_bill[1]));
  const label = (r: PriceRow) => (
    <>{r.export_rp_kwh} Rp/kWh{caseName(r.case) && <span className={cn("font-normal text-zinc-500", r === ref && "text-zinc-600")}> · {caseName(r.case)}</span>}</>
  );
  return (
    <figure className="max-w-3xl space-y-4 rounded-2xl border border-zinc-200 bg-white p-4 sm:p-6">
      <figcaption className="space-y-1">
        <div className="font-semibold text-zinc-900">Saving on the community&apos;s electricity bill, by the price paid for exported solar</div>
        <div className="text-sm text-zinc-500">Median of {fmt(d.homes.communities, 0)} communities of {d.setting.homes} homes, half with solar, with the {ref.discount_pct} % grid-fee discount.</div>
      </figcaption>
      <Bars rows={at40.map((r) => ({ label: label(r), value: r.saving_pct_of_net_bill[1], strong: r === ref }))} max={max} unit="%" colour={PALETTE.battery} soft={PALETTE.batterySoft} />
      <div className="space-y-2 border-t border-zinc-100 pt-3 text-sm leading-relaxed text-zinc-600">
        <p>
          At the reference price, {fmt(h.saving_pct_of_net_bill_discount_only.value, 1)} of the {fmt(h.saving_pct_of_net_bill.value, 1)} points come from the new grid-fee discount and {fmt(h.saving_pct_of_net_bill_price_gap_only.value, 1)} from the gap between the retail price and the export price.
          In money, that is about {fmt(ref.buyer_chf_per_year[1], 0)} CHF a year for a home without solar and {fmt(ref.pv_home_chf_per_year[1], 0)} CHF for a home with solar; the split depends on the price neighbours pay each other.
        </p>
        <Tags><Tag kind="assumed">assumed prices</Tag><Tag kind="modeled">modeled exports</Tag><Tag kind="measured">measured imports</Tag></Tags>
      </div>
    </figure>
  );
}

function DayChart({ d }: { d: LegData }) {
  const [season, setSeason] = useState<"summer" | "winter">("summer");
  const c = d.chart_day_profile;
  const option = useMemo<EChartsOption>(() => {
    // The profiles are stored on UTC days; summer (June to August) is all UTC+2 and winter (December to February) all UTC+1 in Switzerland.
    const shift = (season === "summer" ? 2 : 1) * (60 / c.step_minutes);
    const local = (v: number[]) => [...v.slice(-shift), ...v.slice(0, -shift)];
    const s = c.seasons[season];
    const hours = Array.from({ length: s.draw.length }, (_, i) => `${String(Math.floor((i * c.step_minutes) / 60)).padStart(2, "0")}:${String((i * c.step_minutes) % 60).padStart(2, "0")}`);
    const col: Record<string, string> = { draw: PALETTE.grid, feed: PALETTE.solar, x: PALETTE.battery };
    return {
      animation: false, grid: { left: 44, right: 12, top: 44, bottom: 32 },
      legend: { top: 0, left: 0, itemGap: 14, textStyle: { fontSize: 12 } },
      tooltip: { trigger: "axis", valueFormatter: (v) => `${fmt(+(v as number), 1)} kW` },
      xAxis: { type: "category", data: hours, axisLabel: { fontSize: 11, interval: 4 * (60 / c.step_minutes) - 1 } },
      yAxis: { type: "value", name: "kW", nameTextStyle: { fontSize: 11 }, axisLabel: { fontSize: 11 } },
      series: (["draw", "feed", "x"] as const).map((k) => ({
        type: "line", name: c.series_labels[k][0], showSymbol: false, itemStyle: { color: col[k] },
        lineStyle: { width: k === "x" ? 2.4 : 1.6 }, areaStyle: k === "x" ? { opacity: 0.25 } : undefined, data: local(s[k]),
      })),
    } as EChartsOption;
  }, [c, season]);
  return (
    <figure className="max-w-3xl space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <figcaption className="font-semibold text-zinc-900">A typical day in one community</figcaption>
        <div className="flex gap-1" role="group" aria-label="Season">
          {(["summer", "winter"] as const).map((s) => (
            <button key={s} type="button" aria-pressed={season === s} onClick={() => setSeason(s)}
              className={cn("rounded-md border px-2.5 py-1 text-xs capitalize transition-colors hover:bg-zinc-50", season === s && "border-zinc-900 bg-zinc-900 text-white hover:bg-zinc-800")}>{s}</button>
          ))}
        </div>
      </div>
      <Chart option={option} height={300} />
      <Small>Average over {fmt(c.n_draws, 0)} communities and every day of the {season === "summer" ? "summer (June to August)" : "winter (December to February)"}, in Swiss local time. The shaded area is the solar neighbours use.</Small>
      <Tags><Tag kind="measured">{c.series_labels.draw[0].toLowerCase()}</Tag><Tag kind="modeled">{c.series_labels.feed[0].toLowerCase()}</Tag><Tag kind="modeled">{c.series_labels.x[0].toLowerCase()}</Tag></Tags>
    </figure>
  );
}

function WhereItGoes({ d }: { d: LegData | null }) {
  if (!d) return <Placeholder />;
  const bars = d.chart_mismatch.bars;
  const used = bars.find((b) => b.name === "exchanged at 15 min");
  const allPv = bars.find((b) => b.name === "exchanged at 15 min, all homes with PV");
  const split = bars.filter((b) => LOSS[b.name]);
  return (
    <section className="space-y-6">
      <H2>Most of the shared solar arrives when neighbours don&apos;t need it</H2>
      {used && <P>Of the solar the homes feed into the grid, neighbours use {fmt(used.median, 0)} % within the same 15 minutes, the interval the rules count in. The rest is fed in when they don&apos;t need it:</P>}
      <figure className="max-w-3xl space-y-3">
        <Bars rows={split.map((b) => ({ label: LOSS[b.name], value: b.median, strong: b === used }))} max={100} unit="%" colour={PALETTE.battery} soft={PALETTE.faint} />
        <figcaption className="space-y-2">
          <Small>Share of the solar fed into the grid; medians of {fmt(d.homes.communities, 0)} communities of {d.setting.homes} homes, half with solar.{allPv && <> If every home had solar, neighbours would use only {fmt(allPv.median, 0)} % in time: everyone has surplus at the same moments.</>}</Small>
          <Tags><Tag kind="modeled">modeled</Tag></Tags>
        </figcaption>
      </figure>
      <DayChart d={d} />
    </section>
  );
}

function Control({ d }: { d: LegData | null }) {
  if (!d) return <Placeholder h="h-32" />;
  const c = d.headline.control_assumed_pv;
  return (
    <section className="space-y-4">
      <H2>Smart control adds little to the sharing, and it can raise the peak</H2>
      <P>
        In a separate test, a planner steered the heat pumps. Aiming them at the neighbours&apos; solar added only {fmt(c.added_by_community_term_pct_points, 1)} points to the saving, on top of the {fmt(c.saving_pct_of_bill_own_bill_planner, 1)} % that following the tariff already saves.
        It also has a cost: every planner that follows prices raised the community&apos;s highest 15-minute import, by {c.highest_15min_import_change_pct.planners_without_peak_term} %, or by {c.highest_15min_import_change_pct.with_peak_term} % with a peak penalty.
      </P>
      <Small>The test: {c.homes} homes that have a separate heat-pump meter, with solar assumed on {c.homes_with_assumed_pv} of them, over {c.test_weeks} test weeks.</Small>
      <Tags><Tag kind="assumed">assumed solar</Tag><Tag kind="modeled">modeled heat-pump electricity</Tag></Tags>
    </section>
  );
}

function Trust({ d }: { d: LegData | null }) {
  if (!d) return <Placeholder />;
  const pools = Object.values(d.homes.by_station).map((s) => s.pv).sort((a, b) => a - b);
  const items: [string, ReactNode][] = [
    ["The communities are constructed.", <>Members are drawn from homes near the same weather station, not from one municipality as the rules require.</>],
    ["Exports are modeled.", <>The homes report their solar exports only as daily totals. I spread each day&apos;s total over the quarter-hours with a solar model and checked the method on installations with measured 15-minute exports: the community&apos;s yearly exchange came out within a few percent.</>],
    ["Prices are assumptions.", <>The tariff, the export price and the price neighbours pay each other are assumed. The chart at the top shows how far the export price alone moves the result.</>],
    ["The solar side is small.", <>All shared solar comes from {fmt(d.homes.with_pv, 0)} homes. Each community draws its {fmt(d.setting.homes * d.setting.pv_share, 0)} solar homes from the same {pools.join(" or ")}, so the {fmt(d.homes.communities, 0)} communities overlap a lot, and their spread says little about how a different set of homes would do.</>],
    ["Nobody changes their habits.", <>The {fmt(d.headline.saving_pct_of_net_bill.value, 0)} % assumes everyone uses electricity exactly as their meter recorded. Smart control is the separate test above.</>],
  ];
  return (
    <section className="space-y-5">
      <H2>How far to trust it</H2>
      <P>Read the results as a careful experiment on real homes, not as a forecast for any particular community.</P>
      <dl className="max-w-3xl divide-y divide-zinc-200 border-y border-zinc-200">
        {items.map(([t, body]) => (
          <div key={t} className="grid gap-1 py-4 sm:grid-cols-[14rem_1fr] sm:gap-6">
            <dt className="font-semibold text-zinc-900">{t}</dt>
            <dd className="leading-relaxed text-zinc-700">{body}</dd>
          </div>
        ))}
      </dl>
      <Small>Every assumption and open issue is listed in the <Link href="/audit/" className="text-blue-700 hover:underline">audit</Link>.</Small>
    </section>
  );
}

function Built() {
  const { meta } = useBundle();
  return (
    <section className="space-y-4">
      <H2>How I built it</H2>
      <P>
        The model runs on 15-minute smart-meter data from HEAPO, an open dataset of Swiss heat-pump homes from ETH Zurich, and on the sharing rules of the electricity ordinance in force since 2026.
        Every number on this site is generated from the project&apos;s result files, and the audit traces each one back to its source. I built it mainly with Claude Code agents, under a decision log with registers for assumptions and open issues.
      </P>
      <p className="flex flex-wrap gap-x-5 gap-y-1 text-[15px]">
        <Link href="/methods/" className="font-medium text-blue-700 hover:underline">Data and methods</Link>
        <Link href="/audit/" className="font-medium text-blue-700 hover:underline">Audit</Link>
        {meta?.repo_url && <a href={meta.repo_url} target="_blank" rel="noreferrer" className="font-medium text-blue-700 hover:underline">Code on GitHub</a>}
      </p>
    </section>
  );
}

function Earlier() {
  return (
    <section className="space-y-4 rounded-2xl bg-zinc-50 p-5 sm:p-7">
      <H2>Before this: a district of six buildings</H2>
      <P>
        The project started with a constructed district on the CityLearn simulation framework: three houses and three apartment blocks, each modeled from real heat-pump meter data. It asked what such a district needs from the grid, today and in a warmer climate, and what smart operation can save. In short:
      </P>
      <ul className="max-w-2xl list-disc space-y-1.5 pl-5 text-[17px] leading-relaxed text-zinc-700">
        <li>a warmer climate cuts heating electricity far more than cooling adds;</li>
        <li>flexibility is worth almost nothing today, and much more once solar, a battery and the building&apos;s own thermal mass can shift load;</li>
        <li>a planner reaches about three quarters of the ideal saving, and needs a peak penalty to keep the district&apos;s grid peak in check.</li>
      </ul>
      <Link href="/district/" className="inline-block font-medium text-blue-700 hover:underline">Read the earlier study</Link>
    </section>
  );
}

function Details({ d }: { d: LegData | null }) {
  if (!d) return null;
  const rows = [...d.sensitivity_export_price.rows].sort((a, b) => a.export_rp_kwh - b.export_rp_kwh || b.discount_pct - a.discount_pct);
  const pct = (q: number[]) => `${fmt(q[1], 1)} (${fmt(q[0], 1)} to ${fmt(q[2], 1)})`;
  const h = d.headline, pb = d.phase_b_comparison;
  return (
    <Fold title="All the numbers behind this page">
      <div className="space-y-5">
        <div className="space-y-2">
          <p className="text-sm font-medium">Saving by export price and grid-fee discount</p>
          <Table minWidth={620} head={["Export price", "Grid-fee discount", "Saving, % of the bill", "Home with solar, CHF a year", "Home without, CHF a year"]}
            rows={rows.map((r) => [
              <span key="p">{r.export_rp_kwh} Rp/kWh{caseName(r.case) && <span className="block text-xs text-muted-foreground">{caseName(r.case)}</span>}</span>,
              `${r.discount_pct} %`, pct(r.saving_pct_of_net_bill), fmt(r.pv_home_chf_per_year[1], 0), fmt(r.buyer_chf_per_year[1], 0),
            ])} />
          <Small>Medians, with the 5th to 95th percentile of the communities in brackets. The price neighbours pay each other sits halfway between the export price and 10 Rp/kWh.</Small>
        </div>
        <Small>
          Neighbours&apos; solar covers {fmt(h.exchange_pct_of_imports.value, 1)} % of what the community draws from the grid ({fmt(h.reconstruction_range_pct_of_imports[1], 1)} % with the second way of rebuilding exports).
          With solar on every home it covers {fmt(h.exchange_pct_of_imports_all_pv.value, 1)} % and saves {fmt(h.saving_pct_of_net_bill_all_pv.value, 1)} % of the bill.
        </Small>
        <Small>
          The earlier six-building district exchanged {pb.exchange_pct_of_imports.join(" to ")} % of its imports and saved {pb.saving_pct_of_net_bill.map((v) => fmt(v, 1)).join(" to ")} % of its bill. The real homes exchange and save more, but no run has separated why:
          the district had solar on every building at once, a smoother synthetic load and no homes without solar.
        </Small>
        <Small>This page reads <a href="/bundle/leg.json" className="text-blue-700 hover:underline">leg.json</a>, which the project&apos;s export script writes from its result files.</Small>
      </div>
    </Fold>
  );
}

export function CommunityHome() {
  const { data: d, error } = useBundleFile<LegData>("leg");
  return (
    <article className="space-y-16 pb-8">
      <div className="space-y-8">
        <Hero d={d} />
        {error ? <p className="text-sm text-destructive">Could not load the results: {error}</p> : <PriceFigure d={d} />}
      </div>
      <WhereItGoes d={d} />
      <Control d={d} />
      <Trust d={d} />
      <Built />
      <Earlier />
      <Details d={d} />
    </article>
  );
}
