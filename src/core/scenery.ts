import type { Season } from "./calendar";

/**
 * The wild areas' fixed scenery (note 147, package A3a): every picture a marker of kind
 * `scenery` may name as its `art`. Look only and pure: no Phaser here, and no rule reads it.
 * What blocks the player is the map's `collision` layer; `footprint` says which cells that
 * layer should close under a piece.
 *
 * Pictures: `art/scenery/scenery-*-<season>`, keys `scenery-<season>-<name>`, sources
 * `art-source/scenery/`. Every picture's anchor is its bottom centre, `sceneryAnchor`, and no
 * ground shadow is drawn in: `shadow` is the width in px of the one to add (0 for none).
 *
 * Pieces that belong together:
 * - `toadstools-back` and `toadstools-front` are the two halves of one ring, 64 by 40.
 *   Place both at the ring's back foot line; the front half stands `offset` lower. A tower or a
 *   figure between the two lines sorts between them.
 * - `camp-fire` has four frames, keys `scenery-<season>-camp-fire-<0 to 3>`, all with the ring
 *   of stones; `camp-fire-out` is the same ring unlit. `camp-kettle` hangs over either: same
 *   place, one px lower by `offset`, so that it sorts in front.
 * - The jetty runs down the picture into the water: `jetty-shore`, any number of
 *   `jetty-middle` (16 px each), then `jetty-end` with its posts.
 * - `stepping-stone-*`, `sunk-log`, `shore-stone-*`, `jetty-end` and the reeds stand in water and
 *   bring their own ripple.
 */
export interface SceneryPiece {
  /** Width and height of the picture in px. */
  size: readonly [number, number];
  /**
   * Tiles that should block the player, wide by deep, centred on the anchor with the front row
   * on the anchor's row; null for a piece the player walks over or through.
   */
  footprint: readonly [number, number] | null;
  /** Width of the ground shadow in px; 0 for none. */
  shadow: number;
  /** Tall enough to hide the player behind it, who should then see through it. */
  seeThrough?: boolean;
  /** Lies on the ground or the water: drawn under every figure, never sorted by its foot. */
  flat?: boolean;
  /** Animation frames; the key then ends in `-<frame>`. */
  frames?: number;
  /** Px to add to the shared place of a set. */
  offset?: readonly [number, number];
  /** The seasons it is there; all four if left out. */
  seasons?: readonly Season[];
  /** What stands in its place in the other seasons; nothing if left out. */
  standIn?: string;
}

