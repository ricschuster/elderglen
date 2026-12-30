import { luckyChance } from "./dayluck";
import creatureData from "../content/creatures.json";
import type { Inflicts } from "./effects";
import { dangerCount, dangerDropChance, dangerHealth } from "./danger";
import type { Vec } from "./movement";
import { tileKey } from "./tilekey";

/**
 * The first creatures of the mines (`docs/design/22_mines.md`, "Creatures" and
 * "The rules of a fight"). Pure rules, free of Phaser: a creature is a point
 * with a small state machine, stepped by the scene each frame. Every attack has
 * a wind up the player can see, nothing is faster than walking, and a creature
 * that hits steps back and pauses. Content is `src/content/creatures.json`.
 */

export interface DropDef {
  id: string;
  /** When present, the drop is one item picked from this list instead of `id` (a gem of the band, note 22). */
  oneOf?: string[];
  chance: number;
  min: number;
  max: number;
}

export interface CreatureDef {
  id: string;
  name: string;
  /**
   * "shuffler" walks at the player, "drifter" floats in slow loops, "hopper"
   * moves in three short hops and rests, "dasher" winds up and then makes one
   * straight, shown dash.
   */
  behaviour: "shuffler" | "drifter" | "hopper" | "dasher";
  /** The mine bands (1 to 3) the creature lives in. */
  bands: number[];
  hp: number;
  /** Health a touch costs. */
  touch: number;
  /** Pixels a second. Walking is 80, so no creature outruns the player. */
  speed: number;
  /** Tiles at which it notices the player. */
  sight: number;
  /** Tiles at which it starts an attack. */
  reach: number;
  /** Seconds of wind up before a hit lands. */
  windup: number;
  /** Seconds of pause after a hit. */
  recover: number;
  drops: DropDef[];
  /** Combat XP for a beaten one, by band (placeholder). */
  xp: number;
  /** Kills that meet its slayer goal (note 22). Kinds sharing a `group` share one goal. Absent: no goal (the Burrmouse, note 73). */
  goal?: number;
  /** An item stack handed over free, once, when the slayer goal is met (ours; rings use rings.json `slayer`). */
  reward?: { item: string; count: number };
  /** Slayer group, for kinds that count together (the Gloop colours). */
  group?: string;
  /** A dasher's fixed dash: pixels a second and seconds it lasts. */
  dash?: { speed: number; time: number };
  /** Plays dead as a rock until the player is within sight. */
  sleeper?: boolean;
  /** Splits once when first hit. */
  splits?: boolean;
  /**
   * Armour: "front" halves blade and sling hits that come from the front,
   * "rolled" does so while the creature is curled up (winding up or dashing).
   * A club ignores it (note 22).
   */
  armour?: "front" | "rolled";
  /** The bad effect a landed hit may carry, and the chance (note 94). */
  inflicts?: Inflicts;
  /** A gilded variant of the `of` creature, found in `band` on its own dry streak (note 22). Never in the normal spawn pool. */
  rare?: { of: string; band: number };
  /** Person height (the Old Digger, note 141): the health bar sits higher and a hit reaches any point of it. */
  tall?: boolean;
  /** Runs from the player and never attacks (the Golden Gloop). */
  flees?: boolean;
}

export const CREATURES = creatureData as CreatureDef[];

export const creatureById = (id: string): CreatureDef | undefined =>
  CREATURES.find((c) => c.id === id);

/** The kind a kill is tallied under: a rare creature counts as its base creature (slayer goals, note 22). */
export const baseKind = (kind: string): string =>
  creatureById(kind)?.rare?.of ?? kind;

/** The rare creature of a band (1 to 3), if it has one. */
export const rareOfBand = (band: number): CreatureDef | undefined =>
  CREATURES.find((c) => c.rare?.band === band);

/** Rare spawn dry streak (placeholders, note 22): a chance per creature spawned, rising per miss, capped. */
export const RARE_BASE = 0.002;
export const RARE_STEP = 0.0005;
export const RARE_CAP = 0.03;

