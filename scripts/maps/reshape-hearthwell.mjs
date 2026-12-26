// Hearthwell dressed (note 147, W2): a wood round the edges, fixed trees, gardens by the people who
// live there and lanterns along the streets. Lots, streets, square, river, doors, routes, stages and
// festivals are not moved: nothing is closed on a tile that anybody uses.
//
// A ONE TIME RECORD: `hearthwell.json` is the source (ADR 0014). It refuses a map that has scenery.
//   node scripts/maps/reshape-hearthwell.mjs <in-use.json> [--dry]
// `in-use.json` holds the tiles to keep open, as "x,y" lists: `walk` (every step of every villager's
// year), `fest` (festival spots, starts and marches) and `stage` (heart event marks and paths).
import { readFileSync } from "node:fs";
import { SCENERY_PIECES } from "../../src/core/scenery.ts";
import {
  GROUND,
  Mask,
  OBJECT,
  ascii,
  blob,
  flood,
  footCells,
  loadMap,
  noise,
  rng,
  tidy,
} from "./reshape-lib.mjs";

const map = loadMap("hearthwell");
if (map.objects("scenery", "markers").length)
  throw new Error("Hearthwell is dressed already: edit the map itself.");
const [W, H] = [map.w, map.h];
const random = rng(147);
const inUse = JSON.parse(readFileSync(process.argv[2], "utf8"));
const at = (list) => {
  const m = new Mask(W, H);
  for (const k of list) m.set(...k.split(",").map(Number));
  return m;
};
const before = flood(map, [3, 61], { trees: false });

// 1. What stays open.
const [walk, fest, stage] = [at(inUse.walk), at(inUse.fest), at(inUse.stage)];
// The wedding on the green (note 143 D8): its guests stand on named tiles, the floor between them open.
const guests = Object.values(
  JSON.parse(
    readFileSync(
      new URL("../../src/content/wedding-spots.json", import.meta.url),
    ),
  ).spots,
);
const [gx, gy] = [guests.map((g) => g[0]), guests.map((g) => g[1])];
fest.rect(
  Math.min(...gx) - 1,
  Math.min(...gy) - 1,
  Math.max(...gx) + 1,
  Math.max(...gy) + 1,
);
const road = map.mask((x, y) => map.get("paths", x, y) !== 0);
const water = map.mask((x, y) => map.get("ground", x, y) === GROUND.water);
const keep = new Mask(W, H).or(walk).or(fest).or(stage).or(road);
const lots = [];
for (const { o, x, y } of map.objects("region")) {
  const [w, h] = [o.width / 16, o.height / 16];
  if (/^lot-/.test(o.name)) lots.push([x, y, x + w - 1, y + h - 1]);
  if (/^(lot|behind|exit|bridge|broken)-|^(forecourt|cart-stop)$/.test(o.name))
    keep.rect(x, y, x + w - 1, y + h - 1);
}
for (const c of ["entry", "service", "exit"])
  for (const { o, x, y } of map.objects(c))
    keep.rect(
      x - 1,
      y - 1,
      x + Math.max(1, o.width / 16),
      y + Math.max(1, o.height / 16),
    );
// The festivals' own pieces, and a tile round them; `props` are the well, the stall and the fence.
const festive = new Mask(W, H);
for (const l of map.json.layers) {
  if (!l.properties?.some((p) => p.name === "when")) continue;
  if (l.data) l.data.forEach((v, i) => v && festive.set(i % W, (i / W) | 0));
  for (const o of l.objects ?? [])
    festive.set(Math.floor(o.x / 16), Math.floor(o.y / 16));
}
for (const { o, x, y } of map.objects("prop"))
  festive.rect(x, y, x + o.width / 16 - 1, y + o.height / 16 - 1);
keep.or(festive.grow(1));

const taken = new Mask(W, H);
const land = (x, y) =>
  map.get("ground", x, y) !== undefined &&
  !water.has(x, y) &&
  !map.blocked(x, y) &&
  map.get("objects", x, y) === 0;
