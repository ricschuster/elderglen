// The Lamplighter (note 157): a one button runner. Pure rules on a fixed time
// step. Distances are in tiles, heights count upwards, time is in seconds.

import { seeded } from "./rng";

export const STEP = 1 / 120;
export const HALF_WIDTH = 0.25;
export const HERO_HEIGHT = 1.4;
export const PLATFORM_WIDTH = 4;
const STEP_UP = 0.3; // a ledge this small is climbed without tripping
const FALL_LIMIT = -4;

export interface Tuning {
  runSpeed: number;
  jumpHeight: number;
  holdTime: number;
  gravity: number;
  holdGravity: number;
  fallGravity: number;
  coyoteTime: number;
  bufferTime: number;
  wind: number;
  crumbleTiles: number;
}

export interface Ground {
  x0: number;
  x1: number;
  y: number;
  /** Set for cracked ground: the slab's number. */
  crumble?: number;
}

export interface Level {
  ground: Ground[];
  stones: { x: number; y: number }[];
  movers: { x0: number; x1: number; y: number }[];
  winds: { x0: number; x1: number; dir: number }[];
  oils: { id: number; x: number; y: number }[];
  /** The special finds: moths of light. */
  moths: { id: number; x: number; y: number }[];
  length: number;
  height: number;
}

export function emptyLevel(): Level {
  return {
    ground: [],
    stones: [],
    movers: [],
    winds: [],
    oils: [],
    moths: [],
    length: 0,
    height: 0,
  };
}

/**
 * Adds road to a level. Words: r<n> road, g<n> gap, u<n> and d<n> step up and
 * down, s loose stone, c<n> cracked ground, m<n> water with a log raft,
 * w+ w- w0 wind, o<height>[@offset] lamp oil, f<height>[@offset] a moth of
 * light. A line ending in *N repeats.
 */
export function addRoad(level: Level, line: string): Level {
  const words = line.trim().split(/\s+/);
  let times = 1;
  if (words.at(-1)?.startsWith("*")) times = Number(words.pop()!.slice(1));
  for (let i = 0; i < times; i++) for (const w of words) addWord(level, w);
  return level;
}

function road(level: Level, length: number): void {
  const last = level.ground.at(-1);
  const x0 = level.length;
  level.length += length;
  if (
    last &&
    last.crumble === undefined &&
    last.x1 === x0 &&
    last.y === level.height
  )
    last.x1 = level.length;
  else level.ground.push({ x0, x1: level.length, y: level.height });
}

function addWord(level: Level, word: string): void {
  const kind = word[0]!;
  const rest = word.slice(1);
  const n = Number(rest);
  if (kind === "r") road(level, n);
  else if (kind === "g") level.length += n;
  else if (kind === "u") level.height += n;
  else if (kind === "d") level.height -= n;
  else if (kind === "s") {
    level.stones.push({ x: level.length + 0.5, y: level.height });
    road(level, 1);
  } else if (kind === "c") {
    level.ground.push({
      x0: level.length,
      x1: level.length + n,
      y: level.height,
      crumble: level.ground.length,
    });
    level.length += n;
  } else if (kind === "m") {
    level.movers.push({
      x0: level.length,
      x1: level.length + n,
      y: level.height,
    });
    level.length += n;
  } else if (kind === "w") {
    const open = level.winds.at(-1);
    if (open && open.x1 === Infinity) open.x1 = level.length;
    if (rest !== "0")
      level.winds.push({
        x0: level.length,
        x1: Infinity,
        dir: rest === "+" ? 1 : -1,
      });
  } else if (kind === "o" || kind === "f") {
    const [h, dx] = rest.split("@").map(Number);
    const list = kind === "o" ? level.oils : level.moths;
    list.push({
      id: list.length,
      x: level.length + (dx ?? 0),
      y: level.height + h!,
    });
  } else throw new Error(`Unknown road word: ${word}`);
}

/** A stretch of the twelve lamps: a run up, the road, then the lamp. */
export function buildStretch(lines: string[]): Level {
  const level = emptyLevel();
  for (const line of lines) addRoad(level, line);
  addRoad(level, "r30"); // the road goes on past the lamp
  return level;
}

