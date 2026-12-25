// The Mountain reshaped (note 147, package M2): terraces of rock that turn grey toward the mine, a
// stream that falls into the lake and out of it again, winding roads, and quiet places to find.
//
// A ONE TIME RECORD. The committed `src/content/maps/mountain.json` is the source (ADR 0014): change
// the map there or in Tiled from now on. The script refuses to run on a map that has scenery.
// It ran on the map as of commit ec6df3071: node scripts/maps/reshape-mountain.mjs [--dry] [--ascii]
import { SCENERY_PIECES } from "../../src/core/scenery.ts";
import {
  GROUND,
  Mask,
  OBJECT,
  ascii,
  blob,
  brush,
  curve,
  flood,
  footCells,
  loadMap,
  noise,
  outline,
  rng,
  tidy,
} from "./reshape-lib.mjs";

const map = loadMap("mountain");
if (map.objects("scenery").length > 0) {
  console.error("The Mountain is reshaped already: edit mountain.json itself.");
  process.exit(1);
}
const [W, H] = [map.w, map.h];
const random = rng(1470);
const START = [3, 37];
const mask = () => new Mask(W, H);

// ---------------------------------------------------------------- what stays as it is
const forge = mask().rect(15, 40, 24, 46);
const mouth = mask().rect(66, 7, 70, 10);
const fixed = mask().or(forge).or(mouth);
const BRIDGE = [47, 35, 52, 37];
const bridge = mask().rect(...BRIDGE);
/** The plank bridge's lot, and the ravine under it. */
const planks = mask().rect(73, 45, 78, 49);
const ravine = mask().rect(74, 38, 78, 53);
const rockfall = mask().rect(60, 14, 66, 18);
/** Ground that stays open and clear. */
const open = mask()
  .or(bridge)
  .or(rockfall)
  .rect(0, 34, 1, 40)
  .rect(44, 67, 50, 69)
  .rect(59, 67, 63, 69)
  .rect(72, 46, 73, 48)
  .rect(79, 45, 79, 49)
  .rect(16, 47, 20, 48)
  .rect(65, 11, 70, 13)
  .rect(60, 19, 66, 20);
for (const { x, y } of map.objects("entry"))
  open.rect(x - 1, y - 1, x + 1, y + 1);
open.minus(mask().rect(73, 45, 78, 45).rect(73, 49, 78, 49));

// ---------------------------------------------------------------- clear the old shapes
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++) {
    map.set("paths", x, y, 0);
    const g = map.get("ground", x, y);
    if (g === GROUND.path || g === GROUND.water)
      map.set("ground", x, y, GROUND.grass);
    if (fixed.has(x, y)) continue;
    map.set("objects", x, y, 0);
    map.set("collision", x, y, 0);
  }

// ---------------------------------------------------------------- the rock
const cliff = mask();
/** Columns `[from, to, back row, foot row]`: long runs, one row steps. */
const ROCK = [
  // The mountain's wall behind the lake.
  [0, 5, 0, 5],
  [6, 12, 0, 6],
  [13, 18, 0, 7],
  [19, 26, 0, 8],
  [27, 38, 0, 7],
  [39, 43, 0, 8],
  [44, 45, 0, 9],
  // The bastion between the lake and the mine, and the wall round the mine mouth.
  [46, 57, 0, 4],
  [58, 74, 0, 3],
  [75, 79, 0, 4],
  [46, 51, 7, 16],
  [52, 57, 7, 18],
  [58, 59, 5, 9],
  [58, 59, 13, 18],
  [60, 74, 5, 10],
  [75, 79, 6, 11],
  // The pass: rock on both sides of the rockfall, and the east shoulder.
  [67, 72, 14, 19],
  [73, 74, 15, 20],
  [75, 79, 15, 32],
  // A shelf in front of the wall in the north west.
  [0, 4, 11, 16],
  [5, 10, 11, 17],
  [11, 14, 11, 16],
  // The step down from the lake to the valley road, with the river's fall in it.
  [0, 5, 27, 32],
  [6, 12, 27, 33],
  [13, 16, 27, 32],
  [23, 28, 28, 31],
  [29, 36, 28, 32],
  [37, 53, 27, 32],
  [54, 58, 26, 31],
  [67, 71, 27, 31],
  [72, 74, 27, 32],
  // Lower shelves on the way down to the village.
  [2, 7, 53, 57],
  [8, 14, 53, 58],
  [15, 19, 53, 57],
  [29, 33, 57, 61],
  [34, 40, 57, 62],
  [66, 71, 55, 59],
  [72, 79, 55, 60],
];
for (const [a, b, back, foot] of ROCK) cliff.rect(a, back, b, foot);
cliff.minus(mouth);

