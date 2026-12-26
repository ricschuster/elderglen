// The Harvest Showing's green and both Hollow Eve mazes in their own pictures (note 147, M7): the
// placeholder houses and squares go, `scenery` markers come. These maps are open on their festival
// only, so everything lies on the plain layers. The mazes' walls, sights, chest and ways stay.
//
// A ONE TIME RECORD, like `festivals-forest.mjs`: the map files are the source (ADR 0014). It
// refuses to run on a map that has scenery.
//   node scripts/maps/festivals-green-hedge.mjs [--dry]
import { readFileSync } from "node:fs";
import { SCENERY_PIECES } from "../../src/core/scenery.ts";
import {
  ascii,
  blob,
  brush,
  curve,
  flood,
  footCells,
  GROUND,
  loadMap,
  noise,
  OBJECT,
} from "./reshape-lib.mjs";

const dry = process.argv.includes("--dry");
const spots = JSON.parse(
  readFileSync(
    new URL("../../src/content/festival-spots.json", import.meta.url),
  ),
).festivals;
const problems = [];

/** Put the pieces down, each on open ground, clear of people, starts and services. */
function dress(map, f, pieces) {
  const key = (x, y) => `${x},${y}`;
  const people = Object.values(f.spots);
  const free = new Set([...people, ...f.starts].map(String));
  const services = new Map(
    map.objects("service").map((s) => [key(s.x, s.y), s.o.name]),
  );
  const taken = new Map();
  for (const [art, x, y, flip] of pieces) {
    const at = `${map.id}: ${art} ${x},${y}`;
    for (const [cx, cy] of footCells(art, x, y)) {
      const c = key(cx, cy);
      if (free.has(c)) problems.push(`${at} takes ${c}`);
      if (taken.has(c)) problems.push(`${at} on ${taken.get(c)} at ${c}`);
      if (map.get("objects", cx, cy)) problems.push(`${at} in a wall at ${c}`);
      taken.set(c, art);
    }
    if (art.startsWith("hedge-")) {
      const hedge = (cy) => map.get("objects", x, cy) === OBJECT.tree;
      const ok =
        art === "hedge-ball"
          ? hedge(y) && hedge(y - 1)
          : hedge(y) && !hedge(y + 1);
      if (!ok) problems.push(`${at} has no hedge to hang on`);
    }
    const { size, flat, footprint } = SCENERY_PIECES[art];
    if (!flat && footprint && art !== "bunting-post") {
      const [w] = footprint;
      const mid = x + (w % 2 ? 0.5 : 1);
      for (const [px, py] of people)
        if (py < y && py + 0.3 > y + 1 - size[1] / 16)
          if (Math.abs(px + 0.5 - mid) < size[0] / 32 - 0.2)
            if (!/stall|counter/.test(art) || py < y - 1)
              problems.push(`${at} hides who stands on ${px},${py}`);
    }
    map.scenery(art, x, y, { flip });
  }
  for (const [c, name] of services) {
    const [x, y] = c.split(",").map(Number);
    if (!map.get("collision", x, y))
      problems.push(`${map.id}: ${name} is open`);
  }
}

/** Every start, person and service can be walked to from the door. */
function ways(map, f) {
  const door = map.objects("entry").find((e) => e.o.name === "door");
  const walk = flood(map, [door.x, door.y]);
  const beside = (x, y) =>
    [
      [1, 0],
      [-1, 0],
      [0, 1],
      [0, -1],
    ].some(([dx, dy]) => walk.has(x + dx, y + dy));
  for (const [x, y] of [...f.starts, ...Object.values(f.spots)])
    if (!walk.has(x, y) && !(map.blocked(x, y) && beside(x, y)))
      problems.push(`${map.id}: no way to ${x},${y}`);
  for (const s of map.objects("service"))
    if (!beside(s.x, s.y)) problems.push(`${map.id}: no way to ${s.o.name}`);
}

const refuse = (map) => {
  if (!map.objects("scenery").length) return;
  console.error(`${map.id} is dressed already: edit its file itself.`);
  process.exit(1);
};

