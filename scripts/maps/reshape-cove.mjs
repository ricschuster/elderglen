// The Lake cove reshaped (note 147, package M5): a lantern-lit hollow. Cliffs that bend all round,
// a lake of bays with a willow isle, a waterfall crossed on stepping stones, the ferry's landing
// in its own inlet, and a sandy trail with a lantern at every turn.
//
// A ONE TIME RECORD. The committed `src/content/maps/cove.json` is the source (ADR 0014): change
// the map there or in Tiled from now on. The script refuses to run on a map that has scenery.
//   node scripts/maps/reshape-cove.mjs [--dry] [--ascii]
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

const map = loadMap("cove");
if (map.objects("scenery").length > 0) {
  console.error("The cove is reshaped already: edit cove.json itself.");
  process.exit(1);
}
const [W, H] = [map.w, map.h];
const random = rng(1476);
const START = [9, 8];
const mask = () => new Mask(W, H);
const key = (x, y) => `${x},${y}`;

// ---------------------------------------------------------------- what stays open
/** The heart event stage with every step of its paths, the landing, the ledge's near side. */
const open = mask();
for (const { x, y } of map.objects("mark")) open.set(x, y);
for (const { o, x, y } of map.objects("path"))
  o.polyline.forEach((p, i) => {
    const q = o.polyline[Math.max(0, i - 1)];
    const [ax, ay] = [x + q.x / 16, y + q.y / 16];
    const [bx, by] = [x + p.x / 16, y + p.y / 16];
    open.rect(
      Math.min(ax, bx),
      Math.min(ay, by),
      Math.max(ax, bx),
      Math.max(ay, by),
    );
  });
open.rect(8, 7, 10, 10).rect(41, 35, 41, 35).rect(30, 9, 30, 9);

for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++) {
    map.set("ground", x, y, GROUND.grass);
    map.set("objects", x, y, 0);
    map.set("collision", x, y, 0);
  }

// ---------------------------------------------------------------- the waters
const lake = outline(mask(), [
  [17.4, 11],
  [21.5, 10],
  [26, 10.4],
  [30, 9.8],
  [33.4, 11],
  [39.6, 11],
  [42.4, 13],
  [44.4, 16],
  [44, 19.6],
  [41.2, 22.4],
  [40.4, 25.4],
  [42.4, 28],
  [44, 30.6],
  [41.6, 33],
  [37, 32.4],
  [34, 34.6],
  [29.6, 35.2],
  [25.6, 33.6],
  [21.6, 34],
  [18, 32.4],
  [15, 31],
  [14.4, 28],
  [16.4, 25.4],
  [14.2, 23],
  [13.8, 20],
  [16, 16.6],
  [15.2, 13.4],
]);
const ISLE = [32, 19];
lake.minus(
  blob(mask(), ISLE[0] + 0.5, ISLE[1] - 0.2, 3.7, 2.2, { rough: 0.4, seed: 5 }),
);
/** The fall's plunge, the brook along the cliff's foot, the ferry's inlet through the rock. */
const FALL = { x: 36, foot: 7 };
const plunge = mask().rect(34, 8, 38, 11);
const brook = brush(
  mask(),
  curve([
    [17, 11],
    [15.6, 9],
    [15.4, 7],
    [13, 5.9],
    [9, 6],
    [6, 7],
  ]),
  2.3,
  { wander: 0.2, seed: 3 },
).rect(14, 8, 16, 9);
const inlet = outline(mask(), [
  [-2, 6],
  [2, 5.6],
  [5, 5],
  [9, 5],
  [9, 10.9],
  [5.6, 10.9],
  [3, 10.2],
  [-2, 9.8],
]);
const water = mask();
for (const m of [lake, plunge, brook, inlet]) water.or(m);
tidy(water, 1);
water.rect(8, 7, 10, 10, 0).rect(11, 7, 13, 11, 0);
map.fill("ground", water, GROUND.water);
map.fill("collision", water, 1);

