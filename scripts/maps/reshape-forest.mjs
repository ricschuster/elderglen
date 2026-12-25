// The Forest reshaped (note 147, package M1): winding earth roads, a lake with a bay and a jetty,
// rock ledges, trees in clumps, deep uneven woods round the rim and the places a player remembers.
//
// A ONE TIME RECORD. The committed `src/content/maps/forest.json` is the source (ADR 0014): change
// the map there or in Tiled from now on. The script refuses to run on a map that has scenery.
// It ran on the map as of commit 8ebd9295c: node scripts/maps/reshape-forest.mjs [--dry]
import { readFileSync } from "node:fs";
import { SCENERY_PIECES } from "../../src/core/scenery.ts";
import {
  GROUND,
  OBJECT,
  Mask,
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
  scatterClumps,
  tidy,
} from "./reshape-lib.mjs";

const map = loadMap("forest");
if (map.objects("scenery").length > 0) {
  console.error("The Forest is reshaped already: edit forest.json itself.");
  process.exit(1);
}
const W = map.w;
const H = map.h;
const random = rng(147);
const content = (f) =>
  JSON.parse(
    readFileSync(new URL(`../../src/content/${f}.json`, import.meta.url)),
  );
const START = [73, 116];
const before = flood(map, START);

// ---------------------------------------------------------------- what stays as it is
/** Buildings, the farmstead's fences, yard and lane: x0, y0, x1, y1. */
const FIXED = [
  [84, 15, 109, 33], // the farmstead with its paddocks, yard and lane
  [19, 86, 25, 92], // the hermit's tower
];
const fixed = map.mask((x, y) =>
  FIXED.some(([a, b, c, d]) => x >= a && x <= c && y >= b && y <= d),
);
/** Ground that must stay open and clear: festival places, stage marks, villagers' stands. */
const open = new Mask(W, H);
const layouts = [];
(function find(o) {
  if (!o || typeof o !== "object") return;
  if (o.map === "forest" && o.spots) layouts.push(o);
  else Object.values(o).forEach(find);
})(content("festival-spots"));
const hunt = new Mask(W, H);
for (const l of layouts) {
  for (const [x, y] of [...l.starts, ...Object.values(l.spots)])
    open.rect(x - 1, y - 1, x + 1, y + 1);
  for (const set of [l.hunt?.odd, l.hunt?.even])
    for (const [x, y] of set ?? []) hunt.set(x, y);
}
open.or(hunt);
open.rect(73, 15, 78, 20).rect(69, 17, 72, 21); // the fair's stalls, seen from the south
const icy = layouts.find((l) => l.holes);
const step = (a, b) => (a === b ? 0 : a < b ? 1 : -1);
for (const { x, y } of map.objects("mark"))
  open.rect(x - 1, y - 1, x + 1, y + 1);
for (const { o, x, y } of map.objects("path"))
  for (let i = 1; i < o.polyline.length; i++) {
    const at = [0, 1].map(
      (k) => (k ? y : x) + (k ? o.polyline[i - 1].y : o.polyline[i - 1].x) / 16,
    );
    const to = [x + o.polyline[i].x / 16, y + o.polyline[i].y / 16];
    open.rect(at[0], at[1], at[0], at[1]);
    while (at[0] !== to[0] || at[1] !== to[1]) {
      const wide = Math.abs(to[0] - at[0]) >= Math.abs(to[1] - at[1]);
      at[wide ? 0 : 1] += step(at[wide ? 0 : 1], to[wide ? 0 : 1]);
      open.set(at[0], at[1]);
    }
  }
/** Where the villagers stand on this map (`villagers.json`), and the carved milestone. */
for (const [x, y] of [
  [55, 65],
  [22, 24],
  [30, 30],
  [80, 40],
  [60, 90],
  [40, 70],
  [90, 80],
  [72, 45],
])
  open.rect(x - 1, y - 1, x + 1, y + 1);
for (const { x, y } of map.objects("entry"))
  if (!layouts.some((l) => l.starts.some(([a, b]) => a === x && b === y)))
    open.rect(x - 1, y - 1, x + 1, y + 1);
open.rect(0, 15, 13, 16); // the log's way
open.rect(117, 60, 119, 66).rect(70, 116, 76, 119); // the two road mouths
open.rect(95, 71, 104, 78); // the onion bank

// ---------------------------------------------------------------- clear the old shapes
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++) {
    if (fixed.has(x, y)) continue;
    const o = map.get("objects", x, y);
    if (o) {
      map.set("objects", x, y, 0);
      map.set("collision", x, y, 0);
    }
    const g = map.get("ground", x, y);
    if (g === GROUND.path || g === GROUND.water) map.set("ground", x, y, 1);
    map.set("paths", x, y, 0);
    for (const l of ["collision-lake-frostday", "ground-frostday"])
      map.set(l, x, y, 0);
  }

