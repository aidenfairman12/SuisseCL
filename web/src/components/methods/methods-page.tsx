"use client";
import Link from "next/link";
import type { ReactNode } from "react";
import { ArrowDown, ArrowRight } from "lucide-react";
import { InputsPage } from "@/components/inputs/inputs-page";
import { LazyFold } from "@/components/lazy-fold";
import { ModelPage } from "@/components/model/model-page";
import { Fold, fmt } from "@/components/phase-b/shared";
import { useBundle, useBundleFile } from "@/lib/bundle";
import type { LegData } from "@/lib/types";

type Dataset = { id: string; name: string; publisher: string; licence: string; kind: "source" | "derived" };
type Stage = { id: string; title: string; text: string; datasets: Dataset[] };
type Pipeline = { stages: Stage[] };
const short = (s: string, n = 90) => (s.length > n ? `${s.slice(0, n - 1).trimEnd()}…` : s);

const H2 = ({ children }: { children: ReactNode }) => <h2 className="text-2xl font-semibold tracking-tight">{children}</h2>;

/** How the energy-community study works, in six short entries; every number from leg.json. */
function CommunityMethod() {
  const d = useBundleFile<LegData>("leg").data;
  const { meta } = useBundle();
  if (!d) return <div className="h-64 max-w-3xl rounded-xl bg-zinc-100" aria-hidden />;
  const at40 = d.sensitivity_export_price.rows.filter((r) => r.discount_pct === 40).sort((a, b) => a.export_rp_kwh - b.export_rp_kwh);
  const ref = at40.find((r) => r.case.startsWith("reference"));
  const c = d.headline.control_assumed_pv;
  const [netX, shapeX] = d.headline.reconstruction_range_pct_of_imports;
  const items: [string, ReactNode][] = [
    ["Homes", <>{fmt(d.homes.total, 0)} heat-pump homes from HEAPO, all from the study&apos;s control group: {fmt(d.homes.with_pv, 0)} with solar whose 2023 data are clean and show exports on most days, and {fmt(d.homes.buyers, 0)} that report no export.</>],
    ["Communities", <>Each community has {d.setting.homes} homes from one weather station&apos;s pool, half with solar. Drawing {d.setting.draws_per_station} communities at each of {d.setting.stations.length} stations gives {fmt(d.homes.communities, 0)}; results are their medians, with the spread between them.</>],
    ["Solar exports", <>The homes report exports only as daily totals. Each day&apos;s total is spread over the quarter-hours in which the home drew almost nothing from the grid, weighted by a modeled solar shape. Two variants of the method give {fmt(netX, 1)} and {fmt(shapeX, 1)} % of the community&apos;s imports exchanged. On installations with measured 15-minute exports, the method gets the yearly exchange within a few percent.</>],
    ["Sharing rules", <>From the electricity ordinance in force since January 2026: in each quarter-hour the community exchanges the smaller of what its members feed in and what they draw, and the grid-use tariff on that energy is discounted{ref ? ` by ${ref.discount_pct} %` : ""}.</>],
    ["Prices", <>Assumed: the retail tariff, an export price of {ref?.export_rp_kwh ?? "–"} Rp/kWh (tested from {at40[0]?.export_rp_kwh} to {at40[at40.length - 1]?.export_rp_kwh}), and a price between neighbours halfway between the export price and 10 Rp/kWh.</>],
    ["Smart control", <>A separate test: a planner steers the heat pumps of {c.homes} homes that have a separate heat-pump meter, with solar assumed on {c.homes_with_assumed_pv} of them, over {c.test_weeks} test weeks, and is compared with following the tariff alone.</>],
  ];
  return (
    <section id="community" className="scroll-mt-20 space-y-4">
      <H2>The energy-community study</H2>
      <dl className="max-w-3xl divide-y divide-zinc-200 border-y border-zinc-200">
        {items.map(([t, body]) => (
          <div key={t} className="grid gap-1 py-3.5 sm:grid-cols-[10rem_1fr] sm:gap-6">
            <dt className="font-semibold">{t}</dt>
            <dd className="leading-relaxed text-zinc-700">{body}</dd>
          </div>
        ))}
      </dl>
      {meta?.repo_url && (
        <p className="max-w-3xl text-sm text-muted-foreground">
          The full write-up, with the selection counts, both validations and every sensitivity, is the{" "}
          <a href={`${meta.repo_url}/blob/main/docs/phases/phase_d_completion_report.md`} target="_blank" rel="noreferrer" className="text-blue-700 hover:underline">community study&apos;s report</a> in the repository.
        </p>
      )}
    </section>
  );
}

