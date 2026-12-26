// The Forest's second pass (note 147, M1): the fair's ground cleared and its grove moved to the
// north side, calmer cliffs, and one curve to the jetty. It follows `reshape-forest.mjs`.
//
// A ONE TIME RECORD, as that one is: `forest.json` is the source (ADR 0014). It refuses to run
// again. It ran on the map as of commit a73eea3b0: node scripts/maps/reshape-forest-2.mjs [--dry]
import { readFileSync } from "node:fs";
import { SCENERY_PIECES } from "../../src/core/scenery.ts";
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
  noise,
  rng,
  scatterClumps,
} from "./reshape-lib.mjs";

const map = loadMap("forest");
const quiet = map.layer("quiet-seedswap-fair");
if (!map.objects("tree", quiet.name).length) {
  console.error("The second pass is done already: edit forest.json itself.");
  process.exit(1);
}
const [W, H] = [map.w, map.h];
const random = rng(1472);
const prop = (o, name) => o.properties?.find((p) => p.name === name)?.value;
const isWater = (x, y) => map.get("ground", x, y) === GROUND.water;
const open = (x, y) => {
  map.set("objects", x, y, 0);
  map.set("collision", x, y, 0);
};

// ---------------------------------------------------------------- cliffs: long runs, few steps
/** Columns `[from, to, back row, foot row]`; `area` holds the old ledge, `[x0, y0, x1, y1]`. */
const LEDGES = [
  {
    area: [10, 4, 27, 13],
    runs: [
      [10, 13, 6, 13],
      [14, 20, 5, 11],
      [21, 27, 5, 12],
    ],
  },
  {
    area: [34, 5, 58, 14],
    lake: [36, 57],
    runs: [
      [34, 37, 7, 14],
      [38, 43, 6, 13],
      [44, 51, 6, 11],
      [52, 58, 6, 12],
    ],
  },
  {
    area: [47, 77, 61, 83],
    runs: [
      [47, 50, 77, 81],
      [51, 57, 77, 82],
      [58, 61, 77, 80],
    ],
  },
  {
    area: [102, 33, 119, 42],
    runs: [
      [102, 107, 34, 39],
      [108, 114, 34, 41],
      [115, 119, 34, 42],
    ],
  },
];
for (const { area, runs, lake } of LEDGES) {
  const rock = new Mask(W, H);
  for (const [a, b, back, foot] of runs) rock.rect(a, back, b, foot);
  for (let y = area[1]; y <= area[3]; y++)
    for (let x = area[0]; x <= area[2]; x++) {
      if (rock.has(x, y) || map.get("objects", x, y) !== OBJECT.wall) continue;
      open(x, y);
      const foot = runs.find(([a, b]) => x >= a && x <= b)[3];
      if (y < foot) {
        // Behind the ledge the woods come up to the rock.
        map.set("objects", x, y, OBJECT.tree);
        map.set("collision", x, y, 1);
      } else if (lake && x >= lake[0] && x <= lake[1]) {
        map.set("ground", x, y, GROUND.water);
        map.set("collision-lake-frostday", x, y, 1);
        map.set("ground-frostday", x, y, GROUND.path);
      }
    }
  rock.each((x, y) => {
    if (isWater(x, y)) {
      map.set("ground", x, y, GROUND.grass);
      map.set("collision-lake-frostday", x, y, 0);
      map.set("ground-frostday", x, y, 0);
    }
    map.set("objects", x, y, OBJECT.wall);
    map.set("collision", x, y, 1);
  });
}

// ---------------------------------------------------------------- one curve to the jetty
const jetty = new Mask(W, H).rect(61, 18, 62, 22);
for (let y = 12; y <= 30; y++)
  for (let x = 58; x <= 74; x++)
    if (map.get("ground", x, y) === GROUND.path) {
      map.set("ground", x, y, GROUND.grass);
      map.set("paths", x, y, 0);
    }
const path = brush(
  new Mask(W, H),
  curve([
    [67.5, 36.5],
    [69.4, 31],
    [68.4, 25],
    [67, 20],
    [64.8, 17],
    [62, 16.6],
  ]),
  2.9,
  { wander: 0.15, seed: 6 },
);
path.each((x, y) => {
  if (isWater(x, y) || y > 31) return;
  map.set("ground", x, y, GROUND.path);
  map.set("paths", x, y, 1);
});
const road = map.mask(
  (x, y) =>
    [GROUND.path, GROUND.earth].includes(map.get("ground", x, y)) &&
    !jetty.has(x, y),
);

