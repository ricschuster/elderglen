// The Secret Woods reshaped (note 147, package M6): an old elven wood. Dense trees round winding
// glades: the hollow elder by the way in, the spirit's stone under the silver beech, the fallen
// giant in the west, and behind the root arch a hidden hollow with the spreading oak and the pool.
//
// A ONE TIME RECORD. The committed `src/content/maps/secret-woods.json` is the source (ADR 0014):
// change the map there or in Tiled from now on. It refuses to run on a map that has scenery.
//   node scripts/maps/reshape-secret-woods.mjs [--dry] [--ascii]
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

const map = loadMap("secret-woods");
if (map.objects("scenery").length > 0) {
  console.error(
    "The woods are reshaped already: edit secret-woods.json itself.",
  );
  process.exit(1);
}
const [W, H] = [map.w, map.h];
const random = rng(1477);
const START = [45, 11];
const mask = () => new Mask(W, H);
const key = (x, y) => `${x},${y}`;

for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++) {
    map.set("ground", x, y, GROUND.grass);
    map.set("objects", x, y, 0);
    map.set("collision", x, y, 0);
  }

// ---------------------------------------------------------------- the glades
const glade = mask();
const lane = (points, width, seed, wander = 0.6) =>
  brush(glade, curve(points), width, { wander, seed });
// The way in, past the hollow elder.
glade.rect(43, 10, 47, 13).rect(41, 14, 47, 15);
blob(glade, 41, 11.5, 4.6, 3.2, { rough: 0.3, seed: 21 });
blob(glade, 36.6, 9.8, 4.2, 4.8, { rough: 0.3, seed: 22 });
// It winds round a tongue of wood to the spirit's glade.
lane(
  [
    [37, 12],
    [35.6, 15.6],
    [32, 17.6],
    [28.6, 17],
  ],
  4,
  1,
);
blob(glade, 24.5, 15, 6.4, 5.4, { rough: 0.25, seed: 23 });
blob(glade, 27.4, 10.6, 3.4, 2.6, { rough: 0.2, seed: 24 });
// A nook in the north, and the west glade of the fallen giant.
lane(
  [
    [21, 13],
    [20, 10],
    [19.6, 7.4],
  ],
  3.4,
  2,
);
blob(glade, 19.6, 7.2, 3.4, 2.6, { rough: 0.3, seed: 25 });
lane(
  [
    [21, 15],
    [17, 14],
    [13, 12],
  ],
  3.6,
  3,
);
blob(glade, 11.4, 11.4, 5.6, 4.8, { rough: 0.3, seed: 26 });
blob(glade, 10.6, 18, 5.2, 3.6, { rough: 0.3, seed: 27 });
lane(
  [
    [14, 13],
    [16, 16],
    [14, 18],
  ],
  3,
  4,
);
// South out of the first glade to the arch.
lane(
  [
    [37, 14],
    [39.6, 17.4],
    [38.9, 21],
  ],
  3.6,
  5,
);
glade.rect(38, 21, 39, 26);
glade.rect(37, 21, 40, 22);
// The hidden hollow: the oak's floor, a ring round the pool, the east bank.
blob(glade, 38.6, 30.4, 4.4, 4.6, { rough: 0.25, seed: 28 });
blob(glade, 29, 31.6, 9.4, 5.4, { rough: 0.15, seed: 29 });
blob(glade, 18.4, 32.4, 6.4, 4.6, { rough: 0.25, seed: 30 });
glade.rect(36, 27, 41, 28);
// Three clear rows south of the pool, or the crowns would hide its shore.
lane(
  [
    [21, 35],
    [26, 36.4],
    [32, 36.6],
    [37, 34.6],
  ],
  3.6,
  6,
);
tidy(glade, 2);

// ---------------------------------------------------------------- the pool
const pool = outline(mask(), [
  [23.6, 31.6],
  [24.6, 29.4],
  [27, 28.6],
  [29, 29.8],
  [31.4, 28.4],
  [34.4, 28.6],
  [35.6, 30.6],
  [34.2, 32.4],
  [34, 34],
  [31.6, 35],
  [29.4, 33.6],
  [27, 34.8],
  [24.6, 34],
]);
tidy(pool, 1);
glade.or(pool.grow(1.5));
for (let y = 0; y < H; y++) glade.set(0, y, 0).set(1, y, 0);
for (let x = 0; x < W; x++)
  glade
    .set(x, 0, 0)
    .set(x, 1, 0)
    .set(x, H - 1, 0);

