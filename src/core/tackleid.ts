import tackleData from "../content/tackle.json";

/**
 * The item ids of lures (note 168). An unused lure is its own id (`glint-lure`); a used one carries the casts it has
 * left (`glint-lure#7`), as a dyed hat carries its dye, so it keeps them in the pack, a chest and on the ground.
 * One kind of lure with so many casts left has one id.
 */

/** Casts a lure lasts. */
export const LURE_CASTS = 20;

const LURE_IDS = new Set(tackleData.lures.map((l) => l.id));
const USED = /^([^#@]+)#([1-9]\d*)$/;

export const lureItemId = (id: string, left: number): string =>
  left >= LURE_CASTS ? id : `${id}#${Math.max(1, Math.floor(left))}`;

/** The kind and casts left of a lure item id, undefined for any other id. */
export function lureParts(
  item: string,
): { id: string; left: number } | undefined {
  if (LURE_IDS.has(item)) return { id: item, left: LURE_CASTS };
  const m = USED.exec(item);
  if (!m || !LURE_IDS.has(m[1]!) || +m[2]! >= LURE_CASTS) return undefined;
  return { id: m[1]!, left: +m[2]! };
}

export const isUsedLure = (item: string): boolean =>
  (lureParts(item)?.left ?? LURE_CASTS) < LURE_CASTS;