// ---------------------------------------------------------------- water
const FALL = { x0: 48, x1: 50, y0: 25, y1: 33 };
const SPRING = { x0: 32, x1: 34, foot: 7 };
const lake = outline(mask(), [
  [18.6, 15.5],
  [20.5, 10.5],
  [27, 8.4],
  [36, 7.6],
  [42.5, 9.2],
  [46.4, 11.5],
  [46.8, 17],
  [45, 20.6],
  [41, 22.2],
  [37, 24.6],
  [31, 25],
  [27, 23],
  [23.4, 23.4],
  [20.5, 20.6],
  [18.2, 18.6],
]);
for (let x = 21; x <= 46; x++)
  for (let y = 5; y <= 13; y++) if (!cliff.has(x, y)) lake.set(x, y);
const islet = blob(mask(), 38.6, 14.6, 2.6, 1.5, { rough: 0.25, seed: 4 });
lake.minus(islet);
const river = mask();
brush(
  river,
  curve([
    [45, 17.6],
    [48.4, 18.6],
    [50.2, 21.4],
    [49.6, 26],
  ]),
  4.2,
  { wander: 0.3, seed: 2 },
);
river.minus(mask().rect(0, 25, W, H));
river.rect(FALL.x0, FALL.y0, FALL.x1, FALL.y1);
blob(river, 49.8, 34.6, 3, 2, { rough: 0.12, seed: 3 });
river.rect(48, 34, 51, 39);
brush(
  river,
  curve([
    [49.9, 38],
    [51, 41.4],
    [53.4, 45],
    [55.4, 49.6],
    [54, 55],
    [55.8, 60.4],
    [55, 65],
    [55.6, 72],
  ]),
  4.6,
  { wander: 0.5, seed: 5 },
);
river.minus(cliff);
river.rect(FALL.x0, FALL.y0, FALL.x1, FALL.y1);
lake.minus(mask().rect(46, 0, W, 16));
tidy(lake);
tidy(river, 1);
const water = mask().or(lake).or(river);
// The stream on top runs under the wall's cells: a brown top draws no ground of its own.
const streams = mask()
  .rect(SPRING.x0, 0, SPRING.x1, SPRING.foot)
  .rect(FALL.x0, 27, FALL.x1, 32);
map.fill("ground", mask().or(water).or(streams), GROUND.water);
// Every river cell keeps its kind of fish: the zones only grow to hold the bends.
const zones = Object.fromEntries(
  map.objects("water").map((z) => [z.o.name, z.o]),
);
const zone = (o, x, y, w, h) =>
  Object.assign(o, { x: x * 16, y: y * 16, width: w * 16, height: h * 16 });
zone(zones["river-a"], 46, 17, 8, 21);
zone(zones["river-b"], 47, 38, 11, 8);
zone(zones["river-c"], 50, 46, 9, 24);
zone(zones["mountain-lake"], 18, 8, 28, 18);
const spring = structuredClone(zones["river-a"]);
spring.id = map.json.nextobjectid++;
spring.name = "river-spring";
// It reaches down to the outlet: a zone must have a place to cast from. The lake's comes first.
zone(spring, SPRING.x0, 0, 21, 22);
map.layer("markers").objects.push(spring);

// ---------------------------------------------------------------- the roads
const main = mask();
const trails = mask();
const way = (points, width, seed, wander = 0.35, on = main) =>
  brush(on, curve(points), width, { wander, seed });
