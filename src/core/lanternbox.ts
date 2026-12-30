/**
 * The lantern box (note 157): what one player's box remembers, and the villagers' board.
 * Each player has their own, a guest too. The road's rules are in `lamplighter.ts`, a game
 * being played in `lanterngame.ts`. Free of Phaser and the DOM.
 */
import content from "../content/lamplighter.json";
import { isObject } from "./guards";
import { readRun, type Run } from "./lamplighter";
import type { GameState } from "./save";

/** The furniture piece won from the box, and the service kind of the box in the inn. */
export const LANTERN_BOX = "lantern-box";

export const LAMPS = content.stretches.length;

/** What the box says the first time a player plays it. */
export const LANTERN_FIRST_LINE =
  "Korvi built this box. A lamp inside it makes the shadows.";

export interface LanternBox {
  /** True once the player has opened a box. */
  seen: boolean;
  /** The easier setting is on. */
  easy: boolean;
  /** The twelve lamps left half way, one run for each setting. */
  standard: Run | null;
  easier: Run | null;
  /** Best score on the endless road. */
  best: number;
  /** All twelve lamps have been lit, on either setting. */
  won: boolean;
  /** All twelve lit on the standard setting without losing a life. */
  clean: boolean;
}

export const newLanternBox = (): LanternBox => ({
  seen: false,
  easy: false,
  standard: null,
  easier: null,
  best: 0,
  won: false,
  clean: false,
});

export function loadLanternBox(raw: unknown): LanternBox {
  if (!isObject(raw)) return newLanternBox();
  const best = raw.best;
  return {
    seen: raw.seen === true,
    easy: raw.easy === true,
    standard: readRun(raw.standard, LAMPS),
    easier: readRun(raw.easier, LAMPS),
    best: Number.isInteger(best) && (best as number) > 0 ? (best as number) : 0,
    won: raw.won === true,
    clean: raw.clean === true,
  };
}

/** The box as saved, or undefined while it holds nothing (so an untouched save reads as before). */
export function saveLanternBox(box: LanternBox): LanternBox | undefined {
  return JSON.stringify(box) === JSON.stringify(newLanternBox())
    ? undefined
    : loadLanternBox(box);
}

/**
 * Keep what a game at the box left behind. A win, a clean run and the best score are
 * never taken back, whatever is sent.
 */
export function keepLanternBox(g: GameState, raw: unknown): void {
  const old = g.lanternBox;
  const next = loadLanternBox(raw);
  next.seen ||= old.seen;
  next.won ||= old.won;
  next.clean ||= old.clean;
  next.best = Math.max(next.best, old.best);
  g.lanternBox = next;
}

/** The villagers' scores with the player's best among them, highest first. */
export function lanternBoard(
  best: number,
): { name: string; score: number; you: boolean }[] {
  return [
    ...content.board.map((b) => ({ ...b, you: false })),
    { name: "You", score: best, you: true },
  ].sort((a, b) => b.score - a.score);
}
