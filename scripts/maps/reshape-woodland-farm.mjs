// The Woodland farm in finished art (note 147, F1): room for the real cottage, two large stumps moved off
// its ground, the leftover building in the south east gone, the cave in a rock face, a road to each
// exit, trees in groups, and undergrowth on tiles that already block.
//
// A ONE TIME RECORD: `farm-woodland.json` is the source (ADR 0014). It refuses to run again.
//   node scripts/maps/reshape-woodland-farm.mjs [--dry]
import {
  GROUND,
  Mask,
  OBJECT,
  ascii,
  brush,
  curve,
  flood,
  footCells,
  loadMap,
} from "./reshape-lib.mjs";

const map = loadMap("farm-woodland");
if (map.prop("layoutRev")) {
  console.error("Done already: edit farm-woodland.json itself.");
  process.exit(1);
}
const [W, H] = [map.w, map.h];
const ROOF = 8;
const DOOR = 9;
const START = [6, 7];
const wasOpen = map.mask((x, y) => !map.blocked(x, y));
const soilWas = map.layer("soil").data.filter((v) => v).length;

// ------------------------------------------------- the cottage: door (6, 5), as wide as on the Standard farm
const HOUSE = { x0: 1, x1: 11, y0: 1, y1: 5 };
for (let y = HOUSE.y0; y <= HOUSE.y1; y++)
  for (let x = HOUSE.x0; x <= HOUSE.x1; x++) {
    const door = x === 6 && y === 5;
    map.set("objects", x, y, door ? DOOR : y < 3 ? ROOF : OBJECT.wall);
    // The row behind the roof stays open, as the Standard farm's two do.
    map.set("collision", x, y, door || y === HOUSE.y0 ? 0 : 1);
    map.set("soil", x, y, 0);
  }
// The four soil tiles it takes come back on the field's own edge.
for (const [x, y] of [
  [31, 8],
  [31, 9],
  [31, 10],
  [24, 7],
]) {
  map.set("soil", x, y, 1);
  map.set("ground", x, y, GROUND.earth);
}

// ------------------------------------------------- what stood there
const moveAt = (cls, [x, y], [nx, ny]) => {
  const found = map.objects(cls).find((q) => q.x === x && q.y === y);
  if (!found) throw new Error(`no ${cls} at ${x}, ${y}`);
  map.move(found.o, nx, ny);
};
moveAt("stump", [1, 1], [2, 16]);
moveAt("stump", [11, 3], [25, 6]);
moveAt("rock", [2, 3], [3, 11]);

// ------------------------------------------------- the leftover building: open ground and a copse
for (let y = 20; y <= 23; y++)
  for (let x = 31; x <= 36; x++) {
    map.set("objects", x, y, 0);
    map.set("collision", x, y, 0);
  }

// ------------------------------------------------- the cave in a rock face, on the border row
for (let x = 32; x < W; x++)
  map.set("objects", x, 0, x === 36 ? DOOR : OBJECT.wall);
map.set("ground", 36, 0, GROUND.grass);
map.set("ground", 28, 0, GROUND.path);

// ------------------------------------------------- trees: the same 46, in groups instead of rows
const TREES = [
  // Away from the cave's mouth and the road.
  [[35, 2], [33, 2], "pine"],
  [[37, 1], [38, 12], "pine"],
  [[38, 3], [38, 4], "pine"],
  [[32, 2], [32, 1], "pine"],
  [[30, 1], [24, 2], "maple"],
  [[35, 6], [35, 8], "maple"],
  // The straight column between the field and the pond.
  [
    [29, 4],
    [29, 5],
  ],
  [[29, 6], [27, 7], "maple"],
  [
    [29, 8],
    [30, 7],
  ],
  [
    [28, 10],
    [29, 10],
  ],
  [[29, 12], [30, 12], "maple"],
  [
    [29, 14],
    [28, 13],
  ],
  [
    [29, 17],
    [30, 17],
  ],
  // The bottom row.
  [[9, 28], [8, 25], "maple"],
  [
    [12, 28],
    [11, 26],
  ],
  [[16, 28], [14, 24], "maple"],
  [[29, 28], [28, 25], "maple"],
  [[31, 26], [32, 26], "pine"],
  [[33, 26], [34, 25], "pine"],
  [[35, 26], [36, 27], "pine"],
  [[32, 28], [33, 28], "pine"],
  // The west side.
  [[1, 10], [1, 9], "pine"],
  [[2, 13], [3, 13], "maple"],
  [[1, 15], [1, 14], "pine"],
  [[1, 23], [1, 24], "maple"],
  [[2, 26], [3, 25], "maple"],
];
const all = map.objects("tree");
const moves = TREES.map(([from, to, kind]) => {
  const found = all.find((q) => q.x === from[0] && q.y === from[1]);
  if (!found) throw new Error(`no tree at ${from}`);
  return [found.o, to, kind];
});
for (const [o, [x, y], kind] of moves) {
  map.move(o, x, y);
  if (kind) o.properties.push({ name: "kind", type: "string", value: kind });
}

