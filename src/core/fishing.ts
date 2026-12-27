import fishData from "../content/fish.json";
import potData from "../content/pots.json";
import rodData from "../content/rods.json";
import tableData from "../content/fish-tables.json";
import marketPier from "../content/market-pier.json";
import { dateOf, type Season } from "./calendar";
import { QUALITIES, withQuality, type Quality } from "./quality";
import { harvestXp } from "./skills";
import { DAY_END, clockText } from "./clock";
import type { WaterKind } from "./map";
import type { GameState } from "./save";
import { hasFlag, setFlag } from "./worldflags";
import { rollFind } from "./waterfinds";

/**
 * Fishing, slices 1 to 3 of note 21: a cast, a bite, the bar, the size roll,
 * the fishing skill, and bait and lures (`tackle.ts`). Pots, the other waters,
 * the legends are built (slice 4, note 21). Content is `src/content/fish.json` and `rods.json`. Numbers are
 * placeholders (`docs/design/07_tuning_numbers.md`). Pure rules, no Phaser.
 */
export type Rarity = "common" | "uncommon" | "rare" | "legend" | "unique";
export type Behaviour = "mixed" | "smooth" | "sinker" | "floater" | "dart";
export type Time = "any" | "dawn" | "day" | "dusk" | "night" | "rain";
/** A body of water: each kind has its own fish table (note 71). */
export type Water = WaterKind;

/** The pot that fishes a water: fresh water pots and salt water pots (note 21). */
export type PotKind = "fresh" | "salt";

/** Only the sea is salt water. The cove is a fresh lake (note 76, decision 5). */
export function potKindOf(kind: WaterKind): PotKind {
  return kind === "sea" ? "salt" : "fresh";
}

export interface FishDef {
  id: string;
  name: string;
  water: Water;
  seasons: Season[];
  time: Time;
  /** A weather the fish needs on top of its time: rain, or a dry sky (the legends, note 21). */
  weather?: "rain" | "clear";
  rarity: Rarity;
  behaviour: Behaviour;
  /** 0 to 100: how hard the fish is on the bar. */
  difficulty: number;
  sellPrice: number;
  /** Shortest and longest length, in cm. */
  length: [number, number];
}

export const FISH = fishData as FishDef[];
/**
 * The ordinary roster: every fish that is neither a legend nor the Secret Woods pond's unique
 * fish (the fish seed letter counts these, note 21).
 */
export const ORDINARY_FISH = FISH.filter(
  (f) => f.rarity !== "legend" && f.rarity !== "unique",
);

export function fishById(id: string): FishDef | undefined {
  return FISH.find((f) => f.id === id);
}

export interface RodDef {
  id: string;
  name: string;
  price: number;
  /** The bar's height as a share of the track. */
  barWidth: number;
  /** Cast range in tiles. */
  range: number;
  /** Has a bait slot. */
  bait: boolean;
  /** Lure slots: none, one or two. */
  lures: number;
}

export const RODS = rodData as RodDef[];

export function rodById(id: string | undefined): RodDef | undefined {
  return RODS.find((r) => r.id === id);
}

/** Game minutes one cast takes, win or lose. A placeholder: note 21 is silent. */
export const CAST_MINUTES = 20;

/** Energy a cast costs: 8 at level 0, 0.1 less per level, 7 at level 10 (note 21, as Stardew). */
export const CAST_ENERGY = 8;
export const CAST_ENERGY_PER_LEVEL = 0.1;

export function castEnergy(level: number): number {
  const l = Math.min(Math.max(level, 0), 10);
  return Math.round((CAST_ENERGY - CAST_ENERGY_PER_LEVEL * l) * 10) / 10;
}

/** The message when there is too little energy to cast. */
export const TOO_TIRED_TO_CAST = "You are too tired to cast. Rest or eat.";

/** Odds weights by rarity among the fish the conditions allow. Placeholders. */
export const RARITY_WEIGHT: Record<Rarity, number> = {
  common: 6,
  uncommon: 3,
  rare: 1,
  /** A legend is a lucky bite: a third of a common fish's weight (placeholder). */
  legend: 2,
  /** The Secret Woods pond's one fish: a shy bite, half a common's weight (placeholder). */
  unique: 3,
};