/** Decks: open to walk, with the water painted on under the planks and the stones. */
const quay = mask().rect(8, 7, 10, 10);
const bridge = mask().rect(14, 8, 16, 9);
const stones = mask().rect(34, 10, 38, 10);
const decks = mask().or(quay).or(bridge).or(stones);
map.fill("ground", decks, GROUND.path);
map.fill("collision", decks, 0);

// ---------------------------------------------------------------- the trail and the beaches
const trail = mask();
const way = (points, width, seed, wander = 0.3) =>
  brush(trail, curve(points), width, { wander, seed });
way(
  [
    [11, 9],
    [14, 9],
    [17, 9],
    [21, 8.4],
    [26, 8.9],
    [31, 8.7],
    [34, 10.4],
  ],
  1.9,
  1,
);
way(
  [
    [38.8, 10.4],
    [42, 10],
    [45.4, 12.6],
    [46.4, 16],
    [45.6, 19.6],
    [43.4, 22.6],
    [42.7, 25.4],
    [44.4, 28],
    [46, 31],
    [44, 34.6],
    [39, 35.4],
    [35.4, 37],
    [30, 37.4],
    [25, 37.3],
    [21, 36.4],
    [16, 35.4],
    [13.4, 33.4],
    [12.8, 29.6],
    [12.9, 26],
    [11.8, 21.6],
    [12.9, 17],
    [12.1, 12.6],
    [11.4, 9],
  ],
  1.9,
  2,
);
// Strips of lawn a tile wide between the trail and the water would end in square corners.
trail.rect(17, 9, 25, 9).rect(43, 28, 44, 30).rect(44, 32, 45, 33);
const sand = mask();
blob(sand, 14, 30, 3.2, 3, { rough: 0.35, seed: 11 });
blob(sand, 41.6, 33.6, 3, 2, { rough: 0.35, seed: 12 });
blob(sand, 41, 11, 2.6, 1.8, { rough: 0.3, seed: 13 });
for (const m of [trail, sand]) {
  m.minus(water).minus(decks);
  tidy(m, 1);
  m.minus(water).minus(decks);
}
map.fill("ground", sand, GROUND.earth);
map.fill("ground", trail, GROUND.earth);
const ways = mask().or(trail).or(decks);

// ---------------------------------------------------------------- the hollow's rock
const cliff = mask();
for (const [a, b, back, foot] of [
  // The north wall: its foot swings out and back, and lies in the water by the inlet.
  [0, 2, 0, 5],
  [3, 12, 0, 4],
  [13, 17, 0, 4],
  [18, 21, 0, 5],
  [22, 27, 0, 6],
  [28, 31, 0, 5],
  [32, 39, 0, 7],
  [40, 43, 0, 6],
  [44, 46, 0, 8],
  [47, 49, 0, 11],
  // The east wall.
  [48, 49, 12, 39],
  [48, 48, 12, 14],
  // Its buttress, which the trail bends round.
  [47, 47, 19, 27],
  [45, 46, 20, 26],
  // The west wall, with a shoulder over the lawn.
  [0, 1, 11, 39],
  [2, 3, 12, 17],
  [2, 3, 20, 27],
  [4, 6, 20, 26],
  [2, 2, 28, 28],
  [2, 2, 33, 39],
  // The south rim, seen from behind.
  [0, 7, 38, 39],
  [8, 49, 39, 39],
  [28, 36, 39, 39],
  [44, 49, 38, 39],
])
  cliff.rect(a, back, b, foot);
cliff.minus(water).minus(open).minus(ways);
/** The wood that looks down into the hollow, a few tiles deep where the rim is wide. */
const wood = mask();
for (let x = 0; x < W; x++) {
  if (Math.abs(x - FALL.x) < 4) continue;
  wood.rect(x, 0, x, noise(x, 0, 4, 61) > 0.62 ? 1 : 0);
}
for (let y = 12; y < H; y++) {
  wood.set(0, y);
  wood.set(W - 1, y);
}
wood.rect(0, 38, 3, 39).rect(4, 39, 6, 39).rect(46, 38, 49, 39);
cliff.minus(wood);
map.fill("objects", wood, OBJECT.tree);
map.fill("collision", wood, 1);
map.fill("objects", cliff, OBJECT.wall);
map.fill("collision", cliff, 1);
// The stream on top runs under the wall's cells.
map.fill(
  "ground",
  mask().rect(FALL.x - 1, 0, FALL.x + 1, FALL.foot),
  GROUND.water,
);

