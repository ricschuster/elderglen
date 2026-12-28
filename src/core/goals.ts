import { homeWorld } from "./areas";
import { hasFlag } from "./worldflags";
import goalData from "../content/goals.json";
import { shippedOf } from "./achievements";
import {
  slotTaking,
  type BundleDef,
  type BundleItem,
  HALL_ROOMS,
} from "./bundles";
import { DAYS_PER_SEASON, dateOf } from "./calendar";
import { isWeapon } from "./combat";
import { ALL_CROPS } from "./crops";
import { RODS } from "./fishing";
import {
  goodWord,
  countWord,
  listWords,
  prospect,
  howFromSlot,
  type Prospect,
} from "./goods";
import { isNum, isObject } from "./guards";
import { hallWants } from "./hallwants";
import { deviceWords, shopHoursLines, type GuideControls } from "./guide";
import { itemById } from "./items";
import type { GameState } from "./save";
import { UPGRADABLE } from "./upgrades";
import { SHOPS, VILLAGERS, dayContext } from "./villagers";

/**
 * Story goals (`docs/design/148_new_player_experience.md`, Goals): what to try next,
 * where, and how. A goal is data (`content/goals.json`); when it starts and when it is
 * done are named tests over the game state (`GOAL_TESTS`), never "was the lesson shown",
 * so a goal that is already met is never asked for and none can be missed. The village
 * hall's goals are not in the data: they are made from the open bundles. Pure rules.
 */

/** Saved with the game (`goals`). */
export interface GoalsState {
  /** The bundle that was last given to in the hall this session: the journal keeps it near the top. */
  gave?: string;
  /** The goal the player chose to keep on screen. */
  pinned?: string;
  /** Goals met, with the day. 0 for one that was met before goals were kept, which is never news. */
  done: Record<string, number>;
  /** The day each open goal first stood on the list, so an old one makes room (`weightNow`). */
  since: Record<string, number>;
  /** False for a farm that was under way before there were goals: no first-days goals. */
  beginner: boolean;
}

export const newGoals = (): GoalsState => ({
  done: {},
  since: {},
  beginner: true,
});

/** A test's name and its number or word, as written in the data. */
export type GoalTest = [name: string, arg?: string | number];

type Line = string | { desktop: string; touch: string };

export interface GoalDef {
  id: string;
  chain: string;
  /** How pressing it is beside the others. Hall goals run from 100 to 900 (`hallScore`). */
  weight: number;
  title: string;
  how: Line[];
  /** A place on the Map (`valley-areas.json`). */
  where?: string;
  /** The shop it sends the player to, whose hours are added to `how`. */
  shop?: string;
  /** It starts when all of these hold (always, when empty). */
  start: GoalTest[];
  /** It is done when any of these holds. */
  done: GoalTest[];
}

export const GOALS = goalData as unknown as GoalDef[];
/** The chain a farm that was under way before goals never sees. */
export const FIRST_CHAIN = "first";
/** Most goals open at once beside the hall's. */
export const MAX_OPEN = 4;

const goalById = (id: string): GoalDef | undefined =>
  GOALS.find((d) => d.id === id);

// ---- the tests ---------------------------------------------------------------

const crops = (g: GameState) =>
  [homeWorld(g).farm, g.greenhouse].flatMap((soil) =>
    [...soil.each()].map((p) => ({ ...p, soil })),
  );
const grownBefore = (g: GameState): boolean =>
  ALL_CROPS.some((c) => g.guide.has(c.id) || shippedOf(g, c.id) > 0);

const carriesForHall = (g: GameState): boolean =>
  g.inventory.save().some((s) => s !== null && hallWants(g, s.id));

type Arg = string | number | undefined;

