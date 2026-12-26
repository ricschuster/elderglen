// The Quarry reshaped (note 147, package M3): an old open pit. Benches of grey rock step down from
// the camp to a working floor, and from there to the drowned cut at the bottom.
//
// A ONE TIME RECORD. The committed `src/content/maps/quarry.json` is the source (ADR 0014): change
// the map there or in Tiled from now on. The script refuses to run on a map that has scenery.
// It ran on the map as of commit f7ccb98fa: node scripts/maps/reshape-quarry.mjs [--dry] [--ascii]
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

const map = loadMap("quarry");
if (map.objects("scenery").length > 0) {
  console.error("The Quarry is reshaped already: edit quarry.json itself.");
  process.exit(1);
}
const [W, H] = [map.w, map.h];
const random = rng(1478);
const START = [3, 22];
const mask = () => new Mask(W, H);

// ---------------------------------------------------------------- what stays as it is
const tent = mask().rect(10, 7, 12, 9);
const pads = mask()
  .rect(6, 5, 13, 10)
  .rect(28, 12, 35, 17)
  .rect(46, 26, 53, 31);
/** Where the heart events stand and walk: every mark, and the straight lines of every path. */
const stage = mask();
for (const o of map.layer("stage").objects) {
  if (o.class === "event-area") continue;
  const at = (p) => [
    Math.floor((o.x + p.x) / 16),
    Math.floor((o.y + p.y) / 16),
  ];
  const line = (o.polyline ?? [{ x: 0, y: 0 }]).map(at);
  line.forEach(([x, y], i) => {
    const [px, py] = line[Math.max(0, i - 1)];
    stage.rect(
      Math.min(x, px),
      Math.min(y, py),
      Math.max(x, px),
      Math.max(y, py),
    );
  });
}
/** Ground that stays open and clear. */
const open = mask().or(pads).or(stage).rect(3, 21, 5, 23).rect(20, 20, 23, 20);
for (const { x, y } of map.objects("entry"))
  open.rect(x - 1, y - 1, x + 1, y + 1);
open.minus(tent);
open.minus(mask().rect(0, 0, 2, H));

// ---------------------------------------------------------------- clear the old shapes
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++) {
    map.set("ground", x, y, GROUND.earth);
    map.set("paths", x, y, 0);
    if (tent.has(x, y)) continue;
    map.set("objects", x, y, 0); // the scroll at (9, 9) too: a carved stone stands there now
    map.set("collision", x, y, 0);
  }

// ---------------------------------------------------------------- the rock
const cliff = mask();
/** Columns `[from, to, back row, foot row]`. */
const ROCK = [
  // The wall behind the camp, and the west shoulder over the ravine.
  [0, 4, 0, 15],
  [5, 12, 0, 3],
  [13, 19, 0, 4],
  [20, 26, 0, 5],
  // The first bench: from the camp down to the working floor.
  [5, 8, 12, 16],
  [9, 13, 12, 17],
  [18, 22, 11, 15],
  [23, 26, 10, 13],
  // The great face, cut back into the hill round the second pad.
  [27, 31, 0, 11],
  [32, 37, 0, 10],
  [38, 42, 0, 12],
  // The lookout's wall, and the bench under it.
  [43, 50, 0, 4],
  [51, 57, 0, 3],
  [43, 47, 11, 14],
  [48, 52, 11, 16],
  [56, 59, 11, 17],
  [58, 59, 0, 43],
  [55, 59, 20, 23],
  // The second bench: from the floor down to the drowned cut.
  [0, 7, 30, 34],
  [8, 13, 31, 35],
  [19, 24, 31, 34],
  [25, 31, 31, 35],
  [32, 37, 31, 34],
  [38, 43, 32, 35],
  [47, 52, 33, 36],
  [53, 59, 33, 37],
  // The south rim, seen from behind.
  [0, 4, 30, 43],
  [5, 10, 41, 43],
  [11, 30, 42, 43],
  [31, 37, 41, 43],
  [38, 46, 42, 43],
  [47, 52, 41, 43],
  [53, 59, 40, 43],
];
for (const [a, b, back, foot] of ROCK) cliff.rect(a, back, b, foot);

