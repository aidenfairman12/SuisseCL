"use client";
// The home page: the energy-community study with real homes (Phase D). Every number comes from bundle/leg.json, written by
// swiss/pipeline/export_leg_portfolio.py; nothing is typed by hand. Registry IDs stay off this page (lint: story prose).
import Link from "next/link";
import type { ReactNode } from "react";
import { DayGraphic, PriceChart, SharingRing } from "./community-graphics";
import { Fold, Table, fmt } from "@/components/phase-b/shared";
import { useBundle, useBundleFile } from "@/lib/bundle";
import { PALETTE } from "@/lib/palette";
import type { LegData } from "@/lib/types";
import { Bars, DefList, H2, P, Placeholder, Small, Tag, Tags } from "./page-bits";

/** Short name of a priced case, read from the case text in the data. */
const caseName = (c: string) => (c.startsWith("reference") ? "reference" : c.includes("HKN") ? "EKZ minimum + full origin bonus" : c.startsWith("EKZ 2026 minimum") ? "EKZ 2026 minimum" : "");
/** Plain names for the bars of the mismatch chart, keyed by the names in the data. */
const LOSS: Record<string, string> = {
  "exchanged at 15 min": "used by neighbours within the same 15 minutes",
  "lost within the day": "at the wrong time of day",
  "lost between days of a month": "on the wrong day",
  "lost between seasons": "in the wrong season",
};

/** Median saving at the reference discount under EKZ's 2026 payment: [lowest, highest] across the stated cases for the last quarter. */
function ekz2026Range(d: LegData): [number, number] | null {
  const top = Math.max(...d.sensitivity_export_price.rows.map((r) => r.discount_pct));
  const s = (d.sensitivity_export_price.ekz_2026?.rows ?? []).filter((r) => r.discount_pct === top).map((r) => r.saving_pct_of_net_bill[1]);
  return s.length ? [Math.min(...s), Math.max(...s)] : null;
}

