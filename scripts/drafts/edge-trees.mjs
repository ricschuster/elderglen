// DRAFT ONLY (ADR 0014). A one-off for note 119 step 12.10 (grown trees back): adds 10
// grown trees (4 oak, 3 maple, 3 pine (the marker kinds; birch is only the woods art)) to the Standard farm's edge strips, west x 3 to 8
// and east x 71 to 76, five each side. Run once (seed 12010); the committed
// src/content/maps/farm.json is the source from then on.
// Tiles are usable as in pine-stand.mjs (soil, no collision, no water, path or object
// tile, clear of exits, services, forage, the yard, building sites and water), and also
// clear of the front of the hedge gaps (12.8), which would hide the hedges. Spacing is
// the step 10.5 rule against every grown tree, old and new: no other grown tree in the
// same or next row within 2 tiles across, none two rows away within 1 across; and the
// new trees stand at least 5 tiles from each other so they read as scattered, not a grove.
// Run: node scripts/drafts/edge-trees.mjs && npx prettier --write src/content/maps/farm.json
// DRY=1 prints the placements and writes nothing.
import { readFileSync, writeFileSync } from "node:fs";

const OUT = "src/content/maps/farm.json";
const DRY = process.env.DRY === "1";
const T = 16;
const map = JSON.parse(readFileSync(OUT, "utf8"));
const W = map.width;
const H = map.height;
const layer = (n) => map.layers.find((l) => l.name === n);
const ground = layer("ground").data;
const objects = layer("objects").data;
const collision = layer("collision").data;
const soil = layer("soil").data;
const paths = layer("paths").data;
const markersLayer = layer("markers");
const idx = (x, y) => y * W + x;
let seed = 12010;
const rnd = () =>
  (seed = (seed * 1664525 + 1013904223) % 4294967296) / 4294967296;
const shuffle = (a) => {
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rnd() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
};
const CLUTTER = new Set(["tree", "stump", "rock", "twig", "weed", "log"]);
const all = markersLayer.objects;
const props = (o) =>
  Object.fromEntries((o.properties ?? []).map((q) => [q.name, q.value]));
const blocked = new Set();
const rect = (x0, y0, w, h, m = 0) => {
  for (let y = y0 - m; y < y0 + h + m; y++)
    for (let x = x0 - m; x < x0 + w + m; x++) blocked.add(idx(x, y));
};
for (const o of all.filter((o) => !CLUTTER.has(o.type))) {
  const x = o.x / T;
  const y = o.y / T;
  if (o.type === "entry" || o.type === "service") rect(x, y, 1, 1, 2);
  else if (o.type === "exit") rect(x, y, o.width / T, o.height / T, 2);
  else if (o.type === "forage") rect(x, y, 1, 1, 1);
}
rect(58, 7, 9, 8, 1);
rect(56, 6, 22, 12);
rect(24, 10, 6, 6, 1);
// The hedge gaps of step 12.8 (src/core/boundaries.ts HEDGE_GAPS) and 4 tiles in front.
const GAPS = [
  ["west", 20, 25],
  ["west", 46, 50],
  ["east", 25, 29],
  ["east", 40, 44],
];
for (const [side, y0, y1] of GAPS)
  side === "west"
    ? rect(0, y0 - 1, 6, y1 - y0 + 3)
    : rect(74, y0 - 1, 6, y1 - y0 + 3);
const nearWater = (x, y) => {
  for (let dy = -1; dy <= 1; dy++)
    for (let dx = -1; dx <= 1; dx++) {
      const nx = x + dx;
      const ny = y + dy;
      if (nx >= 0 && ny >= 0 && nx < W && ny < H && ground[idx(nx, ny)] === 4)
        return true;
    }
  return false;
};
const usable = (x, y) => {
  const i = idx(x, y);
  return (
    soil[i] !== 0 &&
    collision[i] === 0 &&
    objects[i] === 0 &&
    paths[i] === 0 &&
    ground[i] !== 4 &&
    !blocked.has(i) &&
    !nearWater(x, y)
  );
};
const at = (o) => ({ x: o.x / T, y: o.y / T });
const taken = new Set(
  all.filter((o) => CLUTTER.has(o.type)).map((o) => idx(at(o).x, at(o).y)),
);
const grown = all
  .filter((o) => o.type === "tree" && (props(o).stage ?? 5) === 5)
  .map(at);
const crowded = (x, y) =>
  grown.some((g) => {
    const dx = Math.abs(g.x - x);
    const dy = Math.abs(g.y - y);
    return (dy <= 1 && dx <= 2) || (dy === 2 && dx <= 1);
  });
const KINDS = [
  "oak",
  "maple",
  "pine",
  "oak",
  "maple",
  "pine",
  "oak",
  "maple",
  "oak",
  "pine",
];
const added = [];
let nextId = map.nextobjectid;
const sides = [
  [3, 8],
  [71, 76],
];
for (let n = 0; n < 10; n++) {
  const [x0, x1] = sides[n % 2];
  const cand = [];
  for (let y = 9; y <= 60; y++)
    for (let x = x0; x <= x1; x++)
      if (usable(x, y) && !taken.has(idx(x, y)) && !crowded(x, y)) {
        const mine = added.filter((a) => a.x >= x0 && a.x <= x1);
        if (mine.every((a) => Math.hypot(a.x - x, a.y - y) >= 5))
          cand.push({ x, y });
      }
  const t = shuffle(cand)[0];
  if (!t) throw new Error("no tile for tree " + n);
  added.push(t);
  grown.push(t);
  taken.add(idx(t.x, t.y));
  all.push({
    id: nextId++,
    name: "tree",
    type: "tree",
    x: t.x * T,
    y: t.y * T,
    width: 0,
    height: 0,
    rotation: 0,
    visible: true,
    properties: [
      { name: "stage", type: "int", value: 5 },
      { name: "kind", type: "string", value: KINDS[n] },
    ],
  });
  console.log(KINDS[n], t.x, t.y);
}
const count = all.filter(
  (o) => o.type === "tree" && (props(o).stage ?? 5) === 5,
).length;
console.log("grown trees now", count);
if (!DRY) {
  map.nextobjectid = nextId;
  writeFileSync(OUT, JSON.stringify(map, null, 2) + "\n");
}