// ---------------------------------------------------------------- what stays open
const open = mask()
  .rect(42, 10, 47, 13)
  .rect(38, 21, 39, 27)
  // In front of the spirit's stone and the note's stone.
  .rect(23, 14, 25, 15)
  .rect(35, 13, 37, 13)
  // The mossy stone with the writing under the great oak (inscription `carve-oak`).
  .rect(19, 31, 21, 32);
const stumps = mask();
for (const { x, y } of map.objects("stump")) stumps.rect(x, y, x + 1, y + 1);
glade.or(stumps.grow(1)).or(open);

const wood = map.mask((x, y) => !glade.has(x, y));
// A clump of trees in the way west, so that the fallen giant's glade is found and not seen.
wood.rect(16, 10, 17, 11);
map.fill("ground", pool, GROUND.water);
map.fill("collision", pool, 1);

// ---------------------------------------------------------------- places
const placed = [];
const problems = [];
const inWater = /^(reed|bulrush|water-lil|sunk|shore-stone|pool-)/;
const put = (art, x, y, flip = false, opts = {}) => {
  for (const [cx, cy] of footCells(art, x, y)) {
    const wet = pool.has(cx, cy) === 1;
    const why =
      wet !== inWater.test(art)
        ? wet
          ? "in the water"
          : "on dry land"
        : open.has(cx, cy)
          ? "on kept ground"
          : stumps.has(cx, cy)
            ? "on a stump"
            : "";
    if (why) problems.push(`${art} at ${x},${y} stands ${why} at ${cx},${cy}`);
    wood.set(cx, cy, 0);
  }
  placed.push({ art, x, y });
  return map.scenery(art, x, y, { flip, ...opts });
};
/** A marker layer that shows by the spirit's flag. */
const when = (name, prop) => {
  map.json.layers.push({
    draworder: "topdown",
    id: map.json.nextlayerid++,
    name,
    type: "objectgroup",
    opacity: 1,
    visible: true,
    x: 0,
    y: 0,
    properties: [{ name: prop, type: "string", value: "elderfruit-spirit" }],
    objects: [],
  });
  return name;
};
const asleep = when("spirit-asleep", "unless");
const awake = when("spirit-awake", "when");

put("spirit-stone", 24, 13, false, { layer: asleep });
put("spirit-stone-awake", 24, 13, false, { layer: awake });
for (const [art, x, y, flip] of [
  // The spirit's glade: the silver beech behind the stone, and the worn ring about it.
  ["elder-silver", 23, 10],
  ["carved-stone-leaf", 21, 13],
  ["carved-stone-slab", 28, 14],
  ["carved-stone-star", 21, 17],
  ["glowcaps", 20, 11],
  ["glowcaps", 27, 13, true],
  // The way in.
  ["elder-hollow", 41, 8],
  ["mushrooms-pale", 38, 9],
  ["glowcaps", 44, 9],
  ["fern-bank", 40, 14],
  ["carved-stone-leaf", 30, 16, true],
  // The west glade.
  ["fallen-giant", 10, 15],
  ["mushrooms-pale", 6, 16],
  ["glowcaps", 11, 17],
  ["mushroom-log", 9, 8],
  ["mushrooms-brown", 7, 10],
  // The nook.
  ["old-stump", 22, 7],
  ["toadstools-back", 18, 9],
  // The arch into the hollow. Its feet close the cells beside the way.
  ["root-arch", 38, 25],
  ["glowcaps", 37, 18],
  ["glowcaps", 41, 29, true],
  // The hollow: the oak nobody planted for himself, and the pool.
  ["elder-spreading", 18, 29],
  ["mushrooms-brown", 13, 31],
  ["glowcaps", 22, 28],
  ["pool-root", 26, 29],
  ["pool-stones", 32, 30],
  ["water-lilies-a", 29, 32],
  ["water-lilies-b", 32, 32],
  ["water-lilies-b", 26, 32],
  ["reeds-b", 24, 33],
  ["reeds-c", 31, 34],
  ["reeds-a", 28, 34],
  ["glowcaps", 35, 34],
  ["glowcaps", 22, 33, true],
  ["carved-stone-slab", 40, 30],
  ["carved-stone-star", 36, 28],
  ["boulder-medium", 41, 34],
])
  put(art, x, y, flip);
const arch = mask().rect(36, 25, 37, 25).rect(40, 25, 41, 25);
map.fill("collision", arch, 1);
wood.minus(arch);
// Low growth, not trees, closes the ground south of the way in, so that no crown hides it.
const bank = mask().rect(44, 14, 47, 15);
map.fill("collision", bank, 1);
for (const [art, x, y, flip] of [
  ["fern-bank", 45, 14],
  ["boulder-medium", 46, 15],
  ["fern-tall", 44, 15, true],
])
  put(art, x, y, flip);

