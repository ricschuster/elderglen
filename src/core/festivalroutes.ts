import { dateOf } from "./calendar";
import data from "../content/festival-spots.json";
import { maps } from "../content/maps";
import { festivalDayToday, festivalToday, type Festival } from "./festivals";
import {
  parseTime,
  resolvePlace,
  whereAt,
  type DayContext,
  type Villager,
} from "./villagers";

/**
 * The festival route layer (note 82, note 79 "festival" spot). Pure: where a
 * person is on a festival day is a function of the festival, the time and, for
 * the Hat Parade, when the player joined. Content lives in
 * `src/content/festival-spots.json`. Every tile and number is a placeholder.
 */

export type Tile = readonly [number, number];
/** The way a figure looks. */
export type Look = "up" | "down" | "left" | "right";

/** One festival's layout on its map (a variant of the map through a `when` condition, note 81). */
export interface FestivalLayout {
  /** The festival id, with `@hall` for the Midwinter Feast in the hall. */
  key: string;
  map: string;
  /** The map layer condition that shows this layout, or null when the map is only the festival's. */
  hold: string | null;
  /** The eight player start tiles (note 81 decision 12). */
  starts: readonly Tile[];
  /** One standing tile per person (the note 79 festival spot). */
  spots: Readonly<Record<string, Tile>>;
  /**
   * An evening festival's stay per person, as `[from, to)` minutes (the Night
   * Market, note 14). A person with a window stands at their spot only inside
   * it; everyone else, and every day festival, stands from opening to the end.
   */
  windows: Readonly<Record<string, readonly [number, number]>>;
  /** Which way a person looks at their spot; down, to the player, when not given. */
  looks: Readonly<Record<string, Look>>;
  /** People who sit on a prop (a bench) rather than stand on free ground. */
  seated: readonly string[];
  /** Hedge niches cut for Hollow Eve, odd year. */
  niches: readonly Tile[];
  /** Tiles kept clear of props and people (doors, hand-in spots, the launch line). */
  keepClear: readonly Tile[];
  holes: readonly Tile[];
  hunt?: SeedHunt;
}

/** The Seedswap hunt (Stardew's egg hunt): packet tiles by year parity. */
export interface SeedHunt {
  seconds: number;
  /** Packets that win, for one player. */
  win: number;
  /** Latest minute to start, so it ends before closing. */
  lastStart: number;
  odd: readonly Tile[];
  even: readonly Tile[];
}

interface RawLayout {
  map: string;
  hold: string | null;
  starts: number[][];
  spots: Record<string, number[]>;
  windows?: Record<string, string[]>;
  looks?: Record<string, Look>;
  seated?: string[];
  niches?: number[][];
  keepClear?: number[][];
  holes?: number[][];
  hunt?: {
    seconds: number;
    win: number;
    lastStart: number;
    odd: number[][];
    even: number[][];
  };
}

const tiles = (a: number[][] | undefined): Tile[] =>
  (a ?? []).map((t) => [t[0]!, t[1]!] as const);

export const LAYOUTS: readonly FestivalLayout[] = Object.entries(
  data.festivals as Record<string, RawLayout>,
).map(([key, r]) => ({
  key,
  map: r.map,
  hold: r.hold,
  starts: tiles(r.starts),
  spots: Object.fromEntries(
    Object.entries(r.spots).map(([id, t]) => [id, [t[0]!, t[1]!] as const]),
  ),
  windows: Object.fromEntries(
    Object.entries(r.windows ?? {}).map(([id, w]) => [
      id,
      [parseTime(w[0]!), parseTime(w[1]!)] as const,
    ]),
  ),
  looks: r.looks ?? {},
  seated: r.seated ?? [],
  niches: tiles(r.niches),
  keepClear: tiles(r.keepClear),
  holes: tiles(r.holes),
  ...(r.hunt
    ? {
        hunt: {
          seconds: r.hunt.seconds,
          win: r.hunt.win,
          lastStart: r.hunt.lastStart,
          odd: tiles(r.hunt.odd),
          even: tiles(r.hunt.even),
        },
      }
    : {}),
}));