// ---------------------------------------------------------------- the rain pool, under its spring
const pool = outline(mask(), [
  [20.4, 38],
  [22.6, 36.6],
  [26, 35.6],
  [30.4, 35.8],
  [33.6, 37],
  [34.2, 38.8],
  [31, 40],
  [27, 39.6],
  [23, 40.2],
]);
pool.rect(27, 36, 30, 37).minus(cliff);
tidy(pool, 1);
map.fill("ground", pool, GROUND.water);

// ---------------------------------------------------------------- ways: nothing grows back on them
const ways = mask();
const way = (points, width, seed) =>
  brush(ways, curve(points), width, { wander: 0.3, seed });
way(
  [
    [3, 22.5],
    [8, 22.8],
    [13, 21.4],
    [16, 17.6],
    [15.8, 13],
    [13.6, 11.4],
    [11.5, 11],
  ],
  2.6,
  1,
);
way(
  [
    [12, 21.8],
    [16, 23],
    [20.5, 23.2],
  ],
  2,
  2,
);
const road = new Mask(W, H, ways.data.slice());
way(
  [
    [16.5, 29],
    [16.5, 38],
  ],
  3,
  3,
);
way(
  [
    [45.4, 31],
    [45.4, 37],
  ],
  2.4,
  4,
);
way(
  [
    [54.4, 19],
    [54.4, 10],
  ],
  2.4,
  5,
);
ways
  .minus(cliff)
  .minus(pool)
  .minus(mask().rect(0, 0, 2, H));
road.minus(cliff).minus(mask().rect(0, 0, 2, H));
tidy(road, 1);

// ---------------------------------------------------------------- the ravine
const ravine = mask().rect(0, 16, 2, 29);
const deck = mask().rect(0, 21, 2, 23);

// ---------------------------------------------------------------- green that creeps back in
const green = mask();
for (const [i, [x, y, rx, ry]] of [
  [23, 8, 4.6, 2.2],
  [18.4, 6, 2.6, 1.4],
  [5.4, 8, 1.2, 3.4],
  [48, 7.4, 5.6, 2.6],
  [57, 8, 1.8, 2.6],
  [4.6, 27.6, 2.2, 2.6],
  [4, 17.4, 2.2, 1.4],
  [57, 28.6, 1.8, 3.6],
  [57, 18.8, 2.4, 1.2],
  [24.4, 15.2, 2.4, 1.5],
  [40.4, 14.4, 2.4, 1.8],
  [35.6, 39.8, 3.6, 1.8],
  [21, 40.4, 3, 1.6],
  [6.6, 38.4, 2.6, 2.4],
  [54.6, 39, 3.4, 1.6],
].entries())
  blob(green, x, y, rx, ry, { rough: 0.6, seed: 60 + i });
green
  .minus(road)
  .minus(pool)
  .minus(ravine)
  .minus(mask().rect(6, 5, 13, 10));
tidy(green, 2);
green.rect(26, 30, 33, 30).rect(28, 29, 31, 29).set(34, 30).minus(cliff); // damp ground over the spring
map.fill("ground", green, GROUND.grass);
if (process.argv.includes("--road")) map.fill("ground", road, GROUND.path);

map.fill("paths", ways, 1);
map.fill("paths", deck, 1);
map.fill("objects", cliff, OBJECT.wall);
map.fill("collision", cliff, 1);
map.fill("collision", pool, 1);
map.fill("collision", ravine, 1);
map.fill("collision", deck, 0);
map.fill("collision", mask().rect(3, 20, 3, 20).rect(3, 24, 3, 24), 1); // the bridge's posts

// ---------------------------------------------------------------- places
const placed = [];
const problems = [];
const put = (art, x, y, flip = false, anywhere = false) => {
  if (!anywhere)
    for (const [cx, cy] of footCells(art, x, y))
      if (
        open.has(cx, cy) ||
        ways.has(cx, cy) ||
        (pool.has(cx, cy) && !/pool|shore/.test(art)) ||
        ravine.has(cx, cy)
      )
        problems.push(
          `${art} at ${x},${y} stands on kept ground at ${cx},${cy}`,
        );
  placed.push({ art, x, y });
  return map.scenery(art, x, y, { flip });
};
// Flat pieces draw in the map's order: the ravine, then the bridge's end over it.
put("ravine-top", 0, 18);
for (let y = 20; y <= 28; y += 2) put("ravine-middle", 0, y);
put("ravine-bottom", 0, 29);
put("plankbridge", 0, 24);
put("plankbridge-front", 0, 24);
for (const [art, x, y] of [
  ["moss-patch-a", 23, 8],
  ["moss-patch-b", 5, 28],
  ["moss-patch-a", 36, 40],
  ["moss-patch-b", 21, 41],
  ["moss-patch-b", 49, 9],
])
  put(art, x, y);