/** The named tests the data may use. Each reads the state as it is now. */
export const GOAL_TESTS: Record<string, (g: GameState, arg: Arg) => boolean> = {
  day: (g, n) => g.day.clock.day >= Number(n),
  /**
   * Time for bed: six in the evening, or a quarter of the energy left. With something in hand for the hall not before
   * nine: at six the way there turned round under a player who was nearly at its door (note 148, player n16).
   */
  evening: (g) =>
    g.day.clock.minutes >= (carriesForHall(g) ? 21 : 18) * 60 ||
    g.day.energy.current <= g.day.energy.max / 4,
  done: (g, id) => String(id) in g.goals.done,
  planted: (g) => crops(g).some((p) => p.plot.crop) || grownBefore(g),
  /** Every bed sown has had its water: one can on one bed ticked it off with the rest still dry (players n19, n22). */
  watered: (g) => {
    const sown = crops(g).filter((p) => p.plot.crop);
    return (
      (sown.length > 0 && sown.every((p) => p.plot.wateredToday)) ||
      sown.some((p) => (p.plot.crop?.daysGrown ?? 0) > 0) ||
      grownBefore(g)
    );
  },
  ripe: (g) => crops(g).some((p) => p.soil.isRipe(p.x, p.y)),
  harvested: grownBefore,
  shipped: (g) =>
    !g.bin.isEmpty || Object.values(g.bin.save().shipped).some((n) => n > 0),
  visited: (g, map) => g.guide.visited(String(map)),
  shop: (g, id) => g.guide.shopSeen(String(id)),
  "hall-begun": (g) =>
    g.hall.bundles.some((b) =>
      b.items.some((i) => g.hall.have(b.id, i.id) > 0),
    ),
  met: (g, n) => greeted(g) >= Number(n),
  gifted: (g) =>
    VILLAGERS.some((v) => Object.keys(g.friendship.giftLog(v.id)).length > 0),
  hearts: (g, n) =>
    VILLAGERS.some((v) => g.friendship.hearts(v.id) >= Number(n)),
  held: (g, id) => g.guide.has(String(id)) || g.inventory.count(String(id)) > 0,
  money: (g, n) => g.money >= Number(n),
  rod: (g) =>
    RODS.some((r) => g.inventory.count(r.id) > 0 || g.guide.has(r.id)),
  fish: (g, n) => g.fishing.kinds >= Number(n),
  floor: (g, n) => g.mines.deepest >= Number(n),
  trainer: (g) => g.combat.trainerMet,
  weapon: (g) => g.inventory.save().some((s) => s !== null && isWeapon(s.id)),
  "copper-shown": (g) => g.mines.copperHandedIn,
  furnace: (g) => g.furnace.gifted,
  "tool-better": (g) =>
    g.toolOrder !== undefined || UPGRADABLE.some((t) => g.toolTiers[t] > 0),
  crafted: (g, id) => g.achievements.hasCrafted(String(id)),
  chest: (g) => !g.chests.all().next().done,
  /** Standing, or being built. */
  building: (g, b) =>
    g.animals.build?.building === b ||
    (b === "coop" ? g.animals.coopBuilt : g.animals.barnBuilt),
  built: (g) => g.animals.coopBuilt || g.animals.barnBuilt,
  animal: (g) => g.animals.animals.length > 0,
  house: (g, n) => g.houseTier >= Number(n) || g.houseBuild !== undefined,
  room: (g, id) => g.hall.roomComplete(String(id)),
  scene: (g, id) => g.story.played.includes(String(id)),
};

const holds = (g: GameState, [name, arg]: GoalTest): boolean =>
  GOAL_TESTS[name]?.(g, arg) ?? false;

const isDone = (g: GameState, d: GoalDef): boolean =>
  d.id in g.goals.done || d.done.some((t) => holds(g, t));
/** The first days are asked for in the first season, on a farm that began with goals. */
const firstDays = (g: GameState): boolean =>
  g.goals.beginner && g.day.clock.day <= DAYS_PER_SEASON;