// ---------------------------------------------------------------- the lake
/** The foot row of the cliff that falls into the lake's north shore, by column. */
const LAKE_CLIFF = [
  [34, 36, 14],
  [37, 38, 13],
  [39, 44, 11],
  [45, 47, 12],
  [48, 50, 13],
  [51, 54, 11],
  [55, 56, 12],
  [57, 58, 13],
];
const lake = outline(new Mask(W, H), [
  [36.5, 14],
  [46, 11.5],
  [56, 13],
  [59, 17.5],
  [63, 18],
  [65, 22],
  [64.8, 28],
  [62.5, 32],
  [60.3, 31],
  [59, 27.8],
  [57, 29],
  [56, 33],
  [51, 35],
  [44, 34.2],
  [39.5, 32.5],
  [38, 29],
  [35.5, 26.5],
  [34.4, 20],
]);
for (const [a, b, foot] of LAKE_CLIFF)
  for (let x = a; x <= b; x++)
    for (let y = 0; y <= foot + 4; y++)
      if (y <= foot) lake.set(x, y, 0);
      else if (x >= 36 && x <= 57) lake.set(x, y);
tidy(lake);
const zone = map.objects("water")[0].o;
lake.each((x, y) => {
  if (x < zone.x / 16 || y < 12 || x > 64 || y > 34) lake.set(x, y, 0);
});
/** The jetty, two tiles wide: water under it, but the player walks on it. */
const JETTY = { x: 61, y0: 18, y1: 22 };
const jetty = new Mask(W, H).rect(61, JETTY.y0, 62, JETTY.y1);
lake.or(jetty);
map.fill("ground", lake, GROUND.water);
map.fill("collision-lake-frostday", lake, 1);
map.fill("collision-lake-frostday", jetty, 0);
map.fill("ground-frostday", lake, GROUND.path);
map.fill("paths", jetty, 1); // nothing sprouts or lands on the planks
for (const [x, y] of icy.holes) map.set("ground-frostday", x, y, GROUND.water);

// ---------------------------------------------------------------- the roads
const main = new Mask(W, H);
const trails = new Mask(W, H);
const way = (points, width, seed, wander = 0.35, on = main) =>
  brush(on, curve(points), width, { wander, seed });
// From the farm to the fork.
way(
  [
    [73.5, 121],
    [73.5, 115],
    [71, 107],
    [69.5, 99],
    [72.5, 91],
    [76, 84.5],
    [75, 77],
    [72.5, 70.5],
  ],
  3.4,
  1,
);
// West from the fork to the west road, and on to the hermit's tower.
way(
  [
    [72.5, 70.5],
    [66, 73.4],
    [59, 70.2],
    [52, 73.2],
    [45, 70.4],
    [39, 73],
    [33, 69.5],
  ],
  3.3,
  2,
);
way(
  [
    [33, 69.5],
    [35, 77],
    [33, 84],
    [35, 90],
    [31, 95],
    [26, 95.5],
    [22.5, 94],
  ],
  3,
  3,
);
// North up the west road to the lake, along its south shore, and back by the east road.
way(
  [
    [33, 69.5],
    [29.8, 62],
    [32.5, 54],
    [34.5, 47],
    [31.5, 41],
    [35, 37],
    [42, 39],
    [49, 36.4],
    [56, 38.8],
    [63, 36.4],
    [67.5, 36.5],
  ],
  3.2,
  4,
);
way(
  [
    [67.5, 36.5],
    [70, 43],
    [66.8, 50],
    [65.6, 57],
    [69, 64],
    [72.5, 70.5],
  ],
  3.3,
  5,
);
// Up the lake's east side to the jetty.
way(
  [
    [67.5, 36.5],
    [69.6, 30],
    [66.7, 24],
    [68, 18.5],
    [65.4, 15.2],
    [62, 17.4],
  ],
  2.8,
  6,
);
// To the farmstead.
way(
  [
    [67.5, 36.5],
    [74, 39],
    [81, 36],
    [87, 38],
    [92.5, 34.5],
    [92.5, 32],
  ],
  3.2,
  8,
);
// To the Mountain.
way(
  [
    [72.5, 70.5],
    [79, 67],
    [86, 69.8],
    [94, 66.8],
    [101, 69],
    [107, 66.5],
    [112, 62.8],
    [121, 63.2],
  ],
  3.4,
  9,
);
// The side trails are bare earth: their edges wander, and the snow covers them in winter.
// To the Wanderer's camp.
way(
  [
    [75.6, 83],
    [79, 86.4],
    [84, 85.6],
    [88, 85.4],
  ],
  2.5,
  10,
  0.4,
  trails,
);
// Through the giant oak's glade, from the one road to the other.
way(
  [
    [66.5, 53],
    [61, 54.6],
    [56, 52],
    [50.5, 51.5],
    [45, 53.4],
    [39, 51],
    [33, 52.5],
  ],
  2.2,
  11,
  0.4,
  trails,
);
// To the log.
way(
  [
    [32, 41],
    [26, 40.6],
    [21, 35],
    [16, 30],
    [14.5, 24],
    [11.5, 18],
    [10.5, 16],
  ],
  2.2,
  12,
  0.4,
  trails,
);
tidy(main, 1).minus(lake).minus(fixed);
tidy(trails, 1).minus(lake).minus(fixed);
map.fill("ground", trails, GROUND.earth);
map.fill("ground", main, GROUND.path);
const roads = trails.or(main);
map.fill("paths", roads, 1);
const lane = map.mask(
  (x, y) => fixed.has(x, y) && map.get("ground", x, y) === GROUND.path,
);
roads.or(lane);
const byRoad = roads.grow(1);

