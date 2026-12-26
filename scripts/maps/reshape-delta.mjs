// The River delta and the Beach reshaped (note 147, package M4): two waters in the marsh with a
// creek between them, a river that winds to a wide mouth, a beach of coves and dunes, a clifftop
// heath above it, and Lamplight Evening in its own pictures.
//
// A ONE TIME RECORD. The committed `src/content/maps/delta.json` is the source (ADR 0014): change
// the map there or in Tiled from now on. The script refuses to run on a map that has scenery.
//   node scripts/maps/reshape-delta.mjs [--dry] [--ascii]
import { readFileSync } from "node:fs";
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

const map = loadMap("delta");
if (map.objects("scenery").length > 0) {
  console.error("The delta is reshaped already: edit delta.json itself.");
  process.exit(1);
}
const [W, H] = [map.w, map.h];
const random = rng(1475);
const START = [13, 3];
const mask = () => new Mask(W, H);
const FEST = "lamplight-evening";
const party = JSON.parse(
  readFileSync(
    new URL("../../src/content/festival-spots.json", import.meta.url),
  ),
).festivals[FEST];
const key = (x, y) => `${x},${y}`;

// ---------------------------------------------------------------- what stays as it is
const houses = mask().rect(40, 34, 48, 40).rect(77, 23, 83, 27);
const doors = mask().rect(44, 40, 44, 40).rect(80, 27, 80, 27);
/** Ground that stays open and clear: heart event stage, entries, exits, crossings, shore row. */
const open = mask();
for (const { x, y } of map.objects("mark")) open.set(x, y);
for (const { o, x, y } of map.objects("path"))
  o.polyline.forEach((p, i) => {
    const q = o.polyline[Math.max(0, i - 1)];
    const [ax, ay, bx, by] = [
      x + q.x / 16,
      y + q.y / 16,
      x + p.x / 16,
      y + p.y / 16,
    ];
    open.rect(
      Math.min(ax, bx),
      Math.min(ay, by),
      Math.max(ax, bx),
      Math.max(ay, by),
    );
  });
/** Two stage marks are a stone's skips over the lake. */
open.rect(36, 43, 38, 43, 0).rect(38, 42, 38, 42, 0);
for (const { x, y } of map.objects("entry", "markers"))
  open.rect(x - 1, y - 1, x + 1, y + 1);
open.rect(10, 0, 16, 2).rect(30, 0, 36, 2);
open.rect(82, 44, 85, 47).rect(90, 44, 92, 47); // both ends of the tide pool footbridge
open.rect(61, 35, 66, 37).rect(80, 48, 82, 58).rect(68, 50, 79, 51);
open.rect(22, 27, 24, 27).rect(60, 9, 61, 11); // the playtest's casting spots
for (const [x, y] of [...party.starts, ...Object.values(party.spots)])
  open.set(x, y);
open.minus(houses);
/** Where Lamplight Evening stands, so that nothing else does. */
const evening = mask().rect(66, 41, 82, 51);

// ---------------------------------------------------------------- clear the old shapes
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++) {
    map.set("ground", x, y, GROUND.grass);
    if (houses.has(x, y)) continue;
    map.set("objects", x, y, 0);
    map.set("collision", x, y, 0);
  }

// ---------------------------------------------------------------- the waters
const lake = outline(mask(), [
  [13.6, 31.4],
  [18.4, 28.8],
  [23, 27.7],
  [27.6, 28.3],
  [30.6, 30.6],
  [34, 31],
  [38, 30.6],
  [39.2, 34],
  [38.6, 38],
  [39.2, 42.6],
  [37.4, 46],
  [34.8, 49.6],
  [30.4, 50],
  [27.4, 52.4],
  [22.4, 52.2],
  [18.8, 49.8],
  [14, 48.8],
  [11.4, 45.4],
  [9.2, 41],
  [10.8, 36.8],
  [12, 34],
]);
const isle = blob(mask(), 19.6, 38.6, 3.6, 2, { rough: 0.5, seed: 12 });
lake.minus(isle).rect(36, 41, 38, 43);
lake.rect(38, 44, 40, 50, 0).rect(37, 46, 40, 50, 0).rect(36, 47, 40, 50, 0);
const south = outline(mask(), [
  [12.4, 61],
  [14.6, 57.8],
  [18.8, 56.6],
  [23, 55.4],
  [30, 55.4],
  [33.4, 57.4],
  [37, 57.8],
  [40.8, 60],
  [42.4, 64],
  [43.4, 73],
  [9.6, 73],
  [10.4, 65],
]).rect(23, 56, 29, 60);
const creek = brush(
  mask(),
  curve([
    [19.6, 49],
    [17.8, 52],
    [17.5, 54],
    [18.4, 57.6],
  ]),
  2.4,
  { wander: 0.2 },
).rect(16, 53, 18, 54);
const river = outline(mask(), [
  [58.6, -3],
  [59.4, 2],
  [61.8, 6.4],
  [62, 11],
  [62.9, 17],
  [63.8, 22],
  [63.4, 27],
  [62, 32],
  [62, 39.6],
  [60.6, 44],
  [59, 48],
  [57, 53.5],
  [67.6, 53.5],
  [66.6, 50.4],
  [65.8, 47],
  [65.6, 43],
  [66, 39.6],
  [66, 32],
  [67.4, 27.4],
  [68.6, 22],
  [67.8, 17],
  [66, 11.6],
  [66.2, 7],
  [64.4, 2.4],
  [63.4, -3],
])
  .rect(60, 33, 67, 39, 0)
  .rect(62, 33, 65, 39);
