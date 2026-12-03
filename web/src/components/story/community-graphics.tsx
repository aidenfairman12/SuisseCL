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

/** One home, drawn upright and centred on (cx, cy): a house with its heat pump (orange) and, for half of them, a solar roof. */
function HouseIcon({ cx, cy, solar }: { cx: number; cy: number; solar: boolean }) {
  return (
    <g>
      <rect x={cx - 9} y={cy - 3} width={18} height={14} rx={1} fill="#fff" stroke="#b9b9c0" strokeWidth={1} />
      <polygon points={`${cx - 11.5},${cy - 2} ${cx},${cy - 12.5} ${cx + 11.5},${cy - 2}`} fill="#e7e7ea" stroke="#b9b9c0" strokeWidth={1} strokeLinejoin="round" />
      {solar && <polygon points={`${cx + 1.6},${cy - 10.4} ${cx + 9.6},${cy - 3.2} ${cx + 7.4},${cy - 1.2} ${cx - 0.6},${cy - 8.4}`} fill={SOLAR} />}
      <rect x={cx - 2} y={cy + 4} width={4} height={7} fill="#d4d4d8" />
      <rect x={cx + 10} y={cy + 5.5} width={4.5} height={5.5} rx={0.5} fill={HEAT} />
    </g>
  );
}

/** How a local electricity community works: homes around the local grid; solar flows in, the shared part flows out to neighbours,
 *  the rest is sold to and bought from the utility. The donut splits the solar fed in over a year. */
function RingSvg({ d, vertical, className }: { d: LegData; vertical: boolean; className: string }) {
  const homes = d.setting.homes, withSolar = Math.round(homes * d.setting.pv_share);
  const flags = solarFlags(homes, withSolar);
  const shared = d.chart_mismatch.bars.find((b) => b.name === "exchanged at 15 min")?.median ?? 0;
  const RH = 168, IN = 66, OUT = RH - 22, SCALE = 1.22;
  // Wide screens: the utility sits to the right of the ring; phones: below it, so the ring can use the full width.
  const C = vertical ? { x: 214, y: 210 } : { x: 212, y: 214 };
  const W = vertical ? 428 : 600, H = vertical ? 566 : 428;
  const gapDeg = vertical ? 90 : 0;
  const ang = (k: number) => ((gapDeg + 12 + (k * 336) / (homes - 1)) * Math.PI) / 180;
  const at = (a: number, r: number) => ({ x: C.x + r * Math.cos(a), y: C.y + r * Math.sin(a) });
  const arc = (r: number, a0: number, a1: number) => {
    const p0 = at(a0, r), p1 = at(a1, r);
    return `M${p0.x.toFixed(2)},${p0.y.toFixed(2)} A${r},${r} 0 ${a1 - a0 > Math.PI ? 1 : 0} 1 ${p1.x.toFixed(2)},${p1.y.toFixed(2)}`;
  };
  const top = -Math.PI / 2, cut = top + (2 * Math.PI * shared) / 100, gap = 0.06;
  const box = vertical ? { x: C.x - 42, y: 500, w: 84, h: 46 } : { x: 486, y: C.y - 23, w: 84, h: 46 };
  // the two lines to the utility: sold (solar, outward) and bought (grid, inward), 6 px either side of the axis
  const o = (side: number) => (vertical ? { x: C.x + side * 6, y: 0 } : { x: 0, y: C.y + side * 6 });
  const sold = vertical ? { x1: o(-1).x, y1: C.y + IN, x2: o(-1).x, y2: box.y } : { x1: C.x + IN, y1: o(-1).y, x2: box.x, y2: o(-1).y };
  const bought = vertical ? { x1: o(1).x, y1: box.y, x2: o(1).x, y2: C.y + IN } : { x1: box.x, y1: o(1).y, x2: C.x + IN, y2: o(1).y };
  const mid = vertical ? (C.y + RH + 18 + box.y) / 2 : 0;
  const pill = (a: number, text: string, colour: string, ink: string) => {
    const p = at(a, 104), w = text.length * 7 + 22;
    return (
      <g>
        <rect x={p.x - w / 2} y={p.y - 13} width={w} height={26} rx={13} fill="#fff" stroke={colour} strokeWidth={1.5} />
        <text x={p.x} y={p.y + 4.5} textAnchor="middle" fontSize={13} fontWeight={600} fill={ink}>{text}</text>
      </g>
    );
  };
  return (
    <svg viewBox={`0 0 ${W} ${H}`} className={className} role="img"
      aria-label={`${homes} homes around the local grid, ${withSolar} with solar. Solar flows into the grid; ${fmt(shared, 0)} % of it is used by neighbours in the same quarter-hour, the rest is sold to the utility.`}>
      <circle cx={C.x} cy={C.y} r={RH + 34} fill="#f6f6f7" />
      {flags.map((solar, k) => {
        const a = ang(k), p0 = at(a, OUT), p1 = at(a, IN);
        const [from, to] = solar ? [p0, p1] : [p1, p0];
        return (
          <g key={k}>
            <line x1={p0.x} y1={p0.y} x2={p1.x} y2={p1.y} stroke="#e6e6e9" strokeWidth={1.2} />
            <line x1={from.x} y1={from.y} x2={to.x} y2={to.y} stroke={solar ? SOLAR : SHARED} strokeWidth={3.2}
              className="suissecl-flow" style={{ animationDelay: `${-((k * 7) % 13) * 0.19}s` }} />
          </g>
        );
      })}
      {[sold, bought].map((l, i) => <line key={`b${i}`} {...l} stroke="#e6e6e9" strokeWidth={1.2} />)}
      <line {...sold} stroke={SOLAR} strokeWidth={3.2} className="suissecl-flow" />
      <line {...bought} stroke={DRAWN} strokeWidth={3.2} className="suissecl-flow" />
      {vertical ? (
        <>
          <text x={C.x - 16} y={mid + 4} textAnchor="end" fontSize={13} fill={MUTED}>sold</text>
          <text x={C.x + 16} y={mid + 4} textAnchor="start" fontSize={13} fill={MUTED}>bought</text>
        </>
      ) : (
        <>
          <text x={443} y={C.y - 15} textAnchor="middle" fontSize={12.5} fill={MUTED}>sold</text>
          <text x={443} y={C.y + 27} textAnchor="middle" fontSize={12.5} fill={MUTED}>bought</text>
        </>
      )}
      <rect x={box.x} y={box.y} width={box.w} height={box.h} rx={12} fill="#fff" stroke="#c9c9cf" strokeWidth={1} />
      <text x={box.x + box.w / 2} y={box.y + box.h / 2 + 5} textAnchor="middle" fontSize={14} fontWeight={600} fill={INK}>utility</text>
      <path d={arc(50, top + gap / 2, cut - gap / 2)} fill="none" stroke={SHARED} strokeWidth={12} strokeLinecap="round" />
      <path d={arc(50, cut + gap / 2, top + 2 * Math.PI - gap / 2)} fill="none" stroke={SOLAR_FILL} strokeWidth={12} strokeLinecap="round" />
      <circle cx={C.x} cy={C.y} r={39} fill="#fff" />
      <text x={C.x} y={C.y - 2} textAnchor="middle" fontSize={13.5} fontWeight={600} fill={INK}>local</text>
      <text x={C.x} y={C.y + 14} textAnchor="middle" fontSize={13.5} fontWeight={600} fill={INK}>grid</text>
      {pill((top + cut) / 2, `${fmt(shared, 0)} % shared`, SHARED, "#0f5f57")}
      {pill((cut + top + 2 * Math.PI) / 2, `${fmt(100 - shared, 0)} % sold`, SOLAR, "#7a5304")}
      {flags.map((solar, k) => {
        const p = at(ang(k), RH);
        return <g key={k} transform={`translate(${p.x.toFixed(2)} ${(p.y + 1).toFixed(2)}) scale(${SCALE})`}><HouseIcon cx={0} cy={0} solar={solar} /></g>;
      })}
    </svg>
  );
}