/** The rod a legend needs (note 21, decision 13). */
export const LEGEND_ROD = "hearthwell-rod";

/**
 * The world flag that records a legend as caught in a year. Legends can be
 * caught again each year (note 21, decision 13a), so the flag names the year.
 */
export function legendFlag(id: string, day: number): string {
  return `legend-${id}-${dateOf(day).year}`;
}

/** The assist levels in the options: off, a bigger bar and calmer fish, and skip the fight. */
export type Assist = 0 | 1 | 2;
export const ASSIST_NAMES = ["Off", "Bigger bar", "Skip the fight"] as const;

/** The assist bar is 30 percent wider (note 07). */
export const ASSIST_BAR = 1.3;

// ---- the roster

export type TimeSlot = "dawn" | "day" | "dusk" | "night";

/** Dawn ends at 8 am. Dusk is the two hours before nightfall, then night. */
export const DAWN_END = 8 * 60;
export const DUSK_LENGTH = 120;

/** When the fishing night begins, by season: the old 8 pm, 8 pm, 7 pm, 6 pm, kept apart from the sky's `NIGHTFALL`. */
export const FISH_NIGHTFALL: Record<string, number> = {
  spring: 20 * 60,
  summer: 20 * 60,
  fall: 19 * 60,
  winter: 18 * 60,
};

export function timeSlot(season: Season, minutes: number): TimeSlot {
  const fall = FISH_NIGHTFALL[season] ?? FISH_NIGHTFALL.spring!;
  if (minutes >= fall) return "night";
  if (minutes >= fall - DUSK_LENGTH) return "dusk";
  if (minutes < DAWN_END) return "dawn";
  return "day";
}

export interface Conditions {
  season: Season;
  /** Minutes since midnight. */
  minutes: number;
  /** Rain or a storm. */
  raining: boolean;
  /** The rod in hand. Legends need the Hearthwell Rod. */
  rod?: string;
  /** The Water room is done at the hall: the four legends of other waters open. */
  waterRoomDone?: boolean;
  /** Legends already caught this year, which cannot bite again until next year. */
  legendsTaken?: readonly string[];
}

/**
 * A legend bites only on the Hearthwell Rod, once the Water room is done
 * (which also opens the cove), and not twice in one year (note 21).
 */
export function legendOpen(f: FishDef, c: Conditions): boolean {
  return (
    c.rod === LEGEND_ROD &&
    c.waterRoomDone === true &&
    !(c.legendsTaken ?? []).includes(f.id)
  );
}

/**
 * The water whose fish table a water draws on. The farm pond is a lake (owner,
 * 2026-11-10, note 21): it fishes the forest lake's table, without its legend.
 */
export function tableOf(water: Water): Water {
  return water === "farm-pond" ? "forest-lake" : water;
}

/**
 * Ordinary fish a water borrows from other waters' tables (`fish-tables.json`, note 73): the
 * Secret Woods pond holds two common fish already in the roster.
 */
export function borrowedFish(water: Water): string[] {
  return (tableData.borrow as Record<string, string[]>)[water] ?? [];
}

/** Fish of a water that the season, time and weather allow, whatever the rod. */
export function fishAvailable(water: Water, c: Conditions): FishDef[] {
  const slot = timeSlot(c.season, c.minutes);
  const rain = c.raining;
  const borrowed = borrowedFish(water);
  return FISH.filter(
    (f) =>
      (f.water === tableOf(water) || borrowed.includes(f.id)) &&
      // A legend keeps to its own water: the pond only borrows the ordinary table.
      (f.rarity !== "legend" || f.water === water) &&
      (f.rarity !== "unique" || f.water === water) &&
      f.seasons.includes(c.season) &&
      (f.time === "any" || (f.time === "rain" ? rain : f.time === slot)) &&
      (f.weather === undefined || (f.weather === "rain") === rain) &&
      (f.rarity !== "legend" || legendOpen(f, c)),
  );
}