// From the Forest to the bridge, and on to the east road.
way(
  [
    [-2, 37.5],
    [5, 37.8],
    [13, 35.9],
    [21, 38],
    [30, 35.4],
    [38, 38],
    [44, 36],
    [48, 36.5],
  ],
  3.3,
  1,
);
way(
  [
    [51, 36.5],
    [57, 37],
    [61.6, 35],
    [63.6, 30],
    [62.3, 25],
    [63.5, 20],
    [63.2, 15],
    [65, 12.4],
    [68.5, 12],
  ],
  3.1,
  2,
);
way(
  [
    [58, 37],
    [61.8, 39],
    [61.4, 43],
    [63.4, 46.8],
    [68, 47.8],
    [74, 47.5],
  ],
  3,
  3,
);
// Down the river's two banks to the village.
way(
  [
    [44, 36.4],
    [45.4, 42],
    [44, 48],
    [46, 54],
    [44, 60.4],
    [46.8, 66],
    [47.4, 72],
  ],
  3.2,
  4,
);
way(
  [
    [64, 47],
    [62, 51],
    [60.8, 55],
    [62, 60.5],
    [60.8, 65.4],
    [61.4, 72],
  ],
  2.7,
  5,
);
// Past the forge.
way(
  [
    [13, 36.6],
    [11.4, 41.5],
    [13.2, 46.4],
    [19, 48.2],
    [26.4, 48.9],
    [34, 46.8],
    [44.6, 48],
  ],
  2.9,
  6,
);
// Side trails are bare stone. Up through the gap to the lake, and to the shrine on the shelf.
const side = (points, width, seed) => way(points, width, seed, 0.35, trails);
side(
  [
    [21, 37],
    [19, 33],
    [20.2, 28.6],
    [17, 24.5],
    [15.4, 19.5],
    [16.8, 14],
    [15, 9.8],
    [10, 9.2],
  ],
  2.1,
  7,
);
side(
  [
    [20, 28],
    [25, 25.6],
    [31, 25.9],
    [38, 25.8],
    [43, 24],
    [46.2, 22.4],
  ],
  1.9,
  8,
);
// The hollow under the lower shelf, and round to the river road.
side(
  [
    [24.6, 49],
    [22.2, 53],
    [25, 57.4],
    [24, 62],
    [29, 65],
    [36, 64.6],
    [44, 61.4],
  ],
  2.1,
  9,
);
side(
  [
    [24, 61.6],
    [18, 60.8],
    [12, 62.4],
  ],
  1.9,
  10,
);
// The old drift under the pass, and the bench above the village.
side(
  [
    [63.4, 23.4],
    [67, 24.4],
    [71, 23.8],
  ],
  2,
  11,
);
side(
  [
    [61.6, 61.6],
    [66, 63.4],
    [71, 62.8],
  ],
  1.9,
  12,
);
// Bare stone where the mountain is worked, or where it falls.
blob(trails, 67, 48, 6, 4.6, { rough: 0.2, seed: 21 }); // the stonekeeper's yard
trails.rect(58, 10, 79, 14);
blob(trails, 63.4, 19.6, 5, 2.4, { rough: 0.4, seed: 22 });
blob(trails, 71, 23.4, 3.6, 2.4, { rough: 0.4, seed: 23 });
blob(trails, 71.5, 34.4, 5.4, 2.6, { rough: 0.5, seed: 24 });
blob(trails, 70, 40.4, 3.4, 1.6, { rough: 0.5, seed: 25 });
blob(trails, 57.6, 20.4, 3, 1.6, { rough: 0.4, seed: 26 });
// The shelf between the two grey walls.
trails.or(mask().rect(46, 4, 79, 6).minus(cliff));
trails.minus(mask().rect(73, 38, 79, 54));
main.minus(mask().rect(58, 0, 79, 13)); // the forecourt is stone
tidy(main, 1).minus(water).minus(fixed).minus(ravine).or(bridge);
tidy(trails, 1).minus(water).minus(fixed).minus(main);
main.minus(cliff);
trails.minus(cliff);
map.fill("ground", trails, GROUND.earth);
map.fill("ground", main, GROUND.path);
map.fill("ground", mask().rect(74, 39, 78, 52), GROUND.earth); // no bird or flower on the dark
map.fill("ground", mask().rect(48, 35, 51, 37), GROUND.water); // the river under the deck
const roads = mask().or(main).or(trails);
map.fill("paths", roads, 1);
map.fill("paths", planks, 1);
map.fill("paths", rockfall, 1);
const byRoad = roads.grow(1);

map.fill("objects", cliff, OBJECT.wall);
map.fill("collision", cliff, 1);
map.fill("collision", water, 1);
map.fill("collision", bridge, 0);
map.fill("collision", islet, 1);
map.fill("collision", ravine, 1);
map.fill("collision", mask().rect(73, 45, 78, 45).rect(73, 49, 78, 49), 1);
map.fill("collision", mask().rect(73, 46, 78, 48), 0); // shut by the ruin's own layer
map.fill("collision", mask().rect(79, 33, 79, 44).rect(79, 50, 79, 54), 1);

// ---------------------------------------------------------------- the woods: a rim, and copses
const wood = mask();
const rim = (d, along, seed, low, high) =>
  d < low + (high - low) * noise(along, d / 3, 6, seed);
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++)
    if (
      rim(x, y, 21, 1, 4) ||
      (y > 54 && rim(W - 1 - x, y, 22, 1, 4)) ||
      rim(H - 1 - y, x, 24, 1, 4)
    )
      wood.set(x, y);