/** The ring, laid out wide on larger screens and tall on phones. */
export function SharingRing({ d }: { d: LegData }) {
  return (
    <div>
      <RingSvg d={d} vertical={false} className="hidden h-auto w-full sm:block" />
      <RingSvg d={d} vertical className="mx-auto block h-auto w-full max-w-[26rem] sm:hidden" />
    </div>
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
  // the headline basis (EKZ's 2026 tariff, D-068) when the data has it, else the earlier 2023-tariff block
  const blk = d.sensitivity_export_price_2026_tariff ?? d.sensitivity_export_price;
  const by = (disc: number) => blk.rows.filter((r) => r.discount_pct === disc).sort((a, b) => a.export_rp_kwh - b.export_rp_kwh);
  const discounts = [...new Set(blk.rows.map((r) => r.discount_pct))].sort((a, b) => b - a);
  const withD = by(discounts[0]), without = by(0);
  const ref8 = withD.find((r) => r.case.startsWith("reference"));
  const ekzMin = withD.find((r) => r.case.startsWith("EKZ 2026 minimum"));
  const ekzBonus = withD.find((r) => r.case.includes("HKN"));
  // EKZ's 2026 payment, averaged over the year's exports: a strip from the lowest to the highest case for the unpublished last quarter.
  const w26 = (blk.ekz_2026?.rows ?? []).filter((r) => r.discount_pct === discounts[0]).map((r) => r.export_weighted_rp_kwh[1]);
  const strip = w26.length ? [Math.min(...w26), Math.max(...w26)] : null;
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
          aria-label={`Saving with the ${discounts[0]} % grid-fee discount: ${withD.map((r) => `${fmt(r.saving_pct_of_net_bill[1], 1)} % at ${r.export_rp_kwh} Rp/kWh`).join(", ")}. Without the discount: ${without.map((r) => `${fmt(r.saving_pct_of_net_bill[1], 1)} %`).join(", ")}.${strip ? ` EKZ's 2026 payment averages ${fmt(strip[0], 1)} to ${fmt(strip[1], 1)} Rp/kWh.` : ""}`}>
          {yTicks.map((t) => (
            <g key={t}>
              <line x1={L} x2={L + pw} y1={Y(t)} y2={Y(t)} stroke={t === 0 ? "#a1a1aa" : GRIDLINE} />
              <text x={L - 7} y={Y(t) + 4} textAnchor="end" fontSize={11} fill={MUTED}>{t}{t === yMax ? " %" : ""}</text>
            </g>
          ))}
          {withD.map((r) => <text key={r.export_rp_kwh} x={X(r.export_rp_kwh)} y={base + 16} textAnchor="middle" fontSize={11} fill={MUTED}>{r.export_rp_kwh}</text>)}
          <text x={L + pw} y={base + 33} textAnchor="end" fontSize={11} fill={MUTED}>export price, Rp/kWh</text>
          {strip && (
            <g>
              <rect x={X(strip[0])} y={T - 8} width={Math.max(3, X(strip[1]) - X(strip[0]))} height={base - T + 8} fill="#a1a1aa" fillOpacity={0.2} />
              <text x={(X(strip[0]) + X(strip[1])) / 2} y={T - 12} textAnchor="middle" fontSize={11.5} fill={MUTED}>{narrow ? "2026" : "EKZ 2026"}</text>
            </g>
          )}
          {marker(ekzMin, narrow ? "minimum" : "EKZ minimum", "end")}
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