const started = (g: GameState, d: GoalDef): boolean =>
  (d.chain !== FIRST_CHAIN || firstDays(g)) &&
  d.start.every((t) => holds(g, t));
const isOpen = (g: GameState, d: GoalDef): boolean =>
  !isDone(g, d) && started(g, d);

/**
 * Mark the goals that are met now. Returns the ones that were on the list a moment
 * ago, for the tick and the chime. Cheap enough to call twice a second.
 */
export function tickGoals(g: GameState): GoalDef[] {
  g.guide.sweep(g);
  const news: GoalDef[] = [];
  for (const d of GOALS) {
    if (isOpen(g, d)) g.goals.since[d.id] ??= g.day.clock.day;
    if (d.id in g.goals.done || !d.done.some((t) => holds(g, t))) continue;
    delete g.goals.since[d.id];
    // Met before it was ever asked for: nothing to cheer.
    const asked = started(g, d);
    g.goals.done[d.id] = asked ? g.day.clock.day : 0;
    if (asked) news.push(d);
  }
  const { pinned } = g.goals;
  if (pinned !== undefined && !openGoals(g).some((o) => o.id === pinned))
    delete g.goals.pinned;
  return news;
}

/** Days a goal keeps its full weight, what it then loses a day, and how low it goes. */
const FRESH_DAYS = 3;
const FADE = 25;
const FADED = 300;
/** The goals of the first day and of the ending never fade. */
const FIRM = 800;

/** The weight of a goal whose shop is shut today. */
const SHUT = 1;

function shutAllDay(g: GameState, shopId: string): boolean {
  const day = g.day.clock.day;
  const shop = SHOPS.find((s) => s.id === shopId);
  return !!shop && dayContext(day, g.weather).weekday === shop.closedDay;
}

/** A goal the player leaves alone slips behind the hall's: nothing here is forced. */
function weightNow(g: GameState, d: GoalDef): number {
  // Nobody is sent to a shop on the day it stays shut: any other open goal goes first.
  if (d.shop && shutAllDay(g, d.shop)) return Math.min(SHUT, d.weight);
  if (d.weight >= FIRM) return d.weight;
  const age = g.day.clock.day - (g.goals.since[d.id] ?? g.day.clock.day);
  return Math.max(
    Math.min(FADED, d.weight),
    d.weight - FADE * Math.max(0, age - FRESH_DAYS),
  );
}

/** The goals field as saved. */
export const saveGoals = (s: GoalsState): GoalsState => ({
  ...(s.pinned !== undefined ? { pinned: s.pinned } : {}),
  done: { ...s.done },
  since: { ...s.since },
  beginner: s.beginner,
});

/**
 * Read the goals. A save from before them (no field) is a farm under way: what it has
 * done counts as done without news, and it is not taught how to hoe, unless it is
 * still on its first day.
 */
export function loadGoals(g: GameState, raw: unknown): void {
  g.goals = newGoals();
  if (!isObject(raw)) {
    g.goals.beginner = g.day.clock.day <= 1;
    for (const d of GOALS)
      if (d.done.some((t) => holds(g, t))) g.goals.done[d.id] = 0;
    return;
  }
  g.goals.beginner = raw.beginner !== false;
  if (typeof raw.pinned === "string") g.goals.pinned = raw.pinned;
  for (const key of ["done", "since"] as const) {
    const days = raw[key];
    if (!isObject(days)) continue;
    for (const [id, day] of Object.entries(days))
      if (goalById(id) && isNum(day)) g.goals[key][id] = day;
  }
}

// ---- what the journal, the line and the map show -----------------------------

