"use client";
// Building blocks shared by the two study pages (the home page and the six-building district): headings, text, how-known tags,
// a plain bar chart and a definition list. Numbers are always passed in from bundle data; nothing here holds a fact.
import type { ReactNode } from "react";
import { fmt } from "@/components/phase-b/shared";
import { useBundle } from "@/lib/bundle";
import { PALETTE } from "@/lib/palette";
import { cn } from "@/lib/utils";

export type Kind = "measured" | "modeled" | "synthetic" | "assumed";
const CLASS: Record<Kind, string> = { measured: "measured", modeled: "modeled", synthetic: "synthetic", assumed: "assumption" };

/** How a number is known, with the provenance colour the audit uses for that class. */
export function Tag({ kind, children }: { kind: Kind; children: ReactNode }) {
  const { colours } = useBundle();
  return (
    <span className="inline-flex items-center gap-1.5 rounded-full border border-zinc-200 bg-white px-2.5 py-0.5 text-xs text-zinc-700">
      <span aria-hidden className="size-1.5 shrink-0 rounded-full" style={{ background: colours[CLASS[kind]] ?? PALETTE.muted }} />
      {children}
    </span>
  );
}

export const Tags = ({ children }: { children: ReactNode }) => <p className="flex flex-wrap gap-1.5">{children}</p>;
export const H2 = ({ children }: { children: ReactNode }) => <h2 className="max-w-3xl text-2xl font-semibold leading-snug tracking-tight">{children}</h2>;
export const P = ({ children, className }: { children: ReactNode; className?: string }) => <p className={cn("max-w-2xl text-[17px] leading-relaxed text-zinc-700", className)}>{children}</p>;
export const Small = ({ children }: { children: ReactNode }) => <p className="max-w-2xl text-sm leading-relaxed text-zinc-500">{children}</p>;
export const Placeholder = ({ h = "h-40" }: { h?: string }) => <div className={cn("max-w-3xl rounded-xl bg-zinc-100", h)} aria-hidden />;

export type BarRow = { label: ReactNode; value: number; lo?: number; colour: string; strong?: boolean };

/** One horizontal bar per row on a shared scale from zero to `max`. With `lo`, the bar is solid up to `lo` and paler up to
 *  `value`, for a range (for example across climates); the label then reads "lo–value". */
export function Bars({ rows, max, unit, digits = 1, format = fmt }: { rows: BarRow[]; max: number; unit: string; digits?: number; format?: (v: number, d: number) => string }) {
  const label = (r: BarRow) => {
    const hi = format(r.value, digits);
    if (r.lo == null) return hi;
    const lo = format(r.lo, digits);
    return lo === hi ? hi : `${lo}–${hi}`;
  };
  return (
    <ul className="space-y-2.5">
      {rows.map((r, i) => (
        <li key={i} className="grid grid-cols-[1fr_auto] items-center gap-x-3 gap-y-1 sm:grid-cols-[15rem_1fr_8.5rem]">
          <span className={cn("text-sm leading-tight text-zinc-700", r.strong && "font-semibold text-zinc-900")}>{r.label}</span>
          <span className="relative order-3 col-span-2 h-3 overflow-hidden rounded-sm bg-zinc-100 sm:order-none sm:col-span-1" aria-hidden>
            <span className="absolute inset-y-0 left-0 rounded-sm opacity-40" style={{ width: `${Math.max(1, (100 * r.value) / max)}%`, background: r.colour }} />
            <span className="absolute inset-y-0 left-0 rounded-sm" style={{ width: `${Math.max(1, (100 * (r.lo ?? r.value)) / max)}%`, background: r.colour }} />
          </span>
          <span className={cn("text-right text-sm tabular-nums text-zinc-700", r.strong && "font-semibold text-zinc-900")}>{label(r)}{" "}{unit}</span>
        </li>
      ))}
    </ul>
  );
}

/** Bold term on the left, explanation on the right; stacks on phones. `cols` sets the term column on wider screens. */
export function DefList({ items, cols = "sm:grid-cols-[14rem_1fr]" }: { items: [string, ReactNode][]; cols?: string }) {
  return (
    <dl className="max-w-3xl divide-y divide-zinc-200 border-y border-zinc-200">
      {items.map(([t, body]) => (
        <div key={t} className={cn("grid gap-1 py-4 sm:gap-6", cols)}>
          <dt className="font-semibold text-zinc-900">{t}</dt>
          <dd className="leading-relaxed text-zinc-700">{body}</dd>
        </div>
      ))}
    </dl>
  );
}
