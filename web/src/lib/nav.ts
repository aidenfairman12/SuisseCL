// Navigation shared by the header, the page headers and the earlier study's list of detail pages.
export type NavItem = { href: string; label: string; hint: string; short?: string };

/** The earlier study, named for what it is; the menu calls it "Earlier study" so the order of the two studies is clear. */
export const DISTRICT: NavItem = { href: "/district/", label: "Six-building district", hint: "the earlier study: heating, solar, control and a warmer climate" };

/** The menu: the community study, the earlier study, how the project was built, and where every number comes from. */
export const MAIN: NavItem[] = [
  { href: "/", label: "Energy community", short: "Community", hint: "what sharing solar is worth to real heat-pump homes" },
  { ...DISTRICT, label: "Earlier study", hint: "the six-building district: heating, solar, control and a warmer climate" },
  { href: "/methods/", label: "Methods", hint: "data, model and how the project was built" },
  { href: "/audit/", label: "Audit", hint: "where every number comes from, and its known limits" },
];

/** Detail pages, not in the menu: each is linked from the page it belongs to and names it in its header. */
export const DETAILS: { parent: NavItem; items: NavItem[] }[] = [
  { parent: DISTRICT, items: [
    { href: "/scenarios/", label: "Scenarios", hint: "solar, battery, building and price assumptions, and what an ideal controller could save" },
    { href: "/controllers/", label: "Controllers", hint: "how close real controllers get to the ideal saving" },
    { href: "/climate/", label: "Climate", hint: "the warmer weather years and the heat-wave week" },
    { href: "/cooling/", label: "Cooling", hint: "warming and cooling levels across the district" },
    { href: "/houses/", label: "Houses", hint: "what cooling adds per building and what reaches the grid" },
    { href: "/explorer/", label: "Explorer", hint: "pick a climate, a cooling level and a controller" },
  ] },
];

/** The page that a detail page belongs to, if any. */
export function parentOf(pathname: string): NavItem | null {
  const p = pathname.endsWith("/") ? pathname : `${pathname}/`;
  return DETAILS.find((g) => g.items.some((i) => i.href === p))?.parent ?? null;
}