// ---------------------------------------------------------------- places
const placed = [];
const problems = [];
const inWater =
  /^(reed|bulrush|water-lil|sunk|shore-stone|mooring|dock-lantern|ferry|stepping|pool-)/;
const put = (art, x, y, flip = false) => {
  const foot = footCells(art, x, y);
  for (const [cx, cy] of foot) {
    const wet = map.get("ground", cx, cy) === GROUND.water;
    const rock = cliff.has(cx, cy);
    const why =
      !rock && wet !== inWater.test(art)
        ? wet
          ? "in the water"
          : "on dry land"
        : open.has(cx, cy)
          ? "on kept ground"
          : ways.has(cx, cy)
            ? "on the trail"
            : rock && !foot.every(([a, b]) => cliff.has(a, b))
              ? "half in rock"
              : "";
    if (why) problems.push(`${art} at ${x},${y} stands ${why} at ${cx},${cy}`);
  }
  placed.push({ art, x, y });
  return map.scenery(art, x, y, { flip });
};
for (const [art, x, y, flip] of [
  // The landing.
  ["pier-shore", 9, 7],
  ["pier-plank", 9, 8],
  ["pier-plank", 9, 9],
  ["pier-plank", 9, 10],
  ["ferry", 5, 9],
  ["dock-lantern", 7, 6, true],
  ["mooring-post", 7, 10],
  ["footbridge", 15, 9],
  ["rope-coil", 11, 7],
  // The fall and the way across it.
  ["waterfall-tall", FALL.x, FALL.foot],
  ["stepping-stone-a", 34, 10],
  ["stepping-stone-b", 35, 10],
  ["stepping-stone-c", 36, 10],
  ["stepping-stone-a", 37, 10, true],
  ["stepping-stone-b", 38, 10, true],
  ["shore-stone-a", 33, 12],
  ["shore-stone-b", 39, 12],
  // The isle nobody reaches, with a lantern somebody lights.
  ["willow", ISLE[0] - 1, ISLE[1]],
  ["cove-lantern", ISLE[0] + 1, ISLE[1] + 1],
  ["bulrush-bed", ISLE[0] - 4, ISLE[1] + 1],
  ["reeds-b", ISLE[0] + 3, ISLE[1] + 2],
  // The rock with the writing on it (inscription `carve-cove`), and its lantern.
  ["grey-boulder-medium", 10, 32],
  // The bench over the water.
  ["stone-bench", 25, 35],
  // The ledge with the glint: the treasure's own tile.
  ["glint-stones", 41, 36],
  ["grey-boulder-medium", 43, 37],
  ["grey-boulder-medium", 38, 38],
  // Willows.
  ["willow", 20, 6],
  ["willow-small", 43, 9, true],
  ["willow-small", 9, 23],
  ["willow", 17, 33, true],
  ["willow-small", 14, 15],
  ["willow", 37, 34],
  ["willow-small", 4, 34],
  // Lanterns at every turn of the trail.
  ["cove-lantern", 13, 10, true],
  ["cove-lantern", 18, 7],
  ["cove-lantern", 26, 7],
  ["cove-lantern", 33, 8],
  ["cove-lantern", 40, 8],
  ["cove-lantern", 45, 15],
  ["cove-lantern", 43, 20],
  ["cove-lantern", 46, 28],
  ["cove-lantern", 43, 33, true],
  ["cove-lantern", 33, 35],
  ["cove-lantern", 22, 35],
  ["cove-lantern", 8, 32],
  ["cove-lantern", 10, 25, true],
  ["cove-lantern", 10, 17, true],
  // On the water.
  ["water-lilies-a", 21, 14],
  ["water-lilies-b", 24, 12],
  ["water-lilies-a", 18, 20],
  ["water-lilies-b", 20, 22],
  ["water-lilies-a", 25, 29],
  ["water-lilies-b", 28, 31],
  ["water-lilies-a", 38, 28],
  ["water-lilies-b", 38, 25],
  ["water-lilies-b", 41, 17],
  ["water-lilies-b", 12, 6],
  ["sunk-log", 21, 26],
  ["shore-stone-a", 27, 23],
  ["shore-stone-b", 39, 23],
  // Ivy down the north wall.
  ["ivy-a", 7, 3],
  ["ivy-b", 14, 4],
  ["ivy-a", 23, 6],
  ["ivy-b", 25, 5],
  ["ivy-a", 30, 5],
  ["ivy-a", 33, 7],
  ["ivy-b", 39, 6],
  ["ivy-a", 45, 7],
  ["ivy-b", 48, 9],
  ["ivy-b", 3, 16],
  ["ivy-a", 5, 26],
  ["ivy-b", 2, 26],
  ["ivy-a", 46, 26],
  // On top of the rock.
  ["bush-b", 47, 3],
  ["bush-c", 5, 39],
  ["thicket", 12, 39],
  ["bush-a", 18, 39],
  ["thicket", 28, 39],
  ["bush-b", 33, 39],
  ["bush-c", 46, 39],
])
  put(art, x, y, flip);