const PIECES = {
  "bush-a": {
    size: [32, 28],
    footprint: [2, 1],
    shadow: 28,
  },
  "bush-b": {
    size: [32, 26],
    footprint: [2, 1],
    shadow: 28,
  },
  "bush-c": {
    size: [32, 28],
    footprint: [2, 1],
    shadow: 26,
  },
  "bush-small-a": {
    size: [20, 18],
    footprint: [1, 1],
    shadow: 17,
  },
  "bush-small-b": {
    size: [16, 16],
    footprint: [1, 1],
    shadow: 13,
  },
  bramble: {
    size: [32, 24],
    footprint: [2, 1],
    shadow: 28,
  },
  thicket: {
    size: [48, 32],
    footprint: [3, 1],
    shadow: 42,
  },
  "fern-small": {
    size: [18, 14],
    footprint: null,
    shadow: 10,
  },
  "fern-medium": {
    size: [26, 20],
    footprint: null,
    shadow: 16,
  },
  "fern-large": {
    size: [36, 28],
    footprint: null,
    shadow: 22,
  },
  "grass-tuft": {
    size: [32, 20],
    footprint: null,
    shadow: 20,
  },
  foxglove: {
    size: [24, 34],
    footprint: null,
    shadow: 16,
    seasons: ["spring", "summer", "fall"],
  },
  bluebells: {
    size: [32, 18],
    footprint: null,
    shadow: 0,
    seasons: ["spring"],
    standIn: "fern-small",
  },
  "dock-leaves": {
    size: [26, 26],
    footprint: null,
    shadow: 14,
    seasons: ["spring", "summer", "fall"],
    standIn: "grass-tuft",
  },
  "mushroom-log": {
    size: [34, 22],
    footprint: [2, 1],
    shadow: 28,
  },
  "log-side": {
    size: [64, 32],
    footprint: [4, 1],
    shadow: 56,
  },
  "log-away": {
    size: [32, 56],
    footprint: [2, 3],
    shadow: 24,
  },
  "dead-trunk": {
    size: [32, 64],
    footprint: [1, 1],
    shadow: 22,
    seeThrough: true,
  },
  "old-stump": {
    size: [34, 24],
    footprint: [2, 1],
    shadow: 30,
  },
  roots: {
    size: [48, 36],
    footprint: [3, 1],
    shadow: 42,
  },
  "boulder-large": {
    size: [48, 40],
    footprint: [3, 2],
    shadow: 44,
  },
  "boulder-medium": {
    size: [32, 28],
    footprint: [2, 1],
    shadow: 30,
  },
  "boulder-small": {
    size: [32, 20],
    footprint: [2, 1],
    shadow: 28,
  },
  "giant-oak": {
    size: [112, 128],
    footprint: [4, 2],
    shadow: 84,
    seeThrough: true,
  },
  "toadstools-back": {
    size: [64, 26],
    footprint: null,
    shadow: 0,
  },
  "toadstools-front": {
    size: [64, 26],
    footprint: null,
    shadow: 0,
    offset: [0, 14],
  },
  "camp-tent": {
    size: [48, 40],
    footprint: [3, 2],
    shadow: 42,
  },
  "camp-fire-out": {
    size: [26, 24],
    footprint: [1, 1],
    shadow: 24,
  },
  "camp-fire": {
    size: [26, 24],
    footprint: [1, 1],
    shadow: 24,
    frames: 4,
  },
  "camp-kettle": {
    size: [30, 36],
    footprint: [1, 1],
    shadow: 0,
    offset: [0, 1],
  },
  "camp-bench": {
    size: [34, 16],
    footprint: [2, 1],
    shadow: 30,
  },
  "camp-pack": {
    size: [16, 19],
    footprint: [1, 1],
    shadow: 14,
  },
  signpost: {
    size: [28, 34],
    footprint: [1, 1],
    shadow: 10,
  },
  footbridge: {
    size: [52, 36],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "stepping-stone-a": {
    size: [20, 14],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "stepping-stone-b": {
    size: [20, 14],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "stepping-stone-c": {
    size: [20, 14],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "jetty-shore": {
    size: [32, 16],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "jetty-middle": {
    size: [32, 16],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "jetty-end": {
    size: [32, 26],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "reeds-a": {
    size: [24, 30],
    footprint: null,
    shadow: 0,
  },
  "reeds-b": {
    size: [32, 32],
    footprint: null,
    shadow: 0,
  },
  "reeds-c": {
    size: [18, 22],
    footprint: null,
    shadow: 0,
  },
  bulrushes: {
    size: [26, 34],
    footprint: null,
    shadow: 0,
  },
  "sunk-log": {
    size: [52, 24],
    footprint: [3, 1],
    shadow: 0,
  },
  "shore-stone-a": {
    size: [28, 20],
    footprint: [2, 1],
    shadow: 0,
  },
  "shore-stone-b": {
    size: [18, 13],
    footprint: [1, 1],
    shadow: 0,
  },
} as const satisfies Record<string, SceneryPiece>;

export type SceneryName = keyof typeof PIECES;

export const SCENERY_PIECES: Readonly<Record<SceneryName, SceneryPiece>> =
  PIECES;

export const SCENERY_NAMES = Object.keys(PIECES) as SceneryName[];

export const isSceneryName = (name: string): name is SceneryName =>
  Object.hasOwn(PIECES, name);

/** The px of the picture that stands on the marker's place: the bottom centre. */
export const sceneryAnchor = (name: SceneryName): [number, number] => {
  const [w, h] = SCENERY_PIECES[name].size;
  return [Math.floor(w / 2), h - 1];
};

/** The piece to draw in this season: itself, its stand in, or undefined for nothing. */
export function sceneryIn(
  name: SceneryName,
  season: Season,
): SceneryName | undefined {
  const piece = SCENERY_PIECES[name];
  if (!piece.seasons || piece.seasons.includes(season)) return name;
  return piece.standIn && isSceneryName(piece.standIn)
    ? piece.standIn
    : undefined;
}

/** The sheet key of a piece in a season it exists in, and of one frame if it moves. */
export const sceneryKey = (
  name: SceneryName,
  season: Season,
  frame = 0,
): string =>
  `scenery-${season}-${name}${SCENERY_PIECES[name].frames ? `-${frame}` : ""}`;
