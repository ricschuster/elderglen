// Hearthwell's own festivals and the hall's Midwinter Feast in their own pictures (note 147, A6c):
// `scenery` markers on the festivals' marker layers and the cells they block on their collision
// layers, in place of the plain wall tiles of note 82. The method of `festivals-forest.mjs`.
//
// A ONE TIME RECORD: `hearthwell.json` and `hall.json` are the source (ADR 0014). A festival
// that is dressed already is refused.
//   node scripts/maps/festivals-hearthwell.mjs <festival> [--dry]
import { readFileSync } from "node:fs";
import { SCENERY_PIECES } from "../../src/core/scenery.ts";
import { flood, footCells, loadMap } from "./reshape-lib.mjs";

const range = (from, to, step) =>
  Array.from(
    { length: Math.floor((to - from) / step) + 1 },
    (_, i) => from + i * step,
  );
/** Posts every four tiles from `x0` to `x1` on row `y`, and `art` hung between them. */
const strung = (art, x0, x1, y) => [
  ...range(x0, x1, 4).map((x) => ["bunting-post", x, y]),
  ...range(x0 + 2, x1 - 2, 4).map((x) => [art, x, y]),
];

/** `[art, x, y]`, and `true` for a mirrored one. */
const DRESS = {
  "hat-parade": [
    ["hat-counter", 74, 65],
    ["hat-mirror", 76, 65],
    ["hat-stand-a", 72, 65],
    ["hat-stand-b", 79, 70],
    ["camp-bench", 77, 67],
    // The pole on the square's green, tubs round it.
    ["ribbon-pole", 74, 73],
    ["flower-tub", 72, 73],
    ["flower-tub", 76, 73],
    // The turn of the march, and the square's mouth.
    ["parade-standard", 47, 62],
    ["parade-standard", 63, 66, true],
    // South of the street's west half, and of the square.
    ...strung("bunting", 45, 53, 65),
    ...strung("bunting", 70, 82, 78),
  ],
  "cake-day": [
    ["cake-table-left", 18, 62],
    ["cake-table-middle", 22, 62],
    ["cake-table-right", 27, 62],
    ["camp-bench", 31, 61],
    ["costume-stall", 33, 61],
    ["cake-board", 13, 61],
    ["flower-tub", 15, 61],
    ["flower-tub", 35, 61],
    ...strung("bunting", 12, 24, 59),
    // Over the way that comes up from the south.
    ...strung("bunting", 30, 34, 67),
    ["flower-tub", 29, 66],
  ],
  "midwinter-feast": [
    ["feast-table-west", 68, 65],
    ["feast-table-east", 75, 65],
    // The tree on the square's green, the gifts under it.
    ["feast-tree", 73, 73],
    ["gift-pile", 71, 73],
    ["gift-pile", 75, 73, true],
    ["feast-cauldron", 80, 64],
    ["bonfire-lit", 78, 72],
    ["brazier-lit", 64, 66],
    ["brazier-lit", 79, 67],
    ["snow-lantern", 67, 73],
    ["snow-lantern", 81, 74],
    ...strung("lantern-string", 65, 77, 63),
    ...strung("bunting", 70, 82, 78),
  ],
  "night-market": [
    ["market-lanterns", 66, 65],
    ["market-curios", 70, 65],
    ["market-trader", 74, 65],
    ["market-hats", 77, 69],
    ...strung("lantern-string", 65, 77, 63),
    ["cove-lantern", 80, 63],
    // The pier: the planks, the keeper's post, the lanterns to float.
    ["market-pier", 62, 69],
    ["pier-booth", 63, 64],
    ["lantern-basket", 63, 70],
    ["float-lantern-a", 60, 67],
    ["float-lantern-b", 59, 70],
    ["float-lantern-c", 61, 73],
    ["float-lantern-b", 58, 65],
    ["float-lantern-a", 59, 76],
    // A fire on the square's green to warm up at.
    ["bonfire-lit", 73, 72],
    ["camp-bench", 70, 72],
    ["camp-bench", 75, 72],
    ["snow-lantern", 66, 73],
    ["snow-lantern", 79, 73],
  ],
  "midwinter-feast-hall": [
    // On the hall's own Long Table, from end to end.
    ["hall-spread-a", 15, 12],
    ["hall-candles", 18, 12],
    ["hall-spread-b", 21, 12],
    ["hall-candles", 24, 12],
    ["hall-pudding", 26, 12],
    ["hall-candles", 28, 12, true],
    ["hall-spread-b", 31, 12, true],
    ["hall-candles", 34, 12, true],
    ["hall-spread-a", 37, 12, true],
    // Evergreen on the walls and either side of the way to the hearth.
    ...[12, 16, 20, 32, 36, 40].map((x) => ["hall-garland", x, 4]),
    ["hall-tree", 23, 6],
    ["hall-tree", 30, 6],
    ["hall-mantel", 26, 1],
    ["hall-wreath", 35, 5],
    ["hall-wreath", 14, 5],
  ],
};
/** The marker and collision layers a festival is spread over; the first of each takes the scenery. */
const PARTS = { "night-market": ["night-market", "night-market-pier"] };
const KEY = { "midwinter-feast-hall": "midwinter-feast@hall" };