// ------------------------------------------------------------ the Harvest Showing
const green = loadMap("green");
refuse(green);
{
  const f = spots["harvest-showing"];
  // The two burrows that look on the green: their doors on row 3 (`OUTLYING` in art-village.ts).
  const LOTS = [
    [3, 7],
    [25, 29],
  ];
  const wood = green.mask();
  for (let y = 0; y < green.h; y++)
    for (let x = 0; x < green.w; x++) {
      const wander = (s) => noise(x, y, 4, s) * 2.6;
      const north = y < 0.6 + wander(3);
      // The sides are deepest in the south corners, and the south edge is open round the way in.
      const corner = Math.max(0, y - 15) * 0.75;
      const west = x < 0.7 + wander(5) + corner;
      const east = green.w - 1 - x < 0.7 + wander(7) + corner;
      if (north || west || east) wood.set(x, y);
    }
  for (let y = 0; y < green.h; y++) wood.set(0, y).set(green.w - 1, y);
  for (let x = 0; x < green.w; x++) wood.set(x, 0);
  wood.rect(8, 18, 27, 20, 0).rect(11, 21, 24, 21, 0);
  for (const [x0] of LOTS) wood.rect(x0 - 1, 0, x0 + 8, 5, 0);

  const road = green.mask();
  const line = (points, w, seed) => brush(road, curve(points), w, { seed });
  line(
    [
      [17.5, 23],
      [17.6, 19],
      [16.6, 15],
      [17, 11],
    ],
    2.6,
    2,
  );
  line(
    [
      [16, 12],
      [12.5, 13.6],
      [9.5, 13.8],
      [6.2, 12.4],
      [6, 8.5],
      [7.5, 4],
    ],
    2,
    3,
  );
  line(
    [
      [18, 11],
      [22.5, 11.4],
      [27, 10.6],
      [29, 7.6],
      [29.5, 4],
    ],
    2,
    4,
  );
  blob(road, 18.8, 10.4, 7.2, 1.7, { rough: 0.3, seed: 6 });
  blob(road, 10.5, 13.8, 3, 1.3, { rough: 0.3, seed: 8 });
  const tufts = green.mask();
  for (const [x, y, rx, ry, seed] of [
    [4.5, 7, 2, 2.4, 11],
    [31.5, 15.5, 2.6, 2, 12],
    [12, 17.2, 2.4, 1.1, 13],
    [24.5, 14, 1.8, 1, 14],
    [23.5, 2.6, 1.8, 1, 15],
  ])
    blob(tufts, x, y, rx, ry, { rough: 0.35, seed });

  for (const name of ["ground", "objects", "collision"])
    green.layer(name).data.fill(name === "ground" ? GROUND.grass : 0);
  green.fill("ground", tufts, GROUND.tuft);
  green.fill("ground", road, GROUND.path);
  green.fill("objects", wood, OBJECT.tree);
  green.fill("collision", wood, 1);
  for (let x = 0; x < green.w; x++) green.set("collision", x, 21, 1);
  for (const [x0, door] of LOTS)
    for (let y = 0; y < 4; y++)
      for (let x = x0; x < x0 + 8; x++) {
        green.set("objects", x, y, x === door && y === 3 ? 9 : 8);
        green.set("collision", x, y, 1);
      }
  // The cider stall's awning would hide this sight.
  const sight = green.objects("service").find((s) => s.o.name === "sight-0");
  sight.o.x = 7 * 16;
  sight.o.y = 9 * 16;

  const row = (posts, y, art) => [
    ...posts.map((x) => ["bunting-post", x, y]),
    ...posts.slice(1).map((x) => [art, x - 2, y]),
  ];
  dress(green, f, [
    ["bandstand", 18, 6],
    ["show-table", 16, 8],
    ["show-judge", 19, 8],
    ["show-counter", 23, 8],
    ["cider-stall", 10, 12],
    ["show-neighbour", 7, 9],
    ["show-child", 26, 10],
    ["show-baker", 12, 16],
    ["camp-bench", 6, 14],
    ["signpost", 17, 20],
    ["apple-barrels", 7, 11],
    ["hay-seat", 8, 16],
    ["hay-seat", 27, 13],
    ["hay-seat", 30, 13],
    ["gourd-heap", 22, 15],
    ["gourd-heap", 12, 6, true],
    ["corn-stook", 3, 6],
    ["corn-stook", 11, 4],
    ["corn-stook", 14, 3, true],
    ["corn-stook", 24, 4, true],
    ["corn-stook", 32, 6, true],
    ["corn-stook", 19, 19],
    ["corn-stook", 15, 19, true],
    ["apple-barrels", 31, 9],
    // Lanterns on both sides of the way in.
    ...row([10, 14], 19, "lantern-string"),
    ...row([21, 25], 19, "lantern-string"),
    // Lamps for the evening.
    ["cove-lantern", 12, 9],
    ["cove-lantern", 22, 13],
    ["cove-lantern", 27, 8],
    ["cove-lantern", 23, 4],
    ["cove-lantern", 4, 13],
    ["cove-lantern", 9, 4],
    ["cove-lantern", 31, 5],
    ["cove-lantern", 29, 15],
    // The south edge.
    ["bush-small-a", 12, 21],
    ["bush-c", 14, 21],
    ["bush-b", 20, 21],
    ["bush-small-b", 23, 21],
    ["bush-small-a", 3, 10],
    ["bush-b", 31, 11],
    ["grass-tuft", 14, 14],
    ["grass-tuft", 25, 12],
    ["fern-small", 33, 13],
    ["leaf-litter-a", 5, 16],
    ["leaf-litter-b", 28, 11],
    ["leaf-litter-a", 21, 18],
    ["leaf-litter-b", 13, 12],
  ]);
  ways(green, f);
}

