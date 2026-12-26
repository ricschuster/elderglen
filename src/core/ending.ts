import trailData from "../content/trail.json";
import { CROPS } from "./crops";
import { fishById } from "./fishing";
import { ELF_LETTER } from "./items";
import type { LetterDef } from "./mail";
import { LOCAL_PLAYER } from "./playerid";
import { splitQuality } from "./quality";
import type { GameState } from "./save";
import type { Held } from "./toolbar";

/**
 * The end of ring 1 (note 144, sections 6 and 7; note 113): the kept things the
 * last scenes hand over, and Aldreth's note trail up to the chalk candle. Free of
 * Phaser and the DOM. The trail and the gifts are the player's; scenes and the
 * trail are host or single player for now (M4).
 */

export const CARRIERS_MARK = "carriers-mark";

/**
 * Keep a letter where the mailbox lists it, to read again. With `item` it also
 * hands the thing over, and leaves it in the mailbox if the pack is full.
 */
export function keep(g: GameState, letter: LetterDef, item?: string): void {
  if (g.mail.has(letter.id)) return;
  const day = g.day.clock.day;
  const owed =
    item !== undefined &&
    g.inventory.count(item) === 0 &&
    !g.inventory.add(item, 1);
  g.mail.queue(letter.id, day, {
    ...letter,
    ...(owed ? { attachment: { items: [{ id: item, count: 1 }] } } : {}),
  });
  g.mail.deliver(day);
  const entry = g.mail.entry(letter.id)!;
  entry.state = owed ? "opened" : "taken";
}

export const ELF_LETTER_PAGE: LetterDef = {
  id: "letter-to-the-elves",
  sender: "Old Greencoat",
  title: "Letter to the elves",
  body: "To the keepers of Evenglade,\n\nThe road is open. The bearer is the one who mended the bridge. Be kind to them, and feed them, and do not make them answer riddles before supper.\n\nOld Greencoat",
  trigger: { kind: "year", year: 0 },
};

const MARK_PAGE: LetterDef = {
  id: "carriers-mark",
  sender: "Lane",
  title: "Carrier's mark",
  body: "A small token, worn smooth. Lane is scratched on one side. The other side is for later.",
  trigger: { kind: "year", year: 0 },
};

export const giveElfLetter = (g: GameState): void =>
  keep(g, ELF_LETTER_PAGE, ELF_LETTER);
export const giveMark = (g: GameState): void =>
  keep(g, MARK_PAGE, CARRIERS_MARK);

// ---- Aldreth's trail -------------------------------------------------------

export const TRAIL_NOTES: readonly LetterDef[] = trailData.notes.map((n) => ({
  ...n,
  sender: trailData.sender,
  trigger: { kind: "year" as const, year: 0 },
}));
export const CHALK_LINE = trailData.chalk;

/**
 * Steps: 0 nothing; 1, 3, 5 a note read and its thing asked; 2, 4, 6 the thing
 * left; 7 the last note, and the candle on the board.
 */
export const TRAIL_DONE = 7;

export interface TrailState {
  step: number;
  /** The day of the last step: what is left is answered on a later day. */
  day: number;
}

export interface Spot {
  map: string;
  x: number;
  y: number;
}

export const NOTE_STONE: Spot = { map: "secret-woods", x: 36, y: 12 };
/** True on the tile the note's stone stands on, which is solid. */
export const isNoteStone = (map: string, x: number, y: number): boolean =>
  map === NOTE_STONE.map && x === NOTE_STONE.x && y === NOTE_STONE.y;
export const ROAD_BOARD: Spot = { map: "hearthwell", x: 101, y: 59 };

interface Drop extends Spot {
  /** The step at which the thing is asked for. */
  step: number;
  count: number;
  wants: (id: string) => boolean;
  hint: string;
  left: string;
  waiting: string;
  gift: { id: string; count: number };
}

const base = (id: string): string => splitQuality(id).base;

export const DROPS: readonly Drop[] = [
  {
    map: "inn",
    x: 25,
    y: 16,
    step: 1,
    count: 1,
    wants: (id) => !!fishById(base(id)),
    hint: "The second shelf, left of the door. A fish would fit.",
    left: "You put the fish on the second shelf, and do not sign it.",
    waiting: "The fish is still on the shelf.",
    gift: { id: "innkeepers-roast", count: 1 },
  },
  {
    map: "library",
    x: 3,
    y: 25,
    step: 3,
    count: 1,
    wants: (id) => /-(jam|pickles)$/.test(base(id)),
    hint: "The tall atlas stands a little out from the shelf. A jar would fit behind it.",
    left: "You slide the jar in behind the tall atlas.",
    waiting: "The jar is still behind the atlas.",
    gift: { id: "ember-berry-seed", count: 5 },
  },
  {
    map: "hearthwell",
    x: 103,
    y: 60,
    step: 5,
    count: 10,
    wants: (id) => CROPS.some((c) => c.id === base(id)),
    hint: "The Outpost step, scraped by every wet boot in the valley. Ten of one crop.",
    left: "You set ten on the step, the best ones on top.",
    waiting: "Your ten are still on the step.",
    gift: { id: "hearthsilver-ore", count: 3 },
  },
];