/** The chance the next creature spawned is its band's rare, after `misses` that were not. */
export const rareChance = (misses: number): number =>
  Math.min(RARE_BASE + RARE_STEP * misses, RARE_CAP);

/**
 * Roll the rare dry streak for every creature of a new floor: a hit turns that
 * creature into the band's rare (and resets the streak), a miss adds one.
 * Returns the new miss count. Mutates `list`.
 */
export function applyRares(
  list: Creature[],
  band: number,
  misses: number,
  random: () => number,
): number {
  const rare = rareOfBand(band);
  if (!rare) return misses;
  for (const c of list) {
    if (random() < rareChance(misses)) {
      c.kind = rare.id;
      c.hp = rare.hp;
      misses = 0;
    } else misses += 1;
  }
  return misses;
}

/** Seconds a creature stays dazed after a hit from a weapon (placeholder). */
export const STAGGER = 0.4;
/** Tiles away that make a creature lose interest, and how long that takes in seconds (note 22). */
export const LOSE_TILES = 6;
export const LOSE_SECONDS = 3;
/** Share of a wind up that assist adds (note 22: assist widens telegraphs). */
export const ASSIST_WINDUP = 1.5;
/** Pixels a hit pushes the creature back, as a short step. */
const STEP_BACK = 14;
/** Tiles within which a dash lands its hit. */
const DASH_HIT = 0.7;
/** A hopper's cycle in seconds, and the three hops in it as [start, end] (note 22: a fixed three step pattern). */
const HOP_CYCLE = 2.1;
const HOPS = [
  [0, 0.3],
  [0.5, 0.8],
  [1, 1.3],
];

export type CreatureState =
  "wander" | "chase" | "windup" | "dash" | "recover" | "stagger";

export interface Creature {
  uid: number;
  kind: string;
  /** Feet position in world pixels, like the player's. */
  x: number;
  y: number;
  hp: number;
  state: CreatureState;
  /** Seconds left in the state, where it has a timer. */
  t: number;
  /** Direction of the current wander, or the dust moth's loop angle. */
  angle: number;
  /** Seconds the player has been out of range (loses interest at `LOSE_SECONDS`). */
  away: number;
  /** Direction it faces, in radians, kept toward the player while it is awake. */
  face: number;
  /** A dash has already landed its hit. */
  struck: boolean;
  /** A small Gloop split from a bigger one. */
  small?: boolean;
  /** Full health as the host told a guest (for the health bar); never saved. */
  maxHp?: number;
}

export interface CreatureSave {
  uid: number;
  kind: string;
  x: number;
  y: number;
  hp: number;
  small?: boolean;
  /** Full health, sent to guests in the `creatures` message for the health bar (note 109). */
  max?: number;
}

/** Full health of a creature, for its health bar: three times the base on a dangerous floor. */
export const creatureMax = (c: Creature, dangerous: boolean): number =>
  Math.max(
    c.hp,
    c.maxHp ?? 0,
    dangerHealth(creatureById(c.kind)?.hp ?? 0, dangerous),
  );

/** The creatures of a band, in the order they are listed in the data. */
export const creaturesOfBand = (band: number): CreatureDef[] =>
  CREATURES.filter((c) => c.bands.includes(band));

/** The mine band (1 to 3) a floor is in. Three bands of 40. */
export const bandNumber = (floor: number): number =>
  floor <= 40 ? 1 : floor <= 80 ? 2 : 3;

/** True on a floor that has creatures at all, so health shows there (note 22, decision 17). */
export const floorHasCreatures = (floor: number): boolean =>
  creaturesOfBand(bandNumber(floor)).length > 0;

export function newCreature(
  uid: number,
  kind: string,
  x: number,
  y: number,
): Creature {
  const def = creatureById(kind);
  return {
    uid,
    kind,
    x,
    y,
    hp: def?.hp ?? 1,
    state: "wander",
    t: 0,
    angle: 0,
    away: 0,
    face: Math.PI / 2,
    struck: false,
  };
}

