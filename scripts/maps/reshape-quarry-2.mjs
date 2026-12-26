// The Quarry's second pass (note 147, M3), after the cliffs learned to bend: stone stairs between the
// benches, a narrow cutting for the rails, softer inner corners, one long east wall, grass that lies
// along the rock, and the lanterns moved to the stairs. It follows `reshape-quarry.mjs`.
//
// A ONE TIME RECORD, as that one is: `quarry.json` is the source (ADR 0014). It refuses to run again.
// It ran on the map as of commit 104d67048: node scripts/maps/reshape-quarry-2.mjs [--dry]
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
  tidy,
} from "./reshape-lib.mjs";

const map = loadMap("quarry");
const artOf = (o) => o.properties?.find((p) => p.name === "art")?.value;
if (map.objects("scenery").some(({ o }) => artOf(o)?.startsWith("stairs"))) {
  console.error("The second pass is done already: edit quarry.json itself.");
  process.exit(1);
}
const [W, H] = [map.w, map.h];
const mask = () => new Mask(W, H);
const START = [3, 22];
const reachedBefore = flood(map, START);

// ---------------------------------------------------------------- the rock
/** Columns `[from, to, back row, foot row]` of the benches that change; `area` holds the old ones. */
const BENCHES = [
  {
    // Below the camp, with the stair at x 15 to 17.
    area: [5, 11, 26, 17],
    runs: [
      [5, 8, 12, 16],
      [9, 14, 12, 17],
      [18, 20, 11, 17],
      [21, 23, 11, 15],
      [24, 26, 10, 13],
    ],
  },
  {
    // Below the lookout, with the stair at x 50 to 52; the lump south of it is gone.
    area: [43, 11, 57, 23],
    runs: [
      [43, 45, 11, 14],
      [46, 49, 11, 16],
      [53, 55, 11, 16],
      [56, 57, 11, 17],
    ],
  },
  { area: [55, 4, 57, 5], runs: [[55, 57, 4, 5]] }, // the lookout's corner
  {
    // Down to the cut in the east, with the stair at x 44 to 46.
    area: [38, 32, 57, 39],
    runs: [
      [38, 43, 32, 36],
      [47, 52, 32, 36],
      [53, 55, 33, 37],
      [56, 57, 33, 39],
    ],
  },
  {
    // The cutting of the rails, x 15 to 17, and the corner in the west.
    area: [5, 30, 24, 37],
    runs: [
      [5, 6, 30, 37],
      [7, 7, 30, 35],
      [8, 14, 31, 35],
      [18, 24, 31, 34],
    ],
  },
];
const newRock = mask();
const freed = mask();
for (const { area, runs } of BENCHES) {
  const rock = mask();
  for (const [a, b, back, foot] of runs) rock.rect(a, back, b, foot);
  for (let y = area[1]; y <= area[3]; y++)
    for (let x = area[0]; x <= area[2]; x++) {
      const was = map.get("objects", x, y) === OBJECT.wall;
      if (rock.has(x, y)) {
        if (!was) newRock.set(x, y);
        map.set("ground", x, y, GROUND.earth);
        map.set("paths", x, y, 0);
        map.set("objects", x, y, OBJECT.wall);
        map.set("collision", x, y, 1);
      } else if (was) {
        freed.set(x, y);
        map.set("objects", x, y, 0);
        map.set("collision", x, y, 0);
      }
    }
}
const wall = (x, y) => map.get("objects", x, y) === OBJECT.wall;

// ---------------------------------------------------------------- the ways: nothing grows on them
const ways = mask()
  .rect(15, 10, 17, 19)
  .rect(50, 10, 52, 18)
  .rect(44, 31, 46, 38)
  .rect(15, 30, 17, 37);
ways.each((x, y) => {
  if (wall(x, y)) throw new Error(`rock in the way at ${x},${y}`);
  map.set("paths", x, y, 1);
  map.set("ground", x, y, GROUND.earth);
});

// ---------------------------------------------------------------- grass along the rock, no round patches
const gone = mask()
  .rect(3, 16, 9, 19)
  .rect(22, 13, 27, 17)
  .rect(36, 12, 43, 17)
  .rect(5, 4, 5, 11)
  .rect(54, 6, 57, 11)
  .rect(54, 17, 57, 24)
  .rect(4, 36, 9, 41)
  .rect(17, 39, 24, 41);
gone.each((x, y) => {
  if (map.get("ground", x, y) === GROUND.grass)
    map.set("ground", x, y, GROUND.earth);
});
const green = mask();
for (const [i, [width, ...points]] of [
  [2.4, [3, 16.8], [5, 17.8], [8.4, 17.9], [12, 18.9]],
  [2.6, [21, 16.8], [24, 15.2], [27.6, 13]],
  [2.6, [38, 13.8], [42, 14], [45, 16], [48, 17.8]],
  [3, [53.6, 7], [56.4, 8], [57, 11]],
  [2.8, [54, 17.8], [57, 19.4], [57.2, 26]],
  [3.4, [7.4, 37], [6, 39.4], [10, 40.6]],
].entries())
  brush(green, curve(points), width, { wander: 0.9, seed: 200 + i });
tidy(green, 2);
green.each((x, y) => {
  if (map.get("ground", x, y) === GROUND.earth)
    if (!wall(x, y) && !ways.has(x, y) && x > 2 && !(x < 4 && y > 18))
      map.set("ground", x, y, GROUND.grass);
});