const side = brush(
  mask(),
  curve([
    [64, 16],
    [59.4, 16.6],
    [55, 18.4],
    [52.2, 21],
    [51.5, 24],
    [51.6, 27],
    [49.8, 30],
    [46, 31.4],
    [41, 31.4],
    [36, 32.6],
  ]),
  3.1,
  { wander: 0.35, seed: 4 },
)
  .rect(48, 22, 54, 25, 0)
  .rect(50, 22, 52, 25)
  .rect(36, 33, 49, 40, 0);
const sea = outline(mask(), [
  [57, 51.4],
  [55.6, 54],
  [55.2, 57],
  [54, 60],
  [52.6, 63],
  [51.6, 66],
  [52, 74],
  [104, 74],
  [104, 50],
  [98, 50],
  [96, 50],
  [93.6, 50.4],
  [91.6, 52],
  [90, 50.6],
  [89.8, 46],
  [90, 40],
  [86, 40],
  [86, 46],
  [85.6, 50],
  [83.4, 51.2],
  [80, 52],
  [76.6, 53],
  [72.6, 53.1],
  [69.6, 52],
  [67, 52],
  [62, 53],
]).rect(86, 40, 89, 51);
sea
  .rect(84, 0, 99, 39, 0)
  .rect(68, 40, 79, 51, 0)
  .rect(85, 43, 85, 48, 0)
  .rect(90, 43, 90, 48, 0);
const pond = blob(mask(), 24.4, 11, 2.7, 1.7, { rough: 0.35, seed: 9 });
const water = mask();
for (const m of [lake, south, creek, river, side, sea, pond]) water.or(m);
tidy(water, 1);
water.rect(85, 43, 85, 48, 0).rect(90, 43, 90, 48, 0).rect(68, 40, 79, 51, 0);
map.fill("ground", water, GROUND.water);
map.fill("collision", water, 1);

// The kinds of water, by boxes that hold the bends: the marsh lake is what is left.
const zones = (name, boxes) => {
  const like = map.layer("markers").objects.find((o) => o.name === "sea");
  for (const [i, [x, y, w, h, kind]] of boxes.entries())
    map.layer("markers").objects.push({
      ...structuredClone(like),
      id: map.json.nextobjectid++,
      name: i ? `${name}-${i + 1}` : name,
      x: x * 16,
      y: y * 16,
      width: w * 16,
      height: h * 16,
      properties: [{ name: "kind", type: "string", value: kind }],
    });
};
const old = map.layer("markers").objects.filter((o) => o.class === "water");
zones("main-channel", [[56, 0, 13, 52, "river"]]);
zones("side-channel", [[39, 13, 18, 20, "river"]]);
zones("sea", [
  [48, 52, 52, 18, "sea"],
  [69, 50, 31, 2, "sea"],
]);
zones("lagoon", [[84, 39, 16, 11, "sea"]]);
map.remove("markers", (o) => old.includes(o) && o.name !== "marsh-lake");

// ---------------------------------------------------------------- the crossings
/** Decks: open to walk, the water runs on under them. */
const decks = mask()
  .rect(62, 35, 65, 37)
  .rect(50, 23, 52, 24)
  .rect(16, 53, 18, 54)
  .rect(80, 48, 82, 58)
  .rect(24, 54, 28, 57)
  .rect(25, 58, 27, 58)
  .rect(86, 44, 89, 47);
map.fill("ground", decks, GROUND.path);
map.fill("collision", decks, 0);
const rails = mask()
  .rect(61, 34, 66, 34)
  .rect(61, 38, 66, 38)
  .rect(85, 43, 90, 43)
  .rect(85, 48, 90, 48);
map.fill("collision", rails, 1);

// ---------------------------------------------------------------- sand
const sand = outline(mask(), [
  [65, 30],
  [68, 29],
  [71, 30.6],
  [75, 29],
  [78, 27.4],
  [82, 27.6],
  [84.6, 30],
  [86, 33],
  [86, 38],
  [100, 37],
  [100, 54],
  [65, 54],
  [65, 40],
]);
outline(sand, [
  [51.4, 48],
  [54, 45],
  [57.6, 43.4],
  [62, 42],
  [62, 54],
  [56, 58],
  [53, 62],
  [51, 70],
  [47.4, 70],
  [48.6, 64],
  [51.4, 59],
  [52.4, 54],
]);
for (const [i, [x, y, rx, ry]] of [
  [71.6, 34, 2.8, 1.2],
  [83.4, 33, 1.8, 1.5],
  [84.4, 41, 1.2, 1.5],
  [67, 42.2, 2.6, 1.2],
  [76.4, 32.4, 1.7, 1],
  [54.4, 50, 1.2, 1],
].entries())
  sand.minus(blob(mask(), x, y, rx, ry, { rough: 0.4, seed: 30 + i }));
sand.minus(water).minus(decks);
tidy(sand, 1);
sand.minus(water).minus(decks);
map.fill("ground", sand, GROUND.earth);

// ---------------------------------------------------------------- roads
const road = mask();
const trail = mask();
const way = (into, points, width, seed, wander = 0.5) =>
  brush(into, curve(points), width, { wander, seed });