// ---------------------------------------------------------------- cliffs
const cliff = new Mask(W, H);
/** `level` keeps the back edge on one line, a row up or down; else it follows the foot. */
const ledge = (columns, deep, level = false) => {
  const back = Math.min(...columns.map((c) => c[2])) - deep + 1;
  for (const [a, b, foot] of columns)
    for (let x = a; x <= b; x++)
      cliff.rect(
        x,
        level ? back - (noise(x, 0, 6, 33) > 0.5 ? 1 : 0) : foot - deep + 1,
        x,
        foot,
      );
};
ledge(LAKE_CLIFF, 6, true);
ledge([[0, 9, 14]], 5);
// North of the log: the woods stand on a shelf of rock. A spur of trees parts it from the lake's.
ledge(
  [
    [10, 10, 13],
    [11, 13, 12],
    [14, 17, 10],
    [18, 19, 11],
    [20, 24, 13],
    [25, 27, 12],
  ],
  6,
  true,
);
// Between the west road and the oak grove: a low shelf south of the trunk road.
ledge(
  [
    [47, 48, 81],
    [49, 51, 82],
    [52, 55, 83],
    [56, 58, 82],
    [59, 61, 81],
  ],
  5,
);
// East of the farmstead road: the corner under the Mountain.
ledge(
  [
    [102, 104, 39],
    [105, 107, 40],
    [108, 111, 41],
    [112, 114, 40],
    [115, 116, 41],
    [117, 119, 42],
  ],
  6,
  true,
);
cliff.minus(byRoad);
map.fill("objects", cliff, OBJECT.wall);
map.fill("collision", cliff, 1);

// ---------------------------------------------------------------- the woods
const wood = new Mask(W, H);
const rim = (d, along, seed, low, high) =>
  d < low + (high - low) * noise(along, d / 3, 7, seed);
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++)
    if (
      rim(x, y, 21, 3, 9) ||
      rim(W - 1 - x, y, 22, 3, 9) ||
      rim(y, x, 23, 5, x > 84 && x < 104 ? 13 : 10) ||
      rim(H - 1 - y, x, 24, 4, 11)
    )
      wood.set(x, y);
// Behind and beside the north ledges.
wood.rect(0, 0, 58, 6).rect(0, 7, 10, 10);
const woods = (list) =>
  list.forEach(([x, y, rx, ry], i) =>
    blob(wood, x, y, rx, ry, { rough: 0.5, seed: 40 + i }),
  );
woods([
  [30.5, 9, 4.5, 7], // the spur between the two north cliffs
  [33, 19, 3, 5], // the lake's west shore
  [113, 34, 6, 4], // on the corner ledge
  [115, 24, 4, 7],
  [12, 111, 14, 9], // the deep south west, round the hidden glade
  [27, 113, 6, 6],
  [9, 82, 6, 4],
  [40, 110, 5, 5],
  [53, 112, 6, 5],
  [62, 113, 4, 4],
  [84, 112, 5, 5],
  [114, 97, 3, 7],
  [113, 53, 3, 5],
  [40, 61, 3, 4], // stands inside the loop of roads
  [44, 43, 4, 2.6],
  [60, 45, 3.4, 3],
  [79, 54, 5, 4],
  [66, 80, 3.4, 4.5],
  [91, 63, 4.6, 2],
  [84, 75, 5, 2.4],
  [82, 100, 4, 5],
  [40, 97, 2, 3],
  [10, 34, 4, 3],
  [22, 44, 0, 0],
]);
/** The hidden glade in the south west and the narrow way to it. */
const glade = blob(new Mask(W, H), 13, 108.5, 6.6, 4.6, {
  rough: 0.3,
  seed: 71,
});
brush(
  glade,
  curve([
    [24, 97],
    [26, 102],
    [22, 105],
    [17, 108],
  ]),
  2.4,
  { wander: 0.2 },
);
/** The rows south of a place, where a tree's crown would stand over it. */
const southOf = (m, rows) => {
  const out = new Mask(W, H);
  m.each((x, y) => out.rect(x, y + 1, x, y + rows));
  return out;
};
const clearings = blob(new Mask(W, H), 15, 97, 6, 5, { rough: 0.2, seed: 72 });
clearings.rect(0, 11, 12, 21); // round the massive log, so that nothing hides it
wood
  .minus(glade)
  .minus(open.grow(1))
  .minus(byRoad.grow(1))
  .minus(southOf(roads, 3))
  .minus(southOf(glade, 2))
  .minus(clearings)
  .minus(fixed.grow(1.5))
  .minus(cliff)
  .minus(lake.grow(1));