export const trailOf = (g: GameState): TrailState =>
  g.story.trail[g.players.localId] ?? { step: 0, day: 0 };

function setStep(g: GameState, step: number): void {
  g.story.trail[g.players.localId] = { step, day: g.day.clock.day };
}

const at = (s: Spot, map: string, x: number, y: number): boolean =>
  s.map === map && s.x === x && s.y === y;

export type TrailResult =
  { kind: "note"; id: string } | { kind: "line"; text: string };

/** How many of `held`'s crop the pack has, over all qualities. */
function stacksOf(g: GameState, held: string): { id: string; n: number }[] {
  const out: { id: string; n: number }[] = [];
  for (const q of [
    held,
    ...["", "-silver", "-gold"].map((s) => base(held) + s),
  ])
    if (g.inventory.count(q) > 0 && !out.some((o) => o.id === q))
      out.push({ id: q, n: g.inventory.count(q) });
  return out;
}

/**
 * Action on a tile of the trail. Undefined where the trail has nothing to say, so
 * the tile behaves as it always did.
 */
/** True on a tile where `trailAction` has something to say. Changes nothing. */
export function atTrail(
  g: GameState,
  map: string,
  x: number,
  y: number,
): boolean {
  if (g.players.localId !== LOCAL_PLAYER) return false;
  if (at(NOTE_STONE, map, x, y)) return true;
  const drop = DROPS.find((d) => at(d, map, x, y));
  if (!drop) return false;
  const { step } = trailOf(g);
  return step === drop.step || step === drop.step + 1;
}

export function trailAction(
  g: GameState,
  map: string,
  x: number,
  y: number,
  held: Held,
): TrailResult | undefined {
  if (g.players.localId !== LOCAL_PLAYER) return undefined;
  const { step, day } = trailOf(g);
  if (at(NOTE_STONE, map, x, y)) {
    if (step > 0)
      return { kind: "line", text: "A flat stone. Nothing under it now." };
    const note = TRAIL_NOTES[0]!;
    keep(g, note);
    setStep(g, 1);
    return { kind: "note", id: note.id };
  }
  const drop = DROPS.find((d) => at(d, map, x, y));
  if (!drop) return undefined;
  if (step === drop.step) {
    const id = held.kind === "item" ? held.id : "";
    if (!id || !drop.wants(id)) return { kind: "line", text: drop.hint };
    const stacks = stacksOf(g, id);
    if (stacks.reduce((n, s) => n + s.n, 0) < drop.count)
      return { kind: "line", text: drop.hint };
    let left = drop.count;
    for (const s of stacks) {
      const take = Math.min(left, s.n);
      if (take > 0) g.inventory.remove(s.id, take);
      left -= take;
    }
    setStep(g, step + 1);
    return { kind: "line", text: drop.left };
  }
  if (step !== drop.step + 1) return undefined;
  if (g.day.clock.day <= day) return { kind: "line", text: drop.waiting };
  if (!g.inventory.add(drop.gift.id, drop.gift.count))
    return {
      kind: "line",
      text: "Something has been left for you, and your pack is full.",
    };
  const note = TRAIL_NOTES[(drop.step + 1) / 2]!;
  keep(g, note);
  setStep(g, step + 1);
  return { kind: "note", id: note.id };
}

/** The line a finished trail adds under the road news. */
export const boardChalk = (g: GameState): string =>
  trailOf(g).step >= TRAIL_DONE ? CHALK_LINE : "";

/** What the trail shows on a map: a prop kind and the tile it stands on. */
export function trailSigns(
  g: GameState,
  mapId: string,
): {
  kind: "notestone" | "paper" | "chalk";
  x: number;
  y: number;
  /** Pixels up from the foot of the tile, for a thing drawn on a wall. */
  lift?: number;
}[] {
  const { step, day } = trailOf(g);
  const out: ReturnType<typeof trailSigns> = [];
  if (mapId === NOTE_STONE.map)
    out.push({ kind: "notestone", x: NOTE_STONE.x, y: NOTE_STONE.y });
  // A corner of paper where an answer waits.
  for (const d of DROPS)
    if (d.map === mapId && step === d.step + 1 && g.day.clock.day > day)
      out.push({ kind: "paper", x: d.x, y: d.y });
  if (mapId === ROAD_BOARD.map && step >= TRAIL_DONE)
    // On the board's own face, a tile over from where the farmer stands to read it.
    out.push({
      kind: "chalk",
      x: ROAD_BOARD.x - 1,
      y: ROAD_BOARD.y,
      lift: 12,
    });
  return out;
}
