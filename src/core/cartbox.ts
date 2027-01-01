/**
 * The box of The Runaway Cart (note 171): what one player's box remembers, and the
 * villagers' board. Each player has their own, a guest too. The rules are in
 * `runawaycart.ts`, a game being played in `cartgame.ts`. Free of Phaser and the DOM.
 */
import content from "../content/runaway-cart.json";
import type { CartGame, CartSave } from "./cartgame";
import { isObject } from "./guards";
import { readRun } from "./runawaycart";
import type { GameState } from "./save";

/** The furniture piece won from the box, and the service kind of the box in the inn. */
export const CART_BOX = "cart-box";

export interface CartBox {
  /** True once the player has opened the box. */
  seen: boolean;
  /** The easier setting is on. */
  easy: boolean;
  /** The run left half way, one for each setting. */
  standard: CartSave | null;
  easier: CartSave | null;
  /** Best score on the endless line. */
  best: number;
  /** The goat has arrived, on either setting. */
  won: boolean;
  /** All pies delivered in one run on the standard setting. */
  feast: boolean;
}

export const newCartBox = (): CartBox => ({
  seen: false,
  easy: false,
  standard: null,
  easier: null,
  best: 0,
  won: false,
  feast: false,
});

const whole = (n: unknown) => Number.isInteger(n) && (n as number) >= 0;

/** A kept run for one setting, or null when it is no good. */
function readSave(raw: unknown, easy: boolean): CartSave | null {
  const run = readRun(raw, content.rules);
  if (!run || !isObject(raw)) return null;
  const { post, time, lost } = raw;
  return {
    ...run,
    easy,
    post: whole(post) ? (post as number) : -1,
    time: typeof time === "number" && time > 0 && time < Infinity ? time : 0,
    lost: Array.isArray(lost) ? lost.filter((n): n is number => whole(n)) : [],
  };
}

export function loadCartBox(raw: unknown): CartBox {
  if (!isObject(raw)) return newCartBox();
  return {
    seen: raw.seen === true,
    easy: raw.easy === true,
    standard: readSave(raw.standard, false),
    easier: readSave(raw.easier, true),
    best: whole(raw.best) ? (raw.best as number) : 0,
    won: raw.won === true,
    feast: raw.feast === true,
  };
}

/** The box as saved, or undefined while it holds nothing. */
export function saveCartBox(box: CartBox): CartBox | undefined {
  return JSON.stringify(box) === JSON.stringify(newCartBox())
    ? undefined
    : loadCartBox(box);
}

/** Takes in what was sent. A win, the feast and the best score are never taken back. */
export function mergeCartBox(old: CartBox, raw: unknown): CartBox {
  const next = loadCartBox(raw);
  next.seen ||= old.seen;
  next.won ||= old.won;
  next.feast ||= old.feast;
  next.best = Math.max(next.best, old.best);
  return next;
}

/** What a guest's game left, taken into their record. */
export function keepCartBox(g: GameState, raw: unknown): void {
  g.cartBox = mergeCartBox(g.cartBox, raw);
}

/** Keeps the run of a game in its setting's place, and what it has won. */
export function keepCartGame(box: CartBox, game: CartGame): void {
  // The endless line leaves the saved runs alone: only the best is remembered.
  if (game.isEndless) {
    box.best = Math.max(box.best, game.score);
    return;
  }
  box[game.run.easy ? "easier" : "standard"] = game.saved;
  box.won ||= game.won;
  box.feast ||= game.feast;
}

/** The villagers' scores with the player's best among them, highest first. */
export function cartBoard(
  best: number,
): { name: string; score: number; you: boolean }[] {
  return [
    ...content.board.map((b) => ({ ...b, you: false })),
    { name: "You", score: best, you: true },
  ].sort((a, b) => b.score - a.score);
}