way(
  road,
  [
    [13.5, -2],
    [13.4, 3.6],
    [15.8, 8],
    [13.6, 14.4],
    [17.4, 21],
    [24, 23.8],
    [32, 22.8],
    [40, 23.6],
  ],
  3,
  1,
);
way(
  road,
  [
    [33.5, -2],
    [33.5, 5],
    [36, 11],
    [38, 16.6],
    [40.5, 23],
  ],
  3,
  2,
);
way(
  road,
  [
    [40, 23.6],
    [46, 23.2],
    [50, 24],
    [53, 24],
    [56.4, 26.6],
    [57, 31],
    [59.4, 35.6],
    [62, 36.5],
  ],
  2.6,
  3,
  0.3,
);
way(
  road,
  [
    [57.2, 32.6],
    [56, 38.6],
    [51.6, 42.4],
    [44.6, 42.4],
  ],
  2.4,
  4,
  0.4,
);
way(
  trail,
  [
    [46.6, 43],
    [48, 47.4],
    [44, 51.6],
    [37.6, 52.6],
    [32, 54.2],
    [27, 53.6],
  ],
  2,
  5,
  0.3,
);
way(
  trail,
  [
    [15.6, 19.6],
    [10, 23.4],
    [6, 29],
    [8, 33.6],
    [5.4, 38],
    [5.4, 43],
    [9.4, 47.6],
    [9.6, 51],
    [13.4, 53.6],
    [16, 54],
    [20, 53.8],
    [25, 53.6],
  ],
  1.9,
  6,
  0.2,
);
way(
  trail,
  [
    [43, 52],
    [46.2, 55.6],
    [47.6, 59.6],
    [48, 62.4],
  ],
  1.9,
  7,
  0.2,
);
/** Paths of trodden sand over the Beach, and a sandy one up to the heath. */
way(
  trail,
  [
    [66, 36.5],
    [71, 37.6],
    [76, 40.4],
    [80.6, 43],
    [81.4, 48],
  ],
  2,
  8,
  0.3,
);
way(
  trail,
  [
    [74, 39],
    [78, 34.4],
    [79.6, 31],
    [80.5, 28],
  ],
  1.8,
  9,
  0.2,
);
const heathWay = way(
  mask(),
  [
    [70.6, 31],
    [71.4, 25],
    [70.4, 18],
    [71.4, 11],
    [77, 8.4],
    [84, 9.4],
    [90, 12],
    [92.4, 18],
    [92, 24.4],
  ],
  1.5,
  10,
  0.3,
);
way(
  heathWay,
  [
    [78, 9],
    [79, 13],
    [79, 20],
    [75, 24],
    [72, 26],
  ],
  1.5,
  11,
  0.1,
);
const ways = mask();
for (const m of [road, trail, heathWay]) {
  tidy(m, 1);
  m.minus(water).minus(houses);
}
map.fill("ground", heathWay, GROUND.earth);
map.fill("ground", trail, GROUND.path);
map.fill("ground", road, GROUND.path);
map.fill("ground", decks, GROUND.path);
for (const m of [road, trail, heathWay, decks]) ways.or(m);

// ---------------------------------------------------------------- rock
const cliff = mask();
const STAIRS = mask().rect(78, 10, 79, 16);
for (const [a, b, back, foot] of [
  // The ledge behind the cottage: the edge of the heath.
  [73, 74, 11, 14],
  [75, 77, 11, 15],
  [78, 81, 11, 15],
  [82, 84, 12, 16],
  [85, 86, 13, 18],
  // The headland over the lagoon and the tide pools, with the lookout behind its edge.
  [85, 85, 32, 36],
  [86, 87, 31, 39],
  [88, 89, 30, 39],
  [90, 92, 30, 37],
  [93, 95, 31, 36],
  [96, 97, 30, 38],
  [97, 99, 29, 41],
  [98, 99, 29, 49],
  // A mossy bank over the farm road.
  [0, 3, 12, 17],
  [4, 7, 12, 16],
  [8, 10, 12, 15],
])
  cliff.rect(a, back, b, foot);
cliff.minus(STAIRS).minus(water);
map.fill("objects", cliff, OBJECT.wall);
map.fill("collision", cliff, 1);

// ---------------------------------------------------------------- the woods
const wood = mask();
const rim = (d, along, seed, low, high) =>
  d < low + (high - low) * noise(along, d / 3, 6, seed);
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++)
    if (
      rim(y, x, 21, 1.6, 5) ||
      (y < 69 && rim(x, y, 22, 1.4, 4.4)) ||
      (y < 28 && rim(W - 1 - x, y, 23, 1.4, 5)) ||
      (x < 12 && rim(H - 1 - y, x, 24, 2, 6)) ||
      (x > 43 && x < 50 && rim(H - 1 - y, x, 25, 1.2, 3))
    )
      wood.set(x, y);
for (const [i, [x, y, rx, ry]] of [
  [24, 4.6, 6.4, 3], // round the hidden pool
  [19.4, 9.6, 1.8, 3.2],
  [29.6, 11, 1.8, 4],
  [4.4, 9, 4, 4],
  [47.6, 6.4, 5, 3.6],
  [46, 14, 2.4, 2.6],
  [56, 6, 2.6, 3.4],
  [3.4, 62, 3.4, 5],
  [76, 4, 5, 2.4],
  [91.6, 4, 6, 3],
  [51.8, 35.6, 1.8, 2.6],
  [52.8, 30, 1.2, 1.2],
].entries())
  blob(wood, x, y, rx, ry, { rough: 0.5, seed: 40 + i });
