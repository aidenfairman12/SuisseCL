"use client";
import { useState } from "react";
import type { EChartsOption } from "echarts";
import { ClassBadge } from "@/components/audit/bits";
import { Chart } from "@/components/charts/echarts";
import { Lead, Loading, Note, Section, Table, fmt } from "@/components/phase-b/shared";
import { Pills } from "@/components/phase-c/shared";
import { useBundleFile } from "@/lib/bundle";
import { PALETTE } from "@/lib/palette";
import type { LegData, LegNumber } from "@/lib/types";

const CLS: Record<string, string> = { measured: "measured", modeled: "modeled", assumed: "assumption" };
const AX = { axisLabel: { fontSize: 11 }, nameTextStyle: { fontSize: 11 } };

function Tile({ title, n, digits = 1 }: { title: string; n: LegNumber; digits?: number }) {
  return (
    <div className="rounded-xl border bg-card p-4">
      <div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground">{title}<ClassBadge cls={CLS[n.label]} /></div>
      <div className="mt-1 text-3xl font-semibold tabular-nums">{fmt(n.value, digits)}<span className="ml-1 text-sm font-normal text-muted-foreground">{n.unit}</span></div>
      <p className="mt-1 text-[11px] leading-snug text-muted-foreground">{n.note}</p>
    </div>
  );
}

function DayChart({ d }: { d: LegData }) {
  const [season, setSeason] = useState<"summer" | "winter">("summer");
  const c = d.chart_day_profile;
  const s = c.seasons[season];
  const hours = Array.from({ length: 96 }, (_, i) => `${String(Math.floor(i / 4)).padStart(2, "0")}:${String((i % 4) * 15).padStart(2, "0")}`);
  const col: Record<string, string> = { draw: PALETTE.grid, feed: PALETTE.solar, x: PALETTE.battery };
  const option: EChartsOption = {
    grid: { left: 52, right: 24, top: 56, bottom: 40 },
    legend: { top: 0, textStyle: { fontSize: 11 } },
    tooltip: { trigger: "axis" },
    xAxis: { type: "category", data: hours, axisLabel: { fontSize: 11, interval: 11 } },
    yAxis: { type: "value", name: c.unit, ...AX },
    series: (["draw", "feed", "x"] as const).map((k) => ({
      type: "line", name: `${c.series_labels[k][0]} (${c.series_labels[k][1]})`, showSymbol: false, itemStyle: { color: col[k] },
      lineStyle: { width: k === "x" ? 2.4 : 1.6 }, areaStyle: k === "x" ? { opacity: 0.25 } : undefined, data: s[k],
    })),
  };
  return (
    <div className="space-y-3">
      <Pills label="Season" value={season} onChange={setSeason} options={[{ id: "summer", label: "Summer (June to August)" }, { id: "winter", label: "Winter (December to February)" }]} />
      <Chart option={option} height={320} />
      <Note>Mean over {c.n_draws} drawn communities per station and all days of the season. {c.time_axis}.</Note>
    </div>
  );
}

function MismatchChart({ d }: { d: LegData }) {
  const c = d.chart_mismatch;
  const option: EChartsOption = {
    grid: { left: 270, right: 40, top: 16, bottom: 36 },
    tooltip: { trigger: "axis", axisPointer: { type: "shadow" } },
    xAxis: { type: "value", name: c.unit, ...AX },
    yAxis: { type: "category", inverse: true, data: c.bars.map((b) => b.name), axisLabel: { fontSize: 11 } },
    series: [{ type: "bar", itemStyle: { color: PALETTE.battery }, data: c.bars.map((b) => b.median) }],
  };
  return <Chart option={option} height={260} />;
}

