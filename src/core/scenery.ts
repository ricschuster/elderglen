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
 *
 * The Mountain, the Quarry and the Lake cove (package A4):
 * - The waterfalls are `offset` below the cliff's foot, so mark the last wall row: the fall covers
 *   the face from the lip down and its foam lies on the water of the next row.
 * - The stone bridge: `stonebridge-left` (2 tiles), any `-middle-a` and `-b` (1 each), `-right` (2),
 *   all marked on the row under the deck. The deck is the three rows above that one. The same run of
 *   `stonebridge-front-*` on the same tiles is the near parapet, in front of a walker.
 * - `plankbridge` fills 6 by 5 tiles, marked on the last row; its deck is the middle three rows, and
 *   `plankbridge-front` on the same tile is the near rail. `plankbridge-ruined` has no way over.
 * - The ravine is 5 tiles wide: `ravine-top` (3 rows), `ravine-middle` (2, repeats), `ravine-bottom`.
 *   Flat pieces draw in the map's order, so the ravine's markers come before the bridge's.
 * - Rails: `rail-bend-down` joins the east side to the south, `rail-bend-up` the east to the north;
 *   `flip` gives the west. `rail-buffer` ends a track that comes from the west.
 * - `*-lit` is the same lamp burning. The ferry's names are its two states; both lie in water.
 * - `glint-stones` marks the cove's treasure; the chest itself is the game's own chest picture.
 * - `ivy-*` hangs on a cliff's face: mark the face's row its tips should reach.
 * - `stairs-<2|3>-<low|short|tall>` (grey) and `stairs-brown-*` climb a cliff through a gap 2 or 3 tiles
 *   wide, 2, 3 or 5 rows high like the cliff faces of those names. Mark the lowest row of the gap, on
 *   the middle tile or left of the middle. Every tile of the way stays open; the kerb laps 4 px over the
 *   rock on each side. It is flat: whoever climbs is in front of it.
 *
 * The Secret Woods (package A3b):
 * - `root-arch` is walked under: mark the left tile of a way two tiles wide, and close the two tiles
 *   on each side of the way on that row.
 * - `elder-hollow`'s doorway is a look only; nobody goes in.
 * - `spirit-stone-awake` is the same stone once the spirit has had its fruit.
 * - `pool-root` and `pool-stones` stand with their foot in the water and bring their own ripple; the
 *   root's top belongs on the bank.
 * - Flat pieces draw in the map's order: moss first, then leaf litter, then roots.
 * - The sun shafts are not scenery: see `SUN_SHAFTS`.
 *
 * The Beach and the delta (package A5):
 * - The pier (3 tiles wide) and the dock (5 wide) run down the picture into the water, marked on the
 *   middle tile: `-shore` on the first deck row, then any run of `-plank` (1 row) and `-middle` (2 rows,
 *   marked on the lower one, with a pile on each side), then `-end`, marked on the first water row below
 *   the deck: it brings the last deck row and the piles under it.
 * - `dock-lantern` takes the place of a pile: mark a water tile right beside the deck.
 * - The ferry lies across the dock's end: mark it on the second row below the deck, on the dock's
 *   middle column. Its far side then meets the deck's edge, and the player steps down into it.
 * - `tidebridge` fills 6 by 6 tiles, marked on the last row, left of the middle: the first and last
 *   column lie on the banks, the deck is rows 2 to 5, open to walk from edge to edge. The top row
 *   holds the far stakes, the last row the piles; both are water. `tidebridge-front` on the same tile
 *   is the near rope. `tidebridge-ruined` is the same lot with no way over.
 * - Pieces with `sea-` in their name, the skerry, the reed beds, the alder and the weir stand in water and
 *   bring their own foam or ripple; the alder brings its hummock too. (`sea-holly` grows on sand.)
 * - `rockpool-*` lie in the sand and are walked over; they are the ground sheet's pictures (A2).
 * - `shell-grit` and the seaweed lines are ground dressing. They are no forage and look like none.
 *
 * The Forest's festivals (package A6a), on the festivals' own marker layers:
 * - `seed-stall` and `frost-counter` are open behind: a keeper on the row north of the counter is seen
 *   between the counter and the awning.
 * - `bunting` hangs between two `bunting-post`s four tiles apart: mark it on the posts' row, on the
 *   middle tile. The next length starts at the same post. Its winter picture has the winter colours.
 * - `fair-arch` is walked under: mark the middle of the way and close only the tiles two to the left
 *   and two to the right, where its posts stand. The way between is three tiles wide.
 * - `rope-rail` is two tiles long and repeats to the east; `rope-rail-end` is the last stake.
 * - `ice-hole-*` lies on the ice of one tile; the map closes that tile itself.
 * - `seed-packet` is the seed hunt's, drawn by the hunt and not from a marker.
 * - `brazier-lit` has four frames; it and `snow-lantern-lit` stand in the place of the unlit piece.
 *
 * The Harvest Showing, Hollow Eve and Lamplight Evening (package A6b), on the festivals' own layers:
 * - `show-counter`, `cider-stall` and `lantern-stall` are open behind, like the seed stall.
 * - `show-judge`, `show-neighbour`, `show-child`, `show-baker` and `eve-guest` are the unnamed people of
 *   the festivals: they stand still and have one look. Their faces are the people's own layers.
 * - Hollow Eve's hedge is no scenery but a wall drawn from the map's cells: see `hedgeMazeKey`. The
 *   `hedge-*` pieces are marked on a hedge cell: `-lantern`, `-sign` and `-wicket` hang on its front, so
 *   the cell south of it is open; `-ball` is a clipped shape that stands on its top and hides
 *   what lies north, so mark it only where hedge stands north of the cell.
 * - The `eve-*` figures stand 6 px high in their tile, since the hedge south of a dead end covers 9 px.
 * - `lantern-string` hangs between two `bunting-post`s, laid out like `bunting`.
 * - `float-lantern-*` lies on the water, always burning, four frames. The rest of the lit pieces stand
 *   in the place of the unlit one; `bonfire-lit` has four frames too.
 *
 * Hearthwell's festivals and the hall's Midwinter Feast (package A6c), on the festivals' own layers:
 * - `hat-counter` is open behind, like the seed stall. The `market-*` booths are not: their keepers are part
 *   of the picture, and they fill two rows, marked on the front one.
 * - The cake table is `cake-table-left` (5 tiles), `-middle` (4) and `-right` (5) side by side, one cloth.
 * - `market-pier` lies along the river bank: mark the last of its five plank rows, on the water tile.
 * - `hall-spread-*`, `hall-candles` and `hall-pudding` are what stands on the hall's own Long Table, marked on
 *   its front row; the table is the hall's. `hall-garland` (four tiles) and `hall-wreath` hang on a wall: mark
 *   the row of the wall's face, the garland one tile right of its left end.
 *
 * Hearthwell itself (package W2):
 * - `tree-*` are the finished trees standing for good: no axe, no saved state. A map that keeps its own
 *   world (`wild`) places `tree` markers instead.
 * - `garden-fence-*`, `garden-hedge-*` and `garden-wall-*` are one tile each, run from `-left` to `-right`;
 *   `garden-fence-post` goes down a side.
 * - The beds are planted anew each season.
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
  /** Drawn from another sheet: its keys are this and `-<season>` (the finished trees). */
  texture?: string;
}