/** The layout a festival uses, given whether the hall is restored (the Midwinter Feast moves into it). */
export function festivalLayout(
  f: Festival,
  hallRestored = false,
  year = 1,
): FestivalLayout | undefined {
  const key =
    f.evenYear && year % 2 === 0
      ? `${f.id}@even`
      : f.placeUpgrade && hallRestored
        ? `${f.id}@hall`
        : f.id;
  return LAYOUTS.find((l) => l.key === key);
}

/** The map conditions to hold on a game day so today's festival layout shows. Empty on other days. */
export function festivalHolds(day: number, hallRestored = false): string[] {
  const f = festivalDayToday(day);
  const hold = f && festivalLayout(f, hallRestored, dateOf(day).year)?.hold;
  return hold ? [hold] : [];
}

/** Everyone who goes to the festival, in the order of the layout. */
export const attendees = (l: FestivalLayout): string[] => Object.keys(l.spots);

/** Minutes since midnight when a person goes home from every festival (Hester, bedtime, decision 6). */
export const LEAVES: Readonly<Record<string, number>> = {
  hester: parseTime(data.hesterLeaves),
};

/** The rival who wins when the player fails the contest (decided 2026-11-12). */
export const RIVALS: Readonly<Record<string, string>> = {
  "seedswap-fair": "linnet",
  frostday: "rushie",
};

/** Festivals that end, and send the player home, after their main event (decided 2026-11-12). */
export const ENDS_AFTER_MAIN_EVENT: readonly string[] = [
  "seedswap-fair",
  "frostday",
];

export const endsAfterMainEvent = (f: Festival): boolean =>
  ENDS_AFTER_MAIN_EVENT.includes(f.id);

// ---- the Hat Parade march (note 82, auto-play)

/** The line, from the head: Cuthbert, the four children, then the other 17. */
export const PARADE_LINE: readonly string[] = [
  "cuthbert",
  "fitch",
  "wren",
  "pim",
  "toby",
  "hattie",
  "podge",
  "linnet",
  "thistle",
  "odette",
  "dorrie",
  "alder",
  "tilda",
  "rufus",
  "bramwell",
  "aurelle",
  "dunmar",
  "cordelia",
  "barnaby",
  "walter",
  "aldreth",
  "hester",
];

/** The player marches at the tail, behind the last villager. */
export const PARADE_TAIL = PARADE_LINE.length;

/** The out lane west to the turn, across, and the back lane east: the two rows of the bridge's deck. */
export const PARADE_PATH: readonly Tile[] = [
  [64, 61],
  [48, 61],
  [48, 60],
  [64, 60],
];

/** The march starts at 14:00 (placeholder, note 82). */
export const PARADE_START = 14 * 60;
/** A player who arrives after 14:30 cannot join at the tail and only sees the march (owner, 2026-11-12). */
export const PARADE_JOIN_CUTOFF = 14 * 60 + 30;
/** Game minutes between one marcher and the next reaching the square mouth. */
export const PARADE_STAGGER = 1;
/** Game minutes per tile while marching (slow) and while walking to or from the line. */
export const MARCH_MIN_PER_TILE = 1;
export const WALK_MIN_PER_TILE = 0.5;

const manhattan = (a: Tile, b: Tile): number =>
  Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]);

/**
 * The start minute of each lap of the march. One lap at 14:00, or, when the
 * player joins late (after 14:00), one extra lap that starts once the player
 * is at the tail and the first lap is over (decided 2026-11-12: the villagers
 * do one extra lap so nobody misses it). The player joins at the tail.
 */
export function paradeLaps(joinedAt?: number, start = PARADE_START): number[] {
  if (joinedAt === undefined || joinedAt <= start) return [start];
  if (joinedAt > PARADE_JOIN_CUTOFF) return [start];
  const firstEnd = start + paradeLapMinutes(PARADE_TAIL, PARADE_PATH[0]!);
  return [start, Math.max(joinedAt, firstEnd)];
}

/** Game minutes from the lap start until marcher `index` is back, for a stand tile. */
export function paradeLapMinutes(index: number, stand: Tile): number {
  const steps = paradeSteps(stand, index, 0);
  return steps[steps.length - 1]!.t;
}