/**
 * What to say at a water with no fish out at this hour, or undefined when some are. A player cast five times into an
 * empty pond before breakfast and blamed their aim (note 148, player m12).
 */
export function emptyWaterLine(
  water: Water,
  c: Conditions,
): string | undefined {
  if (fishAvailable(water, c).length > 0) return undefined;
  const m = nextBites(water, c);
  return m === undefined
    ? "No fish bite here any more today. Try another water."
    : `No fish are out here at this hour. They bite from ${clockText(m)}.`;
}

/** The minute today from which fish are out in a water that is empty now, if they come at all. */
export function nextBites(water: Water, c: Conditions): number | undefined {
  if (fishAvailable(water, c).length > 0) return undefined;
  for (let m = (Math.floor(c.minutes / 10) + 1) * 10; m < DAY_END; m += 10)
    if (fishAvailable(water, { ...c, minutes: m }).length > 0) return m;
  return undefined;
}

/** The longest a player may wait at the water for the fish, in game minutes: a morning's start, not half a day. */
export const WAIT_FOR_FISH = 180;

/** Odds multipliers from lures, among the fish the conditions allow (`tackle.ts`). */
export interface Odds {
  rare?: number;
  night?: number;
  rain?: number;
}

/** A fish's weight in the draw: its rarity weight times any lure that favours it. */
export function fishWeight(f: FishDef, odds: Odds): number {
  let w = RARITY_WEIGHT[f.rarity];
  if (f.rarity === "rare") w *= odds.rare ?? 1;
  if (f.time === "night") w *= odds.night ?? 1;
  if (f.time === "rain") w *= odds.rain ?? 1;
  return w;
}

/**
 * The share of rod bites that are trash in a water (note 21, placeholders): weak
 * waters 15 in 100, the better waters almost none (2 in 100).
 */
export function rodTrashChance(water: string): number {
  const t = potData.rodTrashChance as Record<string, number>;
  return t[water] ?? t.default!;
}
export type Bite =
  | { kind: "none" }
  | { kind: "fish"; fish: FishDef }
  /** The Pearl Lobster, on the sea only (`pots.ts`). */
  | { kind: "lobster" }
  /** A piece of trash, hauled in with no bar (`pots.ts`, `rodTrashChance`). */
  | { kind: "trash"; item: string }
  /** A water plant or jelly lifted with the rod, no bar (`waterfinds.ts`, note 93). */
  | { kind: "find"; item: string };

/**
 * What bites. Every rod can hook any fish the conditions allow, and no level
 * gates rare fish (note 21). The first catch is the tutorial: always a common
 * fish, and a common one stands in if none is in season.
 */
export function bite(
  water: Water,
  c: Conditions,
  random: () => number,
  tutorial = false,
  odds: Odds = {},
): Bite {
  // The sea sometimes gives the rare Pearl Lobster instead of a fish
  // (`rodLobsterChance` in pots.json, note 21, placeholder).
  if (water === "sea" && !tutorial && random() < potData.rodLobsterChance)
    return { kind: "lobster" };
  // Weak waters sometimes give trash: no bar, never on the tutorial cast.
  if (!tutorial && random() < rodTrashChance(water))
    return {
      kind: "trash",
      item: potData.junk[
        Math.min(
          Math.floor(random() * potData.junk.length),
          potData.junk.length - 1,
        )
      ]!.id,
    };
  // A water plant or a jelly, no bar. Never on the tutorial cast.
  if (!tutorial) {
    const found = rollFind(water, c.season, random);
    if (found) return { kind: "find", item: found.id };
  }
  let pool = fishAvailable(water, c);
  if (tutorial) pool = pool.filter((f) => f.rarity === "common");
  if (pool.length === 0) {
    if (!tutorial) return { kind: "none" };
    const stand = FISH.find(
      (f) =>
        f.rarity === "common" &&
        (f.water === tableOf(water) || borrowedFish(water).includes(f.id)),
    );
    return stand ? { kind: "fish", fish: stand } : { kind: "none" };
  }
  const total = pool.reduce((n, f) => n + fishWeight(f, odds), 0);
  let pick = random() * total;
  let fish = pool[pool.length - 1] as FishDef;
  for (const f of pool) {
    pick -= fishWeight(f, odds);
    if (pick < 0) {
      fish = f;
      break;
    }
  }
  return { kind: "fish", fish };
}