/** The rails, laid piece by piece; carts and rocks aside, a figure walks over them. */
const rail = (art, x, y, flip) => {
  put(art, x, y, flip, true);
  if (!pool.has(x, y)) map.set("paths", x, y, 1);
};
// Out of the drowned cut, up the ramp, over the floor and round to the derrick.
rail("rail-across", 21, 38);
rail("rail-across", 20, 38);
rail("rail-across", 19, 38);
rail("rail-across", 18, 38);
rail("rail-across", 17, 38);
rail("rail-bend-up", 16, 38);
for (let y = 37; y > 28; y--) rail("rail-down", 16, y);
rail("rail-bend-down", 16, 28);
for (let x = 17; x < 32; x++) rail("rail-across", x, 28);
rail("rail-bend-up", 32, 28, true);
for (let y = 27; y > 22; y--) rail("rail-down", 32, y);
rail("rail-bend-down", 32, 22);
rail("rail-across", 33, 22);
rail("rail-across", 34, 22);
for (const [art, x, y, flip] of [
  // The spring that fills the pool.
  ["waterfall-short", 28, 35],
  // The way in from the bridge.
  ["pit-lantern", 4, 19],
  ["waymark-stone", 6, 20],
  ["carved-lintel", 10, 19],
  ["spoil-heap", 7, 26],
  ["spoil-heap", 9, 28],
  ["dry-shrub", 5, 27],
  ["grey-boulder-medium", 4, 17],
  // The camp.
  ["waymark-stone", 9, 9, false, true],
  ["timber-props", 16, 6],
  ["pit-lantern", 14, 10],
  ["stone-stack", 21, 7],
  ["bent-pine", 25, 8],
  ["stone-bench", 22, 9],
  // The foot of the ramp up.
  ["pit-lantern", 18, 17],
  ["cut-blocks-small", 21, 17],
  // The great face and what was cut from it.
  ["ladder", 29, 12],
  ["cut-blocks-large", 25, 15],
  ["cut-blocks-small", 37, 13],
  ["cut-blocks-large", 40, 15],
  ["stone-sledge", 40, 18],
  ["pit-lantern", 36, 12],
  // The derrick and the end of its track.
  ["derrick", 38, 21, true],
  ["rail-buffer", 35, 22],
  ["mine-cart", 33, 22],
  ["mine-cart", 24, 28],
  ["tool-rack", 34, 25],
  ["pit-lantern", 34, 19],
  ["yard-bench", 25, 18],
  // The east side of the floor.
  ["spoil-heap", 55, 27],
  ["grey-boulder-cluster", 53, 24],
  ["grey-boulder-medium", 55, 31],
  ["pit-lantern", 44, 31],
  ["cut-blocks-small", 43, 28],
  ["grey-boulder-large", 56, 19],
  // The lookout, with the last fire of the men who worked here.
  ["stone-bench", 50, 10],
  ["camp-fire-out", 50, 8],
  ["camp-bench", 47, 8],
  ["rock-stack", 45, 7],
  ["bent-pine", 53, 6],
  ["pit-lantern", 53, 10],
  // The drowned cut.
  ["pit-lantern", 18, 36],
  ["mine-cart", 19, 38],
  ["shore-stone-a", 32, 38],
  ["shore-stone-b", 23, 39],
  ["pool-stones", 25, 37],
  ["bent-pine", 7, 38],
  ["carved-stone-slab", 11, 38],
  ["carved-stone-star", 13, 40],
  ["cut-blocks-small", 9, 40],
  ["timber-props", 40, 37],
  ["tool-rack", 42, 40],
  ["spoil-heap", 49, 38],
  ["stone-bench", 37, 39],
  ["grey-boulder-large", 55, 39],
  ["old-stump", 52, 40],
  // On the benches.
  ["bent-pine", 3, 6],
  ["bent-pine", 34, 3, true],
  ["bent-pine", 41, 6],
  ["dry-shrub", 30, 4],
  ["grey-boulder-large", 29, 2],
  ["grey-boulder-medium", 37, 5],
  ["dry-shrub", 39, 3],
  ["grey-boulder-medium", 1, 11],
  ["dry-shrub", 2, 13],
  ["dry-shrub", 24, 1],
  ["grey-boulder-medium", 15, 0],
  ["grey-boulder-large", 2, 38],
  ["dry-shrub", 1, 40],
  ["grey-boulder-medium", 57, 42],
  ["dry-shrub", 58, 12],
])
  put(art, x, y, flip);