const southOf = (m, rows) => {
  const out = mask();
  m.each((x, y) => out.rect(x, y + 1, x, y + rows));
  return out;
};
const glade = blob(mask(), 9, 60, 3.4, 3.4, { rough: 0.3, seed: 70 });
const pondGlade = pond.grow(2.4).rect(22, 13, 26, 18);
wood
  .minus(water.grow(1))
  .minus(ways.grow(1))
  .minus(southOf(ways, 3))
  .minus(southOf(glade.grow(0), 2))
  .minus(glade)
  .minus(pondGlade)
  .minus(open.grow(1))
  .minus(houses.grow(2))
  .minus(cliff);
tidy(wood, 2);
wood.minus(open).minus(cliff).minus(ways).minus(water);
map.fill("objects", wood, OBJECT.tree);
map.fill("collision", wood, 1);

// ---------------------------------------------------------------- places
const placed = [];
const problems = [];
const inWater =
  /^(sea-(rock|stack)|skerry|reed|bulrush|water-lil|mud-bank|fish-weir|sunk|shore-stone|mooring|dock-lantern|ferry)/;
const put = (
  art,
  x,
  y,
  flip = false,
  { layer = "markers", block = "collision", loose = false } = {},
) => {
  for (const [cx, cy] of footCells(art, x, y)) {
    const wet = map.get("ground", cx, cy) === GROUND.water;
    const why =
      layer !== "markers"
        ? ""
        : wet !== inWater.test(art)
          ? wet
            ? "in the water"
            : "on dry land"
          : !loose && open.has(cx, cy)
            ? "on kept ground"
            : ways.has(cx, cy)
              ? "on a way"
              : (cliff.has(cx, cy) &&
                    !footCells(art, x, y).every(([a, b]) => cliff.has(a, b))) ||
                  wood.has(cx, cy) ||
                  houses.has(cx, cy)
                ? "in rock, wood or a house"
                : "";
    if (why) problems.push(`${art} at ${x},${y} stands ${why} at ${cx},${cy}`);
  }
  placed.push({ art, x, y, layer });
  return map.scenery(art, x, y, { flip, layer, block });
};
/** An object layer in the place of a tile layer of the same name, or a new one. */
const pictures = (name, condition) => {
  const at = map.json.layers.findIndex((l) => l.name === name);
  const layer = {
    draworder: "topdown",
    id: at < 0 ? map.json.nextlayerid++ : map.json.layers[at].id,
    name,
    type: "objectgroup",
    opacity: 1,
    visible: true,
    x: 0,
    y: 0,
    properties:
      at < 0
        ? [{ name: condition[0], type: "string", value: condition[1] }]
        : map.json.layers[at].properties,
    objects: [],
  };
  if (at < 0) map.json.layers.push(layer);
  else map.json.layers[at] = layer;
};
pictures("bridge-ruined");
pictures("bridge-mended", ["when", "tide-bridge-mended"]);
pictures("ferry-ruined");
pictures("ferry-repaired");
put("tidebridge-ruined", 87, 48, false, { layer: "bridge-ruined" });
put("tidebridge", 87, 48, false, { layer: "bridge-mended" });
put("tidebridge-front", 87, 48, false, { layer: "bridge-mended" });
put("ferry-ruined", 26, 59, false, { layer: "ferry-ruined" });
put("ferry", 26, 59, false, { layer: "ferry-repaired" });
put("plankbridge", 63, 38);
put("plankbridge-front", 63, 38);
put("footbridge", 51, 24);
put("footbridge", 17, 54);
put("stairs-2-short", 78, 15);
put("pier-shore", 81, 48);
for (const y of [50, 52, 54, 56]) put("pier-middle", 81, y);
put("pier-plank", 81, 57);
put("pier-end", 81, 59);
put("dock-shore", 26, 54);
put("dock-middle", 26, 56);
put("dock-end", 26, 58);
for (const [art, x, y, flip] of [
  ["dock-lantern", 83, 54],
  ["dock-lantern", 79, 57, true],
  ["dock-lantern", 29, 57],
  ["mooring-post", 23, 58],
  // The Beach: the old ship, seen from the footbridge and from the pier.
  ["old-hull", 81, 36],
  ["driftwood-small-a", 77, 38],
  ["driftwood-root", 68, 33],
  ["driftwood-small-b", 70, 45],
  ["shell-grit", 75, 42],
  ["shell-grit", 79, 45],
  ["shell-grit", 70, 47],
  ["seaweed-line-a", 71, 51],
  ["seaweed-line-b", 76, 51],
  ["seaweed-line-a", 78, 50],
  ["seaweed-line-b", 68, 50],
  ["net-floats", 85, 49],
  ["grey-boulder-medium", 67, 31],
  ["grey-boulder-cluster", 84, 39],
  ["marram-c", 71, 34],
  ["marram-a", 73, 33],
  ["marram-b", 70, 33],
  ["sea-holly", 72, 35],
  ["thrift", 74, 35],
  ["marram-a", 83, 33],
  ["marram-c", 84, 32],
  ["thrift", 82, 34],
  ["marram-a", 84, 41],
  ["marram-b", 85, 42],
  ["marram-c", 68, 42],
  ["sea-holly", 70, 42],
  // Out in the sea.
  ["sea-stack", 94, 60],
  ["sea-stack-small", 89, 58],
  ["skerry", 74, 62],
  ["sea-rock-medium", 78, 64],
  ["sea-rock-large", 65, 60],
  ["sea-rock-small", 68, 58],
  ["sea-rock-small", 91, 55],
  ["sea-rock-medium", 86, 54],
  ["sea-rock-small", 84, 63],
  ["sea-rock-medium", 57, 63],
  ["sea-rock-small", 54, 66],
  ["sea-rock-small", 69, 54],
  ["sea-rock-small", 87, 41],
  // The river's mouth: mud, reeds and a bank of drift.
  ["mud-bank-a", 62, 47],
  ["mud-bank-b", 64, 45],
  ["reedbed-c", 60, 46],
  ["driftwood-log", 56, 48],
  ["driftwood-small-a", 58, 51],
  ["marram-a", 54, 50],
  ["marram-c", 55, 51],
  ["eel-traps", 59, 43],
  // The tide pools under the cliff.
  ["rockpool-c", 93, 41],
  ["rockpool-b", 95, 45],
  ["rockpool-a", 92, 43],
  ["rockpool-b", 92, 49],
  ["rockpool-a", 94, 49],
  ["sea-rock-medium", 94, 51],
  ["grey-boulder-large", 95, 40],
  ["grey-boulder-medium", 91, 39],
  ["grey-boulder-cluster", 96, 49],
  ["seaweed-line-a", 94, 47],
  ["seaweed-line-b", 91, 48],
  ["shell-grit", 94, 43],
  ["driftwood-small-b", 95, 47],
  // The clifftop: a bench over the lagoon.
  ["stone-bench", 93, 27],
  ["cairn-shrine", 94, 24],
  ["bent-pine", 95, 22],
  ["bent-pine", 87, 26, true],
  ["heather-a", 91, 27],
  ["heather-b", 95, 26],
  ["thrift", 94, 28],
  ["grey-boulder-medium", 94, 16],
  ["grey-boulder-medium", 88, 33],
  ["dry-shrub", 93, 32],
  ["heather-a", 97, 32],
  ["heather-b", 91, 32],
  ["kingcups", 37, 47],
  ["kingcups", 36, 49],
  ["dock-leaves", 41, 51],
  ["grass-tuft", 42, 46],
  ["grass-tuft", 47, 45],
  ["skerry", 62, 67],
  ["sea-stack-small", 97, 67, true],
  ["sea-rock-medium", 93, 66],
  ["grey-boulder-medium", 82, 21],
  ["rock-stack", 86, 6],
  // The marsh lake: the willow isle, the weir at the inlet, jetty gear.
  ["willow", 19, 39],
  ["bulrush-bed", 17, 40],
  ["reedbed-a", 22, 40],
  ["reeds-b", 20, 41],
  ["kingcups", 21, 38],
  ["fish-weir", 36, 35],
  ["mooring-post", 38, 40],
  ["willow", 12, 30, true],
  ["willow", 33, 52],
  ["willow-small", 4, 52],
  ["willow", 41, 28],
  ["willow", 59, 21, true],
  ["willow-small", 48, 27],
  ["willow", 60, 14],
  ["willow-small", 20, 55],
  ["willow", 39, 56, true],
  ["sunk-log", 14, 44],
  ["sunk-log", 36, 63, true],
  ["water-lilies-a", 13, 38],
  ["water-lilies-b", 15, 36],
  ["water-lilies-a", 29, 47],
  ["water-lilies-b", 27, 49],
  ["water-lilies-a", 33, 38],
  ["water-lilies-b", 25, 33],
  ["water-lilies-a", 18, 62],
  ["water-lilies-b", 34, 60],
  ["water-lilies-b", 24, 11],
  ["mud-bank-a", 30, 36],
  ["mud-bank-b", 26, 43],
  ["mud-bank-b", 32, 62],
  ["mud-bank-a", 15, 65],
  ["eel-traps", 37, 50],
  ["fish-casks", 50, 40],
  ["rowboat-beached", 35, 56],
  ["crab-pots", 31, 55],
  ["rope-coil", 23, 54],
  // The hidden pool in the north wood, and the glade in the south west.
  ["camp-bench", 25, 14],
  ["bluebells", 22, 13],
  ["bluebells", 27, 13],
  ["kingcups", 23, 13],
  ["old-stump", 8, 59],
  ["mushroom-log", 6, 58],
  ["bluebells", 10, 59],
  ["bluebells", 5, 60],
  ["toadstools-back", 8, 61],
  ["toadstools-front", 8, 61],
  // The headland between the lake and the sea.
  ["bent-pine", 46, 62],
  ["stone-bench", 50, 63],
  ["grey-boulder-large", 45, 67],
  ["grey-boulder-medium", 51, 60],
  ["marram-c", 49, 65],
  ["marram-a", 51, 62],
  ["thrift", 48, 63],
  ["heather-a", 45, 63],
  // Signposts at the forks.
  ["signpost", 37, 20],
  ["signpost", 60, 33, true],
  ["signpost", 42, 53],
])
  put(art, x, y, flip);
