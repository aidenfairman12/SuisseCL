"use client";
// The six-building district page (Phases A to C): one answer, the live district view, three findings with one chart each, and
// the limits. Numbers come from cooling.json, scenarios.json and heat_peaks.json through useLanding and useHeatPeaks.
import Link from "next/link";
import { useState } from "react";
import { DEFAULT_CONTROLLER, DistrictView } from "@/components/district/district-view";
import { Fold } from "@/components/phase-b/shared";
import { useBundle } from "@/lib/bundle";
import { PALETTE } from "@/lib/palette";
import { HeatPeakTable, LoadDurationChart, useHeatPeaks, type HeatPeaksData } from "./heat-peaks";
import { fmt, rng, useLanding, type Landing } from "./landing-data";
import { Bars, DefList, H2, P, Placeholder, Small, Tag, Tags } from "./page-bits";
import { DistrictDetails } from "./sections";

const More = ({ href, children }: { href: string; children: React.ReactNode }) => (
  <Link href={href} className="inline-block text-[15px] font-medium text-blue-700 hover:underline">{children}</Link>
);

function Answer({ d, peakFall }: { d: Landing | null; peakFall: number | null }) {
  return (
    <section className="space-y-6 pt-4">
      <h1 className="max-w-3xl text-[2rem] font-semibold leading-[1.15] tracking-tight sm:text-[2.6rem]">What does a heat-pump district need from the grid, and what can smart control save?</h1>
      {!d ? <Placeholder h="h-24" /> : (
        <p className="max-w-3xl text-xl leading-snug text-zinc-900 sm:text-2xl">
          At {d.warmLabel.replace(" typical year", "")}, heating electricity falls {fmt(d.heatFallPct, 1)}&nbsp;%, more than cooling adds{peakFall != null && <>, but the highest hour falls only {fmt(peakFall, 1)}&nbsp;%</>}.
          {" "}Smart control saves {fmt(d.ladder[0].saving_year_pct, 1)}&nbsp;% of the bill today and about {fmt(d.ladder[d.ladder.length - 2].saving_year_pct, 0)}&nbsp;% once solar panels and a battery are in place; a planner reaches {rng(d.mpcShare)}&nbsp;% of that.
        </p>
      )}
      <P>
        This was the project&apos;s first study, before the <Link href="/" className="text-blue-700 hover:underline">energy-community work</Link>: a constructed district of six buildings, three houses and three apartment blocks, each modeled from real heat-pump meter data and simulated hour by hour on 2023 Swiss weather and tariffs, and on warmer climate scenarios.
      </P>
      <div className="space-y-1.5">
        <p className="text-sm text-zinc-500">Each number is labelled by how it is known:</p>
        <Tags>
          <Tag kind="measured">measured: heat-pump electricity and weather</Tag>
          <Tag kind="modeled">modeled: heat demand, cooling and room temperature</Tag>
          <Tag kind="synthetic">synthetic: household load and tank sizes</Tag>
          <Tag kind="assumed">assumed: solar, battery and prices</Tag>
        </Tags>
      </div>
    </section>
  );
}