for (const [i, [x, y, rx, ry]] of [
  [3, 21, 3, 3],
  [3, 8.6, 2, 1], // the shelf's far end
  [10, 25, 3, 1.4],
  [28, 40.5, 2.4, 1.6],
  [40, 41.6, 2.2, 2],
  [5, 44, 3, 3],
  [34, 53, 3, 2],
  [6, 51.4, 4, 1.4],
  [18, 66, 5, 2],
  [3, 63, 2.6, 4],
  [38, 55.6, 3, 1.4],
  [70, 53.6, 3, 1.4],
  [74, 65, 4, 2],
  [57.4, 42, 1.6, 2.4],
].entries())
  blob(wood, x, y, rx, ry, { rough: 0.5, seed: 40 + i });
const southOf = (m, rows) => {
  const out = mask();
  m.each((x, y) => out.rect(x, y + 1, x, y + rows));
  return out;
};
const hollow = blob(mask(), 11, 62, 5.6, 2.8, { rough: 0.2, seed: 71 });
const shelf = mask().rect(5, 7, 18, 10);
const bench = blob(mask(), 71, 63, 4.6, 2.2, { rough: 0.2, seed: 72 });
const places = mask()
  .or(hollow)
  .or(shelf)
  .or(bench)
  .rect(66, 21, 74, 26)
  .rect(59, 43, 73, 52);
wood
  .minus(places)
  .minus(southOf(hollow, 2))
  .minus(southOf(bench, 2))
  .minus(open.grow(1))
  .minus(byRoad)
  .minus(southOf(roads, 3))
  .minus(fixed.grow(1.5))
  .minus(southOf(fixed, 4))
  .minus(water.grow(1))
  .minus(mask().rect(72, 36, 79, 54))
  .minus(cliff);
tidy(wood, 2);
wood.minus(open).minus(cliff).minus(roads);
map.fill("objects", wood, OBJECT.tree);
map.fill("collision", wood, 1);

// ---------------------------------------------------------------- places
const placed = [];
const problems = [];
const put = (art, x, y, flip = false, opts = {}) => {
  if (!opts.anywhere)
    for (const [cx, cy] of footCells(art, x, y))
      if (
        main.has(cx, cy) ||
        open.has(cx, cy) ||
        wood.has(cx, cy) ||
        (water.has(cx, cy) && !/shore|sunk/.test(art))
      )
        problems.push(
          `${art} at ${x},${y} stands on kept ground at ${cx},${cy}`,
        );
  placed.push({ art, x, y });
  if (opts.layer) return map.add("scenery", x, y, { art }, opts.layer, art);
  return map.scenery(art, x, y, { flip });
};
/** A conditional tile layer of placeholder cells becomes a layer of markers. */
const asMarkers = (name, properties) => {
  const at = map.json.layers.findIndex((l) => l.name === name);
  const old = map.json.layers[at];
  const layer = {
    draworder: "topdown",
    id: old?.id ?? map.json.nextlayerid++,
    name,
    type: "objectgroup",
    opacity: 1,
    visible: true,
    x: 0,
    y: 0,
    properties: old?.properties ?? properties,
    objects: [],
  };
  if (old) map.json.layers[at] = layer;
  else map.json.layers.push(layer);
};
asMarkers("rockfall");
asMarkers("bridge-ruined");
asMarkers("bridge-mended", [
  { name: "when", type: "string", value: "quarry-open" },
]);
// Flat pieces draw in the map's order, the ravine before the bridge over it: the bridge's layers
// come after `markers`.
const layers = map.json.layers;
for (const name of ["bridge-ruined", "bridge-mended"]) {
  const [l] = layers.splice(
    layers.findIndex((q) => q.name === name),
    1,
  );
  layers.push(l);
}
put("rockfall", 63, 18, false, { layer: "rockfall", anywhere: true });
put("ravine-top", 76, 40);
for (let y = 42; y <= 52; y += 2) put("ravine-middle", 76, y);
put("ravine-bottom", 76, 53);
const ruin = { layer: "bridge-ruined", anywhere: true };
put("plankbridge-ruined", 75, 49, false, ruin);
const deck = { layer: "bridge-mended", anywhere: true };
put("plankbridge", 75, 49, false, deck);
put("plankbridge-front", 75, 49, false, deck);
for (const set of ["stonebridge", "stonebridge-front"])
  for (const [part, x] of [
    ["left", 47],
    ["middle-a", 49],
    ["middle-b", 50],
    ["right", 51],
  ])
    put(`${set}-${part}`, x, 38);
