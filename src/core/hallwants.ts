import { slotFor } from "./bundles";
import { cropById } from "./crops";
import { fishById } from "./fishing";
import { forageById } from "./forage";
import { itemById } from "./items";
import { shellfishById } from "./pots";
import { serviceLabel } from "./labels";
import { QUALITIES, splitQuality } from "./quality";
import type { GameState } from "./save";

/**
 * The hall mark (note 148, ruling 6): goods an open bundle still needs are
 * marked once the player has seen the hall's list. It never blocks a sale.
 */

/** True once the player has stood in the village hall, or has handed anything in. */
const listSeen = (g: GameState): boolean =>
  g.guide.visited("hall") || Object.keys(g.hall.save()).length > 0;

/** How many of this good (at its quality) the open bundles still take. */
export function hallNeed(g: GameState, itemId: string): number {
  if (!listSeen(g)) return 0;
  const { base, quality } = splitQuality(itemId);
  let need = 0;
  for (const def of g.hall.openBundles) {
    if (g.hall.complete(def.id)) continue;
    const slot = slotFor(def, base);
    if (!slot) continue;
    if (QUALITIES.indexOf(quality) < QUALITIES.indexOf(slot.minQuality))
      continue;
    need += Math.max(0, slot.count - g.hall.have(def.id, slot.id));
  }
  return need;
}

export const hallWants = (g: GameState, itemId: string): boolean =>
  hallNeed(g, itemId) > 0;

/**
 * What a full backpack can spare in one go (note 148, player n15): crops, wild goods and fish that no open bundle asks
 * for. Seeds, tools, ore, wood and made things stay.
 */
export function spareGoods(g: GameState): { id: string; count: number }[] {
  const out = new Map<string, number>();
  for (const s of g.inventory.save()) {
    if (!s) continue;
    const { base } = splitQuality(s.id);
    const item = itemById(base);
    const raw =
      cropById(base) ??
      forageById(base) ??
      fishById(base) ??
      shellfishById(base);
    if (!raw || !item || item.keep || item.sellPrice <= 0) continue;
    if (hallWants(g, s.id)) continue;
    out.set(s.id, (out.get(s.id) ?? 0) + s.count);
  }
  return [...out].map(([id, count]) => ({ id, count }));
}

/** The tip's line about it, or undefined when the hall does not want it. */
export function hallLine(g: GameState, itemId: string): string | undefined {
  const need = hallNeed(g, itemId);
  if (need === 0) return undefined;
  return need === 1
    ? "The village hall needs this."
    : `The hall needs ${need} of these.`;
}

/** The open rooms that take something from the player's pack right now, in room order (note 148). */
export function roomsWanting(g: GameState): string[] {
  const held = g.inventory.save().flatMap((s) => (s ? [s.id] : []));
  return g.hall.rooms
    .filter(
      (room) =>
        g.hall.roomStatus(room.id) === "ready" &&
        g.hall
          .bundlesIn(room.id)
          .some((b) =>
            held.some((id) => !g.hall.problem(g.inventory, b.id, id)),
          ),
    )
    .map((room) => room.id);
}

/** True until something has been handed in at this room. */
export const roomUntouched = (g: GameState, room: string): boolean =>
  g.hall.bundlesIn(room).every((b) => g.hall.handedIn(b.id).length === 0);

/**
 * What Action offers at a room's scroll. It names the room and says when it is not open yet: a new player took the
 * Water room's scroll, which stands in the way, for the Foragers' Shelf (note 148).
 */
export function roomWords(g: GameState, room: string): string {
  const name = serviceLabel("hall", room) ?? "shelf";
  const status = g.hall.roomStatus(room);
  if (status !== "ready" && status !== "done") return `${name}: not ready yet`;
  return roomsWanting(g).includes(room)
    ? `Hand in at the ${name}`
    : `Look at the ${name}`;
}
