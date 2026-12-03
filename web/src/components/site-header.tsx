"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { SearchButton } from "./search";
import { MAIN, parentOf } from "@/lib/nav";
import { cn } from "@/lib/utils";

/** The menu: the two studies, Methods and Audit. Detail pages light up the page they belong to. */
export function SiteHeader() {
  const pathname = usePathname();
  const parent = parentOf(pathname)?.href;
  const isOn = (href: string) => (href === "/" ? pathname === "/" : pathname.startsWith(href) || parent === href);
  return (
    <header className="sticky top-0 z-40 border-b bg-background/90 backdrop-blur">
      <div className="mx-auto flex max-w-[1400px] flex-wrap items-center gap-x-3 gap-y-1.5 px-4 py-2.5">
        <Link href="/" className="mr-2 font-semibold tracking-tight">SuisseCL</Link>
        <nav aria-label="Main" className="order-3 -mx-1 flex w-full gap-0.5 overflow-x-auto sm:order-none sm:mx-0 sm:w-auto sm:gap-1">
          {MAIN.map((l) => (
            <Link key={l.href} href={l.href} title={l.hint} aria-current={isOn(l.href) ? "page" : undefined}
              className={cn("shrink-0 rounded-md px-2 py-1.5 text-sm max-[359px]:px-1.5 max-[359px]:text-[13px] sm:px-2.5 text-zinc-600 transition-colors hover:bg-muted hover:text-zinc-900", isOn(l.href) && "bg-muted font-medium text-zinc-900")}>
              {l.short ? <><span className="sm:hidden">{l.short}</span><span className="hidden sm:inline">{l.label}</span></> : l.label}
            </Link>
          ))}
        </nav>
        <div className="ml-auto"><SearchButton /></div>
      </div>
    </header>
  );
}
