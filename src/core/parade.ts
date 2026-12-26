import spots from "../content/festival-spots.json";
import { dateOf } from "./calendar";
import { hatById } from "./hats";
import { festivalDayToday, inZone, type Zone } from "./festivals";
import {
  PARADE_JOIN_CUTOFF,
  PARADE_LINE,
  PARADE_START,
  PARADE_TAIL,
  alongExact,
  paradeLaps,
  paradeSteps,
  type Tile,
} from "./festivalroutes";
import type { GameState } from "./save";
import { setFlag } from "./worldflags";

/**
 * The player's part in the Hat Parade march (`docs/design/82_festival_locations.md`,
 * "Hat Parade on the Hearthwell street"). The march is auto-play: a player on the
 * square in a hat between 14:00 and 14:30 falls in at the tail of the line, input
 * off, and the script walks them out to the turn and back with the villagers. A late
 * player (after 14:00) makes the villagers do one extra lap. Once a year the march
 * earns +20 friendship with each villager who marched (a placeholder to tune).
 * Pure rules; the scene only moves the farmer along `playerMarchAt`.
 */

export const PARADE_FESTIVAL = "hat-parade";
export const PARADE_MAP = "hearthwell";
/** The street's end, the square and its green, where the crowd stands (x 64 to 80, y 60 to 75). */
export const PARADE_SQUARE: Zone = { x: 64, y: 60, w: 17, h: 16 };
/** Friendship with each marcher for marching, once a year (placeholder). */
export const PARADE_FRIENDSHIP = 20;

const JOIN = "hat-parade-march";
const PAID = "hat-parade-friends";

/** The flag that says this year's march has an extra lap. */
export const lateLapFlag = (g: Pick<GameState, "day">): string =>
  `hat-parade-late:${year(g)}`;

const year = (g: Pick<GameState, "day">): number =>
  dateOf(g.day.clock.day).year;

/** The colour of the hat someone wears at the Hat Parade, all day long, or undefined on another day or for others. */
export function paradeHatColour(id: string, day: number): string | undefined {
  if (festivalDayToday(day)?.id !== PARADE_FESTIVAL) return undefined;
  const hat = (spots.paradeHats as Record<string, string>)[id];
  return hat ? hatById(hat)?.color : undefined;
}

/** Where and when the player fell into this year's line: the minute and the tile they stood on. */
export interface Joined {
  at: number;
  stand: Tile;
}

/** This year's join, if the player marched (or is marching). */
export function paradeJoin(
  g: Pick<GameState, "day" | "festivalsJoined">,
): Joined | undefined {
  const prefix = `${JOIN}:${year(g)}:`;
  const key = g.festivalsJoined.find((k) => k.startsWith(prefix));
  if (!key) return undefined;
  const [at, x, y] = key.slice(prefix.length).split(":").map(Number);
  return { at: at!, stand: [x!, y!] };
}

/** The minute the player joined, for `FestivalOpts.paradeJoinedAt` (the extra lap). */
export const paradeJoinedAt = (
  g: Pick<GameState, "day" | "festivalsJoined">,
): number | undefined => paradeJoin(g)?.at;

/** Why the player cannot fall into the line here and now, or undefined when they can. */
export function paradeJoinProblem(
  g: GameState,
  mapId: string,
  x: number,
  y: number,
): string | undefined {
  if (festivalDayToday(g.day.clock.day)?.id !== PARADE_FESTIVAL)
    return "There is no march today.";
  if (mapId !== PARADE_MAP || !inZone(PARADE_SQUARE, x, y))
    return "The march forms on the square.";
  if (paradeJoin(g)) return "You have marched today.";
  if (g.day.clock.minutes < PARADE_START)
    return "The march forms at two o'clock.";
  if (g.day.clock.minutes > PARADE_JOIN_CUTOFF)
    return "The march has gone by. You watch it from the square.";
  if (g.wardrobe.wornOf("hat") === undefined)
    return "Wear a hat to join the march.";
  return undefined;
}

/** Fall in at the tail from a tile. Returns the problem, or undefined once joined. */
export function joinParade(
  g: GameState,
  mapId: string,
  x: number,
  y: number,
): string | undefined {
  const problem = paradeJoinProblem(g, mapId, x, y);
  if (problem) return problem;
  // The clock runs on for the extra lap, whoever in the session joined it.
  if (g.day.clock.minutes > PARADE_START) setFlag(g, lateLapFlag(g));
  g.festivalsJoined.push(`${JOIN}:${year(g)}:${g.day.clock.minutes}:${x}:${y}`);
  return undefined;
}

/** The player's timed path: tail of the last lap, walking in from where they stood and back. */
function steps(j: Joined) {
  const laps = paradeLaps(j.at);
  return paradeSteps(j.stand, PARADE_TAIL, laps[laps.length - 1]!);
}

/** The game minute the player's march is over and control returns. */
export const paradeEnd = (j: Joined): number => {
  const s = steps(j);
  return s[s.length - 1]!.t;
};

/**
 * Where the scripted player is at a game minute: `waiting` at the
 * tile they joined on until the line comes, `marching` with a place between tiles, `done` once it is over.
 */
export function playerMarchAt(
  j: Joined,
  minutes: number,
): { state: "waiting" | "marching" | "done"; tile: Tile } {
  const s = steps(j);
  if (minutes < s[0]!.t) return { state: "waiting", tile: j.stand };
  if (minutes > s[s.length - 1]!.t) return { state: "done", tile: j.stand };
  return { state: "marching", tile: alongExact(s, minutes) ?? j.stand };
}

/**
 * The march is over: +20 friendship with each marcher, once a year. Returns the
 * line to show (Cuthbert's closing words).
 */
export function finishParade(g: GameState): string {
  const key = `${PAID}:${year(g)}`;
  if (g.festivalsJoined.includes(key))
    return "Cuthbert: Well marched. The square is yours again.";
  g.festivalsJoined.push(key);
  for (const id of PARADE_LINE) g.friendship.award(id, PARADE_FRIENDSHIP);
  return "Cuthbert: Well marched, everyone. The whole village cheered you home.";
}