export const saveCreature = (c: Creature): CreatureSave => ({
  uid: c.uid,
  kind: c.kind,
  x: c.x,
  y: c.y,
  hp: c.hp,
  ...(c.small ? { small: true } : {}),
});

export function loadCreature(s: CreatureSave): Creature | undefined {
  const def = creatureById(s.kind);
  if (!def || !Number.isFinite(s.x) || !Number.isFinite(s.y)) return undefined;
  const c = newCreature(s.uid, s.kind, s.x, s.y);
  // A dangerous floor gives three times the health, so the cap is the largest of these.
  c.hp = Math.min(Math.max(Math.round(s.hp), 1), dangerHealth(def.hp, true));
  if (s.small === true) c.small = true;
  if (typeof s.max === "number" && Number.isFinite(s.max) && s.max > 0)
    c.maxHp = Math.min(Math.round(s.max), dangerHealth(def.hp, true));
  return c;
}

/** How many creatures a floor holds: 2 to 5 in the first band (placeholder, note 22). */
export function creatureCount(band: number, random: () => number): number {
  const [lo, hi] = band === 1 ? [2, 5] : [4, 8];
  return lo + Math.floor(random() * (hi - lo + 1));
}

/**
 * Where creatures start on a floor: open tiles that hold no rock, wall, ladder
 * or the way up, at least `keepAway` tiles from the arrival. A creature never
 * spawns on a stair or a ladder (note 22). Positions are the tile's feet point.
 */
export function spawnCreatures(
  floor: number,
  random: () => number,
  open: (x: number, y: number) => boolean,
  width: number,
  height: number,
  arrive: Vec,
  tileSize = 16,
  keepAway = 6,
  more = 0,
  /** Dangerous mode: creatures a floor times 1.5, the base and the extra together (note 22). */
  dangerous = false,
): Creature[] {
  const kinds = creaturesOfBand(bandNumber(floor));
  if (kinds.length === 0) return [];
  const out: Creature[] = [];
  const used = new Set<string>();
  const want = dangerCount(
    creatureCount(bandNumber(floor), random) + more,
    dangerous,
  );
  for (let tries = 0; out.length < want && tries < 600; tries++) {
    const x = 1 + Math.floor(random() * (width - 2));
    const y = 1 + Math.floor(random() * (height - 2));
    if (!open(x, y) || used.has(tileKey(x, y))) continue;
    if (Math.max(Math.abs(x - arrive.x), Math.abs(y - arrive.y)) < keepAway)
      continue;
    used.add(tileKey(x, y));
    const kind = kinds[Math.floor(random() * kinds.length)]!;
    const made = newCreature(
      out.length + 1,
      kind.id,
      (x + 0.5) * tileSize,
      (y + 1) * tileSize - 2,
    );
    made.hp = dangerHealth(made.hp, dangerous);
    out.push(made);
  }
  return out;
}

export interface StepWorld {
  player: Vec;
  /** The creature's feet box, used to walk without entering walls. */
  walk: (c: Creature, dx: number, dy: number) => Vec;
  /** A random number in 0..1. */
  random: () => number;
  assist: boolean;
  tileSize: number;
  /** Oil of Garlic: this creature ignores the player (note 89). */
  calm?: boolean;
}

export interface StepResult {
  /** Health the player loses from a hit that landed this step, if any. */
  hit?: number;
}

const dist = (a: Vec, b: Vec) => Math.hypot(a.x - b.x, a.y - b.y);

