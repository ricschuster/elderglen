// Hearthwell, second pass (note 147, W2b): the single trees of the north west lawn gathered into clumps
// with open glades between them. A ONE TIME RECORD: the map is the source (ADR 0014).
//   node scripts/maps/reshape-hearthwell-2.mjs [--dry]
import { SCENERY_PIECES } from "../../src/core/scenery.ts";
import { ascii, flood, footCells, loadMap, rng } from "./reshape-lib.mjs";

const map = loadMap("hearthwell");
const random = rng(148);
const art = (o) => o.properties?.find((p) => p.name === "art")?.value;
const LOW = /^(fern|grass-tuft|alpine-flowers|bush|boulder-small)/;
const lawn = (x, y) =>
  x >= 5 && x <= 48 && y >= 7 && y <= 33 && !(x > 42 && y > 29);
const old = map
  .objects("scenery", "markers")
  .filter(({ o, x, y }) => lawn(x, y) && /^tree-/.test(art(o)));
if (old.some(({ o }) => o.name === "clump")) throw new Error("Done already.");
const before = flood(map, [3, 61], { trees: false });
for (const { o, x, y } of map.objects("scenery", "markers")) {
  if (!lawn(x, y) || !(/^tree-/.test(art(o)) || LOW.test(art(o)))) continue;
  for (const [cx, cy] of footCells(art(o), x, y))
    map.set("collision", cx, cy, 0);
  map.remove("markers", (q) => q === o);
}
const free = (x, y) =>
  lawn(x, y) &&
  !map.blocked(x, y) &&
  !map.get("objects", x, y) &&
  !map.get("paths", x, y);
const used = new Set();
const put = (piece, x, y) => {
  if (!(piece in SCENERY_PIECES)) throw new Error(piece);
  if (!free(x, y) || used.has(`${x},${y}`)) return false;
  used.add(`${x},${y}`);
  map.scenery(piece, x, y, { flip: random() < 0.5 });
  return true;
};
// Each clump by hand: its middle, and its trees from there. Crowns touch, trunks stand 2 to 3 apart.
const CLUMPS = [
  // On the edge of the deep corner wood.
  [15, 14, "oak -3,0 oak 0,-2 birch 2,1 oak -1,3 birch 4,-1"],
  // The big one in the middle, pines at its heart.
  [
    30,
    18,
    "oak -3,1 pine 0,-1 oak 3,0 birch -1,3 pine 1,2 oak -5,-1 birch 5,2",
  ],
  // By the mountain road.
  [44, 13, "birch 0,0 birch 2,2 oak -2,1"],
  [44, 26, "oak 0,0 oak 2,-2 birch -2,-1 birch 1,3"],
  // Above the library and the orchard.
  [11, 28, "oak -2,-1 oak 1,0 birch 3,-2 birch -1,3"],
  [24, 31, "birch 0,0 oak 2,-1"],
];
let count = 0;
const feet = [];
for (const [cx, cy, list] of CLUMPS)
  for (const [, kind, dx, dy] of list.matchAll(/(\w+) (-?\d+),(-?\d+)/g)) {
    const [x, y] = [cx + Number(dx), cy + Number(dy)];
    if (!put(`tree-${kind}`, x, y)) throw new Error(`no room ${x},${y}`);
    feet.push([x, y]);
    count++;
  }
// Undergrowth at their feet and along the wood; the glades keep a few flowers.
const pick = (list) => list[Math.floor(random() * list.length)];
for (let y = 7; y <= 33; y++)
  for (let x = 5; x <= 48; x++) {
    if (!before.has(x, y)) continue;
    const foot = feet.some(([a, b]) => Math.hypot(a - x, b - y) < 2.3);
    const rim = [-2, -1, 1, 2].some(
      (d) =>
        map.get("objects", x + d, y) === 6 ||
        map.get("objects", x, y + d) === 6,
    );
    const r = random();
    if (r < (foot ? 0.07 : rim ? 0.05 : 0))
      put(pick(["bush-small-a", "bush-a", "bush-small-b"]), x, y);
    else if (r < (foot ? 0.24 : rim ? 0.15 : 0.012))
      put(pick(["fern-small", "grass-tuft", "alpine-flowers"]), x, y);
  }
const after = flood(map, [3, 61], { trees: false });
let lost = 0;
before.each((x, y) => {
  if (!after.has(x, y) && !map.blocked(x, y)) lost++;
});
console.log(ascii(map).split("\n").slice(0, 38).join("\n"));
console.log(`trees ${old.length} before, ${count} now, cut off ${lost}`);
if (!process.argv.includes("--dry")) await map.save({ sameRev: true });