wood.minus(new Mask(W, H).rect(68, 11, 84, 34)); // the Seedswap clearing
tidy(wood, 2);
wood.minus(open).minus(cliff);
map.fill("objects", wood, OBJECT.tree);
map.fill("collision", wood, 1);
// The log's way runs between a rock shelf and a bank of brambles, both low enough to see over.
map.fill("collision", new Mask(W, H).rect(0, 17, 9, 19).rect(0, 14, 9, 14), 1);

// ---------------------------------------------------------------- places
const placed = [];
const problems = [];
const cells = (art, x, y) => footCells(art, x, y);
const put = (art, x, y, flip = false) => {
  for (const [cx, cy] of cells(art, x, y))
    if (
      roads.has(cx, cy) ||
      open.has(cx, cy) ||
      cliff.has(cx, cy) ||
      wood.has(cx, cy)
    )
      problems.push(`${art} at ${x},${y} stands on kept ground at ${cx},${cy}`);
  placed.push({ art, x, y });
  return map.scenery(art, x, y, { flip });
};
// The giant oak in its glade.
put("giant-oak", 51, 47);
put("camp-bench", 57, 49);
for (const [art, x, y, flip] of [
  ["bluebells", 48, 48],
  ["bluebells", 55, 47],
  ["bluebells", 47, 50],
  ["fern-large", 47, 46],
  ["foxglove", 56, 45],
  ["fern-medium", 49, 48],
  ["fern-small", 54, 48],
  ["old-stump", 44, 49],
  ["mushroom-log", 47, 56, true],
  ["bluebells", 53, 55],
  ["grass-tuft", 58, 51],
  // The bank south of the log's way.
  ["thicket", 1, 18],
  ["bramble", 3, 17],
  ["bush-a", 5, 18],
  ["bush-small-b", 9, 17],
  ["fern-large", 3, 19],
  ["bush-small-a", 0, 17],
  ["fern-large", 7, 19],
  ["fern-medium", 9, 19],
  ["bush-b", 1, 20],
  ["dock-leaves", 6, 19],
  // The Wanderer's camp.
  ["camp-tent", 86, 80],
  ["camp-fire", 85, 83],
  ["camp-kettle", 85, 83],
  ["camp-bench", 82, 83],
  ["camp-pack", 88, 81],
  ["log-side", 80, 80],
  ["bush-a", 83, 78],
  ["bush-small-a", 89, 78],
  ["fern-medium", 84, 79],
  ["grass-tuft", 88, 83],
  ["boulder-medium", 91, 83],
  ["fern-large", 78, 81],
  // The hermit's tower, its garden and the ring.
  ["toadstools-back", 14, 95],
  ["toadstools-front", 14, 95],
  ["foxglove", 18, 91],
  ["foxglove", 27, 90],
  ["dock-leaves", 28, 92],
  ["bush-c", 27, 88],
  ["bramble", 16, 89],
  ["dead-trunk", 11, 92],
  ["fern-large", 17, 93],
  ["mushroom-log", 18, 97],
  ["boulder-small", 27, 98],
  ["fern-medium", 11, 97],
  ["foxglove", 10, 95],
  // The ring at the fairy ring stage, and flowers where the hermit gathers.
  ["toadstools-back", 30, 30],
  ["toadstools-front", 30, 30],
  ["foxglove", 19, 20],
  ["bluebells", 25, 21],
  ["foxglove", 26, 27],
  ["dock-leaves", 18, 28],
  ["bramble", 20, 18],
  // The hidden glade.
  ["old-stump", 13, 108],
  ["bluebells", 11, 108],
  ["bluebells", 15, 110],
  ["bluebells", 10, 110],
  ["bluebells", 13, 111],
  ["bluebells", 16, 107],
  ["foxglove", 17, 109],
  ["fern-large", 9, 108],
  ["mushroom-log", 11, 106],
  // The fallen giant below the low shelf.
  ["roots", 39, 80],
  ["log-side", 42, 80],
  ["mushroom-log", 41, 83],
  ["fern-large", 45, 82],
  ["fern-medium", 37, 82],
  ["bluebells", 43, 82],
  // The boulder field under the onion bank.
  ["boulder-large", 107, 82],
  ["boulder-medium", 104, 85],
  ["boulder-small", 110, 85],
  ["boulder-medium", 111, 81],
  ["boulder-large", 101, 82],
  ["boulder-small", 105, 80],
  ["boulder-large", 111, 88],
  ["boulder-small", 107, 88],
  ["boulder-medium", 100, 87],
  ["fern-medium", 109, 82],
  ["fern-small", 103, 82],
  ["grass-tuft", 106, 85],
  ["bramble", 113, 84],
  // Signposts at the forks.
  ["signpost", 76, 65],
  ["signpost", 65, 39, true],
  ["signpost", 36, 67, true],
  // Fallen stone and wood by the ledges.
  ["boulder-medium", 26, 13],
  ["boulder-small", 17, 14],
  ["bush-small-a", 12, 14],
  ["log-away", 100, 46],
  ["boulder-medium", 109, 43],
  ["roots", 28, 48],
  ["dead-trunk", 64, 61],
  ["old-stump", 81, 77],
])
  put(art, x, y, flip);