/** Advance one creature by `dt` seconds. Mutates it. */
export function stepCreature(
  c: Creature,
  dt: number,
  w: StepWorld,
): StepResult {
  const def = creatureById(c.kind);
  if (!def) return {};
  const touch = c.small ? Math.max(1, Math.ceil(def.touch / 2)) : def.touch;
  const d = dist(c, w.player);
  const dir =
    d > 0
      ? { x: (w.player.x - c.x) / d, y: (w.player.y - c.y) / d }
      : { x: 0, y: 0 };
  if (
    d > 0 &&
    c.state !== "stagger" &&
    c.state !== "recover" &&
    c.state !== "dash"
  )
    c.face = Math.atan2(dir.y, dir.x);
  // Calmed by oil: it drops any chase or attack and only wanders.
  if (
    w.calm &&
    (c.state === "chase" || c.state === "windup" || c.state === "dash")
  )
    c.state = "wander";
  const go = (vx: number, vy: number) => {
    const next = w.walk(c, vx * dt, vy * dt);
    c.x = next.x;
    c.y = next.y;
  };

  if (c.state === "stagger" || c.state === "recover") {
    c.t -= dt;
    if (c.state === "recover" && c.t > def.recover - 0.3)
      // A creature that hits steps back and pauses.
      go((-dir.x * STEP_BACK) / 0.3, (-dir.y * STEP_BACK) / 0.3);
    if (c.t <= 0) c.state = "wander";
    return {};
  }

  if (c.state === "dash" && def.dash) {
    c.t -= dt;
    const before = { x: c.x, y: c.y };
    go(Math.cos(c.angle) * def.dash.speed, Math.sin(c.angle) * def.dash.speed);
    const blocked = c.x === before.x && c.y === before.y;
    const lands = d <= DASH_HIT * w.tileSize;
    if (lands || blocked || c.t <= 0) {
      c.state = "recover";
      c.t = def.recover;
      c.away = 0;
    }
    return lands ? { hit: touch } : {};
  }

  if (c.state === "windup") {
    c.t -= dt;
    if (c.t > 0) return {};
    if (def.behaviour === "dasher" && def.dash) {
      // The dash is straight and locked at the end of the wind up: step aside.
      c.state = "dash";
      c.t = def.dash.time;
      c.angle = Math.atan2(dir.y, dir.x);
      return {};
    }
    // The hit lands only if the player is still close: walk away from a wind up.
    const near = d <= (def.reach + 0.3) * w.tileSize;
    c.state = "recover";
    c.t = def.recover;
    c.away = 0;
    return near ? { hit: touch } : {};
  }

  // Wander or chase.
  const sees = !w.calm && d <= def.sight * w.tileSize;
  if (c.state === "wander" && sees) c.state = "chase";
  if (c.state === "chase") {
    if (d > LOSE_TILES * w.tileSize) {
      c.away += dt;
      if (c.away >= LOSE_SECONDS) {
        c.state = "wander";
        c.away = 0;
      }
    } else c.away = 0;
  }

  if (c.state === "chase" && !def.flees && d <= def.reach * w.tileSize) {
    c.state = "windup";
    c.t = def.windup * (w.assist ? ASSIST_WINDUP : 1);
    return {};
  }

  if (def.behaviour === "dasher") {
    // Approaches slowly, or hangs still (a bat has no speed) until it dashes.
    if (c.state === "chase") go(dir.x * def.speed, dir.y * def.speed);
  } else if (def.behaviour === "hopper") {
    // Still until it notices the player, then three hops toward them and a rest.
    if (c.state === "chase") {
      c.angle = (c.angle + dt) % HOP_CYCLE;
      // A fleeing hopper runs the other way, never to attack.
      const sign = def.flees ? -1 : 1;
      if (HOPS.some(([a, b]) => c.angle >= a! && c.angle < b!))
        go(sign * dir.x * def.speed, sign * dir.y * def.speed);
    }
  } else if (def.behaviour === "shuffler") {
    if (c.state === "chase") go(dir.x * def.speed, dir.y * def.speed);
    else if (def.sleeper) {
      // Plays dead as a rock until the player comes near.
    } else {
      c.t -= dt;
      if (c.t <= 0) {
        c.t = 1 + w.random() * 1.5;
        c.angle = w.random() * Math.PI * 2;
      }
      go(
        Math.cos(c.angle) * def.speed * 0.4,
        Math.sin(c.angle) * def.speed * 0.4,
      );
    }
  } else {
    // A drifter loops lazily and leans toward the player once it notices them.
    c.angle += 1.2 * dt;
    const lean = c.state === "chase" ? 0.5 : 0;
    go(
      (Math.cos(c.angle) * (1 - lean) + dir.x * lean) * def.speed,
      (Math.sin(c.angle) * (1 - lean) + dir.y * lean) * def.speed,
    );
  }
  return {};
}

