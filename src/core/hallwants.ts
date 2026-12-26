import { slotFor } from "./bundles";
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

/** The tip's line about it, or undefined when the hall does not want it. */
export function hallLine(g: GameState, itemId: string): string | undefined {
  const need = hallNeed(g, itemId);
  if (need === 0) return undefined;
  return need === 1
    ? "The village hall needs this."
    : `The hall needs ${need} of these.`;
}
