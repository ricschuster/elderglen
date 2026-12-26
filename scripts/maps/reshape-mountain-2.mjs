// The Mountain's second pass (note 147, M2), after the cliffs learned to bend: stone stairs where a
// road climbs a ledge, benches with smaller steps, a stone road above the pass, and lanterns along the
// roads. It follows `reshape-mountain.mjs`.
//
// A ONE TIME RECORD, as that one is: `mountain.json` is the source (ADR 0014). It refuses to run
// again. It ran on the map as of commit 6f9ef1ef2: node scripts/maps/reshape-mountain-2.mjs [--dry]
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

const map = loadMap("mountain");
const artOf = (o) => o.properties?.find((p) => p.name === "art")?.value;
if (map.objects("scenery").some(({ o }) => artOf(o)?.startsWith("stairs"))) {
  console.error("The second pass is done already: edit mountain.json itself.");
  process.exit(1);
}
const [W, H] = [map.w, map.h];
const mask = () => new Mask(W, H);
const START = [3, 37];
const reachedBefore = flood(map, START);

// ---------------------------------------------------------------- the rock
/** Columns `[from, to, back row, foot row]` of the benches that change; `area` holds the old ones. */
const BENCHES = [
  {
    // The step down from the lake, with the stair at x 19 to 21.
    area: [13, 27, 45, 33],
    runs: [
      [13, 18, 27, 32],
      [22, 27, 27, 32],
      [28, 33, 28, 31],
      [34, 40, 28, 32],
      [41, 45, 27, 33],
    ],
  },
  {
    // The step up to the mine, with the stair at x 62 to 64.
    area: [54, 26, 71, 31],
    runs: [
      [54, 61, 26, 31],
      [65, 71, 26, 31],
    ],
  },
  {
    // The lower shelf, one ledge now, with the stair at x 22 to 24.
    area: [15, 53, 33, 61],
    runs: [
      [15, 21, 53, 57],
      [25, 28, 53, 57],
      [29, 33, 55, 59],
    ],
  },
  {
    // The east shoulder steps back round the old drift.
    area: [75, 21, 75, 26],
    runs: [[75, 75, 21, 21]],
  },
];
const newRock = mask();
for (const { area, runs } of BENCHES) {
  const rock = mask();
  for (const [a, b, back, foot] of runs) rock.rect(a, back, b, foot);
  for (let y = area[1]; y <= area[3]; y++)
    for (let x = area[0]; x <= area[2]; x++) {
      const was = map.get("objects", x, y) === OBJECT.wall;
      if (rock.has(x, y)) {
        if (!was) newRock.set(x, y);
        map.set("ground", x, y, GROUND.grass);
        map.set("paths", x, y, 0);
        map.set("objects", x, y, OBJECT.wall);
        map.set("collision", x, y, 1);
      } else if (was) {
        map.set("objects", x, y, 0);
        map.set("collision", x, y, 0);
      }
    }
}

// ---------------------------------------------------------------- the ways up
const paint = (m, ground) =>
  m.each((x, y) => {
    const g = map.get("ground", x, y);
    if (
      map.get("objects", x, y) ||
      g === GROUND.water ||
      (ground === GROUND.earth && g === GROUND.path)
    )
      return;
    map.set("ground", x, y, ground);
    map.set("paths", x, y, 1);
  });
const clearWay = (x0, y0, x1, y1) =>
  mask()
    .rect(x0, y0, x1, y1)
    .each((x, y) => {
      const g = map.get("ground", x, y);
      if (g !== GROUND.earth && g !== GROUND.path) return;
      map.set("ground", x, y, GROUND.grass);
      map.set("paths", x, y, 0);
    });
const way = (points, width, seed) =>
  brush(mask(), curve(points), width, { wander: 0.25, seed });
// Above the pass the road is bare stone, as all ground at the mine: one join, under the stair.
for (let y = 0; y <= 31; y++)
  for (let x = 54; x < W; x++)
    if (map.get("ground", x, y) === GROUND.path)
      map.set("ground", x, y, GROUND.earth);
clearWay(16, 25, 23, 33);
paint(
  way(
    [
      [20.5, 35.6],
      [20.5, 32],
      [20.5, 27],
      [19.4, 25],
      [17.4, 22.6],
    ],
    2.8,
    31,
  ),
  GROUND.earth,
);
paint(
  way(
    [
      [20.5, 26.4],
      [25, 25.9],
      [31, 26.2],
    ],
    2.4,
    32,
  ),
  GROUND.earth,
);
paint(mask().rect(19, 27, 21, 33), GROUND.earth);
paint(mask().rect(22, 52, 24, 59), GROUND.earth);
paint(mask().rect(62, 25, 64, 31), GROUND.earth);
paint(mask().rect(62, 32, 64, 34), GROUND.path);

// ---------------------------------------------------------------- what stood in the way
const road = map.mask((x, y) =>
  [GROUND.path, GROUND.earth].includes(map.get("ground", x, y)),
);
const SMALL = ["tree", "rock", "twig", "weed", "forage"];
const kept = mask();
for (const cls of [...SMALL, "entry", "service", "exit"])
  for (const { x, y } of map.objects(cls)) kept.set(x, y);
const free = (x, y) =>
  map.get("ground", x, y) !== GROUND.water &&
  !map.get("objects", x, y) &&
  !map.blocked(x, y) &&
  !kept.has(x, y) &&
  !road.has(x, y);
