// DRAFT ONLY, DO NOT RUN AGAIN (ADR 0014). A one-off rewrite of the Standard farm's
// starting clutter (note 119, decision 5, "Zoned day 1 farm"). It was run on
// 2026-12-01, and run again the same day with an irregular stone field, a jittered
// pine stand with clearings (note 119, step 5 follow-up); the committed
// src/content/maps/farm.json is the source from then on, and a re-run would replace
// any hand edits to the clutter markers made since.
//
// It removes every `tree`, `stump`, `rock`, `twig` and `weed` marker and places new
// ones by zone: a conifer stand, broadleaf groves near the house, a stone field,
// meadow patches and open ground. Zones are irregular blobs (an ellipse whose edge is
// pushed in and out by a smooth noise). Grown trees (stage 5) never stand on 8
// neighbouring tiles; stand and groves follow a staggered grid about 2 tiles apart.
// Every other marker (entries, exits, services, forage, zones) is kept as it is.
// Only soil tiles that the first draft's clutter could use are filled
// (`scripts/drafts/gen-farm-map.mjs`): no collision, water, path or object tile, nothing
// near a door, exit, service or forage spot, the house yard, the greenhouse or the
// building sites, and not beside water.
//
// Kinds (note 118 ids): pine for the Scots pine, oak, maple for the birch. The yew
// (`mahogany`) is not placed: note 36 keeps Mahogany player planted (it gives Hardwood)
// and the map contract rejects it as a map kind, so the stand is pine only for now.
//
// Run once: node scripts/drafts/zone-farm-markers.mjs && npx prettier --write src/content/maps/farm.json
import { readFileSync, writeFileSync } from "node:fs";

const OUT = "src/content/maps/farm.json";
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
const WATER = 4;
const idx = (x, y) => y * W + x;

let seed = 11905;
const rnd = () =>
  (seed = (seed * 1664525 + 1013904223) % 4294967296) / 4294967296;
const shuffle = (a) => {
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rnd() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
};

// ---- which tiles may take clutter
const CLUTTER = new Set(["tree", "stump", "rock", "twig", "weed"]);
const kept = markersLayer.objects.filter((o) => !CLUTTER.has(o.type));
const blocked = new Set();
const rect = (x0, y0, w, h, m = 0) => {
  for (let y = y0 - m; y < y0 + h + m; y++)
    for (let x = x0 - m; x < x0 + w + m; x++) blocked.add(idx(x, y));
};
for (const o of kept) {
  const x = o.x / T;
  const y = o.y / T;
  if (o.type === "entry" || o.type === "service") rect(x, y, 1, 1, 2);
  else if (o.type === "exit") rect(x, y, o.width / T, o.height / T, 2);
  else if (o.type === "forage") rect(x, y, 1, 1, 1);
}
// As the first draft: the house and its bare yard, the open test patch south of it,
// the greenhouse ruin and the building sites.
rect(58, 7, 9, 8, 1);
rect(56, 6, 22, 12);
rect(60, 19, 4, 3);
rect(24, 10, 6, 6, 1);
rect(52, 20, 6, 5, 1); // coop
rect(60, 20, 7, 6, 1); // barn
rect(52, 27, 3, 5, 1); // silo
rect(60, 27, 4, 3, 1); // stable
// The fish pond spot the pond stages build on (src/core/stages, tests/stages.test.ts).
rect(50, 18, 5, 6);
// As the first draft: the farmyard south of the house stays thin (a third as dense).
const thin = (x, y) => x >= 50 && x <= 76 && y >= 18 && y <= 36;
const skipThin = (t) => thin(t.x, t.y) && rnd() > 1 / 3;

