// The Woodland farm, second pass (note 147, F1): two tile roads of soft earth that curve, soil swapped so the lane
// between the fields can bend, a Beach road through the gap in the south field, a Forest gate wide
// enough to walk through, low undergrowth at the south gate, and the ancestors' shrine.
//
// A ONE TIME RECORD: `farm-woodland.json` is the source (ADR 0014). It refuses to run again.
//   node scripts/maps/reshape-woodland-farm-2.mjs [--dry]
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
if (map.objects("service").some((s) => s.o.name === "shrine-stone")) {
  console.error("Done already: edit farm-woodland.json itself.");
  process.exit(1);
}
const [W, H] = [map.w, map.h];
const START = [6, 7];
const wasOpen = map.mask((x, y) => !map.blocked(x, y));
const count = (layer) => map.layer(layer).data.filter((v) => v).length;
const soilWas = count("soil");
const cells = function* () {
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) yield [x, y];
};

// ------------------------------------------------- the Forest gate: three wide, so it is walked through
const gate = map.objects("exit").find((e) => e.o.name === "forest").o;
Object.assign(gate, { x: 27 * 16, width: 3 * 16 });
for (let x = 27; x <= 29; x++) {
  map.set("objects", x, 0, 0);
  map.set("collision", x, 0, 0);
}

// ------------------------------------------------- the shrine, in the south west glade
const STONE = [6, 24];
const SHRINE = [
  ["shrine-stone", 0, 0],
  ["shrine-stand-1", -2, -1],
  ["shrine-stand-2", 2, -1],
  ["shrine-stand-3", -2, 1],
  ["shrine-stand-4", 2, 1],
].map(([name, dx, dy]) => [name, STONE[0] + dx, STONE[1] + dy]);
for (const [name, x, y] of SHRINE) {
  map.set("collision", x, y, 1);
  map.add("service", x, y, { kind: "shrine" }, "markers", name);
}

// ------------------------------------------------- trees off the new roads and the glade
const TREES = [
  [[23, 21], [12, 27], "maple"],
  [
    [23, 26],
    [15, 27],
  ],
  [
    [11, 20],
    [10, 28],
  ],
  [[3, 25], [2, 28], "maple"],
  [
    [8, 25],
    [9, 24],
  ],
];
const all = map.objects("tree");
for (const [from, to, kind] of TREES) {
  const found = all.find((q) => q.x === from[0] && q.y === from[1]);
  if (!found) throw new Error(`no tree at ${from}`);
  map.move(found.o, ...to);
  if (kind && !found.o.properties.some((p) => p.name === "kind"))
    found.o.properties.push({ name: "kind", type: "string", value: kind });
}

// ------------------------------------------------- roads
const roads = new Mask(W, H);
const road = (width, seed, ...points) =>
  brush(roads, curve(points.map(([x, y]) => [x + 0.5, y + 0.5])), width, {
    wander: 0.2,
    seed,
  });
// From the house door down the west side, round the corner of the field and along between the fields.
road(
  2.1,
  3,
  ...[
    [6, 6],
    [6.4, 8],
    [7, 10.5],
    [6.6, 13],
    [5.6, 15.5],
    [6.2, 18],
  ],
  ...[
    [9, 19.6],
    [14, 19.6],
    [19, 18.6],
    [24, 18.5],
    [29, 19.5],
    [33, 18.4],
  ],
  ...[
    [33.6, 16],
    [34.6, 13.5],
    [36.4, 11],
    [37, 8.6],
    [36, 5.5],
    [34.5, 2.9],
  ],
  ...[
    [31, 2.6],
    [28.6, 1.6],
    [28, 0],
  ],
);
// The Beach road, through the gap in the south field.
road(
  2.2,
  5,
  [23.6, 19],
  [23.6, 21],
  [24.4, 23],
  [24.2, 25.4],
  [22.8, 27.4],
  [22, 29],
);
road(2.3, 13, [34, 16.2], [36.5, 17], [39, 17]);
road(1.6, 9, [36, 1], [35.6, 3]);
// A footpath from the lane to the shrine.
road(1.4, 15, [6.4, 18.5], [6.2, 21], [6, 22.4]);
for (let x = 21; x <= 23; x++) roads.set(x, 29);
for (let x = 27; x <= 29; x++) roads.set(x, 0);