put("waterfall-tall", 33, SPRING.foot);
put("waterfall-tall", 49, 32);
for (const [art, x, y, flip] of [
  ["rapids", 47, 19],
  ["rapids", 54, 47],
  ["rapids", 55, 58],
  // The shrine on the shelf.
  ["cairn-shrine", 8, 8],
  ["bent-pine", 12, 7],
  ["alpine-flowers", 6, 9],
  ["alpine-flowers", 11, 8],
  ["heather-a", 14, 8],
  ["grey-boulder-medium", 5, 9],
  ["heather-b", 10, 10],
  // The lake: an islet, stones, and a bench over the valley.
  ["bent-pine", 38, 14],
  ["boulder-small", 39, 15],
  ["stone-bench", 33, 27],
  // Waymarks where the roads part.
  ["waymark-stone", 24, 34],
  ["waymark-stone", 55, 34],
  ["waymark-stone", 42, 50],
  // The mine's forecourt.
  ["rail-down", 68, 11],
  ["rail-bend-up", 68, 12],
  ["rail-across", 69, 12],
  ["rail-across", 70, 12],
  ["rail-across", 71, 12],
  ["rail-across", 72, 12],
  ["rail-across", 73, 12],
  ["rail-buffer", 74, 12],
  ["mine-cart", 73, 12],
  ["pit-lantern-lit", 62, 11, true],
  ["pit-lantern-lit", 72, 11],
  ["tool-rack", 60, 11],
  ["timber-props", 77, 12],
  ["spoil-heap", 76, 14],
  // The old drift.
  ["timber-props", 73, 22],
  ["spoil-heap", 69, 21],
  ["rail-across", 69, 24],
  ["rail-across", 70, 24],
  ["mine-cart", 72, 24],
  ["grey-boulder-cluster", 73, 26],
  ["dry-shrub", 68, 26],
  // The nook over the fall.
  ["stone-bench", 54, 24],
  ["alpine-flowers", 52, 23],
  ["heather-a", 56, 25],
  // The stonekeeper's yard.
  ["cut-blocks-large", 65, 45],
  ["cut-blocks-small", 66, 46],
  ["yard-bench", 70, 44],
  ["stone-sledge", 70, 50],
  ["carved-lintel", 66, 51],
  ["pit-lantern-lit", 72, 45],
  // The hollow with the standing stones.
  ["rock-stack", 9, 61],
  ["stone-bench", 13, 60],
  ["alpine-flowers", 7, 63],
  ["alpine-flowers", 12, 64],
  ["heather-a", 10, 63],
  ["heather-b", 6, 61],
  // The bench above the village.
  ["stone-bench", 72, 62],
  ["bent-pine", 68, 62],
  ["alpine-flowers", 74, 63],
  ["heather-a", 70, 64],
  // On the rock.
  ["rock-stack", 54, 10],
  ["grey-boulder-large", 50, 9],
  ["dry-shrub", 48, 6],
  ["grey-boulder-large", 44, 3],
  ["boulder-small", 43, 5],
  ["dry-shrub", 45, 5],
  ["grey-boulder-medium", 62, 1],
  ["bent-pine", 72, 5],
  ["dry-shrub", 63, 5],
  ["shore-stone-a", 35, 9],
  ["shore-stone-b", 31, 9],
  ["bent-pine", 23, 2, true],
  ["bent-pine", 42, 2],
  ["grey-boulder-medium", 36, 2],
  ["grey-boulder-large", 77, 20],
  ["dry-shrub", 76, 24],
  ["grey-boulder-medium", 78, 25],
  // Scree at the feet of the walls.
  ["grey-boulder-large", 57, 20],
  ["grey-boulder-cluster", 69, 33],
  ["grey-boulder-large", 73, 35],
  ["grey-boulder-medium", 76, 34],
  ["grey-boulder-medium", 71, 36],
  ["dry-shrub", 74, 37],
  ["grey-boulder-medium", 68, 40],
  ["boulder-large", 14, 21],
  ["boulder-medium", 11, 19],
  ["boulder-medium", 17, 34],
  ["boulder-small", 34, 34],
  ["boulder-medium", 26, 33],
  ["boulder-large", 21, 58],
  ["boulder-small", 32, 63],
  ["log-side", 38, 44],
  ["dead-trunk", 27, 52],
])
  put(art, x, y, flip);