// The massive log lies across the way to the Secret Woods until it is chopped: two by two tiles,
// in place of its placeholder tiles, on the same conditional layer.
const logLayer = map.layer("log");
map.json.layers[map.json.layers.indexOf(logLayer)] = {
  draworder: "topdown",
  id: logLayer.id,
  name: "log",
  type: "objectgroup",
  opacity: 1,
  visible: true,
  x: 0,
  y: 0,
  properties: logLayer.properties,
  objects: [],
};
map.scenery("log-away", 7, 17, { layer: "log" });
for (const y of [15, 16]) {
  map.set("collision", 7, y, 0); // the log itself blocks, by its own rule
  map.set("collision", 8, y, 0);
  map.add(
    "log",
    8,
    y,
    { flag: "secret-log-cleared" },
    "markers",
    `secret-log-${y === 15 ? "c" : "d"}`,
  );
}
// The jetty and the water's edge.
for (let y = JETTY.y0; y <= JETTY.y1; y++)
  map.add(
    "scenery",
    JETTY.x,
    y,
    {
      art:
        y === JETTY.y0
          ? "jetty-shore"
          : y === JETTY.y1
            ? "jetty-end"
            : "jetty-middle",
    },
    "markers",
    "jetty",
  );
/** Reeds and stones hug the shore, in the water, clear of the ice holes and the jetty. */
const ice = new Mask(W, H);
for (const [x, y] of icy.holes) ice.rect(x - 1, y - 1, x + 1, y + 1);
ice.or(open).or(jetty.grow(2));
const shore = [];
lake.each((x, y) => {
  const land = [
    [1, 0],
    [-1, 0],
    [0, 1],
    [0, -1],
  ].some(([dx, dy]) => !lake.has(x + dx, y + dy));
  if (land && !ice.has(x, y) && !cliff.has(x, y - 1)) shore.push([x, y]);
});
const reedy = ["reeds-a", "reeds-b", "reeds-c", "bulrushes"];
for (const [x, y] of shore) {
  const patch = noise(x, y, 5, 81);
  if (patch < 0.5 || placed.some((p) => Math.hypot(p.x - x, p.y - y) < 1.4))
    continue;
  if (random() < 0.8)
    put(reedy[Math.floor(random() * 4)], x, y, random() < 0.5);
}
for (const [art, x, y] of [
  ["shore-stone-a", 57, 26],
  ["shore-stone-b", 61, 28],
  ["shore-stone-a", 39, 16],
  ["shore-stone-b", 37, 20],
  ["shore-stone-b", 43, 15],
  ["shore-stone-a", 54, 15],
  ["sunk-log", 47, 17],
  ["stepping-stone-a", 58, 24],
])
  if (!cells(art, x, y).some(([a, b]) => ice.has(a, b))) put(art, x, y);