export function lampX(level: Level): number {
  return level.length - 24;
}

/** The left edge of a raft. It follows the hero, so it is always fair. */
export function moverLeft(m: Level["movers"][number], heroX: number): number {
  const room = m.x1 - m.x0 - PLATFORM_WIDTH;
  const sway = Math.max(0, Math.min(1.5, room / 2 - 1));
  return m.x0 + room / 2 + sway * Math.sin((heroX - m.x0) * 0.45);
}

export interface Hero {
  x: number;
  y: number;
  vy: number;
  grounded: boolean;
  coyote: number;
  buffer: number;
  holdLeft: number;
  /** Where the hero was when each cracked slab was first stood on. */
  cracked: Record<number, number>;
  got: number[];
  moths: number[];
  out: "" | "gap" | "trip";
}

export function newHero(x = 2, y = 0): Hero {
  return {
    x,
    y,
    vy: 0,
    grounded: true,
    coyote: 0,
    buffer: 0,
    holdLeft: 0,
    cracked: {},
    got: [],
    moths: [],
    out: "",
  };
}

export function cloneHero(h: Hero): Hero {
  return {
    ...h,
    cracked: { ...h.cracked },
    got: [...h.got],
    moths: [...h.moths],
  };
}

/** Take off speed that makes a fully held jump reach `jumpHeight`. */
export function jumpSpeed(t: Tuning): number {
  const g = t.gravity;
  const k = t.holdGravity;
  const a = 1 / (2 * g);
  const b = t.holdTime * (1 - k);
  const c = (g * t.holdTime ** 2 * (k * k - k)) / 2 - t.jumpHeight;
  return (-b + Math.sqrt(Math.max(0, b * b - 4 * a * c))) / (2 * a);
}

export function fallen(h: Hero, g: Ground, t: Tuning): boolean {
  if (g.crumble === undefined) return false;
  const from = h.cracked[g.crumble];
  return from !== undefined && h.x - from >= t.crumbleTiles;
}

export function windAt(level: Level, x: number): number {
  for (const w of level.winds) if (x >= w.x0 && x < w.x1) return w.dir;
  return 0;
}

export interface Input {
  /** The button is down. */
  held: boolean;
  /** The button went down since the last step. */
  pressed: boolean;
}

export type HeroEvent = "jump" | "land" | "oil" | "moth" | "gap" | "trip";