export function CommunityPage() {
  const { data: d, error } = useBundleFile<LegData>("leg");
  if (error) return <p className="text-sm text-destructive">Could not load the community data: {error}</p>;
  if (!d) return <Loading what="the community study" />;
  const h = d.headline;
  const pb = d.phase_b_comparison;
  return (
    <div className="space-y-10">
      <Lead>{d.question}</Lead>
      <Note tone="warn">{d.headline.text} Communities are constructed: {d.setting.label}. This page shows a zero-action result; no controller is involved.</Note>

      <Section title={`A community of ${d.setting.homes} homes, half with solar`} classes={["measured", "modeled", "assumption"]}>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <Tile title="Electricity exchanged inside the community" n={h.exchange_pct_of_imports} />
          <Tile title="Saving on the community's net bill" n={h.saving_pct_of_net_bill} />
          <Tile title="Of that, from the grid-fee discount alone" n={h.saving_pct_of_net_bill_discount_only} />
          <Tile title="Of the saving, from the price gap" n={h.share_from_price_spread} digits={0} />
        </div>
        <Note>With the other export reconstruction the exchange is {fmt(h.reconstruction_range_pct_of_imports[1], 1)} % instead of {fmt(h.reconstruction_range_pct_of_imports[0], 1)} %.</Note>
      </Section>

      <Section title={d.chart_day_profile.title} classes={["measured", "modeled"]}>
        <DayChart d={d} />
      </Section>

      <Section title={d.chart_mismatch.title} classes={["modeled"]}>
        <Lead>Share of the exported energy that is used inside the community at the 15-minute rule, and the shares that find no demand within the day, between the days of a month and between seasons.</Lead>
        <MismatchChart d={d} />
      </Section>

      <Section title="Against the six-building composite of Phase B" classes={["modeled", "assumption"]}>
        <Table minWidth={420} head={["", "Phase B composite", `Real homes, ${d.setting.homes}, half with solar`, `Real homes, ${d.setting.homes}, all with solar`]} rows={[
          ["Exchange, % of imports", `${pb.exchange_pct_of_imports[0]} to ${pb.exchange_pct_of_imports[1]}`, fmt(h.exchange_pct_of_imports.value, 1), fmt(h.exchange_pct_of_imports_all_pv.value, 1)],
          ["Saving, % of net bill", `${pb.saving_pct_of_net_bill[0]} to ${pb.saving_pct_of_net_bill[1]}`, fmt(h.saving_pct_of_net_bill.value, 1), fmt(h.saving_pct_of_net_bill_all_pv.value, 1)],
        ]} />
        <Note>The real-home numbers are larger, but the reason is not established: Phase B had solar on every building at once, a smoother synthetic load and no buyers, and no run separated these. The headline therefore does not rest on this comparison (ISS-058).</Note>
      </Section>

      <Section title="Sensitivity to the grid-fee discount" classes={["assumption"]}>
        <Table minWidth={420} head={["Discount on the grid-use tariff", "Saving, % of gross import cost (5th, 50th, 95th percentile)"]}
          rows={Object.entries(d.sensitivity_saving_pct_gross_import_cost).map(([k, v]) => [k, v.map((x) => fmt(x, 1)).join(" / ")])} />
      </Section>

      <Section title="Sensitivity to the export price" classes={["assumption", "modeled"]}>
        <Lead>Saving as a share of the community net bill (median, 5th to 95th percentile), by export price and discount. The internal price sits halfway between the export price and 10 Rp/kWh.</Lead>
        <Table minWidth={760} head={["Export price, Rp/kWh", "Case", "Discount, %", "Saving, % of net bill", "From the price gap, %", "PV home, CHF/yr", "Buyer, CHF/yr"]}
          rows={d.sensitivity_export_price.rows.map((r) => [String(r.export_rp_kwh), r.case, String(r.discount_pct), `${fmt(r.saving_pct_of_net_bill[1], 1)} (${fmt(r.saving_pct_of_net_bill[0], 1)} to ${fmt(r.saving_pct_of_net_bill[2], 1)})`,
            fmt(r.share_from_price_spread_pct[1], 0), fmt(r.pv_home_chf_per_year[1], 0), fmt(r.buyer_chf_per_year[1], 0)])} />
        <Note>{d.sensitivity_export_price.note}.</Note>
      </Section>

      <Note>{Object.entries(d.labels).map(([k, v]) => `${k}: ${v}`).join(" · ")}.</Note>
    </div>
  );
}