map.fill("objects", wood, OBJECT.tree);
map.fill("collision", wood, 1);

// ---------------------------------------------------------------- helpers for what grows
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
      Math.abs(p.x - x) <
        (Math.min(wide(art), 2) + Math.min(wide(p.art), 2.6)) * room &&
      Math.abs(p.y - y) < 1.4,
  );
/** Behind a standing piece or a crown, where nobody would see it. */
const hidden = (x, y) =>
  placed.some(
    ({ art, x: px, y: py }) =>
      !SCENERY_PIECES[art].flat &&
      Math.abs(px - x) <= wide(art) + 0.3 &&
      y <= py &&
      y > py - tall(art) - 0.3,
  ) ||
  [-1, 0, 1].some((dx) => [0, 1, 2, 3].some((dy) => wood.has(x + dx, y + dy)));

// ---------------------------------------------------------------- forage, stones, twigs, weeds
let walk = flood(map, START);
const used = [];
const settle = (cls, gap) => {
  for (const { o, x: ox, y: oy } of map.objects(cls))
    for (let tries = 0; ; tries++) {
      if (tries > 60000) throw new Error(`no place for ${o.name}`);
      const far = 1 + tries / 300;
      const x = Math.round(ox + (random() * 2 - 1) * far);
      const y = Math.round(oy + (random() * 2 - 1) * far);
      if (!walk.has(x, y) || open.has(x, y) || stumps.has(x, y)) continue;
      // Up to a third may lie at the wood's south edge, half under the crowns.
      if (hidden(x, y) && tries < 30000) continue;
      if (key(x, y) === "36,12") continue;
      if (used.some((u) => Math.hypot(u.x - x, u.y - y) < gap)) continue;
      used.push({ x, y });
      map.move(o, x, y);
      break;
    }
};
settle("forage", 2);
settle("rock", 1.5);
settle("twig", 1.5);
settle("weed", 1.5);

// ---------------------------------------------------------------- moss, leaves and roots underfoot
const FLOOR = [
  ["moss-patch-a", 5],
  ["moss-patch-b", 6],
  ["leaf-litter-a", 4],
  ["leaf-litter-b", 5],
  ["root-run-a", 1.2],
  ["root-run-b", 1.2],
  ["root-run-c", 1.6],
];
const order = [];
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++) order.push({ x, y, r: random() });
order.sort((p, q) => p.r - q.r);
const floor = [];
for (const { x, y } of order) {
  if (!walk.has(x, y) || pool.grow(1).has(x, y)) continue;
  const art = pick(FLOOR);
  if (floor.some((f) => Math.abs(f.x - x) < 3.2 && Math.abs(f.y - y) < 2.2))
    continue;
  if (random() > 0.75) continue;
  floor.push({ x, y });
  put(art, x, y, random() < 0.5);
}

// ---------------------------------------------------------------- undergrowth
const EDGE = [
  ["fern-bank", 4],
  ["fern-tall", 5],
  ["fern-large", 5],
  ["fern-medium", 5],
  ["mushrooms-brown", 1.6],
  ["mushrooms-pale", 1.2],
  ["bluebells", 3],
  ["foxglove", 1.6],
  ["bush-small-a", 1.5],
];
const INNER = [
  ["fern-small", 5],
  ["fern-medium", 3],
  ["bluebells", 4],
  ["grass-tuft", 3],
  ["mushrooms-brown", 1],
];
const edge = wood.grow(1.6);
let grown = 0;
for (const { x, y } of order) {
  if (!walk.has(x, y) || open.has(x, y)) continue;
  if (stumps.grow(1).has(x, y) || pool.has(x, y)) continue;
  const near = edge.has(x, y);
  const thick = noise(x, y, 5, 92);
  if (random() > (near ? 0.3 + thick * 0.6 : thick > 0.5 ? 0.3 : 0.1)) continue;
  const art = pick(near ? EDGE : INNER);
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
  put(art, x, y, random() < 0.5);
  grown++;
}

// ---------------------------------------------------------------- no pockets nobody can reach
walk = flood(map, START);
const closed = [];
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++)
    if (!map.blocked(x, y) && !walk.has(x, y) && !stumps.has(x, y)) {
      map.set("collision", x, y, 1);
      closed.push(key(x, y));
    }

// ---------------------------------------------------------------- report
console.log(
  `scenery ${map.objects("scenery").length} (${grown} undergrowth), open ${walk.data.reduce((a, b) => a + b)} tiles`,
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