// ---------------------------------------------------------------- trees, none to chop (note 76)
const treeAt = mask();
for (const [x, y, kind, stage] of [
  [3, 30, "maple", 5],
  [6, 28, "maple", 4],
  [2, 19, "maple", 5],
  [45, 37, "pine", 4],
  [9, 38, "oak", 5],
  [15, 38, "maple", 5],
  [47, 37, "oak", 5],
]) {
  if (ways.has(x, y) || open.has(x, y) || map.blocked(x, y)) {
    problems.push(`tree at ${x},${y} has no room`);
    continue;
  }
  map.add("tree", x, y, { stage, kind, cosmetic: true });
  treeAt.set(x, y);
}

// ---------------------------------------------------------------- reeds along the shore
const wide = (art) => SCENERY_PIECES[art].size[0] / 32;
const tall = (art) => SCENERY_PIECES[art].size[1] / 16;
const pick = (list) => {
  let r = random() * list.reduce((n, [, w]) => n + w, 0);
  for (const [name, w] of list) if ((r -= w) < 0) return name;
  return list[0][0];
};
const crowds = (art, x, y, room = 0.72) =>
  placed.some(
    (p) =>
      !SCENERY_PIECES[p.art].flat &&
      Math.abs(p.x - x) < (wide(art) + wide(p.art)) * room &&
      Math.abs(p.y - y) < 1.4,
  );
const quiet = open.grow(1.5).or(decks.grow(2));
water.each((x, y) => {
  const land = [
    [1, 0],
    [-1, 0],
    [0, 1],
    [0, -1],
  ].some(([dx, dy]) => !water.has(x + dx, y + dy, 1));
  if (!land || quiet.has(x, y) || noise(x, y, 6, 82) < 0.54) return;
  const front = !water.has(x, y + 1, 1);
  const art = pick(
    front
      ? [
          ["reeds-a", 2],
          ["reeds-c", 3],
        ]
      : [
          ["reedbed-c", 3],
          ["bulrush-bed", 2],
          ["reeds-b", 3],
          ["bulrushes", 3],
        ],
  );
  if (!crowds(art, x, y)) put(art, x, y, random() < 0.5);
});

// ---------------------------------------------------------------- forage
let walk = flood(map, START);
const hidden = (x, y) =>
  placed.some(
    ({ art, x: px, y: py }) =>
      !SCENERY_PIECES[art].flat &&
      Math.abs(px - x) <= wide(art) + 0.3 &&
      y <= py &&
      y > py - tall(art) - 0.3,
  ) ||
  [-1, 0, 1].some((dx) =>
    [0, 1, 2, 3].some((dy) => treeAt.has(x + dx, y + dy)),
  );
