/**
 * The picture keys of the farm buildings (note 137 F6a), in the glimpse sheet
 * `art/buildings/farm-buildings-<season>`. Spring keys; `glimpseKey` swaps the season.
 * Anchors are the bottom centre foot; the `-open` pictures show a hatch or door open.
 */
export type CoopTier = "coop" | "big" | "deluxe";
export type BarnTier = "barn" | "big" | "deluxe";
export type CabinKind = "log" | "stone" | "plank";
export type SiteOf = "coop" | "barn" | "stable" | "silo";

const tierPart = (t: string, base: string): string =>
  t === base ? "" : `-${t}`;

/** The coop picture: tier 1 `coop`, then `big` and `deluxe`; `open` shows the hatches up. */
export const coopLookKey = (
  tier: CoopTier,
  open: boolean,
  season = "spring",
): string =>
  `building-coop${tierPart(tier, "coop")}${open ? "-open" : ""}-${season}`;

/** The barn picture: tier 1 `barn`, then `big` and `deluxe`. */
export const barnLookKey = (
  tier: BarnTier,
  open: boolean,
  season = "spring",
): string =>
  `building-barn${tierPart(tier, "barn")}${open ? "-open" : ""}-${season}`;

export const siloLookKey = (season = "spring"): string =>
  `building-silo-${season}`;

export const stableLookKey = (season = "spring"): string =>
  `building-stable-${season}`;

/** The cabin picture by kind and house tier 0 to 3 (tier 3 draws the tier 2 picture). */
export const cabinLookKey = (
  kind: CabinKind,
  tier: 0 | 1 | 2 | 3,
  season = "spring",
): string =>
  `building-cabin-${kind}${tier === 0 ? "" : tier === 1 ? "-t1" : "-t2"}-${season}`;

/** The building site picture of the building under way. */
export const siteLookKey = (of: SiteOf, season = "spring"): string =>
  `site-${of}-${season}`;