/**
 * The legend gates read from a game: the rod, the Water room and the legends
 * caught this year. The caller adds season, time and weather.
 */
export function legendGates(
  g: Pick<GameState, "hall" | "flags" | "day">,
  rod: string,
): Pick<Conditions, "rod" | "waterRoomDone" | "legendsTaken"> {
  const day = g.day.clock.day;
  return {
    rod,
    waterRoomDone: g.hall.roomComplete("water-room"),
    legendsTaken: FISH.filter(
      (f) => f.rarity === "legend" && hasFlag(g, legendFlag(f.id, day)),
    ).map((f) => f.id),
  };
}

// ---- the cast

/** The slice of a map the cast needs. */
export interface WaterMap {
  isWater(x: number, y: number): boolean;
}

/** Distances in tiles (1 up to `range`) along a line from the player where the tile is water. */
export function waterAhead(
  map: WaterMap,
  px: number,
  py: number,
  dx: number,
  dy: number,
  range: number,
): number[] {
  const out: number[] = [];
  for (let d = 1; d <= range; d++)
    if (map.isWater(px + dx * d, py + dy * d)) out.push(d);
  return out;
}

/** Where a cast of this power (0 to 1) lands, in tiles from the player. */
export function castDistance(power: number, range: number): number {
  const p = Math.min(Math.max(power, 0), 1);
  return 1 + Math.round(p * (range - 1));
}

/**
 * The tile a cast lands on, or undefined where there is no water in range. With
 * assist on, the cast is fixed to the middle of the water in range (note 21). At an ice
 * hole every cast lands in the nearest hole, however long the charge (note 82).
 */
export function landing(
  water: number[],
  range: number,
  power: number,
  assist: Assist,
  hole = false,
): number | undefined {
  if (water.length === 0) return undefined;
  if (hole) return water[0];
  if (assist === 0) {
    const d = castDistance(power, range);
    // Past the far bank the line drops in the nearest water: on a small pond every long throw fell on dry ground (note 148).
    return water.reduce((best, w) =>
      Math.abs(w - d) < Math.abs(best - d) ? w : best,
    );
  }
  const mid = ((water[0] as number) + (water[water.length - 1] as number)) / 2;
  return water.reduce((best, d) =>
    Math.abs(d - mid) < Math.abs(best - mid) ? d : best,
  );
}

/** A landing as a 0 to 1 share of the rod's range, for the size roll. */
export function distanceShare(distance: number, range: number): number {
  return range <= 1
    ? 0
    : Math.min(Math.max((distance - 1) / (range - 1), 0), 1);
}

// ---- the bar

export const BAR = {
  /** Upward pull while the input is held, and gravity otherwise (track per second squared). */
  lift: 3.2,
  gravity: 2.2,
  maxSpeed: 1.3,
  /** Progress gained per second with the fish in the bar, and lost per second outside it. */
  gain: 0.22,
  loss: 0.1,
  start: 0.3,
  /** Share of the fish's pace under assist level one, and of the loss rate. */
  assistCalm: 0.6,
  assistLoss: 0.5,
} as const;

export interface FightSetup {
  behaviour: Behaviour;
  difficulty: number;
  /** The bar height as a share of the track, with the rod and assist already applied. */
  width: number;
  assist: Assist;
  /** The first catch: the meter does not drain, so the fish cannot get away. */
  tutorial?: boolean;
  /** A legend: the bar shows its crown. */
  legend?: boolean;
  /** A Magpie Hook chest appears in the bar during this fight. */
  chest?: boolean;
}