function Hero({ d }: { d: LegData | null }) {
  const at40 = d ? d.sensitivity_export_price.rows.filter((r) => r.discount_pct === 40).sort((a, b) => a.export_rp_kwh - b.export_rp_kwh) : [];
  const [lo, hi] = [at40[0], at40[at40.length - 1]];
  const r26 = d ? ekz2026Range(d) : null;
  return (
    <section className="space-y-6 pt-4">
      <h1 className="max-w-3xl text-[2rem] font-semibold leading-[1.15] tracking-tight sm:text-[2.6rem]">What is sharing solar with neighbours worth to heat-pump homes?</h1>
      {!d || !lo ? <Placeholder h="h-24" /> : (
        <>
          <p className="max-w-3xl text-xl leading-snug text-zinc-900 sm:text-2xl">
            About {fmt(d.headline.saving_pct_of_net_bill.value, 0)} % of the electricity bill{r26 && <>, or {fmt(r26[0], 1)} to {fmt(r26[1], 1)} % with EKZ&apos;s 2026 payment for exported solar</>}.
            {" "}Across export prices from {lo.export_rp_kwh} to {hi.export_rp_kwh} Rp/kWh, it runs from {fmt(lo.saving_pct_of_net_bill[1], 1)} % down to {fmt(hi.saving_pct_of_net_bill[1], 1)} %.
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

/** A point of the "how it works" list, marked with the colour of the flow it describes. */
function Point({ colour, children }: { colour: string; children: ReactNode }) {
  return (
    <li className="grid grid-cols-[0.875rem_1fr] gap-3">
      <span aria-hidden className="mt-[0.55rem] h-[3px] w-3.5 rounded-full" style={{ background: colour }} />
      <span className="text-[15px] leading-relaxed text-zinc-700">{children}</span>
    </li>
  );
}

/** What a local electricity community is: the ring picture beside three short points, in the colours of its flows. */
function HowItWorks({ d }: { d: LegData }) {
  const shared = d.chart_mismatch.bars.find((b) => b.name === "exchanged at 15 min")?.median;
  const ref = d.sensitivity_export_price.rows.find((r) => r.case.startsWith("reference") && r.discount_pct > 0);
  return (
    <section className="grid items-center gap-6 rounded-2xl border border-zinc-200 bg-white p-4 sm:p-6 lg:grid-cols-[minmax(0,1.1fr)_minmax(0,1fr)] lg:gap-10">
      <SharingRing d={d} />
      <div className="space-y-4">
        <h2 className="text-lg font-semibold leading-snug text-zinc-900">How the sharing works</h2>
        <p className="text-[15px] leading-relaxed text-zinc-600">
          No cable runs between the houses. Every home stays on the public grid; a local electricity community only changes how each quarter-hour is counted and billed.
        </p>
        <ul className="space-y-3">
          <Point colour={PALETTE.solar}>Homes with solar feed what they don&apos;t use into the grid.</Point>
          <Point colour={PALETTE.battery}>
            Whatever neighbours draw in the same quarter-hour counts as shared: over a year, {shared != null ? `${fmt(shared, 0)} %` : "a part"} of the solar fed in. They buy it from each other{ref ? `, with ${ref.discount_pct} % off the grid-use fee` : ""}.
          </Point>
          <Point colour={PALETTE.grid}>
            The rest goes through the utility as before: leftover solar is sold at the export price, and the remaining demand is bought at the normal tariff. Neighbours&apos; solar covers {fmt(d.headline.exchange_pct_of_imports.value, 1)} % of what the community draws.
          </Point>
        </ul>
        <p className="text-sm leading-relaxed text-zinc-500">
          One community of {d.setting.homes} homes, {fmt(d.setting.homes * d.setting.pv_share, 0)} with solar. The ring at its centre splits the solar fed in over a year: shared in teal, sold in yellow; medians of {fmt(d.homes.communities, 0)} communities.
        </p>
        <Tags><Tag kind="modeled">modeled exports and sharing</Tag><Tag kind="assumed">assumed prices</Tag></Tags>
      </div>
    </section>
  );
}

function PriceFigure({ d }: { d: LegData | null }) {
  if (!d) return <Placeholder h="h-56" />;
  const at40 = d.sensitivity_export_price.rows.filter((r) => r.discount_pct === 40).sort((a, b) => a.export_rp_kwh - b.export_rp_kwh);
  const ref = at40.find((r) => r.case.startsWith("reference"));
  const ekzMin = at40.find((r) => r.case.startsWith("EKZ 2026 minimum")), ekzBonus = at40.find((r) => r.case.includes("HKN"));
  if (!ref) return null;
  const h = d.headline;
  const e26 = d.sensitivity_export_price.ekz_2026, r26 = ekz2026Range(d);
  const w26 = (e26?.rows ?? []).filter((r) => r.discount_pct === 40).map((r) => r.export_weighted_rp_kwh[1]);
  return (
    <figure className="space-y-4 rounded-2xl border border-zinc-200 bg-white p-4 sm:p-6">
      <figcaption className="max-w-3xl text-lg font-semibold leading-snug text-zinc-900">What moves the saving: the price paid for exported solar</figcaption>
      <div className="grid gap-6 lg:grid-cols-[minmax(0,2fr)_minmax(0,1fr)] lg:gap-10">
        <PriceChart d={d} />
        <div className="space-y-3 text-[15px] leading-relaxed text-zinc-600 lg:pt-8">
          <p>
            Each line is the median of {fmt(d.homes.communities, 0)} communities of {d.setting.homes} homes, half with solar.
            {ekzMin && ekzBonus && <> The dashed lines mark EKZ&apos;s minimum for small installations ({ekzMin.export_rp_kwh} Rp/kWh) and that minimum plus the full origin bonus ({ekzBonus.export_rp_kwh} Rp/kWh).</>}
          </p>
          {e26 && r26 && w26.length > 0 && (
            <p>
              The grey strip is what EKZ pays in 2026: the market price of each quarter, but at least the minimum. Over the year&apos;s exports that averages {fmt(Math.min(...w26), 1)} to {fmt(Math.max(...w26), 1)} Rp/kWh,
              depending on the last quarter&apos;s price, which is published in {monthYear(e26.q4_published)}. The saving there is {fmt(r26[0], 1)} to {fmt(r26[1], 1)} %.
            </p>
          )}
          <p>
            At the reference price of {ref.export_rp_kwh} Rp/kWh, {fmt(h.saving_pct_of_net_bill_discount_only.value, 1)} of the {fmt(h.saving_pct_of_net_bill.value, 1)} points come from the new grid-fee discount and {fmt(h.saving_pct_of_net_bill_price_gap_only.value, 1)} from the gap between the retail price and the export price.
            {" "}In money, that is about {fmt(ref.buyer_chf_per_year[1], 0)} CHF a year for a home without solar and {fmt(ref.pv_home_chf_per_year[1], 0)} CHF for a home with solar; the split depends on the price neighbours pay each other.
          </p>
          <Tags><Tag kind="assumed">assumed prices</Tag><Tag kind="modeled">modeled exports</Tag><Tag kind="measured">measured imports</Tag></Tags>
        </div>
      </div>
    </figure>
  );
}

/** "January 2027" from an ISO date. */
const monthYear = (iso: string) => new Date(`${iso}T12:00:00Z`).toLocaleDateString("en-GB", { month: "long", year: "numeric", timeZone: "UTC" });

/** Plain names for the installed-price references of the battery chart, keyed by the names in the data. */
const installedLabel = (k: string) => (k.startsWith("home") ? "Home battery, installed" : k.startsWith("grid") ? "Grid-scale battery, 50 MWh project" : k);

function Battery({ d }: { d: LegData | null }) {
  const b = d?.battery;
  if (!d || !b) return null;
  const pick = b.rows.find((r) => r.capacity_kwh === 50) ?? b.rows[0];
  const refs = Object.entries(b.installed_price_reference_chf_per_kwh).filter((e): e is [string, number] => typeof e[1] === "number");
  const max = Math.ceil(Math.max(...refs.map(([, v]) => v), ...b.rows.map((r) => r.breakeven_chf_per_kwh[1])) / 100) * 100;
  const a = b.assumptions;
  return (
    <section className="space-y-6">
      <H2>A shared battery would catch more of it, but it doesn&apos;t pay yet</H2>
      <P>
        A battery owned by the community can keep the midday surplus for the evening. The rules allow it as long as it charges only from the community&apos;s own surplus.
        With {fmt(pick.capacity_kwh, 0)} kWh, neighbours&apos; solar would cover {fmt(pick.covered_pct_of_draw[1], 1)} % of what the community draws instead of {fmt(b.without_battery.covered_pct_of_draw[1], 1)} %,
        and the saving would rise from {fmt(b.without_battery.saving_pct_of_net_bill[1], 1)} to {fmt(pick.saving_pct_of_net_bill[1], 1)} %: about {fmt(pick.value_chf_per_year[1], 0)} CHF a year for the whole community.
      </P>
      <figure className="max-w-3xl space-y-3">
        <p className="text-sm font-medium text-zinc-800">What a shared battery could cost and still pay for itself, against what batteries cost</p>
        <Bars rows={[
          ...b.rows.map((r) => ({ label: `Shared battery, ${fmt(r.capacity_kwh, 0)} kWh`, value: r.breakeven_chf_per_kwh[1], colour: PALETTE.battery, strong: r === pick })),
          ...refs.map(([k, v]) => ({ label: installedLabel(k), value: v, colour: PALETTE.soft })),
        ]} max={max} unit="CHF/kWh" digits={0} />
        <figcaption className="space-y-2">
          <Small>
            Price per kWh of capacity at which the yearly saving pays the battery back over {a.years} years at {fmt(a.interest_rate * 100, 0)} % interest, with no running costs; medians of {fmt(d.homes.communities, 0)} communities at the reference export price.
            The battery charges and discharges at most half its capacity per hour and loses {fmt(100 - a.round_trip_efficiency * 100, 0)} % of what it stores. Battery prices for 2025 from Swissolar.
          </Small>
          <Tags><Tag kind="assumed">assumed battery, prices and costs</Tag><Tag kind="modeled">modeled exports</Tag><Tag kind="measured">measured imports</Tag></Tags>
        </figcaption>
      </figure>
    </section>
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
      <H2>Most of the solar arrives when neighbours don&apos;t need it</H2>
      <P>Sharing is counted per quarter-hour. The solar that isn&apos;t shared is fed in when the neighbours don&apos;t need it, mostly at the wrong time of day:</P>
      <figure className="max-w-3xl space-y-3">
        <Bars rows={split.map((b) => ({ label: LOSS[b.name], value: b.median, strong: b === used, colour: b === used ? PALETTE.battery : PALETTE.faint }))} max={100} unit="%" />
        <figcaption className="space-y-2">
          <Small>Share of the solar fed into the grid; medians of {fmt(d.homes.communities, 0)} communities of {d.setting.homes} homes, half with solar.{allPv && <> If every home had solar, neighbours would use only {fmt(allPv.median, 0)} % in time: everyone has surplus at the same moments.</>}</Small>
          <Tags><Tag kind="modeled">modeled</Tag></Tags>
        </figcaption>
      </figure>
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
  const u = d.uncertainty_homes;
  const all = u?.rows.find((r) => r.reconstruction === "net" && r.station === "all");
  const st = (u?.rows ?? []).filter((r) => r.reconstruction === "net" && r.station !== "all").map((r) => r.saving_pct_of_net_bill).sort((a, b) => b - a);
  const items: [string, ReactNode][] = [
    ["The communities are constructed.", <>Members are drawn from homes near the same weather station, not from one municipality as the rules require.</>],
    ["Exports are modeled.", <>The homes report their solar exports only as daily totals. I spread each day&apos;s total over the quarter-hours with a solar model and checked the method on installations with measured 15-minute exports: the community&apos;s yearly exchange came out within a few percent.</>],
    ["Prices are assumptions.", <>The tariff is EKZ&apos;s standard tariff of 2023, and the price neighbours pay each other is assumed. The export price is checked against what EKZ pays in 2026; the chart at the top shows how far it moves the result.</>],
    ["The solar side is small.", u && all && st.length === 2
      ? <>All shared solar comes from {fmt(d.homes.with_pv, 0)} homes, so the result could hinge on which homes happen to be in the data. I resampled the homes {fmt(u.replicates, 0)} times and rebuilt the communities each time: the median saving stayed between {fmt(all.saving_interval_90[0], 1)} and {fmt(all.saving_interval_90[1], 1)} % in nine runs out of ten. The two weather-station areas differ: {fmt(st[0], 1)} and {fmt(st[1], 1)} %.</>
      : <>All shared solar comes from {fmt(d.homes.with_pv, 0)} homes. Each community draws its {fmt(d.setting.homes * d.setting.pv_share, 0)} solar homes from the same {pools.join(" or ")}, so the {fmt(d.homes.communities, 0)} communities overlap a lot.</>],
    ["Nobody changes their habits.", <>The {fmt(d.headline.saving_pct_of_net_bill.value, 0)} % assumes everyone uses electricity exactly as their meter recorded. Smart control is the separate test above.</>],
  ];
  return (
    <section className="space-y-5">
      <H2>How far to trust it</H2>
      <P>Read the results as a careful experiment on real homes, not as a forecast for any particular community.</P>
      <DefList items={items} />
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
  const e26 = d.sensitivity_export_price.ekz_2026;
  const shared = (e26?.rows ?? []).filter((r) => r.discount_pct === 40).map((r) => r.shared_kwh_rp_kwh[1]);
  const gap = d.phase_b_gap;
  const three = gap?.rows.find((r) => r.kind === "composite" && r.members > 1);
  const realHour = gap?.rows.find((r) => r.kind === "real homes" && r.case.includes("half") && r.step === "hour");
  const step15 = gap?.path_a[gap.path_a.length - 1];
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
        {e26 && (
          <div className="space-y-2">
            <p className="text-sm font-medium">With EKZ&apos;s 2026 payment</p>
            <Table minWidth={620} head={["Last quarter's price", "Grid-fee discount", "Average export price", "Saving, % of the bill", "Home with solar, CHF a year", "Home without, CHF a year"]}
              rows={e26.rows.map((r) => [
                r.case.includes("minimum") ? "at the minimum" : "as in the first quarter", `${r.discount_pct} %`, `${fmt(r.export_weighted_rp_kwh[1], 2)} Rp/kWh`,
                pct(r.saving_pct_of_net_bill), fmt(r.pv_home_chf_per_year[1], 0), fmt(r.buyer_chf_per_year[1], 0),
              ])} />
            <Small>
              EKZ pays {e26.rows[0].quarterly_rp_kwh.slice(0, 3).map((v) => fmt(v, 2)).join(", ")} Rp/kWh for the first three quarters; the last quarter&apos;s price is published in {monthYear(e26.q4_published)}.
              {shared.length > 0 && <> The solar shared between neighbours would have earned {fmt(Math.min(...shared), 1)} to {fmt(Math.max(...shared), 1)} Rp/kWh, more than the average export, because the payment is highest in winter, when a larger part of the sharing happens; so these savings sit a little below the line of the chart.</>}
            </Small>
          </div>
        )}
        <Small>
          Neighbours&apos; solar covers {fmt(h.exchange_pct_of_imports.value, 1)} % of what the community draws from the grid ({fmt(h.reconstruction_range_pct_of_imports[1], 1)} % with the second way of rebuilding exports).
          With solar on every home it covers {fmt(h.exchange_pct_of_imports_all_pv.value, 1)} % and saves {fmt(h.saving_pct_of_net_bill_all_pv.value, 1)} % of the bill.
        </Small>
        <Small>
          The earlier six-building district exchanged {pb.exchange_pct_of_imports.join(" to ")} % of its imports and saved {pb.saving_pct_of_net_bill.map((v) => fmt(v, 1)).join(" to ")} % of its bill.
          {three && realHour && step15 ? <> Most of the difference comes from where the solar sits: the district had panels on every building, so all six exported at the same hours. With panels on three of the six, it would exchange {fmt(three.exchange_pct_of_imports[1], 1)} % ({fmt(three.exchange_pct_of_imports[0], 1)} to {fmt(three.exchange_pct_of_imports[2], 1)} %, depending on which three), and real homes exchange more again at the same share ({fmt(realHour.exchange_pct_of_imports[1], 1)} % counted per hour). Counting per quarter-hour instead of per hour takes away only {fmt(step15.from - step15.to, 1)} points.</>
            : <> The real homes exchange and save more: the district had solar on every building at once, a smoother synthetic load and no homes without solar.</>}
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
        {error ? <p className="text-sm text-destructive">Could not load the results: {error}</p> : (
          <>
            {d ? <><HowItWorks d={d} /><DayGraphic d={d} /></> : <Placeholder h="h-96" />}
            <PriceFigure d={d} />
          </>
        )}
      </div>
      <WhereItGoes d={d} />
      <Battery d={d} />
      <Control d={d} />
      <Trust d={d} />
      <Built />
      <Earlier />
      <Details d={d} />
    </article>
  );
}