// ---------------------------------------------------------------- trees
const solid = () => map.mask((x, y) => map.blocked(x, y));
let shut = solid();
const near = (m, x, y, r) => {
  for (let dy = -r; dy <= r; dy++)
    for (let dx = -r; dx <= r; dx++) if (m.has(x + dx, y + dy)) return true;
  return false;
};
const treeOk = (x, y) =>
  !shut.has(x, y, 1) &&
  !open.has(x, y) &&
  !byRoad.has(x, y) &&
  !near(roads, x, y - 2, 1) &&
  !fixed.has(x, y) &&
  !near(shut, x, y, 1) &&
  !placed.some((p) => {
    const [w, h] = SCENERY_PIECES[p.art].size;
    return (
      Math.abs(p.x - x) < w / 32 + 0.7 && y >= p.y - h / 16 && y <= p.y + 3
    );
  });
const GROVES = [
  {
    box: [8, 40, 30, 54],
    clumps: [
      [12, 43, 5],
      [20, 47, 4.5],
      [26, 51, 4],
      [12, 51, 4.5],
    ],
  },
  {
    box: [6, 58, 28, 76],
    clumps: [
      [12, 62, 5],
      [21, 60, 4],
      [15, 71, 5.5],
      [24, 70, 4.5],
    ],
  },
  {
    box: [38, 84, 62, 104],
    clumps: [
      [44, 88, 4.5],
      [53, 93, 5],
      [46, 100, 5],
      [58, 101, 4],
    ],
  },
  {
    box: [70, 12, 82, 30],
    clumps: [
      [73, 19, 4],
      [79, 23, 4],
      [75, 28, 3.5],
    ],
  },
  {
    box: [88, 44, 112, 58],
    clumps: [
      [93, 48, 5],
      [104, 51, 5.5],
      [97, 55, 4],
      [108, 46, 4],
    ],
  },
  {
    box: [88, 92, 112, 112],
    clumps: [
      [93, 96, 5],
      [103, 95, 5],
      [98, 105, 5.5],
      [107, 107, 4.5],
    ],
  },
];
const trees = map.objects("tree");
const taken = [];
for (const { box, clumps } of GROVES) {
  const [a, b, c, d] = box;
  const mine = trees.filter(
    (t) => t.x >= a && t.x <= c && t.y >= b && t.y <= d,
  );
  const spots = scatterClumps(mine.length, clumps, {
    gap: 2,
    random,
    taken,
    ok: (x, y) =>
      x >= a && x <= c && y >= b && y <= d && treeOk(x, y) && !hunt.has(x, y),
  });
  taken.push(...spots);
  // The old ones stand in the middle of a clump, the young at its edge.
  const heart = (s) =>
    Math.min(...clumps.map(([x, y]) => Math.hypot(x - s.x, y - s.y)));
  const stage = (t) => t.o.properties.find((p) => p.name === "stage").value;
  spots.sort((p, q) => heart(p) - heart(q));
  mine.sort((p, q) => stage(q) - stage(p));
  mine.forEach((t, i) => map.move(t.o, spots[i].x, spots[i].y));
}
/** Trees for show: they step out of the woods' edge and stand about the lawns. */
const show = (spots) => {
  for (const s of spots) {
    const r = random();
    map.add("tree", s.x, s.y, {
      stage: random() < 0.86 ? 5 : 4,
      kind: r < 0.55 ? "oak" : r < 0.88 ? "maple" : "pine",
      cosmetic: true,
    });
    taken.push(s);
  }
};
const inGrove = (x, y) =>
  GROVES.some(({ box: [a, b, c, d] }) => x >= a && x <= c && y >= b && y <= d);
const oakGlade = blob(new Mask(W, H), 52, 50, 8, 6, { rough: 0.2, seed: 5 });
const showOk = (x, y) =>
  treeOk(x, y) &&
  !inGrove(x, y) &&
  !oakGlade.has(x, y) &&
  !glade.has(x, y) &&
  !(x >= 10 && x <= 19 && y >= 94 && y <= 100) && // the ring by the tower
  !(x >= 68 && x <= 84 && y >= 11 && y <= 34);
const rimCells = [];
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++)
    if (showOk(x, y) && near(wood, x, y, 3))
      rimCells.push({ x, y, r: random() });
rimCells.sort((p, q) => p.r - q.r);
const edge = [];
for (const c of rimCells)
  if (
    edge.length < 95 &&
    ![...edge, ...taken].some((p) => Math.hypot(p.x - c.x, p.y - c.y) < 2.6)
  )
    edge.push(c);