// Maples and young pines that took hold; they are for show, like every tree here on day one.
const TREES = [
  [20, 9, "maple", 5],
  [18, 7, "maple", 4],
  [48, 6, "maple", 5],
  [44, 9, "maple", 4],
  [57, 29, "pine", 5],
  [56, 30, "maple", 4],
  [4, 29, "maple", 5],
  [57, 9, "pine", 4],
  [34, 40, "maple", 5],
  [38, 41, "pine", 4],
  [5, 40, "pine", 5],
];
for (const [x, y, kind, s] of TREES)
  map.add("tree", x, y, { stage: s, kind, cosmetic: true });
const treeAt = mask();
for (const [x, y] of TREES) treeAt.set(x, y);

// ---------------------------------------------------------------- the rocks lie in fields
const FIELDS = {
  stone: [
    [47.5, 19, 3, 15], // under the lookout's bench, the widest rubble
    [51, 22.6, 2, 5],
    [10.4, 26.4, 2.4, 8], // round the spoil heaps
    [22.6, 25.6, 1.8, 4],
    [38, 27, 2.2, 5],
    [42, 38.6, 2.6, 7], // the dry end of the cut
    [49, 40, 2.2, 5],
    [11, 37.4, 2.2, 4],
    [24, 17.2, 1.6, 3],
    [55.6, 7.6, 1.8, 4],
  ],
  copper: [
    [50.6, 18, 2, 5],
    [44, 16, 1.6, 3],
  ],
  coal: [
    [9, 37, 1.6, 3],
    [12, 29, 1.4, 1],
  ],
  iron: [[51.4, 38, 1.8, 1]],
};
const walk0 = flood(map, START);
const hides = (x, y) =>
  placed.some((p) => {
    const { size, flat } = SCENERY_PIECES[p.art];
    return (
      !flat &&
      Math.abs(p.x - x) <= size[0] / 32 + 0.3 &&
      y <= p.y &&
      y > p.y - size[1] / 16 - 0.3
    );
  }) || TREES.some(([a, b]) => Math.abs(a - x) < 2 && y <= b && y > b - 4);
/** Corners the rocks leave alone, on day one and at night: name, x, y, wide, high. */
const QUIET = [
  ["quiet-nook", 18, 6, 9, 5],
  ["quiet-lookout", 44, 5, 8, 6],
  ["quiet-pool", 34, 38, 5, 4],
];
const quiet = mask();
for (const [, x, y, w, h] of QUIET) quiet.rect(x, y, x + w - 1, y + h - 1);
const used = [];
for (const m of map.objects("rock")) {
  const kind = m.o.properties?.find((p) => p.name === "kind")?.value ?? "stone";
  const fields = FIELDS[kind];
  const total = fields.reduce((n, f) => n + f[3], 0);
  for (let tries = 0; ; tries++) {
    if (tries > 40000) throw new Error(`no place for a ${kind} rock`);
    let r = random() * total;
    const [cx, cy, spread] = fields.find((f) => (r -= f[3]) < 0) ?? fields[0];
    const bell = () => (random() + random() + random()) / 1.5 - 1;
    const wide = spread * (1.3 + tries / 3000);
    const x = Math.round(cx + bell() * wide);
    const y = Math.round(cy + bell() * wide * 0.8);
    if (!walk0.has(x, y) || open.has(x, y) || treeAt.has(x, y)) continue;
    if (map.get("paths", x, y) || quiet.has(x, y) || hides(x, y)) continue;
    if (used.some((u) => Math.hypot(u.x - x, u.y - y) < 1.1)) continue;
    const row = used.filter(
      (u) =>
        (u.x === x && Math.abs(u.y - y) < 5) ||
        (u.y === y && Math.abs(u.x - x) < 5),
    ).length;
    if (row > 2) continue;
    used.push({ x, y });
    map.move(m.o, x, y);
    break;
  }
}