// ---------------------------------------------------------------- the fair's ground
const fair = JSON.parse(
  readFileSync(
    new URL("../../src/content/festival-spots.json", import.meta.url),
  ),
).festivals["seedswap-fair"];
const keep = new Mask(W, H);
for (const [x, y] of [...Object.values(fair.spots), ...fair.starts])
  keep.rect(x - 1, y - 1, x + 1, y + 1);
for (const [x, y] of [...fair.hunt.odd, ...fair.hunt.even]) keep.set(x, y);
/** The green: nothing solid and no litter from here on. */
const green = new Mask(W, H).rect(68, 12, 83, 33);
// The woods behind the grove draw back a little, to an uneven edge.
for (let x = 61; x <= 90; x++)
  for (let y = Math.round(3.4 + 2.2 * noise(x, 3, 5, 9)); y <= 9; y++)
    if (map.get("objects", x, y) === OBJECT.tree) open(x, y);
// The show trees there give way to the grove.
const bed = (x, y) => x >= 60 && x <= 92 && y >= 5 && y <= 11;
map.remove("markers", (o) => {
  const [x, y] = [Math.floor(o.x / 16), Math.floor(o.y / 16)];
  return o.type === "tree" && prop(o, "cosmetic") && bed(x, y);
});
// Trees, stones, twigs and weeds leave the fair's quiet layer: they no longer stand in its way.
const moved = quiet.objects.filter((o) =>
  ["tree", "rock", "twig", "weed"].includes(o.type),
);
map.remove(quiet.name, (o) => moved.includes(o));
map.layer("markers").objects.push(...moved);

const at = ({ x, y }) => `${x},${y}`;
const items = () =>
  ["tree", "rock", "twig", "weed", "forage"].flatMap((c) =>
    map.objects(c).map((m) => ({ ...m, cls: c })),
  );
/** A scenery picture over the cell, or close enough to a trunk there to tangle with it. */
const pieces = () => map.objects("scenery", "markers");
const tangled = (x, y, list) =>
  list.some((p) => {
    const [w, h] = SCENERY_PIECES[prop(p.o, "art")].size;
    return (
      Math.abs(p.x - x) < w / 32 + 0.3 && y > p.y - h / 16 - 0.5 && y <= p.y + 1
    );
  });
const beside = (x, y) => {
  for (let dy = -1; dy <= 1; dy++)
    for (let dx = -1; dx <= 1; dx++)
      if (map.blocked(x + dx, y + dy)) return true;
  return false;
};
const byRoad = road.grow(1);
const treeOk = (x, y) =>
  !beside(x, y) &&
  !keep.has(x, y) &&
  !byRoad.has(x, y) &&
  !road.has(x, y - 2) &&
  !road.has(x, y - 3) &&
  !isWater(x, y);

// The grove: loose clumps along the north side, clear of the green.
const grove = moved.filter((o) => o.type === "tree");
// Undergrowth in the bed makes room; the grove brings its own shade.
for (const { o, x, y } of pieces())
  if (bed(x, y) && random() < 0.6) map.clearScenery(o);
/** Trees in a line with this one, near enough to read as a row. */
const lined = (x, y, list) =>
  list.filter(
    (t) =>
      (t.x === x && Math.abs(t.y - y) < 6) ||
      (t.y === y && Math.abs(t.x - x) < 7),
  ).length;
const spots = [];
const under = pieces();
for (let tries = 0; spots.length < grove.length; tries++) {
  if (tries > 200000) throw new Error(`grove: room for ${spots.length}`);
  const [s] = scatterClumps(
    1,
    [
      [
        [66, 8.5, 5],
        [73, 8, 5],
        [81, 8.5, 5],
        [87, 9, 4],
      ][Math.floor(random() * 4)],
    ],
    {
      gap: 0,
      random,
      ok: (x, y) =>
        bed(x, y) && !green.has(x, y) && treeOk(x, y) && !tangled(x, y, under),
    },
  );
  if (spots.some((t) => Math.hypot(t.x - s.x, t.y - s.y) < 2)) continue;
  if (lined(s.x, s.y, spots) > (tries > 50000 ? 1 : 0)) continue;
  spots.push(s);
}
spots.forEach((s, i) => map.move(grove[i], s.x, s.y));