const nearWater = (x, y) => {
  for (let dy = -1; dy <= 1; dy++)
    for (let dx = -1; dx <= 1; dx++) {
      const nx = x + dx;
      const ny = y + dy;
      if (
        nx >= 0 &&
        ny >= 0 &&
        nx < W &&
        ny < H &&
        ground[idx(nx, ny)] === WATER
      )
        return true;
    }
  return false;
};
const usable = (x, y) => {
  if (x < 3 || x > 76 || y < 8 || y > 60) return false;
  const i = idx(x, y);
  return (
    soil[i] !== 0 &&
    collision[i] === 0 &&
    objects[i] === 0 &&
    paths[i] === 0 &&
    ground[i] !== WATER &&
    !blocked.has(i) &&
    !nearWater(x, y)
  );
};

// ---- zones: smooth value noise bends each ellipse's edge
const lattice = new Map();
const corner = (cx, cy, cell) => {
  const k = `${cell}:${cx},${cy}`;
  if (!lattice.has(k)) lattice.set(k, rnd() * 2 - 1);
  return lattice.get(k);
};
const noise = (x, y, cell = 5) => {
  const corner_ = (cx, cy) => corner(cx, cy, cell);
  const fx = x / cell;
  const fy = y / cell;
  const x0 = Math.floor(fx);
  const y0 = Math.floor(fy);
  const sx = (fx - x0) ** 2 * (3 - 2 * (fx - x0));
  const sy = (fy - y0) ** 2 * (3 - 2 * (fy - y0));
  const a = corner_(x0, y0) + (corner_(x0 + 1, y0) - corner_(x0, y0)) * sx;
  const b =
    corner_(x0, y0 + 1) + (corner_(x0 + 1, y0 + 1) - corner_(x0, y0 + 1)) * sx;
  return a + (b - a) * sy;
};
const blob =
  (cx, cy, rx, ry, wobble = 0.45) =>
  (x, y) =>
    ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <
    1 + wobble * noise(x + cx * 7, y + cy * 3);

// Order matters: the first zone that holds a tile owns it.
const STONE = { cx: 64, cy: 50, rx: 10, ry: 7 };
const ZONES = [
  ["stone", [blob(STONE.cx, STONE.cy, STONE.rx, STONE.ry)]],
  ["conifer", [blob(12, 40, 10, 15), blob(20, 55, 7, 5)]],
  [
    "grove",
    [
      blob(47, 13, 7, 4.5),
      blob(45, 33, 5, 4),
      blob(52, 41, 6, 4.5),
      blob(34, 13, 5, 4),
    ],
  ],
  [
    "meadow",
    [
      blob(25, 31, 5, 3.5),
      blob(40, 24, 4, 3),
      blob(12, 17, 5, 3),
      blob(38, 39, 4, 3),
      blob(66, 41, 3.5, 2.5),
    ],
  ],
];
const zoneOf = (x, y) => {
  for (const [name, shapes] of ZONES)
    if (shapes.some((s) => s(x, y))) return name;
  return "open";
};

const tiles = [];
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++)
    if (usable(x, y)) tiles.push({ x, y, zone: zoneOf(x, y) });
const byZone = {};
for (const t of tiles) (byZone[t.zone] ??= []).push(t);

// ---- placing
const taken = new Map(); // tile index -> marker type
const grown = new Set();
const grownNear = (x, y) => {
  for (let dy = -1; dy <= 1; dy++)
    for (let dx = -1; dx <= 1; dx++)
      if (grown.has(idx(x + dx, y + dy))) return true;
  return false;
};
const out = [];
let nextId = map.nextobjectid;
const prop = (name, value) => ({
  name,
  type: typeof value === "number" ? "int" : "string",
  value,
});
const add = (type, x, y, props = []) => {
  taken.set(idx(x, y), type);
  out.push({
    id: nextId++,
    name: type,
    type,
    x: x * T,
    y: y * T,
    width: 0,
    height: 0,
    rotation: 0,
    visible: true,
    ...(props.length ? { properties: props } : {}),
  });
};
const pickKind = (weights) => {
  const total = Object.values(weights).reduce((a, b) => a + b, 0);
  let r = rnd() * total;
  for (const [k, w] of Object.entries(weights)) if ((r -= w) < 0) return k;
  return Object.keys(weights)[0];
};
const KINDS = {
  conifer: { pine: 1 },
  grove: { oak: 5, maple: 4, pine: 1 },
  stone: { oak: 2, pine: 1, maple: 1 },
  meadow: { oak: 2, maple: 2, pine: 1 },
  open: { oak: 4, maple: 3, pine: 3 },
};
const free = (t) => !taken.has(idx(t.x, t.y));