function DistrictPipeline() {
  const p = useBundleFile<Pipeline>("pipeline").data;
  return (
    <section id="district" className="scroll-mt-20 space-y-4">
      <H2>The six-building district</H2>
      <p className="max-w-3xl leading-relaxed text-zinc-700">The earlier study&apos;s pipeline, from raw data to the dashboard. Its results are on the <Link href="/district/" className="text-blue-700 hover:underline">six-building district</Link> page.</p>
      {!p ? <div className="h-40 rounded-xl border bg-muted/20" /> : (
        <>
          <ol className="grid items-stretch gap-2 md:grid-cols-6" aria-label="Pipeline">
            {p.stages.map((s, i) => (
              <li key={s.id} className="flex flex-col items-stretch gap-2 md:flex-row md:items-center">
                <div className="flex-1 rounded-xl border bg-card p-3 shadow-sm">
                  <div className="text-xs font-medium text-zinc-500">Step {i + 1}</div>
                  <div className="font-medium leading-snug">{s.title}</div>
                  <p className="mt-1 text-xs text-muted-foreground">{s.text}</p>
                </div>
                {i < p.stages.length - 1 && <><ArrowRight className="hidden size-4 shrink-0 text-muted-foreground md:block" /><ArrowDown className="mx-auto size-4 text-muted-foreground md:hidden" /></>}
              </li>
            ))}
          </ol>
          <Fold title="Every dataset, with its source and licence">
          <div className="overflow-x-auto rounded-xl border">
            <table className="w-full min-w-[720px] text-sm">
              <thead className="bg-muted/40 text-left text-xs"><tr>{["Step", "Dataset", "Source or origin", "Licence"].map((h) => <th key={h} className="p-2.5 font-medium">{h}</th>)}</tr></thead>
              <tbody>
                {p.stages.flatMap((s) => s.datasets.map((d, j) => (
                  <tr key={d.id} className="border-t align-top">
                    <td className="p-2.5 text-muted-foreground">{j === 0 ? s.title : ""}</td>
                    <td className="p-2.5">{short(d.name)}</td>
                    <td className="p-2.5">{d.kind === "source" ? d.publisher : "derived in this project"}</td>
                    <td className="p-2.5">{short(d.licence, 60)}</td>
                  </tr>
                )))}
              </tbody>
            </table>
          </div>
          <p className="max-w-3xl text-sm text-muted-foreground">Names and licences are copied from the project&apos;s source registry. The full list, with versions, checksums and access dates, is in the <Link href="/audit/" className="text-blue-700 hover:underline">audit</Link>.</p>
          </Fold>
        </>
      )}
      <div className="space-y-3 pt-2">
        <LazyFold id="model" title="The model" hint="heat pumps, tanks, solar, battery, building and cooling, with the charts behind each assumption">
          <ModelPage />
        </LazyFold>
        <LazyFold id="inputs" title="The input data" hint="weather, electricity price, grid carbon intensity and building demand for 2023">
          <InputsPage />
        </LazyFold>
      </div>
    </section>
  );
}

export function MethodsPage() {
  return (
    <div className="space-y-14">
      <header className="max-w-3xl space-y-2">
        <h1 className="text-3xl font-semibold tracking-tight">Data and methods</h1>
        <p className="text-lg leading-relaxed text-zinc-600">How the two studies were built, where their data come from, and how the project was run.</p>
      </header>
      <CommunityMethod />
      <DistrictPipeline />
      <section className="max-w-3xl space-y-2">
        <H2>Built with AI agents, under a decision log</H2>
        <p className="leading-relaxed text-zinc-700">
          The project was built mainly with Claude Code agents, with ChatGPT working in parallel on the dashboard visualization; Claude Code reviewed that work against the data contract and the dashboard lint before it was merged. Every choice went into a decision log, with separate registers for assumptions and open issues; simulations are replayed to check that results reproduce exactly;
          a lint guards the dashboard against numbers that do not trace back to a generated file; work moved through phase gates that the owner approved; and the owner approved every commit.
        </p>
      </section>
    </div>
  );
}