// ------------------------------------------------- roads
const roads = new Mask(W, H);
const road = (width, seed, ...points) =>
  brush(roads, curve(points.map(([x, y]) => [x + 0.5, y + 0.5])), width, {
    wander: 0.3,
    seed,
  });
// From the house door down the west side, on past the field and round to the Beach road.
road(1.5, 3, [6, 6], [6, 8], [7, 10], [7, 12], [6, 14], [5, 16], [6, 18]);
road(1.5, 5, [6, 18], [6, 21], [6, 24], [8, 27], [13, 27], [18, 28], [22, 28]);
road(2.2, 5, [22, 28], [22, 29]);
// The Forest gate and the cave, round the pond and down the east side to Hearthwell.
road(1.9, 7, [28, 0], [28, 2], [31, 3], [35, 3], [36, 6], [37, 9], [35, 12]);
road(1.3, 9, [36, 1], [36, 3]);
road(1.9, 11, [35, 12], [34, 15], [33, 17], [33, 19]);
road(2, 13, [34, 16], [37, 17], [39, 17]);

const keep = new Mask(W, H);
for (const cls of ["tree", "rock", "forage"])
  for (const { x, y } of map.objects(cls)) keep.set(x, y);
for (const { x, y } of map.objects("stump")) keep.rect(x, y, x + 1, y + 1);
const free = (x, y) =>
  !map.get("soil", x, y) && !map.blocked(x, y) && !keep.has(x, y);
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++) {
    // The long road between the two fields has soil on both sides and stays; the rest is drawn anew.
    const lane = y === 19 && x >= 6 && x <= 33;
    const old = map.get("ground", x, y) === GROUND.path;
    const gate = y === 0 && x === 28;
    const want = lane || gate || (roads.has(x, y) && free(x, y));
    if (want) map.set("ground", x, y, GROUND.path);
    else if (old && y < 28) map.set("ground", x, y, GROUND.grass);
    // Only an old road tile is a road by the rules: a tree may still stand on the new ones, since
    // an old save may have planted one there.
    if (map.get("paths", x, y) && !want) map.set("paths", x, y, 0);
  }

// ------------------------------------------------- undergrowth, on tiles that blocked before
const PIECES = [
  // Where the leftover building stood.
  ["thicket", 33, 20],
  ["bush-a", 35, 21],
  ["bramble", 31, 22],
  ["bush-c", 34, 23],
  ["fern-large", 33, 22],
  ["foxglove", 36, 22],
  ["fern-medium", 32, 21],
  ["fern-small", 33, 23],
  ["bluebells", 36, 23],
  // The border woods' foot.
  ["fern-medium", 0, 8],
  ["fern-large", 0, 12],
  ["foxglove", 0, 17],
  ["fern-medium", 0, 20],
  ["bluebells", 0, 25],
  ["fern-large", 39, 7],
  ["fern-medium", 39, 11],
  ["foxglove", 39, 21],
  ["fern-large", 39, 25],
  ["fern-medium", 16, 0],
  ["bluebells", 20, 0],
  ["fern-medium", 24, 0],
];
for (const [art, x, y] of PIECES) {
  for (const [cx, cy] of [[x, y], ...footCells(art, x, y)])
    if (wasOpen.has(cx, cy))
      throw new Error(`${art} on open ground ${cx},${cy}`);
  map.scenery(art, x, y);
}

// ------------------------------------------------- checks
const closed = [];
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++)
    if (wasOpen.has(x, y) && map.blocked(x, y)) closed.push([x, y]);
const outside = closed.filter(
  ([x, y]) => x < HOUSE.x0 || x > HOUSE.x1 || y < HOUSE.y0 || y > HOUSE.y1,
);
if (outside.length) throw new Error(`closed outside the house: ${outside}`);
const soilNow = map.layer("soil").data.filter((v) => v).length;
if (soilNow !== soilWas) throw new Error(`soil ${soilWas} to ${soilNow}`);
const spots = new Set();
for (const { x, y } of map.objects("tree")) {
  if (spots.has(`${x},${y}`) || map.blocked(x, y) || map.get("paths", x, y))
    throw new Error(`tree at ${x}, ${y}`);
  spots.add(`${x},${y}`);
}
const reached = flood(map, START);
for (const cls of ["entry", "exit", "service", "forage"])
  for (const { o, x, y } of map.objects(cls))
    if (
      ![
        [0, 0],
        [0, 1],
        [0, -1],
        [1, 0],
        [-1, 0],
      ].some(([a, b]) => reached.has(x + a, y + b))
    )
      throw new Error(`cannot reach ${o.name} at ${x}, ${y}`);
console.log(`${closed.length} tiles closed, soil ${soilNow}`);
console.log(ascii(map));
if (!process.argv.includes("--dry")) await map.save();