/** The fisher's gear lies along the shore; for Lamplight Evening it is cleared away. */
const quietBlock = structuredClone(map.layer(`collision-${FEST}`));
quietBlock.id = map.json.nextlayerid++;
quietBlock.name = `collision-quiet-${FEST}`;
quietBlock.data.fill(0);
quietBlock.properties = [
  { name: "unless", type: "string", value: `festival-${FEST}` },
];
map.json.layers.splice(
  map.json.layers.indexOf(map.layer(`collision-${FEST}`)) + 1,
  0,
  quietBlock,
);
const gear = { layer: `quiet-${FEST}`, block: quietBlock.name };
for (const [art, x, y] of [
  ["rowboat-beached", 71, 49],
  ["net-rack", 77, 46],
  ["crab-pots", 74, 48],
  ["fish-casks", 78, 48],
  ["rope-coil", 79, 50],
  ["driftwood-log", 71, 41],
])
  put(art, x, y, art === "driftwood-log", gear);

// ---------------------------------------------------------------- Lamplight Evening
const layer = `markers-${FEST}`;
const block = `collision-${FEST}`;
map.json.layers = map.json.layers.filter((l) => l.name !== `objects-${FEST}`);
map.layer(block).data.fill(0);
const lit = [];
for (const [art, x, y, flip] of [
  ["lantern-stall", 73, 44],
  ["bonfire-lit", 67, 46],
  ["driftwood-bench", 76, 46],
  ["lantern-basket", 71, 44],
  ["lantern-basket", 75, 44],
  // Strings of lanterns behind the stall, from the footbridge's path to the pier's.
  ...[69, 73, 77].map((x) => ["bunting-post", x, 42]),
  ...[71, 75].map((x) => ["lantern-string", x, 42]),
  ["lantern-pole", 72, 48],
  ["lantern-pole", 83, 48],
  ["lantern-pole", 79, 43],
  // Lanterns already out on the water, thinner the further they have gone.
  ["float-lantern-a", 70, 54],
  ["float-lantern-b", 72, 55],
  ["float-lantern-c", 74, 54],
  ["float-lantern-a", 76, 56],
  ["float-lantern-b", 78, 55],
  ["float-lantern-c", 73, 57],
  ["float-lantern-b", 69, 57],
  ["float-lantern-a", 78, 59],
  ["float-lantern-c", 84, 56],
  ["float-lantern-b", 85, 59],
  ["float-lantern-a", 71, 60],
  ["float-lantern-c", 81, 62],
  ["float-lantern-a", 88, 62],
  ["float-lantern-b", 76, 65],
  ["float-lantern-c", 65, 56],
]) {
  for (const [cx, cy] of footCells(art, x, y))
    if (map.get("collision", cx, cy) || map.get(block, cx, cy))
      problems.push(`${FEST}: ${art} ${x},${y} is shut in at ${cx},${cy}`);
    else lit.push([cx, cy]);
  map.scenery(art, x, y, { flip, layer, block });
}
const taken = new Set(lit.map(String));
for (const [who, at] of Object.entries(party.spots))
  if (taken.has(String(at)) && !party.seated?.includes(who))
    problems.push(`${FEST}: ${who} stands in a prop at ${at}`);

