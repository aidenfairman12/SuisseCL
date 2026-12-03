"use client";
import Link from "next/link";
import { DETAILS } from "@/lib/nav";

export function DistrictDetails() {
  const g = DETAILS[0];
  return (
    <section className="space-y-4" id="details">
      <h2 className="text-2xl font-semibold tracking-tight">The full results</h2>
      <p className="max-w-3xl text-base text-muted-foreground">Each finding above has a page with every number behind it.</p>
      <ul className="grid gap-x-8 gap-y-3 sm:grid-cols-2 lg:grid-cols-3">
        {g.items.map((p) => (
          <li key={p.href}><Link href={p.href} className="font-medium text-blue-700 hover:underline">{p.label}</Link><div className="text-sm text-muted-foreground">{p.hint}</div></li>
        ))}
      </ul>
    </section>
  );
}
