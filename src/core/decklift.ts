/**
 * The arch bridges' deck (note 146 G14): how far above the ground a walker on it is drawn.
 * A picture matter only: positions, collisions and depth stay on the ground grid. Free of
 * Phaser and the DOM.
 */
export const ARCH_BRIDGES: readonly string[] = [
  "bridge-north",
  "bridge-middle",
  "bridge-south",
];

/** The crown of the deck, in map pixels above its ends. */
export const DECK_RISE = 12;
/** The walkable rows of a bridge region; the row south of them is the front wall. */
export const DECK_ROWS = 2;

export interface DeckMap {
  readonly tileSize: number;
  readonly regions: readonly {
    id: string;
    x: number;
    y: number;
    w: number;
  }[];
}

/** The arch under ground point (x, y), as its west end, span and north edge in pixels. */
function deckAt(map: DeckMap, x: number, y: number) {
  const ts = map.tileSize;
  for (const r of map.regions) {
    if (!ARCH_BRIDGES.includes(r.id)) continue;
    const west = r.x * ts;
    const span = r.w * ts;
    const north = r.y * ts;
    if (x <= west || x >= west + span) continue;
    if (y > north && y <= north + DECK_ROWS * ts) return { west, span, north };
  }
  return undefined;
}

/** The curve: 0 at both ends, `DECK_RISE` in the middle. `t` runs 0 to 1 along the bridge. */
export function archLift(t: number): number {
  return t <= 0 || t >= 1 ? 0 : DECK_RISE * 4 * t * (1 - t);
}

/** Pixels to draw a figure up, for feet on ground point (x, y). Zero off the arch bridges. */
export function deckLift(map: DeckMap, x: number, y: number): number {
  const d = deckAt(map, x, y);
  return d ? Math.round(archLift((x - d.west) / d.span)) : 0;
}

/**
 * The ground y under a point seen on screen at world (x, y): a click on the raised deck
 * means the ground tile drawn there, not the one north of it.
 */
export function deckGroundY(map: DeckMap, x: number, y: number): number {
  const ts = map.tileSize;
  for (const r of map.regions) {
    if (!ARCH_BRIDGES.includes(r.id)) continue;
    const ground = y + deckLift(map, x, r.y * ts + 1);
    if (ground > r.y * ts && ground <= (r.y + DECK_ROWS) * ts) return ground;
  }
  return y;
}