// ---------------------------------------------------------------- reeds along the still water
const still = mask().or(lake).or(south).or(side).or(creek).or(pond);
const clearShore = open.grow(2).or(decks.grow(2)).or(ways.grow(1.5));
const shore = [];
water.each((x, y) => {
  const land = [
    [1, 0],
    [-1, 0],
    [0, 1],
    [0, -1],
  ].some(([dx, dy]) => !water.has(x + dx, y + dy, 1));
  if (
    land &&
    (still.has(x, y) || (river.has(x, y) && y > 38 && y < 48)) &&
    !clearShore.has(x, y)
  )
    shore.push([x, y]);
});
const REEDY = [
  ["reedbed-a", 3],
  ["reedbed-b", 2],
  ["reedbed-c", 4],
  ["bulrush-bed", 3],
  ["reeds-a", 3],
  ["reeds-b", 3],
  ["bulrushes", 3],
];
const pick = (list) => {
  let r = random() * list.reduce((n, [, w]) => n + w, 0);
  for (const [name, w] of list) if ((r -= w) < 0) return name;
  return list[0][0];
};
const wide = (art) => SCENERY_PIECES[art].size[0] / 32;
const tall = (art) => SCENERY_PIECES[art].size[1] / 16;
for (const [x, y] of shore) {
  if (noise(x, y, 7, 81) < 0.47) continue;
  // Tall beds stand on the far shore or the sides, low reeds in front of open water.
  const front = !water.has(x, y + 1, 1);
  const art = front
    ? pick([
        ["reeds-a", 2],
        ["reeds-c", 3],
        ["bulrushes", 1],
      ])
    : pick(REEDY);
  if (
    placed.some(
      (p) =>
        !SCENERY_PIECES[p.art].flat &&
        Math.abs(p.x - x) < (wide(art) + wide(p.art)) * 0.72 &&
        Math.abs(p.y - y) < 1.3,
    )
  )
    continue;
  put(art, x, y, random() < 0.5);
}