export interface GoalView {
  id: string;
  title: string;
  /** The words of the goal line: the title, or for the hall "Bundle: what to do". */
  line: string;
  /** What to do, one entry a line, in the words of the player's device. */
  how: string[];
  /** A place on the Map (`valley-areas.json`). */
  where?: string;
  /** The spot in that place, where its name alone does not find it (`HALL_SPOT`). */
  spot?: string;
  /** The hall bundle it is made from. */
  bundle?: string;
  /** The goal line inside the hall, where "the hall" says nothing: it names the room. */
  inHall?: string;
  /** The id of that shelf's room, while the goal is to hand goods in there. */
  room?: string;
  /** The shop it sends the player to. */
  shop?: string;
  /** The good to get, whose picture stands beside the goal line: a name alone does not show what to look for. */
  item?: string;
  /** How pressing it is, higher first. */
  score: number;
  /** A chance that ends soon, in words. */
  warning?: string;
}

/**
 * The way to the hall. The Map shows the village as one place and the hall stands far north of it, so a player who came
 * back to an old farm searched it for a day and never found the hall (note 148, player 8).
 */
export const HALL_SPOT = "The village hall, north of Hearthwell";
/** The hall, sought by name from the map page: it is no place of its own there. */
export const HALL_PIN = "the-hall";
export const HALL_WAY =
  "Cross the stone bridge beside the smithy and follow the road north.";

/** Raised when a keeper served the player over their counter: the counter opens the shop only, so this is their hello. */
export const servedBy = (id: string): string => `served:${id}`;

/** How many people the player has greeted: talked to, or bought from (note 148). */
const greeted = (g: GameState): number =>
  VILLAGERS.filter((v) => g.friendship.met(v.id) || hasFlag(g, servedBy(v.id)))
    .length;

/** " (2 of 5)" after a goal that counts people met, so the player sees each hello land. */
function countOf(g: GameState, d: GoalDef): string {
  const met = d.done.find(([name]) => name === "met");
  if (!met) return "";
  const n = greeted(g);
  return ` (${Math.min(n, Number(met[1]))} of ${met[1]})`;
}

function viewOf(g: GameState, d: GoalDef, c?: GuideControls): GoalView {
  const shop = SHOPS.find((s) => s.id === d.shop);
  return {
    id: d.id,
    title: d.title,
    line: d.title + countOf(g, d),
    how: [
      ...d.how.map((l) => deviceWords(l, c)),
      ...(shop ? [`${shopHoursLines(shop).join(". ")}.`] : []),
    ],
    ...(d.where ? { where: d.where } : {}),
    ...(d.shop ? { shop: d.shop } : {}),
    score: weightNow(g, d),
  };
}

const nth = (n: number): string => {
  const tail =
    n % 100 > 10 && n % 100 < 14
      ? "th"
      : (["th", "st", "nd", "rd"][n % 10] ?? "th");
  return `${n}${tail}`;
};

/** A day as a player reads it from today: "the 16th", or "Fall 14" in another season. */
export function dayWords(day: number, today: number): string {
  const { season, dayOfSeason } = dateOf(day);
  return season === dateOf(today).season && day - today < DAYS_PER_SEASON
    ? `the ${nth(dayOfSeason)}`
    : `${season[0]!.toUpperCase()}${season.slice(1)} ${dayOfSeason}`;
}

/** Days before a chance ends from which it is called pressing: seeds, and everything else. */
const WARN_SOWING = 4;
const WARN_SEASON = 7;

/** One good a bundle still misses. */
export interface MissingGood {
  slot: BundleItem;
  /** Its name in the hall's list. */
  name: string;
  /** How many are still wanted. */
  want: number;
  /** The backpack holds all that is wanted. */
  inPack: boolean;
  /** What can be done about it today. */
  prospect: Prospect;
}

const RANK = { now: 0, work: 1, growing: 2, wait: 3 } as const;

/** The easiest way to fill a slot: of a mixed one, the good nearest at hand. */
function slotProspect(g: GameState, slot: BundleItem, want: number): Prospect {
  const all = (slot.anyOf ?? [slot.id]).map((id) => prospect(g, id, want));
  const best = all.reduce((a, b) => (RANK[b.state] < RANK[a.state] ? b : a));
  // Another good can fill it later, so no one season ends the chance.
  if (all.length > 1 && all.some((p) => p.until === undefined))
    return { ...best, until: undefined };
  return best;
}