/** The Magpie Hook chest in the bar (note 21). Placeholders (note 07). */
export const CHEST = {
  /** It appears this many seconds into the fight, at random between the two. */
  appearMin: 1,
  appearMax: 3,
  /** Its height as a share of the track. */
  size: 0.1,
  /** Fetch progress gained per second with the bar over it, and lost otherwise. */
  gain: 0.7,
  loss: 0.2,
} as const;

/**
 * The bar's height for a rod, widened by assist (note 07) and by a lure's
 * extra share. The two add together (note 21).
 */
export function barWidth(rod: RodDef, assist: Assist, extra = 0): number {
  const share = 1 + (assist > 0 ? ASSIST_BAR - 1 : 0) + extra;
  return Math.min(rod.barWidth * share, 0.9);
}

export type FightState = "playing" | "caught" | "lost";

/**
 * The catch bar. The track runs 0 (bottom) to 1 (top). Hold the input to lift
 * the bar, release to let it fall, and keep the fish inside it until the meter
 * fills. A fight with no slip is a perfect catch. Steps are in seconds.
 */
export class Fight {
  barPos = 0;
  barVel = 0;
  /** The fish's centre on the track. */
  fishPos: number;
  progress: number = BAR.start;
  perfect = true;
  state: FightState = "playing";
  private target: number;
  private retarget = 0;
  /** The chest's centre on the track, or undefined when this fight has none. */
  chestAt: number | undefined;
  private chestIn = 0;
  chestProgress = 0;
  /** The chest has been fetched. It pays only if the fish is landed too. */
  chestGot = false;

  constructor(
    readonly setup: FightSetup,
    random: () => number,
  ) {
    this.fishPos = setup.width / 2;
    this.target = this.fishPos;
    this.pickTarget(random);
    if (setup.chest) {
      this.chestIn =
        CHEST.appearMin + random() * (CHEST.appearMax - CHEST.appearMin);
      this.chestAt = CHEST.size / 2 + random() * (1 - CHEST.size);
    }
  }

  /** True while the chest is showing in the bar and not yet fetched. */
  get chestShown(): boolean {
    return this.chestAt !== undefined && this.chestIn <= 0 && !this.chestGot;
  }

  /** True when the chest is inside the bar. */
  private get chestInZone(): boolean {
    const at = this.chestAt ?? 0;
    const half = CHEST.size / 2;
    return (
      at + half >= this.barPos && at - half <= this.barPos + this.setup.width
    );
  }

  /** True when the fish is inside the bar. */
  get inZone(): boolean {
    return (
      this.fishPos >= this.barPos &&
      this.fishPos <= this.barPos + this.setup.width
    );
  }

  private pickTarget(random: () => number): void {
    const { behaviour, difficulty } = this.setup;
    const d = difficulty / 100;
    const at = (lo: number, hi: number) => lo + random() * (hi - lo);
    let reach: [number, number];
    let wait: [number, number];
    switch (behaviour) {
      case "smooth":
        reach = [-0.2, 0.2];
        wait = [1.2, 2.4];
        break;
      case "sinker":
        reach = [-0.45, 0.15];
        wait = [0.7, 1.6];
        break;
      case "floater":
        reach = [-0.15, 0.45];
        wait = [0.7, 1.6];
        break;
      case "dart": {
        const r = 0.2 + 0.5 * d;
        reach = [-r, r];
        wait = [0.3, 1.0];
        break;
      }
      default:
        reach = [-0.4, 0.4];
        wait = [0.6, 1.6];
    }
    this.target = Math.min(Math.max(this.fishPos + at(...reach), 0), 1);
    this.retarget = at(...wait);
  }

  /** The fish's pace along the track, per second. */
  private pace(): number {
    const { behaviour, difficulty, assist } = this.setup;
    let v = 0.15 + 0.55 * (difficulty / 100);
    if (behaviour === "smooth") v *= 0.7;
    if (behaviour === "dart") v *= 1.8;
    if (behaviour === "sinker" && this.target < this.fishPos) v *= 1.3;
    if (behaviour === "floater" && this.target > this.fishPos) v *= 1.3;
    return assist === 1 ? v * BAR.assistCalm : v;
  }