// Grown trees: in the stand and groves on a staggered grid 2 apart (each row moves
// over by one), with some points left out and some nudged a tile; elsewhere scattered.
// The pine stand's rows each get their own random shift and its points are nudged
// across and up or down as well, so no row lines up; a few small clearings stay
// free of grown trees.
const onGrid = (t) => t.y % 2 === 0 && (t.x + t.y / 2) % 2 === 0;
const rowShift = new Map();
const onJitterGrid = (t) => {
  if (t.y % 2 !== 0) return false;
  if (!rowShift.has(t.y)) rowShift.set(t.y, rnd() < 0.5 ? 0 : 1);
  return (t.x + rowShift.get(t.y)) % 2 === 0;
};
const clearings = shuffle([...(byZone.conifer ?? [])])
  .slice(0, 4)
  .map((t) => ({ x: t.x, y: t.y, r: 1.5 + rnd() }));
const inClearing = (x, y) =>
  clearings.some((c) => (x - c.x) ** 2 + (y - c.y) ** 2 <= c.r * c.r);
const zoneTile = (x, y, zone) =>
  tiles.find((u) => u.x === x && u.y === y && u.zone === zone);
const placeGrown = (zone, n, grid, jitter = false) => {
  const pool = shuffle([...(byZone[zone] ?? [])]);
  let placed = 0;
  for (const t of pool) {
    if (placed >= n) break;
    if (grid && !(jitter ? onJitterGrid(t) : onGrid(t))) continue;
    if (skipThin(t)) continue;
    let { x, y } = t;
    if (grid && rnd() < (jitter ? 0.5 : 0.35)) {
      const nx = x + (rnd() < 0.5 ? -1 : 1);
      if (zoneTile(nx, y, zone)) x = nx;
    }
    if (jitter && rnd() < 0.4) {
      const ny = y + (rnd() < 0.5 ? -1 : 1);
      if (zoneTile(x, ny, zone)) y = ny;
    }
    if (zone === "conifer" && inClearing(x, y)) continue;
    if (!usable(x, y) || taken.has(idx(x, y)) || grownNear(x, y)) continue;
    add("tree", x, y, [prop("stage", 5), prop("kind", pickKind(KINDS[zone]))]);
    grown.add(idx(x, y));
    placed++;
  }
  return placed;
};
const placeSome = (zone, n, make, ok = () => true) => {
  const pool = shuffle((byZone[zone] ?? []).filter(free));
  let placed = 0;
  for (const t of pool) {
    if (placed >= n) break;
    if (!free(t) || skipThin(t) || !ok(t)) continue;
    make(t);
    placed++;
  }
  return placed;
};
const young = (zone) => (t) =>
  add("tree", t.x, t.y, [
    prop("stage", rnd() < 0.55 ? 4 : 3),
    prop("kind", pickKind(KINDS[zone])),
  ]);
const plain = (type) => (t) => add(type, t.x, t.y);

const counts = {};
const tally = (k, n) => (counts[k] = (counts[k] ?? 0) + n);

// The stand: the jittered grid first, then any free tile, until it has its 70.
tally("grown", placeGrown("conifer", 70, true, true));
tally("grown", placeGrown("conifer", 70 - counts.grown, false));
const standGrown = counts.grown;
tally("grown", placeGrown("grove", 52, true));
tally("grown", placeGrown("stone", 4, false));
tally("grown", placeGrown("meadow", 4, false));
tally("grown", placeGrown("open", 160 - counts.grown, false));