/** Hit a creature for `damage`. Returns true if it is now beaten. A hit daze pauses it, which breaks any wind up. */
export function hurtCreature(c: Creature, damage: number): boolean {
  c.hp -= damage;
  if (c.hp <= 0) return true;
  c.state = "stagger";
  c.t = STAGGER;
  return false;
}

/** What a beaten creature leaves: each drop rolls its chance, then a count in its range. */
export function rollDrops(
  def: CreatureDef,
  random: () => number,
  dangerous = false,
  /** The game day, for the day's luck on each chance. Without it the plain chances apply. */
  day?: number,
  /** The player's own luck steps on top of the day's (`meals.ts`). */
  luck = 0,
): { id: string; count: number }[] {
  const out: { id: string; count: number }[] = [];
  for (const d of def.drops) {
    const base = dangerDropChance(d.chance, dangerous);
    const chance =
      day === undefined ? base : luckyChance(base, "drop", day, luck);
    if (random() >= chance) continue;
    out.push({
      id: d.oneOf ? d.oneOf[Math.floor(random() * d.oneOf.length)]! : d.id,
      count: d.min + Math.floor(random() * (d.max - d.min + 1)),
    });
  }
  return out;
}

/** The tile (x, y) a creature stands in. */
export const creatureTile = (c: Creature, tileSize = 16): Vec => ({
  x: Math.floor(c.x / tileSize),
  y: Math.floor((c.y - 1) / tileSize),
});

/** Damage a weapon family does to a creature: armour halves it (never to nothing) unless the club swings (note 22). */
export function swingDamage(
  c: Creature,
  damage: number,
  family: string,
  from: Vec,
): number {
  const def = creatureById(c.kind);
  if (!def?.armour || family === "club") return damage;
  const covered =
    def.armour === "rolled"
      ? c.state === "windup" || c.state === "dash"
      : Math.cos(c.face) * (from.x - c.x) + Math.sin(c.face) * (from.y - c.y) >
        0;
  return covered ? Math.max(1, Math.ceil(damage / 2)) : damage;
}

/**
 * A Gloop that survives its first hit splits once: a small one with a single
 * health appears beside it. Returns the new one, or undefined.
 */
export function splitOff(c: Creature, uid: number): Creature | undefined {
  const def = creatureById(c.kind);
  if (!def?.splits || c.small || c.hp <= 0) return undefined;
  const small = newCreature(uid, c.kind, c.x + 10, c.y);
  small.small = true;
  small.hp = 1;
  small.state = "stagger";
  small.t = STAGGER;
  return small;
}

/** Combat XP for a beaten creature: a small split-off gives half. */
export function creatureXp(c: Creature): number {
  const def = creatureById(c.kind);
  if (!def) return 0;
  return c.small ? Math.ceil(def.xp / 2) : def.xp;
}

/** The slayer goals, one per kind or group (note 22): the kinds that count together and the kills needed. */
export interface SlayerGoal {
  id: string;
  name: string;
  kinds: string[];
  goal: number;
  /** A one-off item stack for meeting the goal, when it is not a ring. */
  reward?: { item: string; count: number };
}

export const SLAYER_GOALS: SlayerGoal[] = (() => {
  const out: SlayerGoal[] = [];
  for (const c of CREATURES) {
    if (c.goal === undefined) continue;
    const id = c.group ?? c.id;
    const have = out.find((g) => g.id === id);
    if (have) have.kinds.push(c.id);
    else
      out.push({
        id,
        name: c.group ? c.name.replace(/^\w+ /, "") : c.name,
        kinds: [c.id],
        goal: c.goal,
        ...(c.reward ? { reward: c.reward } : {}),
      });
  }
  return out;
})();

/** Kills toward a slayer goal, all of its kinds added together. */
export const slayerKills = (
  goal: SlayerGoal,
  kills: Record<string, number>,
): number => goal.kinds.reduce((n, k) => n + (kills[k] ?? 0), 0);