// ------------------------------------------------------------ Hollow Eve
const PLAZA = [
  ["bonfire-lit", 2, 8],
  ["hay-seat", 1, 7],
  ["eve-booth", 3, 4],
  ["signpost", 2, 14],
  ["eve-gourd", 1, 1],
  ["eve-gourd", 1, 5],
  ["corn-stook", 1, 14],
];
/** The row of the signpost is the odd year's last, so a gourd closes it. */
const PLAZA_END = [["eve-gourd", 3, 14]];
/** The even year's plaza runs further south, past the signpost at (3, 14). */
const PLAZA_SOUTH = [
  ["eve-gourd", 1, 15],
  ["eve-gourd", 1, 17],
  ["corn-stook", 3, 19],
  ["hay-seat", 1, 20],
  ["eve-gourd", 1, 21],
];
const SIGHTS = {
  "scare-a": "eve-scarecrow",
  "scare-b": "eve-gourds",
  "scare-c": "eve-ghost",
  "scare-d": "eve-raven",
  "talk-v": "eve-guest",
  "sign-g": "hedge-sign",
  cart: "hedge-wicket",
};
const LAMPS = {
  hedge: [
    [5, 1],
    [9, 1],
    [13, 1],
    [19, 1],
    [7, 5],
    [14, 5],
    [17, 7],
    [19, 9],
    [9, 9],
    [12, 11],
    [6, 11],
    [10, 13],
    [15, 13],
    [17, 11],
    [21, 13],
    [18, 3],
    [7, 13],
    [22, 4],
  ],
  "hedge-even": [
    [5, 1],
    [9, 1],
    [13, 1],
    [18, 1],
    [23, 1],
    [7, 5],
    [12, 5],
    [22, 5],
    [8, 7],
    [12, 7],
    [17, 7],
    [23, 7],
    [29, 7],
    [16, 9],
    [10, 11],
    [21, 11],
    [25, 11],
    [28, 13],
    [11, 13],
    [21, 13],
    [14, 15],
    [18, 15],
    [25, 17],
    [6, 17],
    [14, 17],
    [8, 19],
    [13, 19],
    [17, 19],
    [22, 19],
    [25, 13],
  ],
};
const BALLS = {
  hedge: [
    [4, 1],
    [18, 13],
    [6, 9],
    [4, 11],
  ],
  "hedge-even": [
    [4, 1],
    [16, 9],
    [22, 9],
    [8, 13],
    [4, 11],
  ],
};
const mazes = ["hedge", "hedge-even"].map((id) => {
  const map = loadMap(id);
  refuse(map);
  const was = map.layer("collision").data.slice();
  // The bonfire and the bench were wall tiles, which would draw as rock.
  const { data } = map.layer("objects");
  data.forEach((v, i) => {
    if (v !== OBJECT.tree) data[i] = 0;
  });
  // Trodden earth everywhere: no lawn shows between a path and its hedge.
  map.layer("ground").data.fill(GROUND.path);
  const f = spots[id === "hedge" ? "hollow-eve" : "hollow-eve@even"];
  dress(map, { ...f, spots: { ...f.spots, hester: f.spots.cuthbert } }, [
    ...PLAZA,
    ...(id === "hedge-even" ? PLAZA_SOUTH : PLAZA_END),
    ...map
      .objects("service")
      .filter((s) => SIGHTS[s.o.name])
      .map((s) => [SIGHTS[s.o.name], s.x, s.y]),
    ...LAMPS[id].map(([x, y]) => ["hedge-lantern", x, y]),
    ...BALLS[id].map(([x, y]) => ["hedge-ball", x, y]),
  ]);
  map.layer("collision").data.forEach((v, i) => {
    if (v !== was[i] && i % map.w > 3)
      problems.push(`${id}: cell ${i} changed`);
  });
  ways(map, f);
  return map;
});

if (dry) for (const m of [green, ...mazes]) console.log(ascii(m));
console.log(problems.join("\n") || "no problems");
if (!dry && !problems.length)
  for (const m of [green, ...mazes]) await m.save({ sameRev: true });