show(edge);
for (const [n, x, y, r] of [
  [4, 17, 38, 3],
  [4, 24, 30, 3],
  [4, 8, 24, 3],
  [5, 42, 56, 3],
  [3, 60, 58, 2],
  [5, 76, 46, 4],
  [5, 88, 41, 4],
  [4, 98, 41, 3],
  [5, 74, 57, 3],
  [5, 88, 57, 3],
  [5, 62, 65, 3],
  [5, 42, 76, 3],
  [5, 64, 88, 3],
  [5, 66, 104, 4],
  [6, 86, 91, 4],
  [4, 95, 86, 3],
  [5, 50, 107, 4],
  [4, 34, 102, 3],
  [4, 26, 80, 4],
  [3, 80, 76, 3],
  [3, 62, 12, 2],
  [4, 34, 27, 2],
  [4, 106, 73, 3],
  [4, 114, 72, 3],
  [3, 80, 64, 2],
])
  show(scatterClumps(n, [[x, y, r]], { gap: 2, random, taken, ok: showOk }));

// ---------------------------------------------------------------- forage and litter
const treeAt = new Mask(W, H);
for (const t of map.objects("tree")) treeAt.set(t.x, t.y);
const reach = () => flood(map, START);
let walk = reach();
/** Hidden behind the crowns of the trees or woods that stand south of it. */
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
const shade = treeAt
  .grow(3)
  .or(wood.grow(3))
  .or(cliff.grow(2))
  .or(lake.grow(2));
/** Nothing lies about in the places themselves. */
const tidyPlaces = blob(new Mask(W, H), 52, 50, 8, 4.5, { rough: 0.1 });
blob(tidyPlaces, 14.5, 95, 4, 3, { rough: 0 });
blob(tidyPlaces, 30.5, 30, 4, 3, { rough: 0 });
blob(tidyPlaces, 13, 109, 5, 3, { rough: 0 });
tidyPlaces.rect(78, 78, 91, 85);
const used = [];
const lie = (list, gap, bunch) => {
  const done = [];
  for (const m of list) {
    const quiet = m.layer.startsWith("quiet");
    for (let tries = 0; ; tries++) {
      if (tries > 20000)
        throw new Error(`no place for ${m.o.name} ${m.x},${m.y}`);
      const far = 6 + tries / 400;
      const from =
        bunch && done.length && !quiet && random() < bunch
          ? done[done.length - 1]
          : m;
      const spread = from === m ? far : 2.5;
      const x = Math.round(from.x + (random() * 2 - 1) * spread);
      const y = Math.round(from.y + (random() * 2 - 1) * spread);
      if (quiet !== (x >= 69 && x <= 83 && y >= 12 && y <= 33)) continue;
      if (
        !walk.has(x, y) ||
        byRoad.has(x, y) ||
        jetty.has(x, y) ||
        fixed.has(x, y)
      )
        continue;
      if (!quiet && open.has(x, y)) continue;
      if (hunt.has(x, y) || tidyPlaces.has(x, y) || behind(x, y)) continue;
      if (!shade.has(x, y) && random() < 0.85) continue;
      if (map.get("ground", x, y) === GROUND.earth) continue;
      if (
        used.some(
          (u) => Math.hypot(u.x - x, u.y - y) < (done.includes(u) ? gap : 1),
        )
      )
        continue;
      // No rows and columns: they read as laid out with a ruler.
      const lined = done.filter(
        (u) => (u.x === x || u.y === y) && Math.hypot(u.x - x, u.y - y) < 7,
      );
      if (gap < 4 && lined.length > 0) continue;
      const s = { x, y };
      used.push(s);
      done.push(s);
      map.move(m.o, x, y);
      break;
    }
  }
};
const bank = (f) => f.x >= 96 && f.x <= 103 && f.y >= 72 && f.y <= 77;
lie(
  map.objects("forage").filter((f) => !bank(f)),
  4,
  0,
);
lie(map.objects("rock"), 1.9, 0.25);
lie(map.objects("twig"), 2.1, 0.25);
lie(map.objects("weed"), 1, 0.55);