const ok = (x, y) => land(x, y) && !keep.has(x, y) && !taken.has(x, y);
let made;
/** A crown (`half` columns to a side, `tall` rows) hides no road, house front or festival. */
const clearCrown = (x, y, half = 1, tall = 4) => {
  for (let dy = 0; dy < tall; dy++)
    for (let dx = -half; dx <= half; dx++) {
      const [cx, cy] = [x + dx, y - dy];
      if (made?.has(cx, cy)) return false;
      if (road.has(cx, cy) || fest.has(cx, cy) || festive.has(cx, cy))
        return false;
      if (lots.some(([a, b, c, d]) => cx >= a && cx <= c && cy >= b && cy <= d))
        return false;
    }
  return true;
};

// 2. The wood round the edges, deeper in the corners, with a rim that wanders.
const wood = new Mask(W, H);
const deep = (k, n, seed) => k + noise(n, seed * 9, 6, seed) * 4.5 - 1.5;
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++) {
    const west = x < deep(3, y, 3) && (y < 56 || y > 68);
    const north = y < deep(3, x, 4) && (x < 49 || (x > 63 && x < 72) || x > 97);
    const south = y > H - 1 - deep(3, x, 5) && (x < 27 || x > 38);
    if (west || north || south) wood.set(x, y);
    // Banks nobody can reach.
    if (!before.has(x, y) && land(x, y)) wood.set(x, y);
    if (y < 2 && x > 77) wood.set(x, y);
  }
blob(wood, 3, 3, 14, 10, { rough: 0.5, seed: 11 });
blob(wood, 30, 1, 9, 6, { rough: 0.5, seed: 12 });
blob(wood, 2, 104, 13, 9, { rough: 0.5, seed: 13 });
blob(wood, 48, 107, 10, 6, { rough: 0.5, seed: 14 });
blob(wood, 101, 5, 5, 9, { rough: 0.4, seed: 15 });
blob(wood, 1, 80, 7, 6, { rough: 0.4, seed: 16 });
tidy(wood);
const near = keep.grow(1.5);
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++)
    if (wood.has(x, y) && (!land(x, y) || near.has(x, y) || !clearCrown(x, y)))
      wood.set(x, y, 0);
// No crumbs left by the cutting.
tidy(wood, 1);
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++)
    if (wood.has(x, y) && (!land(x, y) || near.has(x, y))) wood.set(x, y, 0);
map.fill("objects", wood, OBJECT.tree);
map.fill("collision", wood, 1);
taken.or(wood);

// 3. Pieces. `put` refuses a tile in use; `lay` takes the nearest free one.
const log = [];
const put = (art, x, y, { flip = false } = {}) => {
  if (!(art in SCENERY_PIECES)) throw new Error(`no piece ${art}`);
  const cells = footCells(art, x, y);
  if (!cells.every(([cx, cy]) => ok(cx, cy))) return false;
  if (!cells.length && (!land(x, y) || taken.has(x, y))) return false;
  map.scenery(art, x, y, { flip });
  for (const [cx, cy] of cells) taken.set(cx, cy);
  if (!cells.length) taken.set(x, y);
  return true;
};
const lay = (art, x, y, opts = {}) => {
  const { reach = 2, crown } = opts;
  const spots = [];
  for (let dy = -reach; dy <= reach; dy++)
    for (let dx = -reach; dx <= reach; dx++)
      spots.push([Math.hypot(dx, dy), x + dx, y + dy]);
  spots.sort((a, b) => a[0] - b[0]);
  for (const [, cx, cy] of spots)
    if ((!crown || clearCrown(cx, cy, ...crown)) && put(art, cx, cy, opts))
      return true;
  log.push(`no room: ${art} ${x},${y}`);
  return false;
};
const tree = (kind, x, y, reach = 2) =>
  lay(`tree-${kind}`, x, y, { reach, crown: [1, 4], flip: random() < 0.5 });
