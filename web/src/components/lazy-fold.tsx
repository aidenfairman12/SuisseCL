"use client";
import { useEffect, useState, type ReactNode } from "react";

/** A closed section that renders (and loads the data of) its content only when opened; opens itself when the address ends in #id. */
export function LazyFold({ id, title, hint, children }: { id: string; title: string; hint?: string; children: ReactNode }) {
  const [open, setOpen] = useState(false);
  useEffect(() => {
    const check = () => { if (window.location.hash === `#${id}`) setOpen(true); };
    check();
    window.addEventListener("hashchange", check);
    return () => window.removeEventListener("hashchange", check);
  }, [id]);
  return (
    <details id={id} open={open} onToggle={(e) => setOpen((e.currentTarget as HTMLDetailsElement).open)} className="group scroll-mt-20 rounded-xl border bg-card">
      <summary className="flex cursor-pointer list-none items-baseline gap-3 p-4 marker:hidden">
        <span aria-hidden className="inline-block w-3 text-muted-foreground transition-transform group-open:rotate-90">›</span>
        <span>
          <span className="font-medium">{title}</span>
          {hint && <span className="block text-sm text-muted-foreground">{hint}</span>}
        </span>
      </summary>
      {open && <div className="border-t p-4">{children}</div>}
    </details>
  );
}