// ---------------------------------------------------------------- what stood in the way
const inPad = (x, y) =>
  map
    .layer("markers")
    .objects.some(
      (o) =>
        o.width > 0 &&
        o.properties?.some((p) => p.name === "pad" && p.value) &&
        x >= o.x / 16 &&
        y >= o.y / 16 &&
        x < (o.x + o.width) / 16 &&
        y < (o.y + o.height) / 16,
    );
const kept = mask();
for (const cls of ["tree", "rock", "entry", "service", "exit"])
  for (const { x, y } of map.objects(cls)) kept.set(x, y);
for (const { x, y } of map.objects("scenery")) kept.set(x, y);
kept.set(49, 17).set(47, 37); // two new lanterns
const free = (x, y) =>
  !wall(x, y) &&
  !map.blocked(x, y) &&
  !kept.has(x, y) &&
  map.get("ground", x, y) !== GROUND.water;
/** The nearest tile that is free and `ok`, and that the player can walk to. */
const near = (x, y, ok = () => true) => {
  const reach = flood(map, START);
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
// Pieces that move, by hand; null takes one away. What the rock took goes too.
const FIRM = {
  "pit-lantern@18,17": [18, 18], // the foot of the camp stair
  "pit-lantern@44,31": [43, 31], // the head of the stair to the cut
  "cut-blocks-small@21,17": [22, 17],
  "stone-bench@50,10": [47, 10],
  "grey-boulder-large@55,39": null,
  "grey-boulder-large@56,19": [56, 20],
};
for (const { o, x, y, layer } of map.objects("scenery")) {
  const art = artOf(o);
  const key = `${art}@${x},${y}`;
  const cells = footCells(art, x, y);
  const hit =
    newRock.has(x, y) ||
    cells.some(([cx, cy]) => newRock.has(cx, cy) || ways.has(cx, cy)) ||
    (ways.has(x, y) && !/^rail|^mine/.test(art));
  if (!(key in FIRM) && !hit) continue;
  for (const [cx, cy] of cells)
    if (!wall(cx, cy)) map.set("collision", cx, cy, 0);
  const to = FIRM[key];
  if (to) {
    map.move(o, ...to);
    for (const [cx, cy] of footCells(art, ...to)) {
      if (ways.has(cx, cy) || wall(cx, cy))
        throw new Error(`${art} has no room at ${cx},${cy}`);
      map.set("collision", cx, cy, 1);
    }
    kept.set(...to);
  } else map.remove(layer, (q) => q === o);
  moved.push(`${key} ${to ? `to ${to}` : "gone"}`);
}
for (const cls of ["rock", "tree"])
  for (const { o, x, y } of map.objects(cls)) {
    if (!newRock.has(x, y) && !ways.has(x, y) && !map.blocked(x, y)) continue;
    const to = near(
      x,
      y,
      (cx, cy) => !map.get("paths", cx, cy) && !inPad(cx, cy),
    );
    map.move(o, to.x, to.y);
    kept.set(to.x, to.y);
    moved.push(`${cls} ${x},${y} to ${to.x},${to.y}`);
  }

// ---------------------------------------------------------------- stairs, lanterns, plants
map.scenery("stairs-3-tall", 16, 17);
map.scenery("stairs-3-tall", 51, 16);
map.scenery("stairs-3-short", 45, 36);
for (const [art, x, y, flip] of [
  ["pit-lantern", 49, 17, true], // the foot of the lookout stair
  ["pit-lantern", 47, 37], // the foot of the stair to the cut
  ["grey-boulder-medium", 54, 38],
  ["heather-a", 6, 17],
  ["grass-tuft", 10, 18],
  ["heather-b", 26, 14],
  ["fern-small", 22, 16],
  ["heather-a", 42, 14],
  ["grass-tuft", 46, 17],
  ["heather-b", 57, 10],
  ["bent-pine", 57, 18, true], // over the corner of the lookout's bench
  ["grass-tuft", 55, 7],
  ["heather-a", 57, 22],
  ["dry-shrub", 57, 24],
  ["fern-small", 8, 40],
  ["grass-tuft", 18, 41],
  ["heather-b", 24, 41],
  // Tough plants on the bare tops.
  ["heather-a", 11, 13],
  ["grass-tuft", 19, 12],
  ["heather-b", 47, 12],
  ["grass-tuft", 55, 12],
  ["heather-b", 50, 33],
  ["grass-tuft", 41, 33],
  ["heather-a", 21, 32],
  ["dry-shrub", 12, 32],
  // The wide floor west of the derrick.
  ["spoil-heap", 19, 26],
  ["dry-shrub", 13, 25],
  ["grass-tuft", 18, 24],
  ["grass-tuft", 27, 23],
  ["dry-shrub", 29, 26],
  ["heather-b", 40, 24],
  ["grass-tuft", 47, 28],
]) {
  const taken = map
    .objects("scenery")
    .find((s) => s.x === x && s.y === y && !artOf(s.o).startsWith("moss"));
  if (taken || (kept.has(x, y) && art !== "pit-lantern")) {
    moved.push(`no ${art} at ${x},${y}`);
    continue;
  }
  map.scenery(art, x, y, { flip: !!flip });
}

// ---------------------------------------------------------------- the checks
const reach = flood(map, START);
const lost = [];
const trees = mask();
for (const { x, y } of map.objects("tree")) trees.set(x, y);
reachedBefore.or(freed).each((x, y) => {
  if (!reach.has(x, y) && !map.blocked(x, y) && !trees.has(x, y))
    lost.push(`${x},${y}`);
});
console.log(moved.join("; "));
console.log("cut off:", lost.join(" ") || "none");
if (process.argv.includes("--dry")) console.log(ascii(map));
else await map.save({ sameRev: true });