/** A run of one tile pieces, broken where a tile is in use, each stretch with its own ends. */
const run = (set, x0, x1, y) => {
  const stretches = [];
  for (let x = x0; x <= x1; x++) {
    if (!ok(x, y)) continue;
    const last = stretches.at(-1);
    if (last?.at(-1) === x - 1) last.push(x);
    else stretches.push([x]);
  }
  for (const s of stretches.filter((s) => s.length > 2))
    for (const x of s) {
      const mid = set === "garden-fence" ? "mid" : x % 2 ? "a" : "b";
      put(
        `${set}-${x === s[0] ? "left" : x === s.at(-1) ? "right" : mid}`,
        x,
        y,
      );
    }
  if (stretches.length !== 1) log.push(`${set} ${x0}-${x1},${y} broken`);
};

// The great oak: the square's green is walked over in every heart event there, and holds the
// ribbon pole, the feast tree and the fire, so it stands at the south edge of the square.
lay("giant-oak", 66, 84, { reach: 3, crown: [3, 7] });

// Fences, hedges and walls first, so that the rest goes round them.
run("garden-fence", 5, 9, 55);
run("garden-fence", 12, 16, 55);
run("garden-wall", 36, 38, 67);
run("garden-hedge", 37, 43, 48);
run("garden-fence", 47, 51, 47);
run("garden-fence", 90, 97, 50);
run("garden-fence", 89, 92, 74);
run("garden-hedge", 19, 24, 53);
run("garden-hedge", 78, 83, 26);
run("garden-hedge", 91, 96, 26);

// Lanterns, before the gardens take the verges.
const LAMPS = [
  // Cart road, bridge and square.
  [9, 59],
  [20, 58],
  [29, 58],
  [36, 63],
  [44, 63],
  [54, 63],
  [64, 74],
  [84, 65],
  [84, 74],
  [95, 63],
  [107, 64],
  // North street.
  [18, 43],
  [31, 43],
  [40, 47],
  [54, 48],
  [64, 43],
  [71, 47],
  [85, 43],
  // Healer lane, sawmill, south street.
  [44, 74],
  [38, 88],
  [46, 93],
  [55, 88],
  [64, 88],
  // West avenue and the way south.
  [35, 53],
  [35, 71],
  [30, 82],
  [28, 97],
  [36, 104],
  // Island avenue, the hall, both mountain roads.
  [85, 22],
  [90, 31],
  [85, 38],
  [85, 53],
  [79, 20],
  [95, 20],
  [71, 5],
  [57, 5],
  [53, 15],
  [51, 34],
];
for (const [x, y] of LAMPS)
  lay("cove-lantern", x, y, { reach: 2, flip: road.has(x - 1, y) });