// Stones and reeds along the lake.
const shore = [];
lake.each((x, y) => {
  const land = [
    [1, 0],
    [-1, 0],
    [0, 1],
    [0, -1],
  ].some(([dx, dy]) => !water.has(x + dx, y + dy));
  if (land && !cliff.has(x, y - 1) && !islet.grow(1).has(x, y))
    shore.push([x, y]);
});
for (const [x, y] of shore) {
  if (noise(x, y, 5, 83) < 0.55 || y > 22) continue;
  if (placed.some((p) => Math.hypot(p.x - x, p.y - y) < 1.5)) continue;
  put(["reeds-a", "reeds-c", "bulrushes"][Math.floor(random() * 3)], x, y);
}
for (const [art, x, y] of [
  ["shore-stone-a", 27, 11],
  ["shore-stone-b", 24, 13],
  ["shore-stone-b", 42, 11],
  ["shore-stone-a", 34, 23],
  ["shore-stone-b", 36, 22],
  ["shore-stone-b", 51, 43],
  ["shore-stone-a", 55, 63],
])
  put(art, x, y);

// ---------------------------------------------------------------- the pines
const near = (m, x, y, r) => {
  for (let dy = -r; dy <= r; dy++)
    for (let dx = -r; dx <= r; dx++) if (m.has(x + dx, y + dy)) return true;
  return false;
};
let shut = map.mask((x, y) => map.blocked(x, y));
/** Everything that blocks but the woods, which a pine may stand beside. */
const hard = mask().or(shut).minus(wood);
const walk0 = flood(map, START);
const upper = flood(map, [60, 30]);
const treeOk = (x, y) =>
  (walk0.has(x, y) || upper.has(x, y)) &&
  !open.has(x, y) &&
  !byRoad.has(x, y) &&
  !near(roads, x, y - 2, 1) &&
  !shut.has(x, y, 1) &&
  !near(hard, x, y, 1) &&
  !places.has(x, y) &&
  !places.has(x, y - 2) &&
  !placed.some((p) => {
    const [w, h] = SCENERY_PIECES[p.art].size;
    return (
      Math.abs(p.x - x) < w / 32 + 0.7 && y >= p.y - h / 16 && y <= p.y + 3
    );
  });
const CLUMPS = [
  [9, 21, 3.4],
  [31, 41, 4],
  [38, 41, 3],
  [8, 48, 4],
  [28, 53, 4],
  [38, 52, 3.4],
  [16, 63, 4],
  [38, 66, 3],
  [57, 24, 2.6],
  [70, 38, 3],
  [66, 65, 4],
  [6, 43, 3.4],
  [32, 41, 4],
  [28, 54, 4],
  [34, 53, 4],
  [52, 41, 3],
  [50, 57, 2.4],
  [20, 54, 3],
  [50, 64, 2.4],
  [71, 41, 2.4],
];
const trees = map.objects("tree");
const lined = (x, y, list) =>
  list.filter(
    (t) =>
      (t.x === x && Math.abs(t.y - y) < 6) ||
      (t.y === y && Math.abs(t.x - x) < 7),
  ).length;
const spots = [];
for (let tries = 0; spots.length < trees.length; tries++) {
  if (tries > 200000) throw new Error(`room for ${spots.length} pines`);
  const [cx, cy, spread] = CLUMPS[Math.floor(random() * CLUMPS.length)];
  const bell = () => (random() + random() + random()) / 1.5 - 1;
  const wide = spread * (1.2 + tries / 60000);
  const s = {
    x: Math.round(cx + bell() * wide),
    y: Math.round(cy + bell() * wide),
  };
  if (!treeOk(s.x, s.y)) continue;
  if (spots.some((t) => Math.hypot(t.x - s.x, t.y - s.y) < 2)) continue;
  if (lined(s.x, s.y, spots) > (tries > 40000 ? 1 : 0)) continue;
  spots.push(s);
}
const heart = (s) =>
  Math.min(...CLUMPS.map(([x, y]) => Math.hypot(x - s.x, y - s.y)));
const stage = (t) => t.o.properties.find((p) => p.name === "stage").value;
spots.sort((p, q) => heart(p) - heart(q));
trees.sort((p, q) => stage(q) - stage(p));
trees.forEach((t, i) => map.move(t.o, spots[i].x, spots[i].y));
// Trees for show: they step out of the woods' edge and stand about the slopes.
const showing = [];
const rimCells = [];
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++)
    if (treeOk(x, y)) rimCells.push({ x, y, r: random() });