// ---------------------------------------------------------------- scree and tough plants
const ROCKY = [
  ["grey-boulder-medium", 3],
  ["grey-boulder-cluster", 2],
  ["dry-shrub", 3],
  ["boulder-small", 2],
];
const PLANTS = [
  ["heather-a", 6],
  ["heather-b", 6],
  ["grass-tuft", 5],
  ["alpine-flowers", 3],
  ["fern-small", 2],
  ["bush-small-b", 1.4],
  ["dry-shrub", 1.4],
];
const TOPS = [
  ["dry-shrub", 4],
  ["grey-boulder-medium", 1.6],
  ["heather-b", 3],
  ["grass-tuft", 3],
];
const pick = (list) => {
  let r = random() * list.reduce((n, [, w]) => n + w, 0);
  for (const [name, w] of list) if ((r -= w) < 0) return name;
  return list[0][0];
};
const shut = map.mask((x, y) => map.blocked(x, y));
const underWall = mask();
cliff.each((x, y) => {
  if (!cliff.has(x, y + 1)) underWall.rect(x, y + 1, x, y + 1);
});
const order = [];
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++) order.push({ x, y, r: random() });
order.sort((p, q) => p.r - q.r);
const top = (x, y) =>
  [-1, 0, 1].every(
    (d) =>
      cliff.has(x + d, y - 1, 1) &&
      cliff.has(x + d, Math.min(H - 1, y + 5)) &&
      cliff.has(x + d, Math.min(H - 1, y + 3)),
  );
let grown = 0;
for (const { x, y } of order) {
  const high = top(x, y);
  if (!high && (!walk0.has(x, y) || open.has(x, y) || ways.has(x, y))) continue;
  if (!high && (map.get("paths", x, y) || treeAt.has(x, y))) continue;
  const lush = green.has(x, y);
  const share = high
    ? 0.05
    : lush
      ? 0.34
      : underWall.has(x, y) && noise(x, y, 5, 91) > 0.5
        ? 0.26
        : 0;
  if (random() > share) continue;
  const art = pick(high ? TOPS : lush ? PLANTS : ROCKY);
  const { size } = SCENERY_PIECES[art];
  const [half, tall] = [size[0] / 32, size[1] / 16];
  if (
    placed.some((p) => {
      const q = SCENERY_PIECES[p.art];
      if (q.flat) return false;
      return (
        Math.abs(p.x - x) < half + q.size[0] / 32 - 0.2 &&
        Math.abs(p.y - y) < 1.6
      );
    })
  )
    continue;
  if (
    used.some(
      (g) =>
        Math.abs(g.x - x) <= half + 0.4 && g.y <= y && g.y > y - tall - 0.3,
    )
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
          ways.has(a, b) ||
          map.get("paths", a, b) ||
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

// ---------------------------------------------------------------- the quiet corners' regions
const region = (name, x, y, w, h) => {
  const like = map
    .layer("markers")
    .objects.find((o) => o.name === "behind-tent");
  map.layer("markers").objects.push({
    ...structuredClone(like),
    id: map.json.nextobjectid++,
    name,
    x: x * 16,
    y: y * 16,
    width: w * 16,
    height: h * 16,
  });
};
for (const q of QUIET) region(...q);

// ---------------------------------------------------------------- no pockets nobody can reach
const walk = flood(map, START);
const closed = [];
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++)
    if (
      !map.blocked(x, y) &&
      !walk.has(x, y) &&
      !treeAt.has(x, y) &&
      !tent.has(x, y)
    ) {
      map.set("collision", x, y, 1);
      closed.push(`${x},${y}`);
    }

// ---------------------------------------------------------------- report
const count = (c) => map.objects(c).length;
console.log(
  `rocks ${count("rock")}, trees ${count("tree")}, scenery ${count("scenery")} (${grown} grown), open ${walk.data.reduce((a, b) => a + b)} tiles, pool ${pool.data.reduce((a, b) => a + b)}`,
);
console.log("closed pockets:", closed.join(" ") || "none");
console.log(problems.join("\n") || "every place fits");
const miss = [];
open.each((x, y) => {
  if (!walk.has(x, y)) miss.push(`${x},${y}`);
});
console.log("kept ground now shut:", miss.join(" ") || "none");
if (process.argv.includes("--ascii")) console.log(ascii(map));
if (!process.argv.includes("--dry")) await map.save();