/** One fixed step. Changes `hero`. `windScale` softens the wind. */
export function stepHero(
  level: Level,
  hero: Hero,
  input: Input,
  t: Tuning,
  windScale = 1,
): HeroEvent[] {
  const events: HeroEvent[] = [];
  if (hero.out) return events;

  hero.buffer = input.pressed ? t.bufferTime : hero.buffer - STEP;
  if (hero.buffer > 0 && (hero.grounded || hero.coyote > 0)) {
    hero.vy = jumpSpeed(t);
    hero.grounded = false;
    hero.coyote = 0;
    hero.buffer = 0;
    hero.holdLeft = t.holdTime;
    events.push("jump");
  }

  const wind = hero.grounded ? 0 : windAt(level, hero.x) * t.wind * windScale;
  const prevX = hero.x;
  const prevY = hero.y;
  hero.x += t.runSpeed * (1 + wind) * STEP;

  if (!hero.grounded) {
    let g = t.gravity;
    if (hero.vy <= 0) g *= t.fallGravity;
    else if (input.held && hero.holdLeft > 0) g *= t.holdGravity;
    else hero.holdLeft = 0;
    hero.holdLeft -= STEP;
    hero.vy -= g * STEP;
    hero.y += hero.vy * STEP;
  }

  // Find what is under the hero, and whether a wall is in the way.
  let floor: number | undefined;
  let under: Ground | undefined;
  const support = (x0: number, x1: number, y: number) => {
    if (hero.x + HALF_WIDTH <= x0 || hero.x - HALF_WIDTH >= x1) return false;
    const reach = hero.grounded
      ? Math.abs(y - prevY) < 0.01
      : hero.vy <= 0 && prevY >= y - STEP_UP && hero.y <= y;
    if (!reach || (floor !== undefined && y <= floor)) return false;
    floor = y;
    return true;
  };
  for (const g of level.ground) {
    if (fallen(hero, g, t)) continue;
    if (support(g.x0, g.x1, g.y)) under = g;
    else if (
      prevX + HALF_WIDTH <= g.x0 &&
      hero.x + HALF_WIDTH > g.x0 &&
      hero.y < g.y - STEP_UP
    ) {
      hero.out = hero.y < g.y - 1 ? "gap" : "trip";
    }
  }
  for (const m of level.movers) {
    const left = moverLeft(m, hero.x);
    if (support(left, left + PLATFORM_WIDTH, m.y)) under = undefined;
  }

  if (!hero.out) {
    if (floor !== undefined) {
      if (!hero.grounded) events.push("land");
      hero.y = floor;
      hero.vy = 0;
      hero.grounded = true;
      if (under?.crumble !== undefined) hero.cracked[under.crumble] ??= hero.x;
    } else if (hero.grounded) {
      hero.grounded = false;
      hero.coyote = t.coyoteTime;
      hero.holdLeft = 0;
    } else {
      hero.coyote -= STEP;
    }
    for (const s of level.stones) {
      if (
        Math.abs(hero.x - s.x) < 0.3 + HALF_WIDTH - 0.1 &&
        hero.y < s.y + 0.55 &&
        hero.y > s.y - 0.6
      )
        hero.out = "trip";
    }
    if (hero.y < FALL_LIMIT + lowest(level, hero.x)) hero.out = "gap";
  }

  const touches = (o: { x: number; y: number }) =>
    Math.abs(hero.x - o.x) < 0.7 &&
    o.y > hero.y - 0.4 &&
    o.y < hero.y + HERO_HEIGHT + 0.2;
  for (const o of level.oils) {
    if (touches(o) && !hero.got.includes(o.id)) {
      hero.got.push(o.id);
      events.push("oil");
    }
  }
  for (const m of level.moths) {
    if (touches(m) && !hero.moths.includes(m.id)) {
      hero.moths.push(m.id);
      events.push("moth");
    }
  }
  if (hero.out) events.push(hero.out);
  return events;
}

/** The lowest road near `x`, so a fall is measured from where you are. */
function lowest(level: Level, x: number): number {
  let y: number | undefined;
  for (const g of level.ground)
    if (g.x1 > x - 12 && g.x0 < x + 12) y = Math.min(y ?? g.y, g.y);
  return y ?? 0;
}

// The twelve lamps: lives, oil and the lamps lit.

export interface Run {
  easy: boolean;
  lamps: number;
  lives: number;
  oil: number;
  /** Oil already taken, as "stretch:id", so it cannot be taken twice. */
  taken: string[];
  /** Moths caught, as "stretch:id". */
  moths: string[];
  /** The stretch (from 0) of each life lost. */
  lost: number[];
}

export interface RunRules {
  lives: number;
  easyLives: number;
  oilForLife: number;
  /** Lamps in one part of the road. */
  partSize: number;
  /** Moths hidden in one part. */
  partMoths: number;
}

export function newRun(rules: RunRules, easy: boolean): Run {
  return {
    easy,
    lamps: 0,
    lives: easy ? rules.easyLives : rules.lives,
    oil: 0,
    taken: [],
    moths: [],
    lost: [],
  };
}

/** Returns true when the drop filled the flask and gave a life. */
export function takeOil(run: Run, rules: RunRules, id: number): boolean {
  const key = `${run.lamps}:${id}`;
  if (run.taken.includes(key)) return false;
  run.taken.push(key);
  run.oil += 1;
  if (run.oil < rules.oilForLife) return false;
  run.oil -= rules.oilForLife;
  run.lives += 1;
  return true;
}

export interface MothCatch {
  /** False when this moth was caught before. */
  caught: boolean;
  /** True when it was the last of its part and gave one more life. */
  life: boolean;
}

/**
 * Catches a moth of the stretch being run. The last moth of a part gives one
 * more life at once. A moth counts once per run, so each part gives it once.
 */