  /** Advance by `dt` seconds with the input held or not. */
  step(dt: number, held: boolean, random: () => number): void {
    if (this.state !== "playing") return;
    const top = 1 - this.setup.width;
    this.barVel += (held ? BAR.lift : -BAR.gravity) * dt;
    this.barVel = Math.min(Math.max(this.barVel, -BAR.maxSpeed), BAR.maxSpeed);
    this.barPos += this.barVel * dt;
    if (this.barPos <= 0) {
      this.barPos = 0;
      this.barVel = Math.max(this.barVel, 0);
    } else if (this.barPos >= top) {
      this.barPos = top;
      this.barVel = Math.min(this.barVel, 0);
    }

    this.retarget -= dt;
    if (this.retarget <= 0) this.pickTarget(random);
    const move = this.pace() * dt;
    const gap = this.target - this.fishPos;
    this.fishPos += Math.abs(gap) <= move ? gap : Math.sign(gap) * move;

    // The chest is fetched with the bar and never touches a perfect catch.
    if (this.chestAt !== undefined && !this.chestGot) {
      if (this.chestIn > 0) this.chestIn -= dt;
      else {
        this.chestProgress +=
          (this.chestInZone ? CHEST.gain : -CHEST.loss) * dt;
        this.chestProgress = Math.max(this.chestProgress, 0);
        if (this.chestProgress >= 1) {
          this.chestProgress = 1;
          this.chestGot = true;
        }
      }
    }

    if (this.inZone) this.progress += BAR.gain * dt;
    else {
      this.perfect = false;
      if (!this.setup.tutorial)
        this.progress -=
          BAR.loss * (this.setup.assist === 1 ? BAR.assistLoss : 1) * dt;
    }
    if (this.progress >= 1) {
      this.progress = 1;
      this.state = "caught";
    } else if (this.progress <= 0) {
      this.progress = 0;
      this.state = "lost";
    }
  }
}

// ---- the catch

/** Silver and gold cut-offs of the size roll (note 21). */
export const SILVER_AT = 0.33;
export const GOLD_AT = 0.67;

/** The hidden size roll: `random * (0.5 + 0.05 * level) + 0.1 * distance`. */
export function sizeRoll(
  level: number,
  distance: number,
  random: () => number,
): number {
  return random() * (0.5 + 0.05 * level) + 0.1 * distance;
}

/** The largest value the size roll can take, for turning it into a length. */
export function sizeRollMax(level: number): number {
  return 0.6 + 0.05 * level;
}

/** Quality from the size roll. A perfect catch lifts any fish one grade, so gold becomes Hearthsilver (note 07). */
export function catchQuality(roll: number, perfect: boolean): Quality {
  const base: Quality =
    roll >= GOLD_AT ? "gold" : roll >= SILVER_AT ? "silver" : "normal";
  if (!perfect) return base;
  return QUALITIES[
    Math.min(QUALITIES.indexOf(base) + 1, QUALITIES.length - 1)
  ] as Quality;
}

/** A fish's length in cm from the size roll. */
export function fishLength(fish: FishDef, roll: number, level: number): number {
  const share = Math.min(Math.max(roll / sizeRollMax(level), 0), 1);
  const [lo, hi] = fish.length;
  return Math.round(lo + share * (hi - lo));
}

/** XP for a catch: the harvest formula on the price, one and a half times for a perfect catch. */
export function catchXp(fish: FishDef, perfect: boolean): number {
  return Math.floor(harvestXp(fish.sellPrice) * (perfect ? 1.5 : 1));
}

export interface FishRecord {
  count: number;
  /** Longest catch in cm. */
  longest: number;
}

export interface FishingSave {
  caught: Record<string, FishRecord>;
  /** Water finds lifted (note 93). Absent in older saves. */
  finds?: number;
}

/** What has been caught: how many of each fish and the longest. Saved with the game. */
export class FishLog {
  private caught = new Map<string, FishRecord>();
  private finds = 0;