// 4. Gardens, by who lives there (note 126).
const GARDENS = [
  // The library: a dwarf's reading corner, all of stone.
  ["waymark-stone", 17, 41],
  ["stone-bench", 21, 49],
  ["stone-bench", 26, 49],
  ["carved-stone-star", 19, 51],
  ["flower-tub", 23, 49],
  ["bush-small-a", 28, 50],
  // The young pair: vegetables and firewood behind the burrow.
  ["veg-bed-b", 33, 36],
  ["timber-props", 38, 36],
  // The smith: stone and timber waiting.
  ["cut-blocks-small", 43, 34],
  ["stone-stack", 47, 34],
  // The hatter's flowers, for the hats, and the store's vegetables.
  ["flower-bed-b", 37, 50],
  ["flower-bed-a", 41, 50],
  ["veg-bed-a", 48, 49],
  ["flower-tub", 51, 49],
  ["camp-bench", 44, 49],
  // The healer's herbs, behind a wall.
  ["herb-bed", 37, 69],
  ["flower-bed-a", 42, 69],
  ["herb-bed", 37, 72],
  ["flower-bed-a", 42, 72],
  ["stone-bench", 39, 74],
  // The carpenter's timber.
  ["timber-props", 38, 81],
  ["timber-props", 38, 84],
  ["log-side", 38, 86],
  ["old-stump", 36, 80],
  ["old-stump", 44, 96],
  ["old-stump", 40, 98],
  ["log-side", 51, 96],
  // The gardener's beds, and the inn's kitchen garden.
  ["flower-bed-a", 69, 53],
  ["flower-bed-b", 70, 48],
  ["veg-bed-a", 74, 48],
  ["veg-bed-b", 78, 48],
  ["veg-bed-a", 82, 48],
  // The retired pair and the grandchild.
  ["veg-bed-a", 91, 53],
  ["flower-bed-b", 95, 52],
  ["camp-bench", 92, 49],
  ["flower-bed-a", 91, 64],
  ["flower-tub", 97, 64],
  // The Outpost's travellers.
  ["signpost", 106, 65],
  ["camp-bench", 105, 70],
  ["log-side", 98, 73],
  // The hall: what is left of the kingdom.
  ["stone-bench", 83, 21],
  ["stone-bench", 92, 21],
  ["carved-stone-leaf", 98, 11],
  ["carved-stone-slab", 70, 13],
  ["boulder-medium", 100, 14],
  // The square and the green.
  ["flower-tub", 86, 69],
  ["flower-bed-a", 84, 63],
  ["flower-tub", 63, 78],
  ["stone-bench", 74, 82],
  ["stone-bench", 86, 79],
  ["flower-bed-b", 81, 85],
  ["camp-bench", 86, 84],
  ["camp-bench", 92, 89],
  ["flower-tub", 91, 84],
  ["flower-bed-a", 73, 97],
  // The farm road and the west lawn.
  ["signpost", 28, 64],
  ["camp-bench", 22, 71],
  ["boulder-medium", 8, 70],
  ["boulder-large", 24, 80],
  ["log-side", 20, 88],
];
for (const [art, x, y] of GARDENS) lay(art, x, y, { reach: 2 });

// Nothing made is hidden behind a crown.
made = new Mask(W, H).or(taken);
wood.each((x, y) => made.set(x, y, 0));

// 5. Trees. The avenue pairs and lone oaks of note 77 keep their places as standing trees.
for (const { o, x, y } of map.objects("tree")) {
  map.remove("markers", (q) => q === o);
  const birch = x > 80 || (x < 30 && random() < 0.4);
  tree(birch ? "birch" : "oak", x, y, 1);
}
// The orchard by the farm road, west of the library.
for (const [j, y] of [42, 47, 52].entries())
  for (const x of [6, 10, 14])
    lay((j + x) % 3 ? "tree-apple" : "tree-cherry", x + (j % 2), y, {
      reach: 1,
      crown: [1, 5],
    });
// Loose groups, thinner toward the houses.
const GROVES = [
  // North west, on the way to the mountain.
  [["oak", "birch", "oak", "pine"], 24, 16, 15, 11, 15],
  [["oak", "birch"], 43, 22, 6, 9, 7],
  // West and south lawns.
  [["oak", "birch", "yew"], 14, 76, 11, 7, 9],
  [["oak", "oak", "birch", "pine"], 17, 94, 11, 9, 14],
  [["birch", "oak"], 45, 100, 8, 4, 7],
  // The island: behind the houses, by the hall, along the avenue.
  [["birch", "oak"], 69, 27, 6, 13, 12],
  [["oak", "yew"], 81, 33, 3, 9, 4],
  [["oak", "birch", "pine"], 100, 29, 6, 15, 14],
  [["yew", "oak"], 100, 18, 5, 5, 4],
  // Round the green.
  [["oak", "birch"], 98, 86, 6, 8, 8],
  [["birch", "oak"], 82, 96, 12, 2, 4],
];
const standing = [];
for (const [kinds, cx, cy, rx, ry, n] of GROVES)
  for (let k = 0, tries = 0; k < n && tries < 900; tries++) {
    const [a, r] = [random() * 7, Math.sqrt(random())];
    const x = Math.round(cx + Math.cos(a) * r * rx);
    const y = Math.round(cy + Math.sin(a) * r * ry);
    // Two or three together, then a gap.
    const gap = random() < 0.6 ? 2.1 : 5.2;
    if (standing.some(([p, q]) => Math.hypot(p - x, q - y) < gap)) continue;
    if (!clearCrown(x, y) || near.has(x, y)) continue;
    if (!put(`tree-${kinds[k % kinds.length]}`, x, y)) continue;
    standing.push([x, y]);
    k++;
  }
