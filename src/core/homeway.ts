import type { Exit } from "./map";
import type { Vec } from "./movement";
import { compassOf } from "./tracker";

/**
 * Which way home is (note 148, player 13): a new player stood lost among their own farm's trees at bedtime, with a goal
 * that said to go to bed and a map that said only "the farm". The next one was told "east" in the Forest, where the
 * road goes north first, and spent half a day in the trees: the way is the way on foot, along the roads. Pure rules.
 */

/** The open exits of a map. */
type ExitsOf = (mapId: string) => readonly Exit[];

const HOUSE = "house";
/** Nearer than this, in steps, the way out is on screen: no word needed. */
const NEAR = 6;

/** The exit that begins the shortest way from a map to the one the house stands on: the house door itself there. */
export const exitHome = (mapId: string, exitsOf: ExitsOf): Exit | undefined =>
  exitToward(mapId, exitsOf, (map) => map === HOUSE);

/** The exit that begins the way through the fewest maps to one of those that `there` names. */
export function exitToward(
  mapId: string,
  exitsOf: ExitsOf,
  there: (mapId: string) => boolean,
): Exit | undefined {
  const seen = new Set([mapId]);
  let row = exitsOf(mapId).map((e) => ({ first: e, to: e.map }));
  while (row.length > 0) {
    const home = row.find((r) => there(r.to));
    if (home) return home.first;
    const next: typeof row = [];
    for (const r of row) {
      if (seen.has(r.to)) continue;
      seen.add(r.to);
      next.push(...exitsOf(r.to).map((e) => ({ first: r.first, to: e.map })));
    }
    row = next;
  }
  return undefined;
}

/** A step off the road counts as this many on it: a road is found and followed, a gap between trees is not. */
const OFF_ROAD = 4;
/** And so many more for each thing beside it: between two stones the trail was a snag at every step (note 148, player n12). */
const TIGHT = 2;
/** A bend that strays less than this from a straight line is not worth a word. */
const BEND = 7;
const MAX_LEGS = 4;

/** The ground of one map, as the way home needs it. */
export interface WayGround {
  width: number;
  height: number;
  blocked: (x: number, y: number) => boolean;
  isPath: (x: number, y: number) => boolean;
}

/** For each tile, the next tile on the way to the exit: -1 where there is none, itself at the exit. */
export interface WayField {
  width: number;
  next: Int32Array;
}

/** The best way to an exit from everywhere on its map, so asking from each step is cheap. */
export function wayField(
  g: WayGround,
  exit: Pick<Exit, "x" | "y" | "w" | "h">,
): WayField {
  const { width, height } = g;
  const next = new Int32Array(width * height).fill(-1);
  const cost = new Float64Array(width * height).fill(Infinity);
  // Whole small costs: a list of tiles for each cost, taken in order.
  const rows: number[][] = [[]];
  for (let y = exit.y; y < exit.y + exit.h; y++)
    for (let x = exit.x; x < exit.x + exit.w; x++) {
      const k = y * width + x;
      cost[k] = 0;
      next[k] = k;
      rows[0]!.push(k);
    }
  for (let c = 0; c < rows.length; c++)
    for (const k of rows[c] ?? []) {
      if (cost[k] !== c) continue;
      const x = k % width;
      const y = (k - x) / width;
      const beside = [
        [x + 1, y],
        [x - 1, y],
        [x, y + 1],
        [x, y - 1],
      ] as const;
      const step =
        c +
        (g.isPath(x, y)
          ? 1
          : OFF_ROAD +
            TIGHT * beside.filter(([nx, ny]) => g.blocked(nx, ny)).length);
      for (const [nx, ny] of beside) {
        if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
        const nk = ny * width + nx;
        if (step >= cost[nk]! || g.blocked(nx, ny)) continue;
        cost[nk] = step;
        next[nk] = k;
        (rows[step] ??= []).push(nk);
      }
    }
  return { width, next };
}

/** The tiles from here to the exit, both ends in it. Empty when there is no way. */
function routeOf(f: WayField, at: Vec): Vec[] {
  const out: Vec[] = [];
  let k = at.y * f.width + at.x;
  while (f.next[k] !== undefined && f.next[k] !== -1) {
    out.push({ x: k % f.width, y: Math.floor(k / f.width) });
    if (f.next[k] === k) return out;
    k = f.next[k]!;
  }
  return [];
}

/** The next tiles on foot, at most `n`, without the one stood on and the next, where the farmer's own head is. Empty close by, where the way out is on screen. */
export function wayAhead(f: WayField, at: Vec, n: number): Vec[] {
  const route = routeOf(f, at);
  return route.length <= NEAR ? [] : route.slice(2, n + 2);
}

/** All the tiles still to walk to the exit, without the one stood on. */
export const wayOn = (f: WayField, at: Vec): Vec[] => routeOf(f, at).slice(1);

/** The corners of a route, without the small bends. */
function corners(route: readonly Vec[]): Vec[] {
  const a = route[0]!;
  const b = route[route.length - 1]!;
  const long = Math.hypot(b.x - a.x, b.y - a.y) || 1;
  let far = 0;
  let at = 0;
  route.forEach((p, i) => {
    const off =
      Math.abs((b.x - a.x) * (a.y - p.y) - (a.x - p.x) * (b.y - a.y)) / long;
    if (off > far) [far, at] = [off, i];
  });
  if (far < BEND) return [a, b];
  return [
    ...corners(route.slice(0, at + 1)),
    ...corners(route.slice(at)).slice(1),
  ];
}

/** ["north", "east", "south"]: the way home on foot, at most four legs. Empty close by, or where there is no way. */
export function homeLegs(f: WayField, at: Vec): string[] {
  const route = routeOf(f, at);
  if (route.length <= NEAR) return [];
  const turns = corners(route);
  const legs: string[] = [];
  for (let i = 1; i < turns.length; i++) {
    const [a, b] = [turns[i - 1]!, turns[i]!];
    const word = compassOf(Math.atan2(b.y - a.y, b.x - a.x));
    if (word !== legs[legs.length - 1]) legs.push(word);
  }
  return legs.slice(0, MAX_LEGS);
}

/** A first stretch shorter than this is over before it is read. */
const SHORT = 4;

/**
 * "south about 30 steps, then east": the next two stretches, with the length of the first. Without it a player walked
 * past the turn and met the opposite word (note 148, player 29). Empty close by, or where there is no way.
 */
export function nextStretch(f: WayField, at: Vec): string {
  const route = routeOf(f, at);
  if (route.length <= NEAR) return "";
  const turns = corners(route);
  const legs: { word: string; steps: number }[] = [];
  for (let i = 1; i < turns.length; i++) {
    const [a, b] = [turns[i - 1]!, turns[i]!];
    const word = compassOf(Math.atan2(b.y - a.y, b.x - a.x));
    const steps = Math.max(Math.abs(b.x - a.x), Math.abs(b.y - a.y));
    const last = legs[legs.length - 1];
    if (last?.word === word) last.steps += steps;
    else legs.push({ word, steps });
  }
  if (legs.length > 1 && legs[0]!.steps < SHORT) legs.shift();
  const [first, then] = legs;
  if (!first) return "";
  const far =
    first.steps < 10
      ? "a few steps"
      : `about ${Math.round(first.steps / 10) * 10} steps`;
  return `${first.word} ${far}${then ? `, then ${then.word}` : ""}`;
}

/** "east, north, then south", or "west". */
export const legWords = (legs: readonly string[]): string =>
  legs.length < 2
    ? legs.join("")
    : `${legs.slice(0, -1).join(", ")}, then ${legs[legs.length - 1]!}`;