  /**
   * Water finds lifted. They count toward the "catch N fish" total only, never the kinds,
   * the roster or the Fish completion category (note 93, owner 2026-11-12).
   */
  get findsLifted(): number {
    return this.finds;
  }

  noteFind(): void {
    this.finds += 1;
  }

  record(id: string): FishRecord | undefined {
    return this.caught.get(id);
  }

  /** Total fish landed. */
  get total(): number {
    let n = 0;
    for (const r of this.caught.values()) n += r.count;
    return n + this.finds;
  }

  /** Different fish landed. */
  get kinds(): number {
    return this.caught.size;
  }

  has(id: string): boolean {
    return this.caught.has(id);
  }

  /** Note a catch. Reports whether it was the first of the kind and a new longest. */
  note(id: string, length: number): { first: boolean; record: boolean } {
    const prev = this.caught.get(id);
    const record = prev !== undefined && length > prev.longest;
    this.caught.set(id, {
      count: (prev?.count ?? 0) + 1,
      longest: Math.max(prev?.longest ?? 0, length),
    });
    return { first: prev === undefined, record };
  }

  save(): FishingSave {
    return {
      caught: Object.fromEntries(
        [...this.caught].map(([id, r]) => [id, { ...r }]),
      ),
      ...(this.finds > 0 ? { finds: this.finds } : {}),
    };
  }

  load(raw: unknown): void {
    this.caught = new Map();
    this.finds = 0;
    if (typeof raw !== "object" || raw === null) return;
    const finds = (raw as Partial<FishingSave>).finds;
    if (typeof finds === "number" && Number.isFinite(finds) && finds > 0)
      this.finds = Math.floor(finds);
    const caught = (raw as Partial<FishingSave>).caught;
    if (typeof caught !== "object" || caught === null) return;
    for (const [id, r] of Object.entries(caught)) {
      if (
        !(fishById(id) || marketPier.fish.some((f) => f.id === id)) ||
        typeof r !== "object" ||
        r === null
      )
        continue;
      const { count, longest } = r as Partial<FishRecord>;
      if (
        typeof count === "number" &&
        Number.isFinite(count) &&
        count > 0 &&
        typeof longest === "number" &&
        Number.isFinite(longest) &&
        longest >= 0
      )
        this.caught.set(id, { count, longest });
    }
  }
}

export interface CatchResult {
  fish: FishDef;
  quality: Quality;
  length: number;
  xp: number;
  /** The first catch of this kind. */
  first: boolean;
  /** A new longest of a kind already caught. */
  record: boolean;
  perfect: boolean;
  /** The catch lay on the ground: the backpack was full. */
  dropped: boolean;
  levelUp?: number;
}

/**
 * Land a fish: roll its size, set the quality, add it to the backpack (or drop
 * it at the player's feet if full, so a fish is never lost), log it and give XP.
 * Assist level two skips the fight: the size roll still decides the grade, and
 * the caller passes `perfect: false`.
 */
export function landFish(
  g: GameState,
  fish: FishDef,
  opts: {
    perfect: boolean;
    distance: number;
    random: () => number;
    /** Where an overflowing catch lies, in tiles. */
    at: { x: number; y: number };
  },
): CatchResult {
  const level = g.skills.level("fishing");
  const roll = sizeRoll(level, opts.distance, opts.random);
  const quality = catchQuality(roll, opts.perfect);
  const length = fishLength(fish, roll, level);
  const item = withQuality(fish.id, quality);
  let dropped = false;
  if (!g.inventory.add(item)) {
    g.ground.drop(opts.at.x, opts.at.y, item, 1);
    dropped = true;
  }
  const { first, record } = g.fishing.note(fish.id, length);
  if (fish.rarity === "legend")
    setFlag(g, legendFlag(fish.id, g.day.clock.day));
  const xp = catchXp(fish, opts.perfect);
  return {
    fish,
    quality,
    length,
    xp,
    first,
    record,
    perfect: opts.perfect,
    dropped,
    levelUp: g.skills.gain("fishing", xp),
  };
}