/** The goods an open bundle still misses, in the hall's order. */
export function missingGoods(g: GameState, def: BundleDef): MissingGood[] {
  const stacks = g.inventory.save().flatMap((s) => (s ? [s] : []));
  return def.items
    .filter((i) => g.hall.have(def.id, i.id) < i.count)
    .map((slot) => {
      const want = slot.count - g.hall.have(def.id, slot.id);
      const have = stacks
        .filter((s) => slotTaking(def, s.id)?.id === slot.id)
        .reduce((n, s) => n + s.count, 0);
      const p = slotProspect(g, slot, want);
      return {
        slot,
        name: slot.name ?? itemById(slot.id)?.name ?? goodWord(slot.id),
        want,
        inPack: have >= want,
        prospect: qualityTodo(slot, want, p),
      };
    });
}

const qualityTodo = (slot: BundleItem, want: number, p: Prospect): Prospect =>
  slot.minQuality === "normal" || slot.anyOf
    ? p
    : {
        ...p,
        // "Plant 5 silver parsnips" sent a player looking for silver ones to plant (note 148, player n9).
        todo: p.todo
          .replace(/^plant /, "grow ")
          .replace(
            countWord(slot.id, want),
            `${countWord(slot.id, want)} of ${slot.minQuality} quality`,
          ),
      };

/** A bundle that is worth an hour today, with the words for it. */
interface HallPlan {
  todo: string;
  where: string;
  score: number;
  warning?: string;
  /** The good it is about, whose picture stands beside the words. */
  item?: string;
  /** The shop to go to for it. */
  shop?: string;
  /** True when it is done in the hall itself. */
  atHall?: true;
}

const lucky = (m: MissingGood): boolean =>
  !!m.prospect.luck && !m.prospect.outToday;

const dayOrLate = (m: MissingGood): number => m.prospect.until ?? Infinity;

function planOf(
  g: GameState,
  def: BundleDef,
  missing: readonly MissingGood[],
): HallPlan {
  const today = g.day.clock.day;
  const filled = g.hall.handedIn(def.id).length;
  const need = def.required - filled;
  const share = filled / def.required;
  // The first 50 wood are for the chest: the goal does not call them away to the hall as they come in (note 148).
  const chest = GOALS.some((d) => d.id === "chest" && isOpen(g, d));
  const ready = missing.filter(
    (m) => m.inPack && !(chest && m.slot.id === "wood"),
  );
  if (ready.length > 0) {
    const names = ready.map((m) =>
      m.slot.anyOf ? m.name.toLowerCase() : countWord(m.slot.id, m.want),
    );
    return {
      todo: `take ${names.length > 2 ? "what you carry" : listWords(names)} to the hall`,
      where: "hearthwell",
      atHall: true,
      score: 700 + 60 * share + (ready.length >= need ? 100 : 0),
    };
  }
  const now = missing
    .filter((m) => m.prospect.state === "now")
    .sort(
      (a, b) =>
        Number(lucky(a)) - Number(lucky(b)) ||
        dayOrLate(a) - dayOrLate(b) ||
        Number(!!b.prospect.outToday) - Number(!!a.prospect.outToday),
    );
  // Goods that can still be had once the first chance is gone, this year.
  const yearEnd = today + 4 * DAYS_PER_SEASON - 1;
  const first = now[0];
  if (first) {
    const { until, todo, place, shop } = first.prospect;
    const sown = first.prospect.sow === true;
    const left = until === undefined ? Infinity : until - today;
    const later = missing.filter(
      (m) =>
        m !== first &&
        dayOrLate(m) > (until ?? 0) &&
        (m.prospect.from ?? 0) <= yearEnd &&
        (m.prospect.state !== "wait" ||
          dateOf(m.prospect.from!).year === dateOf(today).year),
    ).length;
    const pressing = left <= (sown ? WARN_SOWING : WARN_SEASON) && later < need;
    const by =
      until !== undefined && (sown || left <= WARN_SEASON)
        ? ` by ${dayWords(until, today)}`
        : "";
    return {
      todo: `${todo}${by}`,
      where: place,
      ...(shop ? { shop } : {}),
      item: first.slot.id,
      // A rare find is no beginner's plan: "look out for a morel" led the list on day 2 (note 148, player n10).
      score: lucky(first)
        ? 200 + 60 * share
        : pressing
          ? 900 - left
          : 500 + 60 * share + Math.max(0, 40 - left),
      ...(pressing
        ? {
            warning:
              left === 0
                ? "Today is the last day for this until next year."
                : `${left} ${left === 1 ? "day" : "days"} left for this until next year.`,
          }
        : {}),
    };
  }
  const growing = missing.find((m) => m.prospect.state === "growing");
  if (growing)
    return {
      todo: growing.prospect.todo,
      where: "farm",
      score: 350 + 60 * share,
    };
  const work = missing.find((m) => m.prospect.state === "work");
  if (work)
    return {
      todo: work.prospect.todo,
      where: work.prospect.place,
      score: 250 + 60 * share,
    };
  const next = [...missing].sort(
    (a, b) => (a.prospect.from ?? 0) - (b.prospect.from ?? 0),
  )[0];
  const from = next?.prospect.from ?? today;
  return {
    todo: `waits for ${dateOf(from).season}${dateOf(from).year > dateOf(today).year ? " of next year" : ""}`,
    where: "hearthwell",
    score: 100 - Math.min(90, (from - today) / 4),
  };
}

