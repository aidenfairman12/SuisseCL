"use client";
import Link from "next/link";
import { useEffect } from "react";
import { useRouter } from "next/navigation";

/** A page that moved: sends the visitor on (meta refresh without JavaScript, router.replace with it) and links the new place. */
export function Redirect({ to, label }: { to: string; label: string }) {
  const router = useRouter();
  useEffect(() => router.replace(to), [router, to]);
  return (
    <>
      <meta httpEquiv="refresh" content={`0;url=${to}`} />
      <p className="text-sm text-muted-foreground">This page has moved: <Link href={to} className="text-blue-700 hover:underline">{label}</Link>.</p>
    </>
  );
}