// ---------------------------------------------------------------- no rows in the other groves
const GROVES = [
  [8, 40, 30, 54],
  [6, 58, 28, 76],
  [38, 84, 62, 104],
  [88, 44, 112, 58],
  [88, 92, 112, 112],
];
let nudged = 0;
for (const [a, b, c, d] of GROVES)
  for (let pass = 0; pass < 3; pass++)
    for (const t of map.objects("tree")) {
      if (prop(t.o, "cosmetic")) continue;
      if (t.x < a || t.x > c || t.y < b || t.y > d) continue;
      const others = map.objects("tree").filter((u) => u.o !== t.o);
      const was = lined(t.x, t.y, others);
      if (!was) continue;
      const goods = items().filter((g) => g.cls !== "tree");
      let best;
      for (let dy = -2; dy <= 2; dy++)
        for (let dx = -2; dx <= 2; dx++) {
          const [x, y] = [t.x + dx, t.y + dy];
          if (x < a || x > c || y < b || y > d || !treeOk(x, y)) continue;
          if (others.some((u) => Math.hypot(u.x - x, u.y - y) < 2)) continue;
          if (tangled(x, y, under)) continue;
          // Nothing to pick up may end under the trunk or behind the crown.
          if (
            goods.some(
              (g) => Math.abs(g.x - x) <= 1 && g.y <= y && g.y >= y - 3,
            )
          )
            continue;
          const score = lined(x, y, others) + Math.hypot(dx, dy) / 10;
          if (!best || score < best.score) best = { x, y, score };
        }
      if (best && best.score < was) {
        map.move(t.o, best.x, best.y);
        nudged++;
      }
    }

// ---------------------------------------------------------------- what stands in the way moves on
let gone = 0;
for (const { o, x, y } of pieces()) {
  const art = prop(o, "art");
  const wet = /^(reed|bulrush|shore-|sunk|stepping|lily|jetty)/.test(art);
  const cells = footCells(art, x, y);
  const bad =
    wet !== isWater(x, y) ||
    map.get("objects", x, y) === OBJECT.wall ||
    (!wet && [[x, y], ...cells].some(([a, b]) => byRoad.has(a, b))) ||
    cells.some(([a, b]) => map.get("objects", a, b));
  // Only where this pass changed the ground; the rest was settled by the first.
  const near =
    (x >= 58 && x <= 74 && y >= 12 && y <= 31) ||
    LEDGES.some(
      ({ area: [a, b, c, d] }) => x >= a && x <= c && y >= b && y <= d + 1,
    );
  if (!near || !bad || /jetty|camp|sign|toad/.test(art)) continue;
  for (const [a, b] of cells)
    if (!map.get("objects", a, b)) map.set("collision", a, b, 0);
  map.remove("markers", (q) => q === o);
  gone++;
}
const litter = new Set(moved);
let rehomed = 0;
for (const kind of ["rock", "twig", "weed", "forage"])
  for (const m of map.objects(kind)) {
    const inFair = m.layer === quiet.name;
    const walk = flood(map, [73, 116]);
    const here = items().filter((i) => i.o !== m.o);
    const taken = new Set(here.map(at));
    const trees = here.filter((i) => i.cls === "tree");
    const hidden = (x, y) =>
      trees.some((t) => Math.abs(t.x - x) <= 1 && y <= t.y && y >= t.y - 3) ||
      tangled(x, y, under);
    const ok = (x, y) =>
      walk.has(x, y) &&
      !byRoad.has(x, y) &&
      !isWater(x, y) &&
      !taken.has(`${x},${y}`) &&
      !keep.has(x, y) &&
      (inFair || !green.has(x, y));
    const bad =
      !walk.has(m.x, m.y) ||
      taken.has(at(m)) ||
      path.has(m.x, m.y) || // not the onion bank, which is earth too
      (litter.has(m.o) && green.has(m.x, m.y));
    if (!bad) continue;
    const cells = [];
    map.mask(ok).each((x, y) =>
      cells.push({
        x,
        y,
        d: Math.hypot(x - m.x, y - m.y) + (hidden(x, y) ? 8 : 0),
      }),
    );
    cells.sort((p, q) => p.d - q.d);
    const to = cells[Math.floor(random() * 6)];
    map.move(m.o, to.x, to.y);
    rehomed++;
  }

// ---------------------------------------------------------------- report
const walk = flood(map, [73, 116]);
const lost = [];
keep.each((x, y) => {
  if (!walk.has(x, y) && !isWater(x, y)) lost.push(`${x},${y}`);
});
const water = map.mask(isWater).data.reduce((a, b) => a + b);
console.log(
  `grove of ${grove.length} moved; ${nudged} trees nudged out of rows; ${gone} pieces taken off, ${rehomed} things moved on; water ${water} tiles; fair ground shut: ${lost.join(" ") || "none"}`,
);
if (process.argv.includes("--ascii"))
  for (const box of [
    [0, 0, 119, 42],
    [40, 74, 66, 86],
  ])
    console.log(ascii(map, box));
if (!process.argv.includes("--dry")) await map.save({ sameRev: true });