export interface Step {
  t: number;
  p: Tile;
}

/** The ground people cross to and from the line: the square, its green and the street's mouth. */
const PARADE_GROUND = { x: 62, y: 54, w: 24, h: 24 };
/** What a step onto a tile someone stands on costs, against 1 for a free one: people go round each other. */
const STAND_COST = 4;
/** A small price on a corner, so that a way runs straight where it can. */
const TURN_COST = 0.01;
const STEPS: readonly Tile[] = [
  [-1, 0],
  [0, -1],
  [0, 1],
  [1, 0],
];
const ways = new Map<string, readonly Tile[]>();

/**
 * The corners of the way from a tile on the square to the head or the end of the lanes, round what stands
 * there on the day. Straight there when no way is open. The same for everyone in a session.
 */
function wayTo(stand: Tile, mouth: Tile): readonly Tile[] {
  const id = `${stand}|${mouth}`;
  const known = ways.get(id);
  if (known) return known;
  const layout = LAYOUTS.find((l) => l.key === "hat-parade")!;
  const day = maps.getWith(layout.map, new Set([layout.hold!]));
  const people = new Set(Object.values(layout.spots).map(String));
  const { x: x0, y: y0, w, h } = PARADE_GROUND;
  // A place is a tile and the way it was entered by, so that corners can cost a little.
  type Place = { at: Tile; dir: number; cost: number; from?: Place };
  const best = new Map<string, number>();
  const open: Place[] = [{ at: stand, dir: -1, cost: 0 }];
  let end: Place | undefined;
  while (open.length > 0) {
    let k = 0;
    for (let i = 1; i < open.length; i++)
      if (open[i]!.cost < open[k]!.cost) k = i;
    const p = open.splice(k, 1)[0]!;
    if (p.at[0] === mouth[0] && p.at[1] === mouth[1]) {
      end = p;
      break;
    }
    STEPS.forEach(([dx, dy], dir) => {
      const at: Tile = [p.at[0] + dx, p.at[1] + dy];
      if (at[0] < x0 || at[0] >= x0 + w || at[1] < y0 || at[1] >= y0 + h)
        return;
      if (day.isBlocked(at[0], at[1])) return;
      const cost =
        p.cost +
        (people.has(String(at)) ? STAND_COST : 1) +
        (p.dir !== -1 && p.dir !== dir ? TURN_COST : 0);
      const key = `${at}|${dir}`;
      if (cost >= (best.get(key) ?? Infinity)) return;
      best.set(key, cost);
      open.push({ at, dir, cost, from: p });
    });
  }
  const way: Tile[] = [mouth];
  for (let p = end; p?.from; p = p.from)
    if (p.from.dir !== p.dir) way.unshift(p.from.at);
  if (!end) way.unshift(stand);
  ways.set(id, way);
  return way;
}

/** The timed waypoints of marcher `index` for the lap that starts at `lapStart`. */
export function paradeSteps(
  stand: Tile,
  index: number,
  lapStart: number,
): Step[] {
  const mouth = PARADE_PATH[0]!;
  const last = PARADE_PATH[PARADE_PATH.length - 1]!;
  const there = wayTo(stand, mouth);
  const back = [...wayTo(stand, last)].reverse();
  const steps: Step[] = [{ t: 0, p: there[0]! }];
  const walk = (tiles: readonly Tile[], pace: number): void => {
    for (const p of tiles) {
      const from = steps[steps.length - 1]!;
      steps.push({ t: from.t + manhattan(from.p, p) * pace, p });
    }
  };
  walk(there.slice(1), WALK_MIN_PER_TILE);
  // The walk in is timed back from the marcher's turn at the head of the lanes.
  const late = lapStart + index * PARADE_STAGGER - steps[steps.length - 1]!.t;
  for (const s of steps) s.t += late;
  walk(PARADE_PATH.slice(1), MARCH_MIN_PER_TILE);
  walk(back.slice(1), WALK_MIN_PER_TILE);
  return steps;
}