const LANE = (x, y) =>
  (y >= 18 && y <= 20 && x >= 9 && x <= 33) ||
  (y >= 20 && y <= 26 && x >= 22 && x <= 25);
const keep = new Mask(W, H);
for (const cls of ["tree", "rock"])
  for (const { x, y } of map.objects(cls)) keep.set(x, y);
for (const { x, y } of map.objects("stump")) keep.rect(x, y, x + 1, y + 1);
const lane = new Mask(W, H);
let taken = 0;
for (const [x, y] of cells()) {
  const old = map.get("ground", x, y) === GROUND.path;
  const soil = map.get("soil", x, y);
  const want =
    roads.has(x, y) &&
    !map.blocked(x, y) &&
    !keep.has(x, y) &&
    (!soil || LANE(x, y));
  if (want) {
    // Field earth, as the tracks of the Standard farm and the Forest: it takes the soft outline.
    map.set("ground", x, y, GROUND.earth);
    lane.set(x, y);
    if (soil) {
      map.set("soil", x, y, 0);
      taken++;
    }
  } else if (old) map.set("ground", x, y, GROUND.grass);
  if (map.get("paths", x, y) && !want) map.set("paths", x, y, 0);
}

// The soil the roads took comes back in the holes of the south field.
const HOLES = [];
for (const [y, x0, x1] of [
  [22, 9, 15],
  [23, 9, 16],
  [21, 9, 15],
  [24, 10, 15],
  [23, 23, 23],
  [25, 9, 14],
  [22, 26, 28],
  [23, 26, 28],
  [24, 26, 27],
  [26, 11, 14],
])
  for (let x = x0; x <= x1; x++) HOLES.push([x, y]);
const marked = new Mask(W, H);
for (const cls of ["tree", "forage", "rock"])
  for (const { x, y } of map.objects(cls)) marked.set(x, y);
let back = taken;
for (const [x, y] of HOLES) {
  if (!back) break;
  if (map.get("soil", x, y) || map.blocked(x, y) || marked.has(x, y)) continue;
  if (lane.has(x, y)) continue;
  map.set("soil", x, y, 1);
  map.set("ground", x, y, GROUND.earth);
  back--;
}
if (back) {
  console.log(ascii(map), taken);
  throw new Error(`${back} soil tiles with no place`);
}

// The gates' own cells are the pale path, which runs on into the woods past the edge.
for (const e of map.objects("exit")) {
  const [w, h] = [e.o.width / 16, e.o.height / 16];
  if (!["forest", "delta", "hearthwell"].includes(e.o.name)) continue;
  for (let y = e.y; y < e.y + h; y++)
    for (let x = e.x; x < e.x + w; x++) map.set("ground", x, y, GROUND.path);
}

// Grass verges, so the lane shows between two fields of the same earth. They stay soil.
const verge = lane.grow(1);
for (const [x, y] of cells())
  if (
    map.get("soil", x, y) &&
    (verge.has(x, y) || (y > 14 && lane.has(x, y + 2)))
  )
    map.set("ground", x, y, GROUND.grass);

// The festival's notice sign, which drew nothing here.
map.scenery("signpost", 36, 14);

// ------------------------------------------------- the south gate: undergrowth, not crowns over the road
for (const x of [20, 24]) map.set("objects", x, 29, 0);
const PIECES = [
  ["foxglove", 20, 29],
  ["fern-medium", 24, 29],
];
for (const [art, x, y] of PIECES) {
  for (const [cx, cy] of [[x, y], ...footCells(art, x, y)])
    if (wasOpen.has(cx, cy))
      throw new Error(`${art} on open ground ${cx},${cy}`);
  map.scenery(art, x, y);
}

// ------------------------------------------------- checks
const closed = [...cells()].filter(
  ([x, y]) => wasOpen.has(x, y) && map.blocked(x, y),
);
if (closed.length !== SHRINE.length) throw new Error(`closed: ${closed}`);
if (count("soil") !== soilWas) throw new Error("soil");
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
console.log(`${closed.length} tiles closed, ${taken} soil tiles moved`);
console.log(ascii(map));
// Revision 2 has not been in the game yet: old saves take both passes at once.
if (!process.argv.includes("--dry")) await map.save({ sameRev: true });