function Climate({ d, hp, peakFall }: { d: Landing | null; hp: HeatPeaksData | null; peakFall: number | null }) {
  if (!d) return <Placeholder />;
  const warm = d.warmLabel.replace(" typical year", "").replace(" °C", "\u00a0°C");
  const rows = [
    ...d.levels.map((l, i) => ({ label: i === 0 ? "Heating, 2023 weather" : `Heating, ${l.label.replace(" typical year", "").replace(" °C", "\u00a0°C")}`, value: l.heating, colour: i === 0 ? PALETTE.soft : PALETTE.heat, strong: i === 0 || i === d.levels.length - 1 })),
    { label: `Cooling one apartment building, ${warm}`, lo: d.coolOneWarm[0], value: d.coolOneWarm[1], colour: PALETTE.cool },
    ...(d.coolWideWarm != null ? [{ label: `Cooling five of the six buildings, ${warm}`, value: d.coolWideWarm, colour: PALETTE.cool }] : []),
  ];
  return (
    <section className="space-y-5">
      <H2>A warmer climate cuts heating more than cooling adds</H2>
      <P>
        At {warm} the district&apos;s heating electricity falls from {fmt(d.heatNow)} to {fmt(d.heatWarm)} kWh a year, {fmt(d.heatDrop)} kWh less.
        Cooling one apartment building adds {rng(d.coolOneWarm)} kWh, depending on which one{d.coolWideWarm != null && <>, and cooling five of the six buildings {fmt(d.coolWideWarm)} kWh</>}; solar covers {rng(d.pvWarm)}&nbsp;% of it in the same hour.
      </P>
      <figure className="max-w-3xl space-y-3">
        <figcaption className="text-sm font-medium text-zinc-900">Electricity a year for heating and for cooling, kWh</figcaption>
        <Bars rows={rows} max={Math.max(...rows.map((r) => r.value))} unit="kWh" digits={0} format={fmt} />
        <Small>Typical years, thermostat control. The climates are the observed 2023 weather and a Swiss climate-scenario version of it for each level of warming; the paler part of the cooling bar is the range between the three apartment buildings.</Small>
        <Tags><Tag kind="measured">measured weather</Tag><Tag kind="modeled">modeled heat demand and cooling</Tag></Tags>
      </figure>
      {peakFall != null && (
        <P>
          The highest hour falls much less, only {fmt(peakFall, 1)}&nbsp;%, so heat pumps and grid connections still have to be sized for the cold days.
        </P>
      )}
      {hp && (
        <Fold title="The peak in detail: load-duration curve and every building">
          <div className="space-y-4">
            <LoadDurationChart d={hp} height={300} />
            <HeatPeakTable d={hp} />
            <Small>The district peak is the highest hour of all six buildings together, not the sum of their own peaks. Where a building&apos;s peak does not fall, its heat pump already runs at its rated power in that hour.</Small>
          </div>
        </Fold>
      )}
      <p className="flex flex-wrap gap-x-5 gap-y-1"><More href="/houses/">Building by building</More><More href="/cooling/">Climate and cooling in full</More></p>
    </section>
  );
}

function Flexibility({ d }: { d: Landing | null }) {
  if (!d) return <Placeholder />;
  const L = d.ladder;
  return (
    <section className="space-y-5">
      <H2>Smart control is worth little today, and much more with solar panels and a battery</H2>
      <P>
        The exact optimum, a controller that knows the future, is the ceiling for any real one. It saves {fmt(L[0].saving_year_pct, 1)}&nbsp;% of the yearly bill with today&apos;s equipment, and {L.slice(1).map((r) => fmt(r.saving_year_pct, 1)).join(", ").replace(/, ([^,]*)$/, " and $1")}&nbsp;% as each step is added.
      </P>
      <figure className="max-w-3xl space-y-3">
        <figcaption className="text-sm font-medium text-zinc-900">Share of the yearly bill the exact optimum saves, %</figcaption>
        <Bars rows={L.map((r, i) => ({ label: i === 0 ? `Today: ${r.name.toLowerCase()}` : r.name, value: r.saving_year_pct, colour: PALETTE.grid, strong: i === 0 || i === L.length - 1 }))} max={Math.max(...L.map((r) => r.saving_year_pct))} unit="%" digits={1} format={fmt} />
        <Small>Each step adds to the one before. Saving against doing nothing, over the simulated year.</Small>
        <Tags><Tag kind="assumed">assumed solar, battery and prices</Tag><Tag kind="synthetic">synthetic tanks</Tag></Tags>
      </figure>
      <More href="/scenarios/">Every scenario and price structure</More>
    </section>
  );
}