rimCells.sort((p, q) => p.r - q.r);
for (const c of rimCells) {
  if (showing.length >= 24) break;
  if (!near(wood, c.x, c.y, 3) && showing.length > 12) continue;
  if (
    [...showing, ...spots].some((p) => Math.hypot(p.x - c.x, p.y - c.y) < 2.4)
  )
    continue;
  if (lined(c.x, c.y, [...showing, ...spots]) > 1) continue;
  showing.push(c);
  map.add("tree", c.x, c.y, {
    stage: random() < 0.85 ? 5 : 4,
    kind: random() < 0.86 ? "pine" : "oak",
    cosmetic: true,
  });
}

// ---------------------------------------------------------------- forage and litter
const treeAt = mask();
for (const t of map.objects("tree")) treeAt.set(t.x, t.y);
let walk = flood(map, START);
const behind = (x, y) => {
  for (let dy = 1; dy <= 3; dy++)
    for (let dx = -1; dx <= 1; dx++)
      if (treeAt.has(x + dx, y + dy) || wood.has(x + dx, y + dy)) return true;
  return placed.some((p) => {
    const [w, h] = SCENERY_PIECES[p.art].size;
    return (
      Math.abs(p.x - x) <= w / 32 + 0.5 && y <= p.y && y > p.y - h / 16 - 0.5
    );
  });
};
const shade = treeAt.grow(3).or(wood.grow(3)).or(cliff.grow(2));
const used = [];
const lie = (list, gap, bunch) => {
  const done = [];
  for (const m of list)
    for (let tries = 0; ; tries++) {
      if (tries > 40000)
        throw new Error(`no place for ${m.o.name} ${m.x},${m.y}`);
      const last = bunch && done.length && random() < bunch && done.at(-1);
      const from = last || m;
      const spread = last ? 2.5 : 6 + tries / 400;
      const x = Math.round(from.x + (random() * 2 - 1) * spread);
      const y = Math.round(from.y + (random() * 2 - 1) * spread);
      if (!walk.has(x, y) || treeAt.has(x, y) || byRoad.has(x, y)) continue;
      if (open.has(x, y) || places.has(x, y) || behind(x, y)) continue;
      if (!shade.has(x, y) && random() < 0.7) continue;
      if (
        used.some(
          (u) => Math.hypot(u.x - x, u.y - y) < (done.includes(u) ? gap : 1),
        )
      )
        continue;
      if (gap < 4 && lined(x, y, done) > 0) continue;
      const s = { x, y };
      used.push(s);
      done.push(s);
      map.move(m.o, x, y);
      break;
    }
};
lie(map.objects("forage"), 4, 0);
lie(map.objects("rock"), 1.9, 0.3);
lie(map.objects("twig"), 2.1, 0.25);
lie(map.objects("weed"), 1, 0.55);

// ---------------------------------------------------------------- undergrowth
const SHADY = [
  ["fern-large", 3],
  ["fern-medium", 6],
  ["fern-small", 6],
  ["heather-a", 6],
  ["heather-b", 5],
  ["bush-b", 2],
  ["bush-small-a", 3],
  ["bush-small-b", 3],
  ["grass-tuft", 5],
  ["alpine-flowers", 2],
  ["boulder-small", 2],
  ["boulder-medium", 1.4],
  ["mushroom-log", 0.5],
  ["old-stump", 0.6],
  ["dead-trunk", 0.5],
];
const LAWN = [
  ["heather-a", 6],
  ["heather-b", 6],
  ["grass-tuft", 7],
  ["alpine-flowers", 4],
  ["boulder-small", 2],
  ["bush-small-b", 1.4],
];
const ROCKY = [
  ["dry-shrub", 6],
  ["heather-b", 3],
  ["grass-tuft", 3],
  ["grey-boulder-medium", 3],
  ["grey-boulder-cluster", 1.4],
  ["heather-a", 2],
];
const pick = (list) => {
  let r = random() * list.reduce((n, [, w]) => n + w, 0);
  for (const [name, w] of list) if ((r -= w) < 0) return name;
  return list[0][0];
};
/** Where the mountain is grey and bare. */
const bare = (x, y) => (x > 52 && y < 34) || x > 65;
shut = map.mask((x, y) => map.blocked(x, y));
const goods = ["forage", "rock", "twig", "weed"].flatMap((c) => map.objects(c));
const close = treeAt.grow(2.3).or(wood.grow(2)).or(cliff.grow(1.5));
/** The flat top of a mass, clear of its rims and of the face. */
const top = (x, y) =>
  [-1, 0, 1].every((d) => cliff.has(x + d, y - 1) && cliff.has(x + d, y + 5));
