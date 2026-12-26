// The clock at a festival held in place (note 111 "Owner rulings 2026-11-29", Stardew): it stands still from the
// moment the player is in until the festival ends, except while the Hat Parade march runs, which the organiser
// (Cuthbert) starts by talk. The Night Market is exempt (it has its own evenings and keeps the clock).
// Pure rules, free of Phaser and the DOM.
import { dateOf } from "./calendar";
import {
  festivalDayToday,
  festivalMapFor,
  festivalPlace,
  joinKey,
} from "./festivals";
import {
  PARADE_JOIN_CUTOFF,
  PARADE_PATH,
  PARADE_START,
  PARADE_TAIL,
  paradeLapMinutes,
  paradeLaps,
} from "./festivalroutes";
import { PARADE_FESTIVAL, lateLapFlag } from "./parade";
import type { GameState } from "./save";
import { hasFlag, setFlag } from "./worldflags";

/** The organiser of every festival held in place: the main event starts when a player talks to them. */
export const ORGANISER = "cuthbert";

/** Slack after the last marcher is home, so a player who fell in from the far corner of the square is done too. */
const PARADE_SLACK = 20;

const startedFlag = (g: Pick<GameState, "day">): string =>
  `hat-parade-started:${dateOf(g.day.clock.day).year}`;

/** The game minute the march is over for everyone (one lap from 14:00, the players walk home). */
export const PARADE_RUN_END: number =
  PARADE_START + paradeLapMinutes(PARADE_TAIL, PARADE_PATH[0]!) + PARADE_SLACK;

/** The same for the extra lap, which waits for the first one to end or the last join. */
export const PARADE_LATE_END: number =
  Math.max(...paradeLaps(PARADE_JOIN_CUTOFF)) +
  paradeLapMinutes(PARADE_TAIL, PARADE_PATH[0]!) +
  PARADE_SLACK;

/** True while the march runs: started today and not over. The clock ticks only for this. */
export function paradeRunning(
  g: Pick<GameState, "day" | "flags">,
  minutes = g.day.clock.minutes,
): boolean {
  const f = festivalDayToday(g.day.clock.day);
  return (
    f?.id === PARADE_FESTIVAL &&
    hasFlag(g, startedFlag(g)) &&
    minutes < (hasFlag(g, lateLapFlag(g)) ? PARADE_LATE_END : PARADE_RUN_END)
  );
}

/** Today's festival is held in place (no map of its own) on this map, and it is between its opening and its end. */
export function inPlaceHere(
  g: Pick<GameState, "day">,
  mapId: string,
  hallRestored = false,
): boolean {
  const day = g.day.clock.day;
  const f = festivalDayToday(day);
  if (!f) return false;
  const year = dateOf(day).year;
  if (festivalMapFor(f, year)) return false;
  const m = g.day.clock.minutes;
  return (
    m >= f.opens &&
    m < f.ends &&
    festivalPlace(f, hallRestored, year).map === mapId
  );
}

/** A festival held in place is on for this player: they went in and stand on its place's map in its hours. */
export function inPlaceOn(
  g: Pick<GameState, "day" | "festivalsJoined">,
  mapId: string,
  hallRestored = false,
): boolean {
  const f = festivalDayToday(g.day.clock.day);
  return (
    !!f &&
    g.festivalsJoined.includes(joinKey(f, g.day.clock.day)) &&
    inPlaceHere(g, mapId, hallRestored)
  );
}

/** True when the single player clock stands still: a festival held in place is on, and no march is running. */
export function inPlaceClockHeld(
  g: Pick<GameState, "day" | "festivalsJoined" | "flags">,
  mapId: string,
  hallRestored = false,
): boolean {
  return inPlaceOn(g, mapId, hallRestored) && !paradeRunning(g);
}

/** The festival that is drawn after dark, and the minute its light is drawn at (note 82, note 147 R4). */
const DUSK_FESTIVAL = "lamplight-evening";
export const DUSK_DRAWN = 20 * 60 + 30;

/**
 * The minute the light of this map is drawn at: the clock's, but at Lamplight Evening never earlier than
 * late dusk once the player is in, since the clock stands still from then on. Look only: every rule, the
 * clock on screen included, reads the clock itself.
 */
export function drawnMinutes(
  g: Pick<GameState, "day" | "festivalsJoined">,
  mapId: string,
  hallRestored = false,
): number {
  const { day, minutes } = g.day.clock;
  return minutes < DUSK_DRAWN &&
    festivalDayToday(day)?.id === DUSK_FESTIVAL &&
    inPlaceOn(g, mapId, hallRestored)
    ? DUSK_DRAWN
    : minutes;
}

/**
 * Cuthbert starts the march. The clock goes to two o'clock (the march's own time, so every villager's path and the
 * join window work as before) and runs until the march is over. Returns Cuthbert's line, or a problem.
 */
export function startParade(g: GameState): { ok: boolean; line: string } {
  const f = festivalDayToday(g.day.clock.day);
  if (f?.id !== PARADE_FESTIVAL)
    return { ok: false, line: "There is no march today." };
  if (hasFlag(g, startedFlag(g)))
    return {
      ok: false,
      line: paradeRunning(g)
        ? "Cuthbert: The march is under way. Wear a hat and stand on the square."
        : "Cuthbert: The march is over. Well done, everyone.",
    };
  setFlag(g, startedFlag(g));
  g.day.clock.minutes = PARADE_START;
  return {
    ok: true,
    line: "Cuthbert: Hats on, everyone! Fall in on the square, the march begins.",
  };
}