export function takeMoth(run: Run, rules: RunRules, id: number): MothCatch {
  const key = `${run.lamps}:${id}`;
  if (run.moths.includes(key)) return { caught: false, life: false };
  run.moths.push(key);
  const part = Math.floor(run.lamps / rules.partSize);
  const life = mothsInPart(run, rules, part) === rules.partMoths;
  if (life) run.lives += 1;
  return { caught: true, life };
}

export function mothsInPart(run: Run, rules: RunRules, part: number): number {
  return run.moths.filter(
    (k) => Math.floor(Number(k.split(":")[0]) / rules.partSize) === part,
  ).length;
}

export interface PartEnd {
  part: number;
  /** Lives given back up to the starting number. */
  refilled: number;
}

/**
 * Lights the next lamp. At the end of a part (but not of the road) lives are
 * filled up to the starting number.
 */
export function lightLamp(
  run: Run,
  rules: RunRules,
  stretches: number,
): PartEnd | null {
  run.lamps += 1;
  if (run.lamps % rules.partSize !== 0) return null;
  const part = run.lamps / rules.partSize - 1;
  const base = run.easy ? rules.easyLives : rules.lives;
  const refilled = run.lamps < stretches ? Math.max(0, base - run.lives) : 0;
  run.lives += refilled;
  return { part, refilled };
}

/** Returns true when no lives are left and the road starts again. */
export function flameOut(run: Run): boolean {
  run.lives -= 1;
  run.lost.push(run.lamps);
  return run.lives <= 0;
}

/** Reads a saved run, or null when it is not a run that can be gone on with. */
export function readRun(raw: unknown, stretches: number): Run | null {
  if (typeof raw !== "object" || raw === null) return null;
  const r = raw as Partial<Run>;
  const whole = (n: unknown) => Number.isInteger(n) && (n as number) >= 0;
  if (!whole(r.lamps) || !whole(r.lives) || !whole(r.oil)) return null;
  if (r.lamps! >= stretches || r.lives! < 1 || !Array.isArray(r.taken))
    return null;
  const texts = (v: unknown): string[] =>
    Array.isArray(v) ? v.filter((x): x is string => typeof x === "string") : [];
  return {
    easy: r.easy === true,
    lamps: r.lamps!,
    lives: r.lives!,
    oil: r.oil!,
    taken: texts(r.taken),
    moths: texts(r.moths),
    lost: Array.isArray(r.lost) ? r.lost.filter(whole) : [],
  };
}

/** `readRun` from saved text. */
export function parseRun(text: string | null, stretches: number): Run | null {
  try {
    return readRun(JSON.parse(text ?? ""), stretches);
  } catch {
    return null;
  }
}

// The endless road.

export interface Piece {
  level: number;
  road: string;
}

export interface Endless {
  level: Level;
  rng: () => number;
  pieces: Piece[];
  last: number;
  /** Starts as far on as this, so harder pieces join at once. */
  skip: number;
}

export function newEndless(seed: number, pieces: Piece[], skip = 0): Endless {
  const level = addRoad(emptyLevel(), "r16");
  return { level, rng: seeded(seed), pieces, last: -1, skip };
}

/** Lays road until it reaches `upTo`. Harder pieces join as it goes. */
export function extendEndless(e: Endless, upTo: number): void {
  while (e.level.length < upTo) {
    const at = e.level.length + e.skip;
    const tier = at < 90 ? 0 : at < 260 ? 1 : 2;
    const pool = e.pieces
      .map((p, i) => ({ p, i }))
      .filter(({ p, i }) => p.level <= tier && i !== e.last);
    const pick = pool[Math.floor(e.rng() * pool.length)]!;
    e.last = pick.i;
    addRoad(e.level, pick.p.road);
  }
}

export function endlessScore(
  distance: number,
  oil: number,
  moths: number,
  points: { oilPoints: number; mothPoints: number },
): number {
  return (
    Math.floor(distance) + oil * points.oilPoints + moths * points.mothPoints
  );
}

export function endlessPace(
  distance: number,
  top: number,
  rampTiles: number,
): number {
  return 1 + (top - 1) * Math.min(1, Math.max(0, distance / rampTiles));
}
