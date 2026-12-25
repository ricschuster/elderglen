// The Forest's festivals in their own pictures (note 147, W1): the Seedswap Fair and Frostday
// get `scenery` markers on their marker layers, with the cells they block on their collision
// layers, in place of the plain wall tiles of note 82; `ground-frostday` is marked as ice.
//
// A ONE TIME RECORD, like `reshape-forest.mjs`: `forest.json` is the source (ADR 0014). It
// refuses to run on a map that has festival scenery.
//   node scripts/maps/festivals-forest.mjs [--dry]
import { readFileSync } from "node:fs";
import { SCENERY_PIECES } from "../../src/core/scenery.ts";
import { flood, footCells, loadMap } from "./reshape-lib.mjs";

const map = loadMap("forest");
if (map.objects("scenery", "markers-frostday").length) {
  console.error("The festivals are dressed already: edit forest.json itself.");
  process.exit(1);
}
const spots = JSON.parse(
  readFileSync(
    new URL("../../src/content/festival-spots.json", import.meta.url),
  ),
).festivals;

/** `[art, x, y]`, and `true` for a mirrored one. */
const FAIR = [
  ["seed-stall", 75, 16],
  ["camp-bench", 70, 18],
  // Bunting behind the stall, on the green's north side.
  ...[69, 73, 77, 81].map((x) => ["bunting-post", x, 12]),
  ...[71, 75, 79].map((x) => ["bunting", x, 12]),
  // The way in from the farmstead road, and the one from the lake path.
  ["fair-arch", 75, 36],
  ["flower-tub", 72, 34],
  ["flower-tub", 78, 34],
  ["fair-board", 79, 36],
  ["bunting-post", 66, 34],
  ["bunting", 68, 34],
  ["bunting-post", 70, 34],
  ...[80, 84].map((x) => ["bunting-post", x, 34]),
  ["bunting", 82, 34],
  // Lamps for the evening: by the arch and the stall.
  ...[
    [71, 34],
    [79, 34],
    [73, 16],
    [78, 16],
  ].map(([x, y]) => ["cove-lantern", x, y]),
  // Round the stall.
  ["seedling-crates", 72, 14],
  ["seed-sacks", 79, 15],
  // West and east of the hunt's ground, a table each.
  ["swap-table-b", 71, 24],
  ["seed-baskets", 73, 24],
  ["flower-tub", 68, 22],
  ["swap-table", 80, 24],
  ["seedling-crate", 83, 21],
  ["flower-tub", 83, 25],
  ["seedling-cart", 81, 29],
  ["seedling-crates", 83, 18],
];
const HOLES = spots.frostday.holes;
const FROST = [
  ...HOLES.map(([x, y], i) => [`ice-hole-${"ab"[(i + (i >> 2)) % 2]}`, x, y]),
  ["frost-counter", 58, 36],
  ["camp-bench", 40, 37],
  // Along the east shore, beside the path to the jetty.
  ["snowman-a", 64, 19],
  ["snowman-b", 65, 22],
  ["snowman-a", 66, 26, true],
  ["snowman-b", 66, 30, true],
  // The south shore: the judging, the prizes, warm places.
  ["fish-scale", 56, 32],
  ["prize-table", 63, 34],
  ["brazier-lit", 46, 39],
  ["brazier-lit", 61, 39],
  ["rope-rail", 41, 34],
  ["rope-rail-end", 43, 34],
  ["rope-rail", 53, 35],
  ["rope-rail-end", 55, 35],
  ["snow-lantern", 45, 35],
  ["snow-lantern", 52, 35],
  ["cove-lantern", 38, 35],
  ["cove-lantern", 61, 34],
  ["sledge", 36, 34, true],
  ["wood-sledge", 36, 39],
  ...[48, 52, 56].map((x) => ["bunting-post", x, 40]),
  ...[50, 54].map((x) => ["bunting", x, 40]),
  ["bunting-post", 66, 34],
  ["bunting", 68, 34],
  ["bunting-post", 70, 34],
  // Out on the ice.
  ["ice-carving", 48, 28],
  ["ice-stool", 43, 23],
  ["ice-stool", 47, 23],
  ["ice-stool", 55, 23],
  ["ice-stool", 52, 27, true],
  ["brazier-lit", 57, 20],
  ["brazier-lit", 39, 27],
  ["sledge", 60, 25],
  ["snow-lantern", 45, 18],
  ["snow-lantern", 51, 18],
  ["snow-lantern", 38, 23],
  ["snow-lantern", 59, 31],
  ["snow-lantern", 44, 28],
  ["snow-lantern", 52, 24],
];