const order = [];
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++) order.push({ x, y, r: random() });
order.sort((p, q) => p.r - q.r);
let grown = 0;
for (const { x, y } of order) {
  const high = top(x, y) && !streams.grow(2).has(x, y);
  if (!high && (!walk.has(x, y) || byRoad.has(x, y) || open.has(x, y)))
    continue;
  const shady = close.has(x, y);
  const thick = noise(x, y, 7, 91);
  const share = high
    ? 0.07
    : shady
      ? 0.08 + thick * 0.36
      : thick > 0.55
        ? 0.07
        : 0.02;
  if (random() > share) continue;
  const art = pick(bare(x, y) ? ROCKY : high ? LAWN : shady ? SHADY : LAWN);
  const { size } = SCENERY_PIECES[art];
  const [half, tall] = [size[0] / 32, size[1] / 16];
  if (
    placed.some((p) => {
      const w = SCENERY_PIECES[p.art].size[0] / 32;
      return Math.abs(p.x - x) < half + w - 0.2 && Math.abs(p.y - y) < 1.6;
    })
  )
    continue;
  if (
    goods.some(
      (g) =>
        Math.abs(g.x - x) <= half + 0.4 && g.y <= y && g.y > y - tall - 0.3,
    )
  )
    continue;
  if (
    treeAt.has(x, y) ||
    (half > 0.8 && (treeAt.has(x + 1, y) || treeAt.has(x - 1, y)))
  )
    continue;
  const foot = footCells(art, x, y);
  if (!high && foot.length > 0) {
    if (
      foot.some(
        ([a, b]) =>
          shut.has(a, b, 1) ||
          treeAt.has(a, b) ||
          open.has(a, b) ||
          byRoad.has(a, b) ||
          goods.some((g) => g.x === a && g.y === b),
      )
    )
      continue;
    // Walking round it must stay possible: every open cell about it hangs together.
    const [x0, x1] = [foot[0][0] - 1, foot.at(-1)[0] + 1];
    const [y0, y1] = [foot[0][1] - 1, foot.at(-1)[1] + 1];
    const ring = [];
    for (let i = x0; i <= x1; i++) ring.push([i, y0]);
    for (let i = y0 + 1; i <= y1; i++) ring.push([x1, i]);
    for (let i = x1 - 1; i >= x0; i--) ring.push([i, y1]);
    for (let i = y1 - 1; i > y0; i--) ring.push([x0, i]);
    const free = ring.map(([a, b]) => !shut.has(a, b, 1) && !treeAt.has(a, b));
    if (free.filter((f, i) => f && !free.at(i - 1)).length > 1) continue;
  }
  put(art, x, y, random() < 0.5);
  grown++;
  for (const [a, b] of foot) shut.set(a, b);
}

// ---------------------------------------------------------------- no pockets nobody can reach
const beyond = flood(map, [68, 12], {
  solid: map.mask(
    (x, y) => map.get("collision", x, y) !== 0 && !rockfall.has(x, y),
  ),
});
walk = flood(map, START);
const closed = [];
// Nobody climbs to the shelf between the grey walls.
map.fill("collision", mask().rect(46, 4, 79, 6), 1);
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++)
    if (
      !map.blocked(x, y) &&
      !walk.has(x, y) &&
      !beyond.has(x, y) &&
      !treeAt.has(x, y) &&
      !fixed.has(x, y) &&
      !open.has(x, y) &&
      !planks.has(x, y)
    ) {
      map.set("collision", x, y, 1);
      closed.push(`${x},${y}`);
    }

// ---------------------------------------------------------------- report
const count = (c) => map.objects(c).length;
console.log(
  `trees ${trees.length} to chop, ${showing.length} for show; scenery ${count("scenery")} (${grown} undergrowth); rocks ${count("rock")}, twigs ${count("twig")}, weeds ${count("weed")}, forage ${count("forage")}; lake ${lake.data.reduce((a, b) => a + b)} tiles`,
);
console.log("closed pockets:", closed.join(" ") || "none");
console.log(problems.join("\n") || "every place fits");
const miss = [];
open.each((x, y) => {
  if (!walk.has(x, y) && !beyond.has(x, y)) miss.push(`${x},${y}`);
});
console.log("kept ground now shut:", miss.join(" ") || "none");
if (process.argv.includes("--ascii")) console.log(ascii(map));
if (!process.argv.includes("--dry")) await map.save();
