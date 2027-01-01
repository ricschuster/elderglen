/**
 * Hats, shirts and trousers as backpack items (note 169): getting one, wearing it, taking it off, and whether the
 * player still has it. Item ids and the three slots are in `hats.ts`, the dresser in `dresser.ts`. Free of Phaser
 * and the DOM.
 */
import { wearId, wearParts, type WearKind } from "./hats";
import type { Inventory } from "./inventory";
import type { LetterDef } from "./mail";
import type { GameState } from "./save";

/** A letter that carries a piece when the pack had no room. It waits in the mailbox until there is. */
function postWear(g: GameState, item: string): void {
  let n = 1;
  while (g.mail.has(`wear-gift-${n}`)) n++;
  const letter: LetterDef = {
    id: `wear-gift-${n}`,
    sender: "The hat-makers",
    title: "Left behind",
    body: "Your backpack was full, so we kept this safe for you. It is yours. Make room for it, and take it out of this letter.",
    trigger: { kind: "first-achievement" },
    attachment: { items: [{ id: item, count: 1 }] },
  };
  g.mail.queue(letter.id, g.day.clock.day + 1, letter);
}

/**
 * Hand the acting player a piece they have won, sewn or been given: into the pack, or by post the next morning
 * when that is full, as the game's other rewards go. Never lost.
 */
export function giveWear(g: GameState, item: string): "pack" | "post" {
  g.wardrobe.note(item);
  if (g.inventory.add(item, 1)) return "pack";
  postWear(g, item);
  return "post";
}

/** Give a once-only hat, by its own id. False, and nothing given, when the player has ever had it (ruling 6). */
export function giveHatOnce(g: GameState, hat: string): boolean {
  const item = wearId("hat", hat);
  if (!wearParts(item) || g.wardrobe.has(hat)) return false;
  giveWear(g, item);
  return true;
}

/** Put a bought piece in the pack. False, and nothing changed, when it is full: the caller takes no money. */
export function buyWear(g: GameState, item: string): boolean {
  if (!g.inventory.add(item, 1)) return false;
  g.wardrobe.note(item);
  return true;
}

/** Every item in a pack or chest. */
function* idsIn(inv: Inventory): Generator<string> {
  for (let i = 0; i < inv.size; i++) {
    const s = inv.slot(i);
    if (s) yield s.id;
  }
}

/** Where the player may have put a piece: on them, in their pack, a chest, a dresser, the lost box or a letter. */
function* placesOf(g: GameState, kind: WearKind): Generator<string> {
  const worn = g.wardrobe.wornItem(kind);
  if (worn) yield worn;
  yield* idsIn(g.inventory);
  for (const c of g.chests.all()) yield* idsIn(c.items);
  for (const p of g.furniture.holders()) yield* p.holds ?? [];
  yield* g.furniture.stash;
  yield* Object.keys(g.lostFound?.[g.players.localId] ?? {});
  for (const e of g.mail.save())
    if (e.state !== "taken")
      for (const i of e.letter?.attachment?.items ?? []) yield i.id;
}

/** True when the acting player still has a piece of this cut, in any dye. */
export function hasWear(g: GameState, kind: WearKind, id: string): boolean {
  for (const item of placesOf(g, kind)) {
    const p = wearParts(item);
    if (p?.kind === kind && p.id === id) return true;
  }
  return false;
}

/** Note every piece in every player's pack as had: one picked up or taken from a chest is known by the next morning. */
export function noteCarried(g: GameState): void {
  for (const p of g.players.each())
    for (const id of idsIn(p.inventory)) p.wardrobe.note(id);
}

/**
 * Wear a piece from the pack. What was worn takes the slot it leaves, so there is always room. `from` is the pack
 * slot pressed; without it the first such piece goes on. `slot` is the slot chosen beside the farmer, if any.
 * Returns why not, or undefined when it is on.
 */
export function wearItem(
  g: GameState,
  item: string,
  from?: number,
  slot?: WearKind,
): string | undefined {
  const kind = wearParts(item)?.kind;
  if (!kind || (slot !== undefined && slot !== kind))
    return "That cannot be worn.";
  const inv = g.inventory;
  let at = from;
  if (at === undefined)
    for (let i = 0; i < inv.size && at === undefined; i++)
      if (inv.slot(i)?.id === item) at = i;
  if (at === undefined || inv.slot(at)?.id !== item)
    return "You do not have that.";
  if (!inv.swapOne(at, g.wardrobe.wornItem(kind)))
    return "You do not have that.";
  g.wardrobe.setWorn(kind, item);
  return undefined;
}

/** Take a worn piece off into the pack. Returns why not: nothing on, or no room. */
export function takeOffItem(g: GameState, kind: WearKind): string | undefined {
  const item = g.wardrobe.wornItem(kind);
  if (!item) return "You are not wearing one.";
  if (!g.inventory.add(item, 1)) return "The pack is full.";
  g.wardrobe.setWorn(kind, undefined);
  return undefined;
}

/** The pieces of a kind worn or in the pack, by their own ids, once each: what the Pack's empty slots ask for. */
export function wearInReach(g: GameState, kind: WearKind): string[] {
  const out = new Set<string>();
  const worn = g.wardrobe.wornOf(kind);
  if (worn) out.add(worn);
  for (const item of idsIn(g.inventory)) {
    const p = wearParts(item);
    if (p?.kind === kind) out.add(p.id);
  }
  return [...out];
}

/** The pack item for a piece named by its own id or its item id, if one is there. */
export function packWearOf(
  g: GameState,
  kind: WearKind,
  id: string,
): string | undefined {
  for (const item of idsIn(g.inventory)) {
    const p = wearParts(item);
    if (p?.kind === kind && (p.id === id || item === id)) return item;
  }
  return undefined;
}
