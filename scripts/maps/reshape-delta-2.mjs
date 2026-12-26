// The delta's second pass (note 147, M4): cliffs that taper in place of square ends, the headland's
// foot in the lagoon, and dune grass in patches without corners. It follows `reshape-delta.mjs`.
//
// A ONE TIME RECORD, as that one is: `delta.json` is the source (ADR 0014). It refuses to run
// again. It ran on the map as of commit bdcf44119: node scripts/maps/reshape-delta-2.mjs [--dry]
import {
  GROUND,
  OBJECT,
  ascii,
  flood,
  footCells,
  loadMap,
} from "./reshape-lib.mjs";

const map = loadMap("delta");
if (map.get("objects", 99, 47) !== OBJECT.wall) {
  console.error("The second pass is done already: edit delta.json itself.");
  process.exit(1);
}
const problems = [];

// ---------------------------------------------------------------- cliffs: steps, no square ends
/** `area` holds the old rock, `[x0, y0, x1, y1]`; `rows` the new, `[from, to, back row, foot row]`. */
const ROCK = [
  {
    // The mossy bank over the farm road sinks into the meadow at its east end.
    area: [0, 12, 10, 17],
    rows: [
      [0, 3, 11, 17],
      [4, 7, 12, 16],
      [8, 10, 13, 15],
    ],
  },
  {
    // The heath's ledge, low at both ends and as deep as the stairs beside them.
    area: [73, 11, 86, 18],
    rows: [
      [72, 74, 12, 14],
      [75, 77, 11, 15],
      [80, 81, 11, 15],
      [82, 84, 12, 16],
      [85, 87, 14, 17],
    ],
  },
  {
    // The headland. Its foot stands in the lagoon, and its east arm ends in boulders and pines.
    area: [85, 29, 99, 49],
    rows: [
      [85, 85, 32, 36],
      [86, 87, 31, 38],
      [88, 89, 30, 38],
      [90, 92, 30, 37],
      [93, 94, 31, 36],
      [95, 97, 30, 39],
      [98, 99, 29, 42],
    ],
  },
];
for (const { area, rows } of ROCK) {
  const [x0, y0, x1, y1] = area;
  for (let y = y0; y <= y1; y++)
    for (let x = x0; x <= x1; x++)
      if (map.get("objects", x, y) === OBJECT.wall) {
        map.set("objects", x, y, 0);
        map.set("collision", x, y, 0);
      }
  for (const [a, b, back, foot] of rows)
    for (let y = back; y <= foot; y++)
      for (let x = a; x <= b; x++) {
        if (map.get("ground", x, y) === GROUND.path)
          problems.push(`rock on a way at ${x},${y}`);
        map.set("objects", x, y, OBJECT.wall);
        map.set("collision", x, y, 1);
        map.set("ground", x, y, GROUND.grass);
      }
}

// ---------------------------------------------------------------- ground
const ground = (cells, kind) => {
  for (const [x, y] of cells) map.set("ground", x, y, kind);
};
const run = (y, x0, x1) =>
  Array.from({ length: x1 - x0 + 1 }, (_, i) => [x0 + i, y]);
// The sea reaches the headland's foot, so nobody walks round the broken footbridge.
ground(run(39, 86, 89), GROUND.water);
for (const [x, y] of run(39, 86, 89)) map.set("collision", x, y, 1);
// Dune grass in slanting patches.
ground([...run(33, 70, 73), ...run(34, 70, 73)], GROUND.earth);
ground(
  [
    ...run(32, 73, 75),
    ...run(33, 71, 75),
    ...run(34, 69, 73),
    ...run(35, 69, 70),
  ],
  GROUND.grass,
);
ground([...run(41, 66, 68), ...run(42, 66, 68)], GROUND.earth);
ground(
  [...run(41, 66, 67), ...run(42, 66, 69), ...run(43, 67, 68)],
  GROUND.grass,
);
ground([...run(39, 83, 84), ...run(42, 84, 85)], GROUND.grass);
// Pines on a grass bank where the headland's arm ends.
for (let y = 43; y <= 48; y++) {
  ground([[99, y]], GROUND.grass);
  if (y !== 43 && y !== 46) continue;
  map.set("objects", 99, y, OBJECT.tree);
  map.set("collision", 99, y, 1);
}
ground(
  [
    [98, 43],
    [98, 44],
  ],
  GROUND.grass,
);

// ---------------------------------------------------------------- pictures
const markers = map.layer("markers").objects;
const clear = (art, x, y) => {
  const hit = map
    .objects("scenery", "markers")
    .find((m) => m.o.name === art && m.x === x && m.y === y);
  if (!hit) return problems.push(`no ${art} at ${x},${y}`);
  map.clearScenery(hit.o);
};
const put = (art, x, y, flip = false, on = "ground") => {
  for (const [cx, cy] of footCells(art, x, y)) {
    const rock = map.get("objects", cx, cy) === OBJECT.wall;
    if (on === "rock" ? !rock : map.blocked(cx, cy))
      problems.push(`${art} ${x},${y} has no room at ${cx},${cy}`);
  }
  map.scenery(art, x, y, { flip });
};
// The bench by the hidden pool stood half behind an oak.
clear("camp-bench", 25, 14);
put("camp-bench", 24, 14);
put("grey-boulder-medium", 98, 45);
put("grey-boulder-medium", 98, 48, true);
put("marram-a", 97, 43);
// A lamp for the night by the footbridge and by each of the two doors.
put("cove-lantern", 60, 38);
put("cove-lantern", 49, 41);
put("cove-lantern", 77, 28);
// Life on the bare tops.
for (const [art, x, y, flip] of [
  ["bush-small-a", 1, 13],
  ["fern-medium", 5, 13, true],
  ["heather-a", 76, 12],
  ["heather-b", 81, 12],
  ["grey-boulder-medium", 83, 13],
  ["heather-a", 86, 15, true],
])
  put(art, x, y, flip, "rock");

// Lamplight Evening: lanterns light the way in from the footbridge too.
const FEST = "lamplight-evening";
for (const [x, y] of [
  [68, 35],
  [75, 35],
  [71, 40],
]) {
  if (map.blocked(x, y) || map.get(`collision-${FEST}`, x, y))
    problems.push(`lantern-pole ${x},${y} has no room`);
  map.scenery("lantern-pole", x, y, {
    layer: `markers-${FEST}`,
    block: `collision-${FEST}`,
  });
}

// ---------------------------------------------------------------- report
const walk = flood(map, [13, 3]);
if (walk.has(93, 45))
  problems.push("the tide pools are open without the bridge");
for (const o of markers.filter((o) =>
  ["forage", "rock", "twig", "weed"].includes(o.class),
)) {
  const [x, y] = [Math.floor(o.x / 16), Math.floor(o.y / 16)];
  if (map.get("collision", x, y))
    problems.push(`${o.name} shut in at ${x},${y}`);
}
console.log(problems.join("\n") || "every place fits");
if (process.argv.includes("--ascii")) console.log(ascii(map, [66, 8, 99, 52]));
if (!process.argv.includes("--dry")) await map.save({ sameRev: true });