/** The nearest tile that is free and `ok`, and that the player can walk beside. */
const near = (x, y, ok = () => true, reach = flood(map, START)) => {
  let best;
  for (let cy = y - 8; cy <= y + 8; cy++)
    for (let cx = x - 8; cx <= x + 8; cx++) {
      const d = Math.hypot(cx - x, cy - y);
      if ((!best || d < best.d) && reach.has(cx, cy) && free(cx, cy))
        if (ok(cx, cy)) best = { x: cx, y: cy, d };
    }
  if (!best) throw new Error(`no room near ${x},${y}`);
  return best;
};
const moved = [];
const shift = (o, x, y, to) => {
  map.move(o, to.x, to.y);
  kept.set(x, y, 0).set(to.x, to.y);
  moved.push(`${o.class} ${x},${y} to ${to.x},${to.y}`);
};
// Big pieces first, by hand; small scenery that the rock took goes.
const FIRM = {
  "boulder-large@21,58": [19, 59],
  "dry-shrub@68,26": [67, 25],
};
for (const { o, x, y, layer } of map.objects("scenery")) {
  const art = artOf(o);
  if (layer !== "markers") continue;
  const to = FIRM[`${art}@${x},${y}`];
  const buried = newRock.has(x, y);
  if (!to && !buried) continue;
  for (const [cx, cy] of footCells(art, x, y))
    if (map.get("objects", cx, cy) !== OBJECT.wall)
      map.set("collision", cx, cy, 0);
  if (to) {
    map.move(o, ...to);
    for (const [cx, cy] of footCells(art, ...to)) {
      if (road.has(cx, cy) || map.get("objects", cx, cy))
        throw new Error(`${art} has no room at ${cx},${cy}`);
      map.set("collision", cx, cy, 1);
    }
  } else map.remove("markers", (q) => q === o);
  moved.push(`${art} ${x},${y} ${to ? `to ${to}` : "gone"}`);
}
const trees = () => map.objects("tree");
for (const cls of SMALL)
  for (const { o, x, y } of map.objects(cls)) {
    const hides = cls === "tree" && x === 64 && y === 38; // its crown lay over the road
    const stands =
      map.blocked(x, y) || (road.has(x, y) && !reachedBefore.has(x, y));
    const onWay =
      road.has(x, y) &&
      ((x >= 18 && x <= 25 && y >= 22 && y <= 60) ||
        (x >= 61 && x <= 65 && y >= 24 && y <= 34));
    if (!hides && !onWay && !(stands && (newRock.has(x, y) || cls !== "tree")))
      continue;
    shift(
      o,
      x,
      y,
      near(
        hides ? 67 : x,
        y,
        (cx, cy) =>
          cls !== "tree" ||
          (trees().every(
            (t) => t.o === o || Math.hypot(t.x - cx, t.y - cy) >= 2,
          ) &&
            [-1, 0, 1].every(
              (d) => !road.has(cx + d, cy) && !road.has(cx + d, cy - 2),
            )),
      ),
    );
  }

// ---------------------------------------------------------------- stairs, lanterns, the tops
map.scenery("stairs-brown-3-tall", 20, 32);
map.scenery("stairs-3-tall", 63, 31);
map.scenery("stairs-brown-3-short", 23, 57);
for (const [x, y, flip] of [
  [5, 34], // the road from the Forest
  [22, 33, true], // the foot of the lake stair
  [18, 25], // and its top
  [25, 47], // the forge
  [53, 34], // the footbridge
  [61, 33], // the foot of the mine stair
  [66, 25, true], // and its top
  [43, 53], // the river road
  [59, 50], // the hall road
  [21, 58], // the hollow
]) {
  const at = near(x, y);
  map.scenery("pit-lantern", at.x, at.y, { flip: !!flip });
  kept.set(at.x, at.y);
  moved.push(`lantern ${at.x},${at.y}`);
}
for (const [art, x, y] of [
  ["heather-a", 50, 13],
  ["dry-shrub", 55, 13],
  ["grass-tuft", 47, 11],
  ["bent-pine", 77, 29],
  ["heather-b", 78, 17],
  ["grass-tuft", 76, 23],
  ["heather-a", 70, 27],
  ["heather-b", 56, 27],
  ["bush-small-a", 38, 29],
  ["grass-tuft", 31, 29],
  ["fern-small", 26, 28],
  ["heather-a", 10, 28],
  ["bush-small-b", 4, 28],
  ["heather-b", 18, 53],
  ["fern-small", 27, 53],
  ["grass-tuft", 68, 56],
  ["heather-a", 75, 56],
])
  map.scenery(art, x, y);

// The mine's mouth stands in the rock now, so the strip of ground behind it (note 146 G12) is closed.
map.remove("markers", (o) => o.name === "behind-mine");
for (let x = 66; x <= 70; x++) map.set("collision", x, 7, 1);

// ---------------------------------------------------------------- the checks
const reach = flood(map, START);
const lost = [];
reachedBefore.each((x, y) => {
  if (!reach.has(x, y) && !map.blocked(x, y) && !kept.has(x, y))
    lost.push(`${x},${y}`);
});
console.log(moved.join("; "));
console.log("cut off:", lost.join(" ") || "none");
if (process.argv.includes("--ascii") || process.argv.includes("--dry"))
  console.log(ascii(map));
if (!process.argv.includes("--dry")) await map.save({ sameRev: true });