for (const [z, n] of [
  ["conifer", 18],
  ["grove", 14],
  ["meadow", 6],
  ["stone", 2],
  ["open", 30],
])
  tally("young", placeSome(z, n, young(z)));
for (const [z, n] of [
  ["conifer", 30],
  ["grove", 6],
  ["stone", 6],
  ["open", 18],
])
  tally("stump", placeSome(z, n, plain("stump")));

// The stone field: as many stones as when each tile had a 4 in 5 chance, but in
// clumps and gaps: a tile's weight falls off from the middle and a finer noise
// lifts or drops it, and tiles are drawn by weight (key r^(1/w)), so the middle is
// thick, the edge ragged and open patches show. Elsewhere a few.
{
  const pool = (byZone.stone ?? []).filter(free).filter((t) => !thin(t.x, t.y));
  const n = Math.round(pool.length * 0.8);
  const weight = (t) => {
    const d =
      ((t.x - STONE.cx) / STONE.rx) ** 2 + ((t.y - STONE.cy) / STONE.ry) ** 2;
    const w = 1 - 0.8 * Math.min(d, 1.4) + 1.5 * noise(t.x, t.y, 2);
    return Math.max(w, 0.02);
  };
  const keyed = pool.map((t) => ({ t, k: rnd() ** (1 / weight(t)) }));
  keyed.sort((a, b) => b.k - a.k);
  for (const { t } of keyed.slice(0, n)) add("rock", t.x, t.y);
  tally("rock", n);
}
const restRocks = 350 - counts.rock;
for (const [z, share] of [
  ["open", 0.6],
  ["conifer", 0.2],
  ["grove", 0.1],
  ["meadow", 0.1],
])
  tally("rock", placeSome(z, Math.round(restRocks * share), plain("rock")));

// Meadows: weeds in thick clusters. Elsewhere scattered.
tally(
  "weed",
  placeSome("meadow", 1e9, plain("weed"), () => rnd() < 0.85),
);
const restWeeds = 300 - counts.weed;
for (const [z, share] of [
  ["open", 0.75],
  ["grove", 0.15],
  ["stone", 0.1],
])
  tally("weed", placeSome(z, Math.round(restWeeds * share), plain("weed")));

// Twigs everywhere, thickest under trees.
for (const [z, n] of [
  ["conifer", 130],
  ["grove", 70],
  ["open", 220],
  ["meadow", 15],
  ["stone", 15],
])
  tally("twig", placeSome(z, n, plain("twig")));

// ---- checks and write
for (const o of out) {
  const x = o.x / T;
  const y = o.y / T;
  if (!usable(x, y)) throw new Error(`bad tile ${x},${y}`);
}
for (const g of [...grown]) {
  const x = g % W;
  const y = Math.floor(g / W);
  grown.delete(g);
  if (grownNear(x, y)) throw new Error(`grown trees touch at ${x},${y}`);
  grown.add(g);
}
const kinds = {};
for (const o of out)
  if (o.type === "tree") {
    const p = Object.fromEntries(o.properties.map((q) => [q.name, q.value]));
    const k = `${p.stage === 5 ? "grown" : "young"} ${p.kind}`;
    kinds[k] = (kinds[k] ?? 0) + 1;
  }
const zoneSizes = Object.fromEntries(
  Object.entries(byZone).map(([k, v]) => [k, v.length]),
);

markersLayer.objects = [...kept, ...out];
map.nextobjectid = nextId;
writeFileSync(OUT, JSON.stringify(map, null, 2) + "\n");
console.log({
  standGrown,
  clearings,
  usable: tiles.length,
  zoneSizes,
  counts,
  kinds,
  filled: out.length,
});