const used = [];
for (const { o, x: ox, y: oy } of map.objects("forage"))
  for (let tries = 0; ; tries++) {
    if (tries > 40000) throw new Error(`no place for ${o.name}`);
    const far = 1 + tries / 300;
    const x = Math.round(ox + (random() * 2 - 1) * far);
    const y = Math.round(oy + (random() * 2 - 1) * far);
    if (!walk.has(x, y) || ways.has(x, y) || open.has(x, y) || hidden(x, y))
      continue;
    if (used.some((u) => Math.hypot(u.x - x, u.y - y) < 3)) continue;
    used.push({ x, y });
    map.move(o, x, y);
    break;
  }

// ---------------------------------------------------------------- undergrowth
const SHADY = [
  ["fern-large", 5],
  ["fern-medium", 7],
  ["fern-small", 5],
  ["fern-bank", 1.5],
  ["bush-a", 2],
  ["bush-small-a", 3],
  ["bush-small-b", 3],
  ["foxglove", 3],
  ["bluebells", 3],
  ["dock-leaves", 2],
  ["grey-boulder-medium", 0.8],
];
const DAMP = [
  ["grass-tuft", 5],
  ["kingcups", 5],
  ["dock-leaves", 3],
  ["fern-medium", 3],
  ["bush-small-a", 1.4],
  ["boulder-small", 1],
];
const LAWN = [
  ["grass-tuft", 7],
  ["fern-small", 3],
  ["bluebells", 2],
  ["bush-small-b", 1.4],
];
const ON_TOP = [
  ["fern-medium", 3],
  ["grass-tuft", 4],
  ["bush-small-a", 2],
  ["heather-b", 2],
];
const nearWater = lake.grow(2).or(brook.grow(1.6));
const nearRock = cliff.grow(2).or(treeAt.grow(1.6));
const shut = map.mask((x, y) => map.blocked(x, y));
const order = [];
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++) order.push({ x, y, r: random() });
order.sort((p, q) => p.r - q.r);
let grown = 0;
for (const { x, y } of order) {
  const top =
    cliff.has(x, y) && cliff.has(x, y + 5, 1) && cliff.has(x, y - 1, 1);
  if (!walk.has(x, y) && !top) continue;
  if (ways.has(x, y) || open.has(x, y) || sand.has(x, y)) continue;
  if (treeAt.has(x, y) || Math.abs(x - FALL.x) < 3) continue;
  const thick = noise(x, y, 6, 92);
  const [list, share] = top
    ? [ON_TOP, 0.16]
    : nearRock.has(x, y)
      ? [SHADY, 0.1 + thick * 0.42]
      : nearWater.has(x, y)
        ? [DAMP, thick > 0.45 ? 0.26 : 0.07]
        : [LAWN, thick > 0.55 ? 0.16 : 0.04];
  if (random() > share) continue;
  const art = pick(list);
  if (crowds(art, x, y, 0.95)) continue;
  if (
    used.some(
      (g) =>
        Math.abs(g.x - x) <= wide(art) + 0.4 &&
        g.y <= y &&
        g.y > y - tall(art) - 0.3,
    )
  )
    continue;
  const foot = footCells(art, x, y);
  if (!top && foot.length > 0) {
    if (
      foot.some(
        ([a, b]) =>
          shut.has(a, b, 1) ||
          treeAt.has(a, b) ||
          open.has(a, b) ||
          ways.has(a, b),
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
  if (top && foot.some(([a, b]) => !cliff.has(a, b))) continue;
  put(art, x, y, random() < 0.5);
  grown++;
  for (const [a, b] of foot) shut.set(a, b);
}

// ---------------------------------------------------------------- no pockets nobody can reach
walk = flood(map, START);
const closed = [];
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++)
    if (!map.blocked(x, y) && !walk.has(x, y) && !treeAt.has(x, y)) {
      map.set("collision", x, y, 1);
      closed.push(key(x, y));
    }

// ---------------------------------------------------------------- report
console.log(
  `scenery ${map.objects("scenery").length} (${grown} undergrowth), trees ${map.objects("tree").length}, open ${walk.data.reduce((a, b) => a + b)} tiles`,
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