/** The place on a timed path at a minute, between tiles too, or undefined outside it. */
export function alongExact(
  steps: readonly Step[],
  t: number,
): Tile | undefined {
  const first = steps[0]!;
  const last = steps[steps.length - 1]!;
  if (t < first.t || t > last.t) return undefined;
  for (let i = 1; i < steps.length; i++) {
    const a = steps[i - 1]!;
    const b = steps[i]!;
    if (t <= b.t) {
      const k = b.t === a.t ? 1 : (t - a.t) / (b.t - a.t);
      return [a.p[0] + (b.p[0] - a.p[0]) * k, a.p[1] + (b.p[1] - a.p[1]) * k];
    }
  }
  return last.p;
}

/** The tile on a timed path at a minute, or undefined outside it. */
export function along(steps: readonly Step[], t: number): Tile | undefined {
  const at = alongExact(steps, t);
  return at && [Math.round(at[0]), Math.round(at[1])];
}

/** Where a villager is during a festival, or undefined when their normal day applies. */
export interface FestivalWhere {
  map: string;
  x: number;
  y: number;
  state: "standing" | "marching" | "home";
  /** A marcher's place between tiles. */
  fx?: number;
  fy?: number;
  look?: Look;
}

export interface FestivalOpts {
  hallRestored?: boolean;
  /** The minute the player joined the Hat Parade, if they have. A late joiner adds a lap. */
  paradeJoinedAt?: number;
  /** The calendar year, for the even-year Hollow Eve layout. Defaults to year 1. */
  year?: number;
}

/** A person on their spot, looking the way the layout says. */
function standing(layout: FestivalLayout, id: string, at: Tile): FestivalWhere {
  const look = layout.looks[id];
  return {
    map: layout.map,
    x: at[0],
    y: at[1],
    state: "standing",
    ...(look ? { look } : {}),
  };
}

/**
 * The festival layer of the route (note 79 selection order: festival first).
 * Before the festival opens and after it ends, undefined: the normal day. From
 * opening to the end a person stands at their spot, except Hester, who goes
 * home at 20:30 (decision 6), and the Hat Parade marchers while the line moves.
 * People who are not in the layout keep their normal day.
 */
export function festivalWhere(
  v: Villager,
  f: Festival,
  t: number,
  opts: FestivalOpts = {},
): FestivalWhere | undefined {
  const layout = festivalLayout(f, opts.hallRestored, opts.year);
  const stand = layout?.spots[v.id];
  if (!layout || !stand) return undefined;
  const stay = layout.windows[v.id];
  if (stay) {
    if (t < stay[0] || t >= stay[1]) return undefined;
    return standing(layout, v.id, stand);
  }
  if (t < f.opens || t >= f.ends) return undefined;
  const leaves = LEAVES[v.id];
  if (leaves !== undefined && t >= leaves) {
    const home = resolvePlace(v.home)!;
    return { map: home.map ?? "", x: home.x, y: home.y, state: "home" };
  }
  if (f.id === "hat-parade") {
    const index = PARADE_LINE.indexOf(v.id);
    if (index >= 0)
      for (const lap of paradeLaps(opts.paradeJoinedAt)) {
        const at = alongExact(paradeSteps(stand, index, lap), t);
        if (at)
          return {
            map: layout.map,
            x: Math.round(at[0]),
            y: Math.round(at[1]),
            fx: at[0],
            fy: at[1],
            state: "marching",
          };
      }
  }
  return standing(layout, v.id, stand);
}

/**
 * Where a villager is on a game day at a time: the festival layer if a festival
 * is on and they go, else the normal route (`whereAt`). The Night Market is an
 * evening festival: its people stand at their spots only inside their window
 * (note 14), and every other hour follows the normal route.
 */
export function villagerNow(
  v: Villager,
  day: number,
  ctx: DayContext,
  t: number,
  opts: FestivalOpts = {},
):
  | { festival: FestivalWhere }
  | { festival?: undefined; route: ReturnType<typeof whereAt> } {
  const f = festivalToday(day);
  const fw = f
    ? festivalWhere(v, f, t, { ...opts, year: dateOf(day).year })
    : undefined;
  if (fw) return { festival: fw };
  return { route: whereAt(v, ctx, t) };
}