const id = process.argv[2];
const pieces = DRESS[id];
if (!pieces)
  throw new Error(`name a festival: ${Object.keys(DRESS).join(", ")}`);
const map = loadMap(id === "midwinter-feast-hall" ? "hall" : "hearthwell");
const parts = PARTS[id] ?? [id];
const layer = `markers-${id}`;
const block = `collision-${id}`;
if (map.objects("scenery", layer).length)
  throw new Error(`${id} is dressed already: edit the map itself.`);

const f = JSON.parse(
  readFileSync(
    new URL("../../src/content/festival-spots.json", import.meta.url),
  ),
).festivals[KEY[id] ?? id];
const problems = [];
const need = [...Object.values(f.spots), ...f.starts, ...(f.keepClear ?? [])];
const free = new Set(need.map(String));
const key = (x, y) => `${x},${y}`;

const gone = parts.flatMap((p) => [`objects-${p}`, `ground-${p}`]);
map.json.layers = map.json.layers.filter((l) => !gone.includes(l.name));
for (const p of parts) map.layer(`collision-${p}`).data.fill(0);
const things = ["tree", "rock", "twig", "weed", "forage"].flatMap((c) =>
  map.objects(c, "markers"),
);
for (const [art, x, y, flip] of pieces) {
  if (!(art in SCENERY_PIECES)) throw new Error(`no piece ${art}`);
  for (const [cx, cy] of footCells(art, x, y)) {
    const at = `${id}: ${art} ${x},${y} on ${cx},${cy}`;
    if (map.get(block, cx, cy) || map.blocked(cx, cy))
      problems.push(`${at}, which is closed`);
    if (free.has(key(cx, cy))) problems.push(`${at}, which must stay free`);
    if (things.some((t) => t.x === cx && t.y === cy))
      problems.push(`${at}, where something grows`);
  }
  map.scenery(art, x, y, { flip, layer, block });
}

// What a visitor needs is in reach from the way in, and so is every door and exit.
const solid = map.mask((x, y) =>
  map.json.layers.some(
    (l) =>
      l.name.startsWith("collision") &&
      l.data[y * map.w + x] &&
      !l.properties?.some(
        (p) =>
          (p.name === "when" && p.value !== `festival-${parts[0]}`) ||
          (p.name === "unless" && p.value === `festival-${parts[0]}`),
      ),
  ),
);
const from = map.id === "hall" ? f.starts[0] : [3, 61];
const walk = flood(map, from, { solid });
const usual = flood(map, from);
for (const [x, y] of need)
  if (!walk.has(x, y) && usual.has(x, y))
    problems.push(`${id}: no way to ${x},${y}`);
const seat = (x, y) =>
  [
    [0, 0],
    [1, 0],
    [-1, 0],
    [0, 1],
    [0, -1],
  ].map(([dx, dy]) => [x + dx, y + dy]);
for (const cls of ["exit", "entry", "service"])
  for (const { o, x, y, layer: on } of map.objects(cls))
    if (on === "markers" || on.endsWith(id) || on.endsWith(`${id}-pier`)) {
      const near = (m) => seat(x, y).some(([cx, cy]) => m.has(cx, cy));
      if (!near(walk) && near(usual))
        problems.push(`${id}: no way to the ${cls} ${o.name}`);
    }
console.log(problems.join("\n") || "no problems");
if (!process.argv.includes("--dry") && !problems.length)
  await map.save({ sameRev: true });
