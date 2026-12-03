"use client";
// The two pictures of the home page, drawn as SVG from leg.json: a summer and a winter day in one community, and the saving
// against the export price. Layout is computed in pixels from the measured width, so text keeps its size on phones.
import { useEffect, useRef, useState } from "react";
import { fmt } from "@/components/phase-b/shared";
import { PALETTE } from "@/lib/palette";
import type { LegData } from "@/lib/types";

const SOLAR = PALETTE.solar, SOLAR_FILL = "#f6cd5a", DRAWN = PALETTE.grid, SHARED = PALETTE.battery, HEAT = PALETTE.heat;
const NIGHT = "#eef1f6", GRIDLINE = "#e4e4e7", INK = "#3f3f46", MUTED = "#71717a";

function useWidth<T extends HTMLElement>() {
  const ref = useRef<T>(null);
  const [w, setW] = useState(0);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    // ResizeObserver reports the starting size too, so there is no separate first measurement
    const ro = new ResizeObserver(([e]) => setW(Math.round(e.contentRect.width)));
    ro.observe(el);
    return () => ro.disconnect();
  }, []);
  return [ref, w] as const;
}

/** True once after mount (false first), or at once when the visitor prefers reduced motion: drives the one reveal of the day. */
function useReveal() {
  const [still] = useState(() => typeof window !== "undefined" && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  const [shown, setShown] = useState(false);
  useEffect(() => {
    if (still) return;
    const id = requestAnimationFrame(() => requestAnimationFrame(() => setShown(true)));
    return () => cancelAnimationFrame(id);
  }, [still]);
  return still || shown;
}

// ------------------------------------------------------------------ the street: one community's homes

/** A fixed, irregular choice of which homes have solar (half of them), so the row looks like a street, not a pattern. */
function solarFlags(n: number, k: number) {
  let s = 7;
  const r = () => ((s = (s * 48271) % 2147483647) / 2147483647);
  const order = Array.from({ length: n }, (_, i) => i).sort(() => r() - 0.5);
  const on = new Set(order.slice(0, k));
  return Array.from({ length: n }, (_, i) => on.has(i));
}

function House({ x, solar, tall }: { x: number; solar: boolean; tall: number }) {
  const top = 3 - tall, eave = 13 - tall;
  return (
    <g transform={`translate(${x} 0)`}>
      <rect x={4} y={eave} width={20} height={26 - eave} fill="#fff" stroke="#c9c9cf" strokeWidth={1} />
      <polygon points={`2,${eave + 1} 14,${top} 26,${eave + 1}`} fill="#e4e4e7" stroke="#c9c9cf" strokeWidth={1} strokeLinejoin="round" />
      {solar && <polygon points={`${17.4},${top + 3.2} ${23},${eave - 1.6} ${21.6},${eave + 0.2} ${16},${top + 5}`} fill={SOLAR} />}
      <rect x={12} y={19} width={4} height={7} fill="#d4d4d8" />
      <rect x={24.5} y={21.5} width={4} height={4.5} fill={HEAT} />
    </g>
  );
}

function Street({ homes, withSolar }: { homes: number; withSolar: number }) {
  const flags = solarFlags(homes, withSolar);
  const cell = 30;
  const row = (from: number, to: number, className: string) => (
    <svg viewBox={`0 -6 ${(to - from) * cell} 33`} className={className} aria-hidden>
      <line x1={0} y1={26.5} x2={(to - from) * cell} y2={26.5} stroke="#c9c9cf" strokeWidth={1} />
      {flags.slice(from, to).map((s, i) => <House key={i} x={i * cell} solar={s} tall={[0, 2, 1, 3, 0, 1][(from + i) % 6]} />)}
    </svg>
  );
  const half = Math.ceil(homes / 2);
  return (
    <>
      {row(0, homes, "hidden h-auto w-full sm:block")}
      <div className="space-y-1 sm:hidden">{row(0, half, "block h-auto w-full")}{row(half, homes, "block h-auto w-full")}</div>
    </>
  );
}

// ------------------------------------------------------------------ one average day

type Series = { draw: number[]; feed: number[]; x: number[] };
const SEASON_NAME = { summer: "A summer day", winter: "A winter day" } as const;

function clock(i: number, step: number) {
  const m = i * step;
  return `${String(Math.floor(m / 60)).padStart(2, "0")}:${String(m % 60).padStart(2, "0")}`;
}

function DayPanel({ name, s, step, yMax, labels, shown }: { name: keyof typeof SEASON_NAME; s: Series; step: number; yMax: number; labels: boolean; shown: boolean }) {
  const [ref, w] = useWidth<HTMLDivElement>();
  const [hover, setHover] = useState<number | null>(null);
  const n = s.feed.length;
  const H = w < 420 ? 200 : 230;
  const L = 30, R = 6, T = 30, B = 22, pw = Math.max(0, w - L - R), ph = H - T - B, base = T + ph;
  const X = (i: number) => L + (i / (n - 1)) * pw;
  const Y = (v: number) => T + ph * (1 - v / yMax);
  const area = (v: number[]) => `M${X(0)},${base} ${v.map((y, i) => `L${X(i).toFixed(1)},${Y(y).toFixed(1)}`).join(" ")} L${X(n - 1)},${base}Z`;
  const line = (v: number[]) => v.map((y, i) => `${i ? "L" : "M"}${X(i).toFixed(1)},${Y(y).toFixed(1)}`).join(" ");
  const day = s.feed.map((v) => v > 0.5);
  const rise = day.indexOf(true), set = day.lastIndexOf(true);
  const peak = s.feed.indexOf(Math.max(...s.feed));
  const total = (v: number[]) => v.reduce((a, b) => a + b, 0) * (step / 60);
  const sun = { x: X(peak), y: Math.max(T - 12, Y(s.feed[peak]) - 16) };
  const ctrl = { x: 2 * sun.x - (X(rise) + X(set)) / 2, y: 2 * sun.y - base };
  const ticks = [0, 6, 12, 18, 24].map((h) => ({ h, i: (h * 60) / step }));
  const grid = [20, 40, 60].filter((g) => g < yMax);
  const drawMax = Math.max(...s.draw);
  const summary = `${SEASON_NAME[name]}: solar fed in peaks at ${fmt(s.feed[peak], 0)} kW around ${clock(peak, step)}; the homes draw between ${fmt(Math.min(...s.draw), 0)} and ${fmt(drawMax, 0)} kW from the grid; at most ${fmt(Math.max(...s.x), 0)} kW is shared.`;
  const move = (e: React.PointerEvent<SVGSVGElement>) => {
    const r = e.currentTarget.getBoundingClientRect();
    const i = Math.round(((e.clientX - r.left - L) / pw) * (n - 1));
    setHover(i >= 0 && i < n ? i : null);
  };
  return (
    <div className="min-w-0 space-y-2">
      <div className="flex flex-wrap items-baseline justify-between gap-x-3">
        <h3 className="font-semibold text-zinc-900">{SEASON_NAME[name]}</h3>
        <p className="text-xs text-zinc-500">kW, whole community</p>
      </div>
      <ul className="flex flex-wrap gap-x-4 gap-y-1 text-sm text-zinc-700">
        <li className="flex items-center gap-1.5"><span aria-hidden className="inline-block h-2.5 w-3.5 rounded-[2px]" style={{ background: SOLAR_FILL, outline: `1px solid ${SOLAR}` }} />fed in <b className="font-semibold tabular-nums">{fmt(total(s.feed), 0)}&nbsp;kWh</b></li>
        <li className="flex items-center gap-1.5"><span aria-hidden className="inline-block h-0.5 w-3.5" style={{ background: DRAWN }} />drawn <b className="font-semibold tabular-nums">{fmt(total(s.draw), 0)}&nbsp;kWh</b></li>
        <li className="flex items-center gap-1.5"><span aria-hidden className="inline-block h-2.5 w-3.5 rounded-[2px]" style={{ background: SHARED }} />shared <b className="font-semibold tabular-nums">{fmt(total(s.x), 0)}&nbsp;kWh</b></li>
      </ul>
      <div ref={ref} className="relative">
        {w > 0 && (
          <svg width={w} height={H} role="img" aria-label={summary} className="block touch-pan-y select-none" onPointerMove={move} onPointerLeave={() => setHover(null)}>
            {rise > 0 && <rect x={L} y={T} width={X(rise) - L} height={ph} fill={NIGHT} />}
            {set < n - 1 && <rect x={X(set)} y={T} width={L + pw - X(set)} height={ph} fill={NIGHT} />}
            {grid.map((g) => (
              <g key={g}>
                <line x1={L} x2={L + pw} y1={Y(g)} y2={Y(g)} stroke={GRIDLINE} strokeWidth={1} />
                <text x={L - 6} y={Y(g) + 4} textAnchor="end" fontSize={11} fill={MUTED}>{g}</text>
              </g>
            ))}
            {rise >= 0 && <path d={`M${X(rise)},${base} Q${ctrl.x},${ctrl.y} ${X(set)},${base}`} fill="none" stroke="#f59e0b" strokeOpacity={0.45} strokeWidth={1.2} strokeDasharray="3 4" />}
            <path d={area(s.feed)} fill={SOLAR_FILL} fillOpacity={0.75} stroke={SOLAR} strokeWidth={1.4} strokeLinejoin="round" />
            <path d={area(s.x)} fill={SHARED} fillOpacity={0.9} />
            <path d={line(s.draw)} fill="none" stroke={DRAWN} strokeWidth={2} strokeLinejoin="round" />
            {rise >= 0 && (
              <g>
                <circle cx={sun.x} cy={sun.y} r={13} fill="#f59e0b" fillOpacity={0.18} />
                <circle cx={sun.x} cy={sun.y} r={7} fill="#f59e0b" />
              </g>
            )}
            {labels && rise >= 0 && (
              <g fontSize={12} fill={INK}>
                <text x={X(peak)} y={Y(s.feed[peak] * 0.55)} textAnchor="middle">solar fed in</text>
                <text x={X(peak)} y={base - 5} textAnchor="middle" fill="#fff" fontWeight={600}>shared</text>
                {pw < 400
                  ? <text x={L + 3} y={Y(Math.max(...s.draw.slice(0, rise))) - 8} textAnchor="start" fill={DRAWN}>drawn from the grid</text>
                  : <text x={Math.min(X(Math.min(n - 1, set + 6)) + 58, L + pw - 2)} y={Y(Math.max(...s.draw.slice(set))) - 8} textAnchor="end" fill={DRAWN}>drawn from the grid</text>}
              </g>
            )}
            <line x1={L} x2={L + pw} y1={base} y2={base} stroke="#a1a1aa" strokeWidth={1} />
            {ticks.map((t) => (
              <text key={t.h} x={X(Math.min(t.i, n - 1)) + (t.h === 24 ? 0 : 0)} y={H - 6} textAnchor={t.h === 0 ? "start" : t.h === 24 ? "end" : "middle"} fontSize={11} fill={MUTED}>{`${String(t.h).padStart(2, "0")}:00`}</text>
            ))}
            {hover !== null && (
              <g pointerEvents="none">
                <line x1={X(hover)} x2={X(hover)} y1={T - 4} y2={base} stroke={INK} strokeWidth={1} strokeDasharray="2 3" />
                <text x={Math.min(Math.max(X(hover), L + 70), L + pw - 70)} y={T - 16} textAnchor="middle" fontSize={11.5} fill={INK}>
                  {clock(hover, step)}: in {fmt(s.feed[hover], 0)}, drawn {fmt(s.draw[hover], 0)}, shared {fmt(s.x[hover], 0)} kW
                </text>
              </g>
            )}
            <rect x={L} y={0} width={pw + R} height={base} fill="#fff" pointerEvents="none"
              style={{ transformOrigin: `${L + pw + R}px 0px`, transform: shown ? "scaleX(0)" : "scaleX(1)", transition: "transform 1.6s cubic-bezier(.25,.7,.25,1)" }} />
          </svg>
        )}
      </div>
    </div>
  );
}

/** The hero picture: one community's homes, then an average summer and winter day on the same scale. */
export function DayGraphic({ d }: { d: LegData }) {
  const c = d.chart_day_profile;
  const shown = useReveal();
  // The profiles are stored on UTC days; June to August is all UTC+2 in Switzerland and December to February all UTC+1.
  const local = (v: number[], hours: number) => { const k = hours * (60 / c.step_minutes); return [...v.slice(-k), ...v.slice(0, -k)]; };
  const season = (name: "summer" | "winter", h: number): Series => {
    const s = c.seasons[name];
    return { draw: local(s.draw, h), feed: local(s.feed, h), x: local(s.x, h) };
  };
  const summer = season("summer", 2), winter = season("winter", 1);
  const top = Math.max(...summer.feed, ...summer.draw, ...winter.feed, ...winter.draw);
  const yMax = Math.ceil((top * 1.08) / 10) * 10;
  const withSolar = Math.round(d.setting.homes * d.setting.pv_share);
  return (
    <figure className="space-y-5 rounded-2xl border border-zinc-200 bg-white p-4 sm:p-6">
      <figcaption className="max-w-3xl space-y-1">
        <div className="text-lg font-semibold leading-snug text-zinc-900">Why it isn&apos;t more: sun and demand rarely meet</div>
        <p className="text-[15px] leading-relaxed text-zinc-600">
          One community of {d.setting.homes} heat-pump homes, {withSolar} of them with solar. In summer they feed in far more at midday than their neighbours draw; in winter they draw far more than the sun gives. Only the overlap, in teal, is shared.
        </p>
      </figcaption>
      <div className="pt-1"><Street homes={d.setting.homes} withSolar={withSolar} /></div>
      <div className="grid gap-x-8 gap-y-6 md:grid-cols-2">
        <DayPanel name="summer" s={summer} step={c.step_minutes} yMax={yMax} labels shown={shown} />
        <DayPanel name="winter" s={winter} step={c.step_minutes} yMax={yMax} labels={false} shown={shown} />
      </div>
      <p className="text-sm leading-relaxed text-zinc-500">
        Average of {fmt(c.n_draws, 0)} communities over every day of June to August and of December to February, in Swiss local time; grey marks the hours without sun. Drawn from the grid is measured; fed in and shared are modeled. Move over a day to read the values.
      </p>
    </figure>
  );
}

// ------------------------------------------------------------------ saving against the export price

type Row = LegData["sensitivity_export_price"]["rows"][number];

/** Saving against the export price, with and without the grid-fee discount; the band is the middle 90 % of communities. */
export function PriceChart({ d }: { d: LegData }) {
  const [ref, w] = useWidth<HTMLDivElement>();
  const by = (disc: number) => d.sensitivity_export_price.rows.filter((r) => r.discount_pct === disc).sort((a, b) => a.export_rp_kwh - b.export_rp_kwh);
  const discounts = [...new Set(d.sensitivity_export_price.rows.map((r) => r.discount_pct))].sort((a, b) => b - a);
  const withD = by(discounts[0]), without = by(0);
  const ref8 = withD.find((r) => r.case.startsWith("reference"));
  const ekzMin = withD.find((r) => r.case.startsWith("EKZ 2026 minimum"));
  const ekzBonus = withD.find((r) => r.case.includes("HKN"));
  const x0 = withD[0].export_rp_kwh, x1 = withD[withD.length - 1].export_rp_kwh;
  const yMax = Math.ceil(Math.max(...withD.map((r) => r.saving_pct_of_net_bill[2])) / 2) * 2;
  const narrow = w < 480;
  const H = narrow ? 260 : 300, L = 34, R = 14, T = 34, B = 40, pw = Math.max(0, w - L - R), ph = H - T - B, base = T + ph;
  const X = (p: number) => L + ((p - x0) / (x1 - x0)) * pw;
  const Y = (v: number) => T + ph * (1 - v / yMax);
  const path = (rows: Row[], k: number) => rows.map((r, i) => `${i ? "L" : "M"}${X(r.export_rp_kwh).toFixed(1)},${Y(r.saving_pct_of_net_bill[k]).toFixed(1)}`).join(" ");
  const band = `${path(withD, 2)} ${[...withD].reverse().map((r) => `L${X(r.export_rp_kwh).toFixed(1)},${Y(r.saving_pct_of_net_bill[0]).toFixed(1)}`).join(" ")}Z`;
  const yTicks = Array.from({ length: yMax / 2 + 1 }, (_, i) => i * 2);
  const marker = (r: Row | undefined, text: string, anchor: "start" | "end") => r && (
    <g>
      <line x1={X(r.export_rp_kwh)} x2={X(r.export_rp_kwh)} y1={T - 8} y2={base} stroke="#a1a1aa" strokeDasharray="3 3" />
      <text x={X(r.export_rp_kwh) + (anchor === "start" ? 4 : -4)} y={T - 12} textAnchor={anchor} fontSize={11.5} fill={MUTED}>{text}</text>
    </g>
  );
  return (
    <div ref={ref} className="space-y-2">
      <ul className="flex flex-wrap gap-x-5 gap-y-1 text-sm text-zinc-700">
        <li className="flex items-center gap-2"><span aria-hidden className="inline-block h-[3px] w-5 rounded" style={{ background: SHARED }} />with the {discounts[0]}&nbsp;% grid-fee discount</li>
        <li className="flex items-center gap-2"><span aria-hidden className="inline-block h-3 w-5 rounded-sm" style={{ background: SHARED, opacity: 0.18 }} />its middle 90&nbsp;% of communities</li>
        <li className="flex items-center gap-2"><span aria-hidden className="inline-block w-5 border-t-2 border-dashed" style={{ borderColor: "#a1a1aa" }} />without the discount</li>
      </ul>
      {w > 0 && (
        <svg width={w} height={H} role="img" className="block"
          aria-label={`Saving with the ${discounts[0]} % grid-fee discount: ${withD.map((r) => `${fmt(r.saving_pct_of_net_bill[1], 1)} % at ${r.export_rp_kwh} Rp/kWh`).join(", ")}. Without the discount: ${without.map((r) => `${fmt(r.saving_pct_of_net_bill[1], 1)} %`).join(", ")}.`}>
          {yTicks.map((t) => (
            <g key={t}>
              <line x1={L} x2={L + pw} y1={Y(t)} y2={Y(t)} stroke={t === 0 ? "#a1a1aa" : GRIDLINE} />
              <text x={L - 7} y={Y(t) + 4} textAnchor="end" fontSize={11} fill={MUTED}>{t}{t === yMax ? " %" : ""}</text>
            </g>
          ))}
          {withD.map((r) => <text key={r.export_rp_kwh} x={X(r.export_rp_kwh)} y={base + 16} textAnchor="middle" fontSize={11} fill={MUTED}>{r.export_rp_kwh}</text>)}
          <text x={L + pw} y={base + 33} textAnchor="end" fontSize={11} fill={MUTED}>export price, Rp/kWh</text>
          {marker(ekzMin, narrow ? "EKZ minimum" : "EKZ 2026 minimum", "end")}
          {marker(ekzBonus, narrow ? "+ bonus" : "+ full origin bonus", "start")}
          <path d={band} fill={SHARED} fillOpacity={0.13} />
          <path d={path(without, 1)} fill="none" stroke="#a1a1aa" strokeWidth={1.8} strokeDasharray="5 4" />
          <path d={path(withD, 1)} fill="none" stroke={SHARED} strokeWidth={2.6} strokeLinejoin="round" />
          {withD.map((r, i) => {
            const isRef = r === ref8;
            const edge = i === 0 ? "start" : i === withD.length - 1 ? "end" : "middle";
            return (
              <g key={r.export_rp_kwh}>
                <circle cx={X(r.export_rp_kwh)} cy={Y(r.saving_pct_of_net_bill[1])} r={isRef ? 6 : 4} fill={isRef ? SHARED : "#fff"} stroke={SHARED} strokeWidth={2} />
                <text x={X(r.export_rp_kwh) + (edge === "start" ? 2 : edge === "end" ? -2 : 0)} y={Y(r.saving_pct_of_net_bill[1]) - 11} textAnchor={edge} fontSize={isRef ? 13 : 12} fontWeight={isRef ? 700 : 500} fill="#18181b" stroke="#fff" strokeWidth={4} paintOrder="stroke">{fmt(r.saving_pct_of_net_bill[1], 1)}</text>
              </g>
            );
          })}
        </svg>
      )}
    </div>
  );
}