function Control({ d }: { d: Landing | null }) {
  if (!d) return <Placeholder />;
  const rows = [
    { label: "Thermostat", lo: d.peakThermostat[0], value: d.peakThermostat[1], colour: PALETTE.soft },
    { label: "Planner aiming at the bill only", lo: d.peakMpc[0], value: d.peakMpc[1], colour: PALETTE.heat, strong: true },
    { label: "Planner with a small peak penalty", lo: d.peakMpcWeighted[0], value: d.peakMpcWeighted[1], colour: PALETTE.grid },
  ];
  return (
    <section className="space-y-5">
      <H2>A planner gets about three quarters of the ideal saving, but needs a peak penalty</H2>
      <P>
        Real controllers plan with forecasts. A planner (model predictive control) reaches {rng(d.mpcShare)}&nbsp;% of the ideal saving and a simple solar rule {rng(d.ruleShare)}&nbsp;%; learning controllers did not beat their reference.
        Aiming only at the bill, the planner more than doubles the district&apos;s highest hour. A small peak penalty brings it close to the thermostat&apos;s level, at the same or a slightly higher saving ({rng(d.savingMpcWeighted, 1)}&nbsp;% against {rng(d.savingMpc, 1)}&nbsp;%).
      </P>
      <figure className="max-w-3xl space-y-3">
        <figcaption className="text-sm font-medium text-zinc-900">Highest hour of the district, kW</figcaption>
        <Bars rows={rows} max={Math.max(...rows.map((r) => r.value))} unit="kW" digits={0} format={fmt} />
        <Small>Ranges span the climates and cooling levels; the paler part of a bar is the range.</Small>
        <Tags><Tag kind="modeled">modeled</Tag><Tag kind="assumed">assumed solar, battery and prices</Tag></Tags>
      </figure>
      <More href="/controllers/">Every controller and forecast</More>
    </section>
  );
}

const LIMITS: [string, string][] = [
  ["A composite district.", "The buildings are separate homes, not neighbours on one street; that is why there is no map."],
  ["Synthetic storage.", "No home has a documented tank or battery. Their sizes follow a stated rule, and the storage results depend on it."],
  ["Modeled cooling.", "The cooling device is the heat pump run in reverse, and several of its parameters have no source."],
  ["Synthetic household load.", "The non-heating load is constructed, and it is the forecast that limits what a planner can do."],
];

function Trust({ cap }: { cap: number | null }) {
  const items: [string, React.ReactNode][] = [...LIMITS];
  if (cap) items.push(["Heat-pump capacity.", `The model's heat pumps can deliver about ${fmt(cap, 1)} times the rated heat of the one installed unit that could be checked on a site visit, so the savings may be somewhat optimistic.`]);
  return (
    <section className="space-y-5">
      <H2>How far to trust it</H2>
      <P>Read the results as a controlled experiment on a realistic district, not as a forecast for a real one.</P>
      <DefList items={items} />
    </section>
  );
}

function Built() {
  const { meta } = useBundle();
  return (
    <section className="space-y-4">
      <H2>How it was built</H2>
      <P>
        The district runs in CityLearn, hour by hour over 2023. Heat demand is derived from measured heat-pump electricity and outdoor temperature, then run through heat pumps, tanks, solar, a battery and a building thermal model.
        Controllers from a thermostat to learning agents are compared with the exact optimum on the same held-out weeks. I built it mainly with Claude Code agents, with ChatGPT working in parallel on the dashboard visualization, under a decision log.
      </P>
      <p className="flex flex-wrap gap-x-5 gap-y-1 text-[15px]">
        <Link href="/methods/#district" className="font-medium text-blue-700 hover:underline">Data and methods</Link>
        <Link href="/audit/" className="font-medium text-blue-700 hover:underline">Audit</Link>
        {meta?.repo_url && <a href={meta.repo_url} target="_blank" rel="noreferrer" className="font-medium text-blue-700 hover:underline">Code on GitHub</a>}
      </p>
    </section>
  );
}

export function DistrictStudy() {
  const [controller, setController] = useState(DEFAULT_CONTROLLER);
  const d = useLanding();
  const hp = useHeatPeaks();
  const peakFall = hp ? -hp.changes["gwl3.0_none"].district.heat_el.peak_pct : null;
  return (
    <article className="space-y-16 pb-8">
      <div className="space-y-8">
        <Answer d={d} peakFall={peakFall} />
        <section aria-label="The district, hour by hour">
          <DistrictView controller={controller} onController={setController} variant="sample" />
        </section>
      </div>
      <Climate d={d} hp={hp} peakFall={peakFall} />
      <Flexibility d={d} />
      <Control d={d} />
      <Trust cap={hp?.capacity_check?.sfh_low_model_over_real ?? null} />
      <Built />
      <DistrictDetails />
    </article>
  );
}