const PIECES = {
  "bush-a": {
    size: [32, 28],
    footprint: [2, 1],
    shadow: 28,
  },
  "bush-a-berries": {
    size: [32, 28],
    footprint: [2, 1],
    shadow: 28,
    seasons: ["spring", "fall"],
  },
  "bush-b": {
    size: [32, 26],
    footprint: [2, 1],
    shadow: 28,
  },
  "bush-b-berries": {
    size: [32, 26],
    footprint: [2, 1],
    shadow: 28,
    seasons: ["spring", "fall"],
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
  "bush-small-a-berries": {
    size: [20, 18],
    footprint: [1, 1],
    shadow: 17,
    seasons: ["spring", "fall"],
  },
  "bush-small-b": {
    size: [16, 16],
    footprint: [1, 1],
    shadow: 13,
  },
  "bush-small-b-berries": {
    size: [16, 16],
    footprint: [1, 1],
    shadow: 13,
    seasons: ["spring", "fall"],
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
  "waterfall-tall": {
    size: [48, 100],
    footprint: null,
    shadow: 0,
    frames: 4,
    offset: [0, 10],
  },
  "waterfall-short": {
    size: [32, 65],
    footprint: null,
    shadow: 0,
    frames: 4,
    offset: [8, 9],
  },
  rapids: {
    size: [48, 32],
    footprint: null,
    shadow: 0,
    flat: true,
    frames: 4,
  },
  "stonebridge-left": {
    size: [32, 74],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "stonebridge-middle-a": {
    size: [16, 74],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "stonebridge-middle-b": {
    size: [16, 74],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "stonebridge-right": {
    size: [32, 74],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "stonebridge-front-left": {
    size: [32, 30],
    footprint: null,
    shadow: 0,
    offset: [8, 0],
  },
  "stonebridge-front-middle-a": {
    size: [16, 30],
    footprint: null,
    shadow: 0,
  },
  "stonebridge-front-middle-b": {
    size: [16, 30],
    footprint: null,
    shadow: 0,
  },
  "stonebridge-front-right": {
    size: [32, 30],
    footprint: null,
    shadow: 0,
    offset: [8, 0],
  },
  "plankbridge-ruined": {
    size: [96, 80],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  plankbridge: {
    size: [96, 80],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "plankbridge-front": {
    size: [96, 32],
    footprint: null,
    shadow: 0,
    offset: [8, 0],
  },
  "ravine-top": {
    size: [80, 48],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "ravine-middle": {
    size: [80, 32],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "ravine-bottom": {
    size: [80, 24],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "grey-boulder-large": {
    size: [48, 42],
    footprint: [3, 2],
    shadow: 44,
  },
  "grey-boulder-medium": {
    size: [32, 30],
    footprint: [2, 1],
    shadow: 30,
  },
  "grey-boulder-cluster": {
    size: [48, 26],
    footprint: [3, 1],
    shadow: 44,
  },
  "rock-stack": {
    size: [48, 72],
    footprint: [3, 1],
    shadow: 44,
    seeThrough: true,
  },
  "bent-pine": {
    size: [100, 88],
    footprint: [1, 1],
    shadow: 30,
    seeThrough: true,
  },
  "heather-a": {
    size: [32, 18],
    footprint: null,
    shadow: 0,
  },
  "heather-b": {
    size: [20, 14],
    footprint: null,
    shadow: 0,
  },
  "alpine-flowers": {
    size: [28, 15],
    footprint: null,
    shadow: 0,
    seasons: ["spring", "summer"],
    standIn: "grass-tuft",
  },
  "dry-shrub": {
    size: [30, 24],
    footprint: null,
    shadow: 12,
  },
  "waymark-stone": {
    size: [24, 32],
    footprint: [1, 1],
    shadow: 22,
  },
  "cairn-shrine": {
    size: [32, 34],
    footprint: [2, 1],
    shadow: 30,
  },
  rockfall: {
    size: [112, 88],
    footprint: [7, 5],
    shadow: 104,
  },
  "yard-bench": {
    size: [48, 32],
    footprint: [3, 1],
    shadow: 44,
  },
  "cut-blocks-small": {
    size: [32, 24],
    footprint: [2, 1],
    shadow: 30,
  },
  "cut-blocks-large": {
    size: [48, 40],
    footprint: [3, 1],
    shadow: 46,
  },
  "stone-sledge": {
    size: [56, 28],
    footprint: [3, 1],
    shadow: 48,
  },
  "carved-lintel": {
    size: [56, 28],
    footprint: [3, 1],
    shadow: 50,
  },
  derrick: {
    size: [84, 96],
    footprint: [3, 1],
    shadow: 44,
    seeThrough: true,
  },
  "mine-cart": {
    size: [28, 25],
    footprint: [1, 1],
    shadow: 24,
  },
  // The carts' stop at Hearthwell's inn and on the farms. Its wheel, not the picture's middle, stands on
  // the marker's tile; the shafts and the bed's end reach over the open tiles beside it.
  "travel-cart": {
    size: [40, 27],
    footprint: [1, 1],
    shadow: 34,
    offset: [-2, -2],
  },
  "rail-across": {
    size: [16, 16],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "rail-down": {
    size: [16, 16],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "rail-bend-down": {
    size: [16, 16],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "rail-bend-up": {
    size: [16, 16],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "rail-buffer": {
    size: [20, 24],
    footprint: [1, 1],
    shadow: 0,
  },
  "tool-rack": {
    size: [40, 32],
    footprint: [2, 1],
    shadow: 36,
  },
  "stone-stack": {
    size: [48, 36],
    footprint: [3, 1],
    shadow: 46,
  },
  "timber-props": {
    size: [48, 28],
    footprint: [3, 1],
    shadow: 46,
  },
  "spoil-heap": {
    size: [48, 32],
    footprint: [3, 1],
    shadow: 46,
  },
  "pit-lantern": {
    size: [30, 38],
    footprint: [1, 1],
    shadow: 10,
  },
  "pit-lantern-lit": {
    size: [30, 38],
    footprint: [1, 1],
    shadow: 10,
  },
  "stairs-2-low": {
    size: [40, 36],
    footprint: null,
    shadow: 0,
    flat: true,
    offset: [8, 0],
  },
  "stairs-2-short": {
    size: [40, 52],
    footprint: null,
    shadow: 0,
    flat: true,
    offset: [8, 0],
  },
  "stairs-2-tall": {
    size: [40, 84],
    footprint: null,
    shadow: 0,
    flat: true,
    offset: [8, 0],
  },
  "stairs-3-low": {
    size: [56, 36],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "stairs-3-short": {
    size: [56, 52],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "stairs-3-tall": {
    size: [56, 84],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "stairs-brown-2-low": {
    size: [40, 36],
    footprint: null,
    shadow: 0,
    flat: true,
    offset: [8, 0],
  },
  "stairs-brown-2-short": {
    size: [40, 52],
    footprint: null,
    shadow: 0,
    flat: true,
    offset: [8, 0],
  },
  "stairs-brown-2-tall": {
    size: [40, 84],
    footprint: null,
    shadow: 0,
    flat: true,
    offset: [8, 0],
  },
  "stairs-brown-3-low": {
    size: [56, 36],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "stairs-brown-3-short": {
    size: [56, 52],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "stairs-brown-3-tall": {
    size: [56, 84],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  ladder: {
    size: [20, 60],
    footprint: null,
    shadow: 0,
  },
  willow: {
    size: [96, 104],
    footprint: [2, 1],
    shadow: 64,
    seeThrough: true,
  },
  "willow-small": {
    size: [64, 72],
    footprint: [1, 1],
    shadow: 40,
    seeThrough: true,
  },
  "cove-lantern": {
    size: [16, 40],
    footprint: [1, 1],
    shadow: 10,
  },
  "cove-lantern-lit": {
    size: [16, 40],
    footprint: [1, 1],
    shadow: 10,
  },
  "stone-bench": {
    size: [48, 24],
    footprint: [3, 1],
    shadow: 44,
  },
  "glint-stones": {
    size: [24, 18],
    footprint: [1, 1],
    shadow: 20,
    frames: 3,
  },
  "ivy-a": {
    size: [24, 48],
    footprint: null,
    shadow: 0,
  },
  "ivy-b": {
    size: [20, 30],
    footprint: null,
    shadow: 0,
  },
  "water-lilies-a": {
    size: [48, 26],
    footprint: null,
    shadow: 0,
    flat: true,
    seasons: ["spring", "summer", "fall"],
  },
  "water-lilies-b": {
    size: [30, 18],
    footprint: null,
    shadow: 0,
    flat: true,
    seasons: ["spring", "summer", "fall"],
  },
  "mooring-post": {
    size: [16, 24],
    footprint: [1, 1],
    shadow: 0,
  },
  ferry: {
    size: [72, 42],
    footprint: null,
    shadow: 0,
  },
  "ferry-ruined": {
    size: [72, 42],
    footprint: null,
    shadow: 0,
  },
  "elder-spreading": {
    size: [176, 176],
    footprint: [8, 2],
    shadow: 132,
    seeThrough: true,
  },
  "elder-silver": {
    size: [128, 192],
    footprint: [5, 2],
    shadow: 96,
    seeThrough: true,
  },
  "elder-hollow": {
    size: [128, 128],
    footprint: [6, 2],
    shadow: 108,
    seeThrough: true,
  },
  "fallen-giant": {
    size: [144, 72],
    footprint: [8, 2],
    shadow: 132,
  },
  "root-arch": {
    size: [88, 76],
    footprint: null,
    shadow: 0,
    seeThrough: true,
    offset: [8, 0],
  },
  "root-run-a": {
    size: [64, 28],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "root-run-b": {
    size: [48, 32],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "root-run-c": {
    size: [32, 18],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "fern-bank": {
    size: [64, 38],
    footprint: null,
    shadow: 48,
  },
  "fern-tall": {
    size: [48, 38],
    footprint: null,
    shadow: 32,
  },
  "mushrooms-brown": {
    size: [36, 24],
    footprint: null,
    shadow: 22,
  },
  "mushrooms-pale": {
    size: [28, 28],
    footprint: null,
    shadow: 18,
  },
  glowcaps: {
    size: [36, 28],
    footprint: null,
    shadow: 24,
  },
  "glowcaps-lit": {
    size: [36, 28],
    footprint: null,
    shadow: 24,
  },
  "spirit-stone": {
    size: [34, 52],
    footprint: [1, 1],
    shadow: 28,
  },
  "spirit-stone-awake": {
    size: [34, 52],
    footprint: [1, 1],
    shadow: 28,
  },
  "carved-stone-leaf": {
    size: [26, 32],
    footprint: [1, 1],
    shadow: 20,
  },
  "carved-stone-slab": {
    size: [48, 24],
    footprint: [3, 1],
    shadow: 42,
  },
  "carved-stone-star": {
    size: [30, 26],
    footprint: [2, 1],
    shadow: 26,
  },
  "pool-root": {
    size: [48, 32],
    footprint: null,
    shadow: 0,
  },
  "pool-stones": {
    size: [48, 26],
    footprint: [3, 1],
    shadow: 0,
  },
  "moss-patch-a": {
    size: [64, 40],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "moss-patch-b": {
    size: [48, 24],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "leaf-litter-a": {
    size: [48, 32],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "leaf-litter-b": {
    size: [32, 20],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "pier-shore": {
    size: [56, 16],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "pier-plank": {
    size: [56, 16],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "pier-middle": {
    size: [56, 32],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "pier-end": {
    size: [56, 32],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "dock-shore": {
    size: [88, 16],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "dock-plank": {
    size: [88, 16],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "dock-middle": {
    size: [88, 32],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "dock-end": {
    size: [88, 32],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "dock-lantern": {
    size: [28, 46],
    footprint: [1, 1],
    shadow: 0,
  },
  "dock-lantern-lit": {
    size: [28, 46],
    footprint: [1, 1],
    shadow: 0,
  },
  "tidebridge-ruined": {
    size: [96, 96],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  tidebridge: {
    size: [96, 96],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "tidebridge-front": {
    size: [96, 32],
    footprint: null,
    shadow: 0,
    offset: [8, 0],
  },
  "driftwood-small-a": {
    size: [30, 14],
    footprint: null,
    shadow: 0,
  },
  "driftwood-small-b": {
    size: [24, 12],
    footprint: null,
    shadow: 0,
  },
  "driftwood-log": {
    size: [64, 30],
    footprint: [4, 1],
    shadow: 0,
  },
  "driftwood-root": {
    size: [48, 38],
    footprint: [2, 1],
    shadow: 0,
  },
  "old-hull": {
    size: [128, 76],
    footprint: [7, 2],
    shadow: 0,
    seeThrough: true,
  },
  // Afloat and tied up: the water under it blocks already, and stays fishable.
  "rowboat-moored": {
    size: [72, 34],
    footprint: null,
    shadow: 0,
  },
  "rowboat-beached": {
    size: [62, 34],
    footprint: [3, 1],
    shadow: 0,
  },
  "net-rack": {
    size: [60, 44],
    footprint: [3, 1],
    shadow: 50,
  },
  "crab-pots": {
    size: [38, 32],
    footprint: [2, 1],
    shadow: 34,
  },
  "rope-coil": {
    size: [22, 14],
    footprint: null,
    shadow: 18,
  },
  "fish-casks": {
    size: [36, 32],
    footprint: [2, 1],
    shadow: 32,
  },
  "net-floats": {
    size: [22, 38],
    footprint: [1, 1],
    shadow: 10,
  },
  "marram-a": {
    size: [38, 28],
    footprint: null,
    shadow: 0,
  },
  "marram-b": {
    size: [24, 20],
    footprint: null,
    shadow: 0,
  },
  "marram-c": {
    size: [54, 24],
    footprint: null,
    shadow: 0,
  },
  "sea-holly": {
    size: [24, 16],
    footprint: null,
    shadow: 0,
  },
  thrift: {
    size: [30, 18],
    footprint: null,
    shadow: 0,
  },
  "seaweed-line-a": {
    size: [52, 12],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "seaweed-line-b": {
    size: [34, 10],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "shell-grit": {
    size: [36, 14],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "sea-rock-large": {
    size: [50, 42],
    footprint: [3, 2],
    shadow: 0,
  },
  "sea-rock-medium": {
    size: [34, 26],
    footprint: [2, 1],
    shadow: 0,
  },
  "sea-rock-small": {
    size: [22, 15],
    footprint: [1, 1],
    shadow: 0,
  },
  skerry: {
    size: [76, 26],
    footprint: [4, 1],
    shadow: 0,
  },
  "sea-stack": {
    size: [84, 104],
    footprint: [5, 2],
    shadow: 0,
    seeThrough: true,
  },
  "sea-stack-small": {
    size: [48, 58],
    footprint: [3, 1],
    shadow: 0,
    seeThrough: true,
  },
  "reedbed-a": {
    size: [48, 50],
    footprint: null,
    shadow: 0,
    seeThrough: true,
  },
  "reedbed-b": {
    size: [72, 54],
    footprint: null,
    shadow: 0,
    seeThrough: true,
  },
  "reedbed-c": {
    size: [32, 40],
    footprint: null,
    shadow: 0,
  },
  "bulrush-bed": {
    size: [48, 44],
    footprint: null,
    shadow: 0,
  },
  "mud-bank-a": {
    size: [64, 18],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "mud-bank-b": {
    size: [38, 12],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "rockpool-a": {
    size: [26, 14],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "rockpool-b": {
    size: [45, 25],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "rockpool-c": {
    size: [66, 39],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "marsh-alder": {
    size: [80, 100],
    footprint: [3, 1],
    shadow: 0,
    seeThrough: true,
  },
  "fish-weir": {
    size: [88, 44],
    footprint: [5, 2],
    shadow: 0,
  },
  "eel-traps": {
    size: [44, 34],
    footprint: [2, 1],
    shadow: 36,
  },
  kingcups: {
    size: [24, 12],
    footprint: null,
    shadow: 0,
    seasons: ["spring", "summer"],
    standIn: "reeds-c",
  },
  "seed-packet": {
    size: [14, 18],
    footprint: null,
    shadow: 10,
    frames: 8,
    seasons: ["spring"],
  },
  "seed-stall": {
    size: [76, 66],
    footprint: [4, 1],
    shadow: 70,
    seasons: ["spring"],
  },
  "swap-table": {
    size: [52, 34],
    footprint: [3, 1],
    shadow: 46,
    seasons: ["spring"],
  },
  "swap-table-b": {
    size: [52, 34],
    footprint: [3, 1],
    shadow: 46,
    seasons: ["spring"],
  },
  "seed-sacks": {
    size: [40, 28],
    footprint: [2, 1],
    shadow: 36,
    seasons: ["spring"],
  },
  "seedling-crate": {
    size: [22, 22],
    footprint: [1, 1],
    shadow: 20,
    seasons: ["spring"],
  },
  "seedling-crates": {
    size: [36, 38],
    footprint: [2, 1],
    shadow: 34,
    seasons: ["spring"],
  },
  "seed-baskets": {
    size: [36, 26],
    footprint: [2, 1],
    shadow: 32,
    seasons: ["spring"],
  },
  "flower-tub": {
    size: [22, 28],
    footprint: [1, 1],
    shadow: 18,
  },
  "seedling-cart": {
    size: [60, 36],
    footprint: [3, 1],
    shadow: 46,
    seasons: ["spring"],
  },
  "fair-board": {
    size: [26, 32],
    footprint: [1, 1],
    shadow: 20,
    seasons: ["spring"],
  },
  "fair-arch": {
    size: [100, 72],
    footprint: null,
    shadow: 0,
    seeThrough: true,
    seasons: ["spring"],
  },
  bunting: {
    size: [64, 44],
    footprint: null,
    shadow: 0,
  },
  "bunting-post": {
    size: [14, 48],
    footprint: [1, 1],
    shadow: 8,
  },
  "frost-counter": {
    size: [46, 66],
    footprint: [2, 1],
    shadow: 40,
    seasons: ["winter"],
  },
  "prize-table": {
    size: [52, 38],
    footprint: [3, 1],
    shadow: 48,
    seasons: ["winter"],
  },
  "rope-rail": {
    size: [32, 22],
    footprint: [2, 1],
    shadow: 0,
    seasons: ["winter"],
  },
  "rope-rail-end": {
    size: [16, 22],
    footprint: [1, 1],
    shadow: 0,
    seasons: ["winter"],
  },
  brazier: {
    size: [24, 36],
    footprint: [1, 1],
    shadow: 20,
    seasons: ["winter"],
  },
  "brazier-lit": {
    size: [24, 36],
    footprint: [1, 1],
    shadow: 20,
    frames: 4,
    seasons: ["winter"],
  },
  sledge: {
    size: [34, 20],
    footprint: [2, 1],
    shadow: 28,
    seasons: ["winter"],
  },
  "wood-sledge": {
    size: [52, 32],
    footprint: [3, 1],
    shadow: 46,
    seasons: ["winter"],
  },
  "fish-scale": {
    size: [46, 50],
    footprint: [2, 1],
    shadow: 24,
    seasons: ["winter"],
  },
  "snow-lantern": {
    size: [20, 20],
    footprint: [1, 1],
    shadow: 16,
    seasons: ["winter"],
  },
  "snow-lantern-lit": {
    size: [20, 20],
    footprint: [1, 1],
    shadow: 16,
    seasons: ["winter"],
  },
  "snowman-a": {
    size: [30, 40],
    footprint: [1, 1],
    shadow: 20,
    seasons: ["winter"],
  },
  "snowman-b": {
    size: [30, 40],
    footprint: [1, 1],
    shadow: 20,
    seasons: ["winter"],
  },
  "ice-carving": {
    size: [34, 50],
    footprint: [2, 1],
    shadow: 30,
    seasons: ["winter"],
  },
  "ice-hole-a": {
    size: [26, 22],
    footprint: null,
    shadow: 0,
    flat: true,
    offset: [0, 3],
    seasons: ["winter"],
  },
  "ice-hole-b": {
    size: [26, 22],
    footprint: null,
    shadow: 0,
    flat: true,
    offset: [0, 3],
    seasons: ["winter"],
  },
  "ice-stool": {
    size: [34, 24],
    footprint: [2, 1],
    shadow: 30,
    seasons: ["winter"],
  },
  bandstand: {
    size: [100, 104],
    footprint: [5, 3],
    shadow: 84,
    seeThrough: true,
    seasons: ["fall"],
  },
  "show-table": {
    size: [56, 42],
    footprint: [3, 1],
    shadow: 50,
    seasons: ["fall"],
  },
  "show-counter": {
    size: [60, 66],
    footprint: [3, 1],
    shadow: 52,
    seasons: ["fall"],
  },
  "show-judge": {
    size: [24, 44],
    footprint: [1, 1],
    shadow: 14,
    seasons: ["fall"],
  },
  "show-neighbour": {
    size: [28, 40],
    footprint: [1, 1],
    shadow: 14,
    seasons: ["fall"],
  },
  "show-child": {
    size: [18, 38],
    footprint: [1, 1],
    shadow: 14,
    seasons: ["fall"],
  },
  "show-baker": {
    size: [20, 40],
    footprint: [1, 1],
    shadow: 14,
    seasons: ["fall"],
  },
  "cider-stall": {
    size: [60, 66],
    footprint: [3, 1],
    shadow: 52,
    seasons: ["fall"],
  },
  "apple-barrels": {
    size: [40, 32],
    footprint: [2, 1],
    shadow: 36,
    seasons: ["fall"],
  },
  "corn-stook": {
    size: [28, 40],
    footprint: [1, 1],
    shadow: 24,
    seasons: ["fall"],
  },
  "gourd-heap": {
    size: [46, 32],
    footprint: [3, 1],
    shadow: 42,
    seasons: ["fall"],
  },
  "hay-seat": {
    size: [22, 18],
    footprint: [1, 1],
    shadow: 20,
    seasons: ["spring", "summer", "fall"],
  },
  "eve-booth": {
    size: [32, 46],
    footprint: [1, 1],
    shadow: 26,
    seasons: ["fall"],
  },
  "eve-scarecrow": {
    size: [34, 48],
    footprint: [1, 1],
    shadow: 14,
    offset: [0, -6],
    seasons: ["fall"],
  },
  "eve-gourds": {
    size: [28, 46],
    footprint: [1, 1],
    shadow: 24,
    offset: [0, -6],
    seasons: ["fall"],
  },
  "eve-gourds-lit": {
    size: [28, 46],
    footprint: [1, 1],
    shadow: 24,
    offset: [0, -6],
    seasons: ["fall"],
  },
  "eve-gourd": {
    size: [18, 18],
    footprint: [1, 1],
    shadow: 16,
    seasons: ["fall"],
  },
  "eve-gourd-lit": {
    size: [18, 18],
    footprint: [1, 1],
    shadow: 16,
    seasons: ["fall"],
  },
  "eve-ghost": {
    size: [26, 42],
    footprint: [1, 1],
    shadow: 14,
    frames: 4,
    offset: [0, -6],
    seasons: ["fall"],
  },
  "eve-raven": {
    size: [22, 46],
    footprint: [1, 1],
    shadow: 10,
    offset: [0, -6],
    seasons: ["fall"],
  },
  "eve-guest": {
    size: [26, 42],
    footprint: [1, 1],
    shadow: 16,
    offset: [0, -6],
    seasons: ["fall"],
  },
  "hedge-lantern": {
    size: [12, 22],
    footprint: null,
    shadow: 0,
    offset: [0, 1],
    seasons: ["fall"],
  },
  "hedge-lantern-lit": {
    size: [12, 22],
    footprint: null,
    shadow: 0,
    offset: [0, 1],
    seasons: ["fall"],
  },
  "hedge-sign": {
    size: [18, 24],
    footprint: null,
    shadow: 0,
    offset: [0, 1],
    seasons: ["fall"],
  },
  "hedge-wicket": {
    size: [20, 32],
    footprint: null,
    shadow: 0,
    offset: [0, 1],
    seasons: ["fall"],
  },
  "hedge-ball": {
    size: [24, 44],
    footprint: null,
    shadow: 0,
    offset: [0, 1],
    seasons: ["fall"],
  },
  bonfire: {
    size: [32, 50],
    footprint: [1, 1],
    shadow: 30,
    offset: [0, -3],
    seasons: ["summer", "fall", "winter"],
  },
  "bonfire-lit": {
    size: [32, 50],
    footprint: [1, 1],
    shadow: 0,
    frames: 4,
    offset: [0, -3],
    seasons: ["summer", "fall", "winter"],
  },
  "lantern-string": {
    size: [64, 44],
    footprint: null,
    shadow: 0,
    seasons: ["summer", "fall", "winter"],
  },
  "lantern-string-lit": {
    size: [64, 44],
    footprint: null,
    shadow: 0,
    seasons: ["summer", "fall", "winter"],
  },
  "lantern-stall": {
    size: [60, 66],
    footprint: [3, 1],
    shadow: 52,
    seasons: ["summer"],
  },
  "lantern-stall-lit": {
    size: [60, 66],
    footprint: [3, 1],
    shadow: 52,
    seasons: ["summer"],
  },
  "lantern-pole": {
    size: [34, 48],
    footprint: [1, 1],
    shadow: 10,
    seasons: ["summer"],
  },
  "lantern-pole-lit": {
    size: [34, 48],
    footprint: [1, 1],
    shadow: 10,
    seasons: ["summer"],
  },
  "lantern-basket": {
    size: [26, 26],
    footprint: [1, 1],
    shadow: 22,
    seasons: ["summer", "winter"],
  },
  "lantern-basket-lit": {
    size: [26, 26],
    footprint: [1, 1],
    shadow: 22,
    seasons: ["summer", "winter"],
  },
  "driftwood-bench": {
    size: [36, 20],
    footprint: [2, 1],
    shadow: 32,
    seasons: ["summer"],
  },
  "float-lantern-a": {
    size: [20, 24],
    footprint: null,
    shadow: 0,
    frames: 4,
    seasons: ["summer", "winter"],
  },
  "float-lantern-b": {
    size: [20, 24],
    footprint: null,
    shadow: 0,
    frames: 4,
    seasons: ["summer", "winter"],
  },
  "float-lantern-c": {
    size: [20, 24],
    footprint: null,
    shadow: 0,
    frames: 4,
    seasons: ["summer", "winter"],
  },
  "hat-counter": {
    size: [46, 66],
    footprint: [2, 1],
    shadow: 38,
    seasons: ["spring"],
  },
  "hat-stand-a": {
    size: [28, 50],
    footprint: [1, 1],
    shadow: 20,
    seasons: ["spring"],
  },
  "hat-stand-b": {
    size: [28, 50],
    footprint: [1, 1],
    shadow: 20,
    seasons: ["spring"],
  },
  "hat-mirror": {
    size: [26, 42],
    footprint: [1, 1],
    shadow: 22,
    seasons: ["spring"],
  },
  "ribbon-pole": {
    size: [76, 96],
    footprint: [1, 1],
    shadow: 16,
    seasons: ["spring"],
  },
  "parade-standard": {
    size: [30, 64],
    footprint: [1, 1],
    shadow: 10,
    seasons: ["spring"],
  },
  "cake-table-left": {
    size: [80, 72],
    footprint: [5, 1],
    shadow: 76,
    seasons: ["summer"],
  },
  "cake-table-middle": {
    size: [64, 72],
    footprint: [4, 1],
    shadow: 64,
    seasons: ["summer"],
  },
  "cake-table-right": {
    size: [80, 72],
    footprint: [5, 1],
    shadow: 76,
    seasons: ["summer"],
  },
  "costume-stall": {
    size: [30, 36],
    footprint: [1, 1],
    shadow: 26,
    seasons: ["summer"],
  },
  "cake-board": {
    size: [26, 32],
    footprint: [1, 1],
    shadow: 20,
    seasons: ["summer"],
  },
  "feast-tree": {
    size: [72, 100],
    footprint: [2, 1],
    shadow: 44,
    seeThrough: true,
    seasons: ["winter"],
  },
  "feast-tree-lit": {
    size: [72, 100],
    footprint: [2, 1],
    shadow: 44,
    seeThrough: true,
    seasons: ["winter"],
  },
  "feast-table-west": {
    size: [96, 46],
    footprint: [6, 1],
    shadow: 90,
    seasons: ["winter"],
  },
  "feast-table-west-lit": {
    size: [96, 46],
    footprint: [6, 1],
    shadow: 90,
    seasons: ["winter"],
  },
  "feast-table-east": {
    size: [80, 46],
    footprint: [5, 1],
    shadow: 74,
    seasons: ["winter"],
  },
  "feast-table-east-lit": {
    size: [80, 46],
    footprint: [5, 1],
    shadow: 74,
    seasons: ["winter"],
  },
  "feast-cauldron": {
    size: [40, 48],
    footprint: [2, 1],
    shadow: 34,
    frames: 4,
    seasons: ["winter"],
  },
  "gift-pile": {
    size: [38, 26],
    footprint: [2, 1],
    shadow: 34,
    seasons: ["winter"],
  },
  "market-lanterns": {
    size: [46, 62],
    footprint: [2, 2],
    shadow: 40,
    seasons: ["winter"],
  },
  "market-lanterns-lit": {
    size: [46, 62],
    footprint: [2, 2],
    shadow: 40,
    seasons: ["winter"],
  },
  "market-curios": {
    size: [46, 62],
    footprint: [2, 2],
    shadow: 40,
    seasons: ["winter"],
  },
  "market-curios-lit": {
    size: [46, 62],
    footprint: [2, 2],
    shadow: 40,
    seasons: ["winter"],
  },
  "market-trader": {
    size: [46, 62],
    footprint: [2, 2],
    shadow: 40,
    seasons: ["winter"],
  },
  "market-trader-lit": {
    size: [46, 62],
    footprint: [2, 2],
    shadow: 40,
    seasons: ["winter"],
  },
  "market-hats": {
    size: [46, 62],
    footprint: [2, 2],
    shadow: 40,
    seasons: ["winter"],
  },
  "market-hats-lit": {
    size: [46, 62],
    footprint: [2, 2],
    shadow: 40,
    seasons: ["winter"],
  },
  "pier-booth": {
    size: [26, 52],
    footprint: [1, 1],
    shadow: 22,
    seasons: ["winter"],
  },
  "pier-booth-lit": {
    size: [26, 52],
    footprint: [1, 1],
    shadow: 22,
    seasons: ["winter"],
  },
  "market-pier": {
    size: [32, 96],
    footprint: null,
    shadow: 0,
    flat: true,
    offset: [4, 0],
    seasons: ["winter"],
  },
  "hall-spread-a": {
    size: [64, 48],
    footprint: [4, 2],
    shadow: 0,
    seasons: ["winter"],
  },
  "hall-spread-a-lit": {
    size: [64, 48],
    footprint: [4, 2],
    shadow: 0,
    seasons: ["winter"],
  },
  "hall-spread-b": {
    size: [64, 48],
    footprint: [4, 2],
    shadow: 0,
    seasons: ["winter"],
  },
  "hall-spread-b-lit": {
    size: [64, 48],
    footprint: [4, 2],
    shadow: 0,
    seasons: ["winter"],
  },
  "hall-candles": {
    size: [32, 48],
    footprint: [2, 2],
    shadow: 0,
    seasons: ["winter"],
  },
  "hall-candles-lit": {
    size: [32, 48],
    footprint: [2, 2],
    shadow: 0,
    seasons: ["winter"],
  },
  "hall-pudding": {
    size: [32, 48],
    footprint: [2, 2],
    shadow: 0,
    seasons: ["winter"],
  },
  "hall-pudding-lit": {
    size: [32, 48],
    footprint: [2, 2],
    shadow: 0,
    seasons: ["winter"],
  },
  "hall-garland": {
    size: [64, 24],
    footprint: null,
    shadow: 0,
    offset: [8, 0],
    seasons: ["winter"],
  },
  "hall-mantel": {
    size: [40, 16],
    footprint: null,
    shadow: 0,
    offset: [8, 4],
    seasons: ["winter"],
  },
  "hall-wreath": {
    size: [22, 24],
    footprint: null,
    shadow: 0,
    offset: [0, -6],
    seasons: ["winter"],
  },
  "hall-tree": {
    size: [44, 70],
    footprint: [1, 1],
    shadow: 20,
    seeThrough: true,
    seasons: ["winter"],
  },
  "hall-tree-lit": {
    size: [44, 70],
    footprint: [1, 1],
    shadow: 20,
    seeThrough: true,
    seasons: ["winter"],
  },
  // A wedding on the green (package W2b), drawn with its scene.
  "wedding-arch": {
    size: [56, 62],
    footprint: null,
    shadow: 0,
  },
  "wedding-garland": {
    size: [68, 44],
    footprint: null,
    shadow: 0,
  },
  "wedding-runner": {
    size: [144, 22],
    footprint: null,
    shadow: 0,
    flat: true,
  },
  "wedding-candles": {
    size: [16, 34],
    footprint: null,
    shadow: 10,
    seasons: ["winter"],
  },
  // Hearthwell (package W2).
  "garden-fence-left": {
    size: [16, 24],
    footprint: [1, 1],
    shadow: 0,
  },
  "garden-fence-mid": {
    size: [16, 24],
    footprint: [1, 1],
    shadow: 0,
  },
  "garden-fence-right": {
    size: [16, 24],
    footprint: [1, 1],
    shadow: 0,
  },
  "garden-fence-post": {
    size: [16, 24],
    footprint: [1, 1],
    shadow: 0,
  },
  "garden-hedge-a": {
    size: [16, 32],
    footprint: [1, 1],
    shadow: 0,
  },
  "garden-hedge-b": {
    size: [16, 32],
    footprint: [1, 1],
    shadow: 0,
  },
  "garden-hedge-left": {
    size: [16, 32],
    footprint: [1, 1],
    shadow: 0,
  },
  "garden-hedge-right": {
    size: [16, 32],
    footprint: [1, 1],
    shadow: 0,
  },
  "garden-wall-a": {
    size: [16, 24],
    footprint: [1, 1],
    shadow: 0,
  },
  "garden-wall-b": {
    size: [16, 24],
    footprint: [1, 1],
    shadow: 0,
  },
  "garden-wall-left": {
    size: [16, 24],
    footprint: [1, 1],
    shadow: 0,
  },
  "garden-wall-right": {
    size: [16, 24],
    footprint: [1, 1],
    shadow: 0,
  },
  "veg-bed-a": {
    size: [48, 40],
    footprint: [3, 2],
    shadow: 0,
  },
  "veg-bed-b": {
    size: [48, 48],
    footprint: [3, 2],
    shadow: 0,
  },
  "flower-bed-a": {
    size: [32, 30],
    footprint: [2, 1],
    shadow: 0,
  },
  "flower-bed-b": {
    size: [48, 32],
    footprint: [3, 1],
    shadow: 0,
  },
  "herb-bed": {
    size: [48, 26],
    footprint: [3, 1],
    shadow: 0,
  },
  "tree-oak": {
    size: [48, 72],
    footprint: [1, 1],
    shadow: 48,
    seeThrough: true,
    texture: "tree-oak-grown",
  },
  "tree-birch": {
    size: [36, 80],
    footprint: [1, 1],
    shadow: 36,
    seeThrough: true,
    texture: "tree-birch-grown",
  },
  "tree-pine": {
    size: [48, 80],
    footprint: [1, 1],
    shadow: 48,
    seeThrough: true,
    texture: "tree-pine-grown",
  },
  "tree-yew": {
    size: [48, 64],
    footprint: [1, 1],
    shadow: 48,
    seeThrough: true,
    texture: "tree-yew-grown",
  },
  "tree-apple": {
    size: [48, 80],
    footprint: [1, 1],
    shadow: 44,
    seeThrough: true,
    texture: "tree-fruit-apple-grown",
  },
  "tree-cherry": {
    size: [48, 80],
    footprint: [1, 1],
    shadow: 44,
    seeThrough: true,
    texture: "tree-fruit-cherry-grown",
  },
} as const satisfies Record<string, SceneryPiece>;

export type SceneryName = keyof typeof PIECES;

export const SCENERY_PIECES: Readonly<Record<SceneryName, SceneryPiece>> =
  PIECES;

export const SCENERY_NAMES = Object.keys(PIECES) as SceneryName[];

export const isSceneryName = (name: string): name is SceneryName =>
  Object.hasOwn(PIECES, name);

/**
 * Light falling through the Secret Woods' crowns (note 147 A3b): white and warm, see through, the
 * same picture in every season. Not a scenery marker, since it lies over everything. Anchor
 * bottom centre, on the pool of light the shaft throws on the ground. Draw it above the figures
 * and the crowns with additive blending, by day only, and never on a wet or grey day.
 */
export const SUN_SHAFTS = {
  "sun-shafts-a": { size: [128, 160] },
  "sun-shafts-b": { size: [80, 128] },
} as const satisfies Record<string, { size: readonly [number, number] }>;

export type SunShaftName = keyof typeof SUN_SHAFTS;

export const sunShaftKey = (name: SunShaftName): string =>
  `scenery-light-${name}`;

/**
 * The clipped hedge of the Hollow Eve maze (note 147 A6b), `art/scenery/hedge-maze-fall`: one picture
 * of 16 by 32 for every hedge cell, drawn with its lower half on the cell and depth sorted by the
 * cell's bottom edge. Its upper half is the hedge's height over the cell to the north, so the row past
 * the map's south edge is drawn too. There are 47
 * shapes by the neighbours and 8 pictures of each, by the cell's place, whose leaves run on into the
 * next cell's.
 */
export const HEDGE_MAZE = { tile: [16, 32], shapes: 47, phases: 8 } as const;

/** The neighbours clockwise from the north, one bit each. */
const HEDGE_BESIDE = [
  [0, -1],
  [1, -1],
  [1, 0],
  [1, 1],
  [0, 1],
  [-1, 1],
  [-1, 0],
  [-1, -1],
] as const;

/** Drop a corner's bit unless hedge stands on both sides of it. */
const hedgeShape = (bits: number): number => {
  let shape = bits;
  for (const corner of [1, 3, 5, 7]) {
    const sides = (1 << (corner - 1)) | (1 << ((corner + 1) % 8));
    if ((bits & sides) !== sides) shape &= ~(1 << corner);
  }
  return shape;
};

const HEDGE_SHAPES = [
  ...new Set(Array.from({ length: 256 }, (_, bits) => hedgeShape(bits))),
].sort((a, b) => a - b);

/** The sheet key of the hedge on a cell. `isHedge` must say true for the cells past the map's edge. */
export function hedgeMazeKey(
  isHedge: (x: number, y: number) => boolean,
  x: number,
  y: number,
): string {
  let bits = 0;
  HEDGE_BESIDE.forEach(([dx, dy], k) => {
    if (isHedge(x + dx, y + dy)) bits |= 1 << k;
  });
  const shape = HEDGE_SHAPES.indexOf(hedgeShape(bits));
  const phase = ((x + 2 * (y >> 1)) & 3) + 4 * (y & 1);
  return `hedge-maze-fall-${shape}-${phase}`;
}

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
): string => {
  const { texture, frames } = SCENERY_PIECES[name];
  if (texture) return `${texture}-${season}`;
  return `scenery-${season}-${name}${frames ? `-${frame}` : ""}`;
};