/** The bundle's lines: what is near, what waits, and how to get the first of them. */
function hallHow(
  g: GameState,
  def: BundleDef,
  missing: readonly MissingGood[],
  need: number,
  today: number,
): string[] {
  const names = (list: readonly MissingGood[]): string =>
    list
      .map(
        (m) =>
          `${m.name.charAt(0).toUpperCase()}${m.name.slice(1)}${m.want > 1 ? ` x${m.want}` : ""}`,
      )
      .join(", ");
  const pack = missing.filter((m) => m.inPack);
  const rest = missing.filter((m) => !m.inPack);
  const by = (state: Prospect["state"]): MissingGood[] =>
    rest.filter((m) => m.prospect.state === state);
  const waits = new Map<string, MissingGood[]>();
  for (const m of by("wait")) {
    const { season, year } = dateOf(m.prospect.from!);
    // "Waits for fall" in the fall itself reads as a mistake: it is the next one (note 148).
    const s = `${season}${year > dateOf(today).year ? " of next year" : ""}`;
    waits.set(s, [...(waits.get(s) ?? []), m]);
  }
  const row = (label: string, list: readonly MissingGood[]): string[] =>
    list.length ? [`${label}: ${names(list)}`] : [];
  const near = [...by("now")].sort((a, b) => dayOrLate(a) - dayOrLate(b));
  const lead = near[0] ?? by("work")[0] ?? by("growing")[0] ?? by("wait")[0];
  return [
    need >= missing.length
      ? "Everything below is needed."
      : `Any ${need}${need < def.required ? " more" : ""} of the goods below ${need === 1 ? "finishes" : "finish"} it.`,
    ...row("You carry", pack),
    ...row("You can get now", near),
    ...row("Growing", by("growing")),
    ...by("work").map(
      (m) => `Needs something first: ${names([m])} (${m.prospect.todo})`,
    ),
    ...[...waits].flatMap(([s, list]) => row(`Waits for ${s}`, list)),
    ...(lead && !pack.length
      ? [
          `${lead.name.charAt(0).toUpperCase()}${lead.name.slice(1)}: ${howFromSlot(g, lead.slot)}`,
        ]
      : []),
  ];
}

