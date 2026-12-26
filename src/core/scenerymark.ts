import type { Glow } from "./lights";
import type { TileRect } from "./map";
import { SCENERY_PIECES, isSceneryName, type SceneryName } from "./scenery";

/**
 * Fixed scenery placed on a map (note 147 E2): a marker object of class `scenery` whose string
 * property `art` names a piece of `core/scenery.ts`, with an optional bool `flip` to mirror it.
 * Look only: what blocks the player is the `collision` layer, and `sceneryProblems` checks that
 * the two agree.
 */
export interface SceneryMark {
  x: number;
  y: number;
  /** The piece's name as the map gives it; `problems()` reports one the table lacks. */
  art: string;
  flip?: boolean;
}

const TILE_PX = 16;

/** The tiles a piece should block, its front row on the marker's; undefined if it blocks none. */
export function sceneryFoot(
  mark: SceneryMark,
  name: SceneryName,
): TileRect | undefined {
  const foot = SCENERY_PIECES[name].footprint;
  if (!foot) return undefined;
  const [w, h] = foot;
  // An even width has no middle tile: the marker is the one left of the middle.
  return {
    x: mark.x - Math.floor((w - 1) / 2),
    y: mark.y - h + 1,
    w,
    h,
  };
}

/**
 * The world pixel a piece's bottom centre stands on: the bottom middle of the marker's tile, or
 * half a tile to the right for a piece an even number of tiles wide, so that it fills whole tiles.
 */
export function sceneryPlace(
  mark: SceneryMark,
  name: SceneryName,
): { x: number; y: number } {
  const { footprint, flat, size, offset } = SCENERY_PIECES[name];
  const tiles = footprint
    ? footprint[0]
    : flat && size[0] % TILE_PX === 0
      ? size[0] / TILE_PX
      : 1;
  return {
    x: (mark.x + (tiles % 2 === 0 ? 1 : 0.5)) * TILE_PX + (offset?.[0] ?? 0),
    y: (mark.y + 1) * TILE_PX + (offset?.[1] ?? 0),
  };
}

/** Whether a piece of scenery stands on a tile, or hangs on the maze's hedge there. */
export const sceneryAt = (
  marks: readonly SceneryMark[],
  x: number,
  y: number,
): boolean =>
  marks.some((m) => {
    const foot = isSceneryName(m.art) ? sceneryFoot(m, m.art) : undefined;
    if (!foot && m.art.startsWith("hedge-")) return m.x === x && m.y === y;
    return (
      foot !== undefined &&
      x >= foot.x &&
      x < foot.x + foot.w &&
      y >= foot.y &&
      y < foot.y + foot.h
    );
  });

/** What is wrong with a map's scenery: an unknown piece, or one the player could walk through. */
export function sceneryProblems(
  marks: readonly SceneryMark[],
  blocked: (x: number, y: number) => boolean,
): string[] {
  const out: string[] = [];
  for (const m of marks) {
    const at = `scenery at ${m.x},${m.y}`;
    if (!isSceneryName(m.art)) {
      out.push(`${at} has the art "${m.art}", which is not in the table`);
      continue;
    }
    const foot = sceneryFoot(m, m.art);
    if (!foot) continue;
    const open: string[] = [];
    for (let y = foot.y; y < foot.y + foot.h; y++)
      for (let x = foot.x; x < foot.x + foot.w; x++)
        if (!blocked(x, y)) open.push(`${x},${y}`);
    if (open.length > 0)
      out.push(`${at} ("${m.art}") stands on open tiles: ${open.join(" ")}`);
  }
  return out;
}

/** The pieces that give light through the night's light map (note 129), radius in tiles. */
export const SCENERY_LIGHTS: Partial<Record<SceneryName, number>> = {
  "camp-fire": 3,
  "cairn-shrine": 2,
  "pit-lantern": 3,
  "cove-lantern": 3,
  "dock-lantern": 3,
  brazier: 3,
  "brazier-lit": 3,
  "snow-lantern": 2,
  // Hollow Eve (note 147 M7): the maze must be dark between its lanterns.
  "hedge-lantern": 2,
  "eve-booth": 3,
  "eve-gourds": 3,
  "eve-gourd": 2,
  "eve-guest": 2,
  "eve-ghost": 1,
  "hedge-sign": 1,
  "hedge-wicket": 2,
  // The Harvest Showing: lamps under the roofs, for its last hours.
  bandstand: 4,
  "cider-stall": 3,
  "show-counter": 3,
  "show-table": 3,
  bonfire: 5,
  "bonfire-lit": 5,
  "lantern-string": 3,
  "lantern-basket": 2,
  // Lamplight Evening (note 147 M4).
  "lantern-stall": 3,
  "lantern-pole": 3,
  "float-lantern-a": 1,
  "float-lantern-b": 1,
  "float-lantern-c": 1,
  // The Secret Woods (note 147 M6).
  "glowcaps-lit": 2,
  "spirit-stone-awake": 3,
  "feast-tree": 5,
  "feast-table-west": 3,
  "feast-table-east": 3,
  "feast-cauldron": 3,
  "market-lanterns": 4,
  "market-curios": 3,
  "market-trader": 3,
  "market-hats": 3,
  "pier-booth": 3,
  // The hearth under it burns bright on the feast evening.
  "hall-mantel": 7,
  "hall-spread-a": 4,
  "hall-spread-b": 4,
  "hall-candles": 5,
  "hall-pudding": 3,
  "hall-tree": 5,
};

/** Pieces whose light is not the usual warm cream, and what it lifts the night to. */
const SCENERY_COLOURS: Partial<
  Record<SceneryName, readonly [number, number, number]>
> = {
  "glowcaps-lit": [0.36, 0.74, 0.6],
  "spirit-stone-awake": [0.92, 0.78, 0.5],
};

/** How far above a piece's foot its light hangs, in tiles; 0 if left out, less than 0 for below. */
const LIGHT_RISE: Partial<Record<SceneryName, number>> = {
  "feast-tree": 2.5,
  "hall-tree": 1.5,
  "hall-mantel": -2,
  "hall-candles": 1,
  "hall-pudding": 1,
};

/** The picture a piece shows while the village lamps burn (note 129), if it has one. */
export function litScenery(name: SceneryName): SceneryName | undefined {
  const lit = `${name}-lit`;
  return isSceneryName(lit) ? lit : undefined;
}

/** Whether a piece is out only while the lamps burn: the lanterns afloat on the water. */
export const outByNight = (name: SceneryName): boolean =>
  name.startsWith("float-lantern-");

/** The glows of a map's lit scenery, for the scene to add to `lightLayer`. */
export function sceneryGlows(marks: readonly SceneryMark[]): Glow[] {
  return marks.flatMap((m) => {
    if (!isSceneryName(m.art)) return [];
    // A piece with a lit picture may be named by either, and gives light as the lit one.
    const lit = litScenery(m.art);
    const radius = SCENERY_LIGHTS[m.art] ?? (lit && SCENERY_LIGHTS[lit]);
    const colour = SCENERY_COLOURS[lit ?? m.art];
    const y = m.y - (LIGHT_RISE[m.art] ?? 0);
    return radius === undefined
      ? []
      : [
          {
            x: m.x,
            y,
            radius,
            onlyAtNight: true,
            soft: true,
            ...(colour ? { colour } : {}),
          },
        ];
  });
}