// ---------------------------------------------------------------- trees
const treeAt = mask();
const TREES = [
  // To chop: two loose groves on the north meadows. They grow back in their places.
  ...[
    [21, 18, "oak", 5],
    [24, 19, "maple", 5],
    [27, 17, "oak", 5],
    [29, 19, "maple", 4],
    [44, 18, "maple", 5],
    [47, 19, "oak", 5],
    [49, 16, "maple", 5],
    [53, 12, "oak", 5],
    [51, 14, "maple", 4],
    [57, 12, "oak", 5],
  ].map((t) => [...t, true]),
  [8, 21, "oak", 5],
  [5, 24, "maple", 5],
  [3, 27, "oak", 5],
  [9, 27, "maple", 4],
  [4, 49, "maple", 5],
  [7, 54, "oak", 5],
  [12, 57, "maple", 5],
  [6, 63, "oak", 5],
  [26, 26, "maple", 5],
  [31, 27, "oak", 5],
  [35, 27, "maple", 4],
  [50, 47, "oak", 5],
  [53, 43, "maple", 5],
  [52, 40, "oak", 5],
  [40, 55, "maple", 5],
  [44, 58, "oak", 5],
  [42, 57, "pine", 5],
  [36, 55, "maple", 4],
  [60, 26, "maple", 5],
  [60, 30, "oak", 5],
  [52, 11, "maple", 4],
  [73, 18, "pine", 5],
  [76, 19, "pine", 4],
  [84, 21, "pine", 5],
  [73, 7, "pine", 5],
  [81, 6, "pine", 5],
  [83, 5, "pine", 4],
  [87, 8, "pine", 5],
  [94, 20, "pine", 5],
  [69, 8, "maple", 5],
  [69, 13, "pine", 4],
];
for (const [x, y, kind, stage, chop] of TREES) {
  if (map.blocked(x, y) || ways.has(x, y) || open.has(x, y)) {
    problems.push(`tree at ${x},${y} has no room`);
    continue;
  }
  map.add("tree", x, y, { stage, kind, ...(chop ? {} : { cosmetic: true }) });
  treeAt.set(x, y);
}

// ---------------------------------------------------------------- forage and litter
let walk = flood(map, START);
/** Behind the mended footbridge. */
const pools = flood(map, [93, 45]);
const hides = (x, y, room = 0.3) =>
  placed.some(({ art, x: px, y: py }) => {
    if (SCENERY_PIECES[art].flat) return false;
    return (
      Math.abs(px - x) <= wide(art) + room &&
      y <= py &&
      y > py - tall(art) - room
    );
  }) ||
  [-1, 0, 1].some((dx) =>
    [1, 2, 3].some(
      (dy) => treeAt.has(x + dx, y + dy) || wood.has(x + dx, y + dy),
    ),
  );
const used = [];
const lie = (list, ok, gap) => {
  for (const m of list)
    for (let tries = 0; ; tries++) {
      if (tries > 30000)
        throw new Error(`no place for ${m.o.name} ${m.x},${m.y}`);
      const far = tries === 0 ? 0 : Math.min(30, 2 + tries / 60);
      const x = Math.round(m.x + (random() * 2 - 1) * far);
      const y = Math.round(m.y + (random() * 2 - 1) * far);
      if (
        !ok(x, y) ||
        map.blocked(x, y) ||
        treeAt.has(x, y) ||
        open.has(x, y) ||
        doors.has(x, y) ||
        ways.has(x, y) ||
        hides(x, y) ||
        taken.has(key(x, y))
      )
        continue;
      if (map.get(quietBlock.name, x, y)) continue;
      if (used.some((u) => Math.hypot(u.x - x, u.y - y) < gap)) continue;
      const row = used.filter(
        (u) =>
          (u.x === x && Math.abs(u.y - y) < 5) ||
          (u.y === y && Math.abs(u.x - x) < 5),
      ).length;
      if (row > 1 && tries < 20000) continue;
      used.push({ x, y });
      map.move(m.o, x, y);
      break;
    }
};
const inPools = (x, y) => x >= 90 && x <= 98 && y >= 38 && y <= 51;
const wasIn = (test) => (m) => test(m.x, m.y);
const forage = map.objects("forage");
lie(
  forage.filter(wasIn(inPools)),
  (x, y) => inPools(x, y) && pools.has(x, y),
  1,
);
lie(
  forage.filter((m) => m.x < 56),
  (x, y) => x < 56 && walk.has(x, y) && !sand.has(x, y),
  3,
);
lie(
  forage.filter((m) => m.x >= 56 && !inPools(m.x, m.y)),
  (x, y) =>
    x >= 56 && !inPools(x, y) && walk.has(x, y) && (sand.has(x, y) || y < 30),
  1.8,
);
for (const c of ["rock", "twig", "weed"])
  lie(
    map.objects(c),
    (x, y) =>
      walk.has(x, y) && !evening.has(x, y) && (c !== "weed" || !sand.has(x, y)),
    1.5,
  );