const key = (x, y) => `${x},${y}`;
/** Cells to keep free, and cells whose sight a tall picture must not take. */
function freeOf(f) {
  const free = new Set([...Object.values(f.spots), ...f.starts].map(String));
  const seen = new Set();
  for (const p of [...(f.hunt?.odd ?? []), ...(f.hunt?.even ?? [])]) {
    free.add(String(p));
    seen.add(String(p));
  }
  for (const [x, y] of f.holes ?? []) {
    seen.add(key(x, y));
    for (const [dx, dy] of [
      [1, 0],
      [-1, 0],
      [0, 1],
      [0, -1],
    ])
      free.add(key(x + dx, y + dy));
  }
  return { free, seen };
}

const problems = [];
function dress(id, pieces) {
  const layer = `markers-${id}`;
  const block = `collision-${id}`;
  map.json.layers = map.json.layers.filter((l) => l.name !== `objects-${id}`);
  map.layer(block).data.fill(0);
  for (const [x, y] of spots[id].holes ?? []) map.set(block, x, y, 1);
  const { free, seen } = freeOf(spots[id]);
  const things = ["tree", "rock", "twig", "weed", "forage", "scenery"]
    .flatMap((c) => map.objects(c, "markers"))
    .filter(
      ({ o }) => !(o.name in SCENERY_PIECES) || footCells(o.name, 0, 0)[0],
    );
  for (const [art, x, y, flip] of pieces) {
    const cells =
      art === "fair-arch"
        ? [
            [x - 2, y],
            [x + 2, y],
          ]
        : footCells(art, x, y);
    for (const [cx, cy] of cells) {
      if (map.get(block, cx, cy) || map.blocked(cx, cy) !== onLake(id, cx, cy))
        problems.push(`${id}: ${art} ${x},${y} stands on ${cx},${cy}`);
      if (free.has(key(cx, cy)))
        problems.push(`${id}: ${art} ${x},${y} takes ${cx},${cy}`);
      if (things.some((t) => t.x === cx && t.y === cy))
        problems.push(`${id}: ${art} ${x},${y} on a thing at ${cx},${cy}`);
      map.set(block, cx, cy, 1);
    }
    const { size, flat } = SCENERY_PIECES[art];
    if (!flat && !/^bunting$|arch/.test(art))
      for (const s of seen) {
        const [sx, sy] = s.split(",").map(Number);
        const mid = cells.length ? cells[0][0] + cells.length / 2 : x + 0.5;
        if (sy < y && sy + 0.5 > y + 1 - size[1] / 16)
          if (Math.abs(sx + 0.5 - mid) < size[0] / 32)
            problems.push(`${id}: ${art} ${x},${y} hides ${s}`);
      }
    map.scenery(art, x, y, { flip, layer, block });
  }
}
/** Whether a cell is ordinary water that the festival freezes. */
const onLake = (id, x, y) =>
  id === "frostday" && map.get("collision-lake-frostday", x, y) !== 0;

dress("seedswap-fair", FAIR);
dress("frostday", FROST);
const ice = map.layer("ground-frostday");
ice.properties.push({ name: "surface", type: "string", value: "ice" });

// The fair's ground is mown: undergrowth there would stand before packets and props.
const quiet = map.layer("quiet-seedswap-fair");
for (const { o, x, y } of map.objects("scenery", "markers"))
  if (x >= 68 && x <= 84 && y >= 12 && y <= 36) {
    if (footCells(o.name, x, y).length)
      problems.push(
        `${o.name} at ${x},${y} blocks: it needs a collision layer`,
      );
    map.remove("markers", (q) => q === o);
    quiet.objects.push(o);
  }

for (const id of ["seedswap-fair", "frostday"]) {
  const solid = map.mask((x, y) =>
    map.json.layers.some(
      (l) =>
        l.name.startsWith("collision") &&
        l.data[y * map.w + x] &&
        !l.properties?.some(
          (p) =>
            (p.name === "when" && p.value !== `festival-${id}`) ||
            (p.name === "unless" && p.value === `festival-${id}`),
        ),
    ),
  );
  const walk = flood(map, [73, 116], { solid });
  const f = spots[id];
  for (const [x, y] of [
    ...Object.values(f.spots),
    ...f.starts,
    ...(f.hunt?.odd ?? []),
    ...(f.hunt?.even ?? []),
  ])
    if (!walk.has(x, y)) problems.push(`${id}: no way to ${x},${y}`);
}
console.log(problems.join("\n") || "no problems");
if (!process.argv.includes("--dry") && !problems.length)
  await map.save({ sameRev: true });