// ---------------------------------------------------------------- undergrowth
/** How often each piece grows, by where: near woods and trees, or out on the lawn. */
const SHADY = [
  ["fern-large", 5],
  ["fern-medium", 8],
  ["fern-small", 6],
  ["bush-a", 3],
  ["bush-b", 3],
  ["bush-c", 1.4],
  ["bush-small-a", 4],
  ["bush-small-b", 4],
  ["bramble", 2.4],
  ["thicket", 2],
  ["foxglove", 2.6],
  ["dock-leaves", 2],
  ["mushroom-log", 0.35],
  ["old-stump", 0.4],
  ["boulder-small", 1],
  ["boulder-medium", 0.5],
  ["dead-trunk", 0.5],
  ["bluebells", 1.6],
];
const LAWN = [
  ["grass-tuft", 8],
  ["fern-small", 3],
  ["bush-small-b", 2],
  ["bush-a", 1.4],
  ["bush-b", 1.4],
  ["boulder-small", 1.4],
  ["dock-leaves", 2],
  ["foxglove", 1.4],
  ["bluebells", 1],
];
const pick = (list) => {
  let r = random() * list.reduce((n, [, w]) => n + w, 0);
  for (const [name, w] of list) if ((r -= w) < 0) return name;
  return list[0][0];
};
shut = solid();
const goods = [
  ...map.objects("forage"),
  ...map.objects("rock"),
  ...map.objects("twig"),
  ...map.objects("weed"),
];
const close = treeAt.grow(2.3).or(wood.grow(2)).or(cliff.grow(1.5));
const order = [];
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++) order.push({ x, y, r: random() });
order.sort((p, q) => p.r - q.r);
const growth = [];
for (const { x, y } of order) {
  if (
    !walk.has(x, y) ||
    byRoad.has(x, y) ||
    jetty.has(x, y) ||
    fixed.grow(0).has(x, y)
  )
    continue;
  if (x >= 95 && x <= 104 && y >= 71 && y <= 78) continue;
  const shady = close.has(x, y);
  // Whole patches stay calm.
  const thick = noise(x, y, 8, 91);
  if (random() > (shady ? 0.1 + thick * 0.42 : thick > 0.55 ? 0.05 : 0.012))
    continue;
  const art = pick(shady ? SHADY : LAWN);
  const { size } = SCENERY_PIECES[art];
  const half = size[0] / 32;
  const tall = size[1] / 16;
  if (
    placed.some((p) => {
      const w = SCENERY_PIECES[p.art].size[0] / 32;
      return Math.abs(p.x - x) < half + w - 0.2 && Math.abs(p.y - y) < 1.6;
    })
  )
    continue;
  // Never over something to pick up, and never on top of a trunk.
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
  const foot = cells(art, x, y);
  if (foot.length > 0) {
    if (
      foot.some(
        ([a, b]) =>
          shut.has(a, b, 1) ||
          treeAt.has(a, b) ||
          open.has(a, b) ||
          byRoad.has(a, b) ||
          hunt.has(a, b) ||
          (a >= 68 && a <= 84 && b >= 11 && b <= 34) ||
          goods.some((g) => g.x === a && g.y === b),
      )
    )
      continue;
    // Walking round it must stay possible: every open cell about it hangs together.
    const [xs, ys] = [foot.map((f) => f[0]), foot.map((f) => f[1])];
    const box = [
      Math.min(...xs) - 1,
      Math.min(...ys) - 1,
      Math.max(...xs) + 1,
      Math.max(...ys) + 1,
    ];
    const ring = [];
    for (let i = box[0]; i <= box[2]; i++) ring.push([i, box[1]]);
    for (let i = box[1] + 1; i <= box[3]; i++) ring.push([box[2], i]);
    for (let i = box[2] - 1; i >= box[0]; i--) ring.push([i, box[3]]);
    for (let i = box[3] - 1; i > box[1]; i--) ring.push([box[0], i]);
    const free = ring.map(([a, b]) => !shut.has(a, b, 1) && !treeAt.has(a, b));
    if (free.filter((f, i) => f && !free.at(i - 1)).length > 1) continue;
  } else if (open.has(x, y) && random() < 0.6) continue;
  growth.push(put(art, x, y, random() < 0.5));
  for (const [a, b] of foot) shut.set(a, b);
}

// ---------------------------------------------------------------- no pockets nobody can reach
walk = reach();
let shutIn = 0;
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++)
    if (
      !map.blocked(x, y) &&
      !walk.has(x, y) &&
      !treeAt.has(x, y) &&
      !fixed.has(x, y)
    ) {
      map.set("objects", x, y, near(wood, x, y, 1) ? OBJECT.tree : 0);
      map.set("collision", x, y, 1);
      shutIn++;
    }

// ---------------------------------------------------------------- report
let lost = 0;
before.each((x, y) => (lost += walk.has(x, y) ? 0 : 1));
const count = (c) => map.objects(c).length;
console.log(
  `trees ${trees.length} to chop, ${count("tree") - trees.length} for show; scenery ${count("scenery")} (${growth.length} undergrowth); rocks ${count("rock")}, twigs ${count("twig")}, weeds ${count("weed")}, forage ${count("forage")}; lake ${lake.data.reduce((a, b) => a + b)} tiles; closed ${shutIn} pocket tiles; ${lost} once open tiles are now woods, rock, water or a thing`,
);
const miss = [];
open.each((x, y) => {
  if (!lake.has(x, y) && !walk.has(x, y) && before.has(x, y))
    miss.push(`${x},${y}`);
});
console.log(problems.join("\n") || "every place fits");
console.log("kept ground now shut:", miss.join(" ") || "none");
if (process.argv.includes("--ascii")) console.log(ascii(map));
if (!process.argv.includes("--dry")) await map.save();