for (const [x, y] of [
  [66, 9],
  [102, 73],
  [96, 97],
])
  lay("willow-small", x, y, { reach: 3, crown: [2, 5] });

// 6. Undergrowth: along the wood's rim, at the feet of the trees and the banks, a little in the open.
const LOW = ["fern-small", "grass-tuft", "alpine-flowers", "grass-tuft"];
const HIGH = [
  "bush-small-a",
  "bush-small-b",
  "bush-a",
  "bush-b",
  "boulder-small",
];
const rim = wood.grow(2.5);
const bank = water.grow(1.5);
const trunks = new Mask(W, H);
for (const [x, y] of standing) trunks.set(x, y);
const foot = trunks.grow(2.3);
const pick = (list) => list[Math.floor(random() * list.length)];
for (let y = 1; y < H - 1; y++)
  for (let x = 1; x < W - 1; x++) {
    if (!before.has(x, y) || keep.has(x, y) || taken.has(x, y)) continue;
    const r = random();
    const [low, high] = rim.has(x, y)
      ? [0.1, 0.05]
      : foot.has(x, y)
        ? [0.1, 0.02]
        : bank.has(x, y)
          ? [0.07, 0.02]
          : [0.018, 0.004];
    if (r < high) put(pick(HIGH), x, y);
    else if (r < high + low) put(pick(LOW), x, y);
  }
// Reeds in the water, in patches along the banks, clear of the bridges and the mill.
const dock = keep.grow(3);
for (let y = 2; y < H - 2; y++)
  for (let x = 1; x < W - 1; x++) {
    if (!water.has(x, y) || dock.has(x, y) || (x > 53 && y > 78 && y < 90))
      continue;
    const shore = [
      [1, 0],
      [-1, 0],
      [0, -1],
    ].some(([dx, dy]) => !water.has(x + dx, y + dy, 1));
    if (shore && noise(x, y, 5, 21) > 0.62 && random() < 0.6)
      map.add(
        "scenery",
        x,
        y,
        { art: pick(["reeds-a", "reeds-b", "reeds-c"]) },
        "markers",
        "reeds",
      );
  }

// A tile or two shut in by the wood is filled, so that nobody and no forage lands there.
const open = flood(map, [3, 61], { trees: false });
before.each((x, y) => {
  if (!open.has(x, y) && !map.blocked(x, y)) put("bush-small-a", x, y);
});

// 7. Nothing may be cut off, and no route closed.
const after = flood(map, [3, 61], { trees: false });
const lost = [];
let closed = 0;
before.each((x, y) => {
  if (after.has(x, y)) return;
  closed++;
  if (!map.blocked(x, y)) lost.push([x, y]);
});
for (const [name, m] of Object.entries({ walk, fest, stage }))
  m.each((x, y) => {
    if (before.has(x, y) && !after.has(x, y))
      log.push(`${name} ${x},${y} shut`);
  });
console.log(ascii(map));
console.log(log.join("\n"));
console.log(
  `closed ${closed} (wood ${[...wood.data].filter((v, i) => v && before.data[i]).length}), cut off ${lost.length}`,
  lost.slice(0, 20).join(" "),
  `scenery ${map.objects("scenery", "markers").length}`,
);
if (!process.argv.includes("--dry")) await map.save();