/** True once the player knows of the hall's lists. */
const hallKnown = (g: GameState): boolean =>
  !firstDays(g) || "hall" in g.goals.done;

/** "Weaver's bundle", and "Spring Crops" as it is. */
const bundleWord = (b: BundleDef): string =>
  b.name.endsWith("'s") ? `${b.name} bundle` : b.name;

/** Which shelf of the hall takes a bundle: there are six, and walking round them all is no fun (note 148). */
const roomName = (b: BundleDef): string =>
  HALL_ROOMS.find((r) => r.id === b.room)?.name ?? b.room;
const shelfOf = (b: BundleDef): string =>
  `In the hall, look at this shelf: ${roomName(b)}.`;

/** The goals of the bundles in the rooms that have opened, most pressing first. */
export function hallGoals(g: GameState): GoalView[] {
  if (!hallKnown(g)) return [];
  return g.hall.openBundles
    .filter((b) => !g.hall.complete(b.id))
    .map((b): GoalView => {
      const missing = missingGoods(g, b);
      const plan = planOf(g, b, missing);
      const words = `${bundleWord(b)}: ${plan.todo}`;
      const shop = SHOPS.find((x) => x.id === plan.shop);
      return {
        id: `hall:${b.id}`,
        title: words,
        line: words,
        ...(plan.atHall
          ? {
              inHall: words.replace(/to the hall$/, `to the ${roomName(b)}`),
              room: b.room,
            }
          : {}),
        how: [
          ...(plan.atHall ? [HALL_WAY, shelfOf(b)] : []),
          ...(shop ? [`${shopHoursLines(shop).join(". ")}.`] : []),
          ...hallHow(
            g,
            b,
            missing,
            b.required - g.hall.handedIn(b.id).length,
            g.day.clock.day,
          ),
        ],
        where: plan.where,
        ...(plan.shop ? { shop: plan.shop } : {}),
        ...(plan.atHall ? { spot: HALL_SPOT } : {}),
        bundle: b.id,
        score: plan.score,
        ...(plan.item ? { item: plan.item } : {}),
        ...(plan.warning ? { warning: plan.warning } : {}),
      };
    })
    .sort((a, b) => b.score - a.score);
}

/** The data's goals that are open now, most pressing first and at most `MAX_OPEN`. */
export function storyGoals(g: GameState, c?: GuideControls): GoalView[] {
  return GOALS.filter((d) => isOpen(g, d))
    .map((d) => viewOf(g, d, c))
    .sort((a, b) => b.score - a.score)
    .filter((o, i) => i < MAX_OPEN || o.id === g.goals.pinned);
}

/** Every open goal, most pressing first. */
export function openGoals(g: GameState, c?: GuideControls): GoalView[] {
  return [...storyGoals(g, c), ...hallGoals(g)].sort(
    (a, b) => b.score - a.score,
  );
}

/** The goal the screen shows: the pinned one while it is open, else the most pressing. */
export function currentGoal(
  g: GameState,
  c?: GuideControls,
): GoalView | undefined {
  const open = openGoals(g, c);
  return open.find((o) => o.id === g.goals.pinned) ?? open[0];
}

/** Keep a goal on screen, or let it go if it was the one kept. */
export function pinGoal(g: GameState, id: string): void {
  if (g.goals.pinned === id) delete g.goals.pinned;
  else g.goals.pinned = id;
}

/** Goals met on this day or the two before, newest first, for the ticks in the journal. */
export function recentGoals(g: GameState, days = 3): string[] {
  const today = g.day.clock.day;
  return GOALS.filter((d) => {
    const on = g.goals.done[d.id];
    return on !== undefined && on > 0 && today - on < days;
  })
    .sort((a, b) => g.goals.done[b.id]! - g.goals.done[a.id]!)
    .map((d) => d.title);
}