// ---------------------------------------------------------------- undergrowth
const SHADY = [
  ["fern-large", 4],
  ["fern-medium", 7],
  ["fern-small", 6],
  ["bush-a", 2.4],
  ["bush-b", 2.4],
  ["bush-c", 1.2],
  ["bush-small-a", 3],
  ["bush-small-b", 3],
  ["bramble", 2],
  ["foxglove", 2],
  ["dock-leaves", 3],
  ["grass-tuft", 4],
];
const DAMP = [
  ["grass-tuft", 6],
  ["kingcups", 5],
  ["dock-leaves", 4],
  ["fern-medium", 2],
  ["bush-small-a", 1.4],
  ["boulder-small", 1],
];
const LAWN = [
  ["grass-tuft", 8],
  ["dock-leaves", 2],
  ["bush-small-b", 1.6],
  ["foxglove", 1],
  ["fern-small", 1.4],
];
const HEATH = [
  ["heather-a", 7],
  ["heather-b", 7],
  ["thrift", 3],
  ["grass-tuft", 3],
  ["dry-shrub", 3],
  ["grey-boulder-medium", 1.2],
  ["bush-small-b", 1],
];
const DUNE = [
  ["marram-a", 6],
  ["marram-b", 6],
  ["marram-c", 5],
  ["sea-holly", 3],
  ["thrift", 2.4],
];
const SHINGLE = [
  ["marram-b", 3],
  ["shell-grit", 2],
  ["driftwood-small-a", 1],
  ["driftwood-small-b", 1.4],
  ["sea-holly", 1],
];
const nearWater = lake.grow(0).or(south).or(side).or(creek).or(pond).grow(2.4);
const nearWood = wood.grow(2).or(treeAt.grow(2)).or(cliff.grow(1.3));
const lawnBySand = sand.grow(2.6);
const shut = map.mask(
  (x, y) => map.blocked(x, y) || map.get(quietBlock.name, x, y) !== 0,
);
const near = (m, x, y) =>
  [-1, 0, 1].some((dx) => [-1, 0, 1].some((dy) => m.has(x + dx, y + dy)));
const order = [];
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++) order.push({ x, y, r: random() });
order.sort((p, q) => p.r - q.r);
let grown = 0;
for (const { x, y } of order) {
  if (!walk.has(x, y) && !pools.has(x, y)) continue;
  if (ways.has(x, y) || open.has(x, y) || near(decks, x, y)) continue;
  if (evening.has(x, y) || inPools(x, y) || houses.has(x, y)) continue;
  const thick = noise(x, y, 7, 91);
  const bare = sand.has(x, y);
  const coast = x > 65 || (x > 46 && y > 52);
  const dune = !bare && coast && lawnBySand.has(x, y);
  let list = LAWN;
  let share = thick > 0.58 ? 0.09 : 0.015;
  if (bare) {
    list = SHINGLE;
    share = near(sand, x, y) && thick > 0.6 ? 0.07 : 0.01;
  } else if (dune) {
    list = DUNE;
    share = 0.14 + thick * 0.3;
  } else if (coast) {
    list = HEATH;
    share = thick > 0.5 ? 0.24 : 0.04;
  } else if (nearWood.has(x, y)) {
    list = SHADY;
    share = 0.08 + thick * 0.36;
  } else if (nearWater.has(x, y)) {
    list = DAMP;
    share = thick > 0.45 ? 0.24 : 0.06;
  }
  if (random() > share) continue;
  const art = pick(list);
  if (
    placed.some(
      (p) =>
        !SCENERY_PIECES[p.art].flat &&
        Math.abs(p.x - x) < wide(art) + wide(p.art) - 0.2 &&
        Math.abs(p.y - y) < 1.5,
    )
  )
    continue;
  if (
    used.some(
      (g) =>
        Math.abs(g.x - x) <= wide(art) + 0.4 &&
        g.y <= y &&
        g.y > y - tall(art) - 0.3,
    )
  )
    continue;
  if (treeAt.has(x, y) || (wide(art) > 0.8 && near(treeAt, x, y))) continue;
  const foot = footCells(art, x, y);
  if (foot.length > 0) {
    if (
      foot.some(
        ([a, b]) =>
          shut.has(a, b, 1) ||
          treeAt.has(a, b) ||
          open.has(a, b) ||
          ways.has(a, b) ||
          used.some((g) => g.x === a && g.y === b),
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
walk = flood(map, START).or(flood(map, [93, 45]));
const closed = [];
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++)
    if (
      !map.blocked(x, y) &&
      !walk.has(x, y) &&
      !treeAt.has(x, y) &&
      !doors.has(x, y) &&
      !decks.has(x, y)
    ) {
      map.set("collision", x, y, 1);
      closed.push(key(x, y));
    }

// The sea meets other water only at the river's mouth.
const kindAt = (x, y) => {
  const at = map
    .objects("water")
    .find(
      ({ o }) =>
        x * 16 >= o.x &&
        x * 16 < o.x + o.width &&
        y * 16 >= o.y &&
        y * 16 < o.y + o.height,
    );
  return at?.o.properties[0].value ?? "marsh-lake";
};
sea.each((x, y) => {
  if (x > 69 && water.has(x, y) && kindAt(x, y) !== "sea")
    problems.push(`the sea at ${x},${y} is ${kindAt(x, y)}`);
});

// ---------------------------------------------------------------- report
const count = (c) => map.objects(c).length;
console.log(
  `scenery ${count("scenery")} (${grown} undergrowth), trees ${count("tree")}, forage ${count("forage")}, rocks ${count("rock")}, open ${walk.data.reduce((a, b) => a + b)} tiles`,
);
console.log("closed pockets:", closed.join(" ") || "none");
console.log(problems.join("\n") || "every place fits");
const miss = [];
open.each((x, y) => {
  if (!walk.has(x, y)) miss.push(key(x, y));
});
console.log("kept ground now shut:", miss.join(" ") || "none");
if (process.argv.includes("--ascii")) console.log(ascii(map));
if (!process.argv.includes("--dry")) await map.save();
