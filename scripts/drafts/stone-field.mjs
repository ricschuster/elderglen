// DRAFT ONLY (ADR 0014). A one-off re-laying of the Standard farm's stone field (note
// 119, step 10.6). It was run on 2026-12-02; the committed src/content/maps/farm.json is
// the source from then on, and a re-run would thin the field again from its new layout
// (so run it once). The same seed on the same map gives the same field.
//
// The field (step 5, `zone-farm-markers.mjs`) had about 160 stones on 4 in 5 of its
// tiles, which read as a grid of grey eggs. As the owner ruled: fewer, clumpier stones
// and some boulders. The script removes every `rock` marker in the field (the step 5
// ellipse, a little larger) and lays them again: a few clumps by dart throwing, each a
// round blob whose weight falls off from its middle, tiles drawn by weight (key r^(1/w))
// squared, with a low floor so a few loose stones lie between; the stone nearest each clump's
// middle, and a few more in the big clumps, get the marker property `boulder` (true),
// which draws a bigger picture (look only: the rules see a plain stone on one tile, and
// no two boulders sit side by side). The stones the field gives up go to the open
// ground outside it, in twos and threes, so the farm's stone count drops only a little.
//
// New stones go only on usable tiles (as `pine-stand.mjs`: soil, no collision, water,
// path or object tile, clear of doors, exits, services, forage, the yard and building
// sites, not beside water) with no other clutter marker on them, and not on the three
// spare tiles of a large stump's 2 by 2 block or a log's block.
//
// Run once: node scripts/drafts/stone-field.mjs && npx prettier --write src/content/maps/farm.json
// DRY=1 prints the counts and an ASCII map of the field and writes nothing.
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
const WATER = 4;
const idx = (x, y) => y * W + x;

let seed = 11912;
const rnd = () =>
  (seed = (seed * 1664525 + 1013904223) % 4294967296) / 4294967296;
const shuffle = (a) => {
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rnd() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
};

// ---- which tiles may take clutter: as zone-farm-markers.mjs
const CLUTTER = new Set(["tree", "stump", "rock", "twig", "weed", "log"]);
const all = markersLayer.objects;
const fixed = all.filter((o) => !CLUTTER.has(o.type));
const blocked = new Set();
const rect = (x0, y0, w, h, m = 0) => {
  for (let y = y0 - m; y < y0 + h + m; y++)
    for (let x = x0 - m; x < x0 + w + m; x++) blocked.add(idx(x, y));
};
for (const o of fixed) {
  const x = o.x / T;
  const y = o.y / T;
  if (o.type === "entry" || o.type === "service") rect(x, y, 1, 1, 2);
  else if (o.type === "exit") rect(x, y, o.width / T, o.height / T, 2);
  else if (o.type === "forage") rect(x, y, 1, 1, 1);
}
rect(58, 7, 9, 8, 1);
rect(56, 6, 22, 12);
rect(60, 19, 4, 3);
rect(24, 10, 6, 6, 1);
rect(52, 20, 6, 5, 1);
rect(60, 20, 7, 6, 1);
rect(52, 27, 3, 5, 1);
rect(60, 27, 4, 3, 1);
rect(50, 18, 5, 6);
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

// ---- how many, placeholders (note 119 step 10.6)
const FIELD_SHARE = 0.62; // of the field's old stones that stay in it
const CLUMPS = 6;
const BOULDERS = 11;

// ---- the field: step 5's ellipse, a little larger
const inField = (x, y) => ((x - 64) / 10) ** 2 + ((y - 50) / 7) ** 2 < 1.35;
const at = (o) => ({ x: o.x / T, y: o.y / T });
const props = (o) =>
  Object.fromEntries((o.properties ?? []).map((q) => [q.name, q.value]));
const removed = all.filter(
  (o) => o.type === "rock" && inField(at(o).x, at(o).y),
);
const removedSet = new Set(removed);
const rest = all.filter((o) => !removedSet.has(o));

// Tiles held by other clutter, and the spare tiles of large stumps and logs.
const taken = new Set();
for (const o of rest) {
  if (!CLUTTER.has(o.type)) continue;
  const { x, y } = at(o);
  taken.add(idx(x, y));
  if (o.type === "stump") rect(x, y, 2, 2);
}
const free = (x, y) => usable(x, y) && !taken.has(idx(x, y));

let nextId = map.nextobjectid;
const added = [];
const make = (x, y, boulder = false) => {
  const o = {
    id: nextId++,
    name: "rock",
    type: "rock",
    x: x * T,
    y: y * T,
    width: 0,
    height: 0,
    rotation: 0,
    visible: true,
    ...(boulder
      ? { properties: [{ name: "boulder", type: "bool", value: true }] }
      : {}),
  };
  taken.add(idx(x, y));
  added.push(o);
  return o;
};

// ---- clumps in the field
const pool = [];
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++)
    if (inField(x, y) && free(x, y)) pool.push({ x, y });
const clumps = [];
for (const t of shuffle([...pool])) {
  if (clumps.length >= CLUMPS) break;
  if (clumps.some((c) => Math.hypot(c.x - t.x, c.y - t.y) < 5)) continue;
  clumps.push({ x: t.x, y: t.y, r: 2 + rnd() * 1.2 });
}
const weight = (t) => {
  let w = 0;
  for (const c of clumps)
    w += Math.exp(-((Math.hypot(c.x - t.x, c.y - t.y) / c.r) ** 2));
  return w * w + 0.002;
};
const inFieldCount = Math.round(removed.length * FIELD_SHARE);
const keyed = pool.map((t) => ({ t, k: rnd() ** (1 / weight(t)) }));
keyed.sort((a, b) => b.k - a.k);
const fieldStones = keyed.slice(0, inFieldCount).map(({ t }) => t);
const isStone = new Set(fieldStones.map((t) => idx(t.x, t.y)));

// Boulders: the stone nearest each clump's middle, then the stones with the most
// stone neighbours; never two side by side (8 directions).
const boulder = new Set();
const neighbours = (t) => {
  let n = 0;
  for (let dy = -1; dy <= 1; dy++)
    for (let dx = -1; dx <= 1; dx++)
      if ((dx || dy) && isStone.has(idx(t.x + dx, t.y + dy))) n++;
  return n;
};
const lonely = (t) => {
  for (let dy = -1; dy <= 1; dy++)
    for (let dx = -1; dx <= 1; dx++)
      if ((dx || dy) && boulder.has(idx(t.x + dx, t.y + dy))) return false;
  return true;
};
for (const c of clumps) {
  const near = [...fieldStones].sort(
    (a, b) =>
      Math.hypot(a.x - c.x, a.y - c.y) - Math.hypot(b.x - c.x, b.y - c.y),
  )[0];
  if (near && lonely(near)) boulder.add(idx(near.x, near.y));
}
for (const t of shuffle([...fieldStones]).sort(
  (a, b) => neighbours(b) - neighbours(a),
)) {
  if (boulder.size >= BOULDERS) break;
  if (!boulder.has(idx(t.x, t.y)) && lonely(t)) boulder.add(idx(t.x, t.y));
}
for (const t of fieldStones) make(t.x, t.y, boulder.has(idx(t.x, t.y)));

// ---- the rest go to the open ground outside the field, in twos and threes
const open = [];
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++)
    if (!inField(x, y) && x > 27 && free(x, y)) open.push({ x, y });
let moved = 0;
const toMove = removed.length - fieldStones.length;
for (const t of shuffle(open)) {
  if (moved >= toMove) break;
  if (!free(t.x, t.y)) continue;
  make(t.x, t.y);
  moved++;
  const n = 1 + Math.floor(rnd() * 2);
  for (let k = 0; k < n && moved < toMove; k++) {
    const nb = shuffle([
      [1, 0],
      [-1, 0],
      [0, 1],
      [0, -1],
      [1, 1],
      [-1, 1],
    ]).find(
      ([dx, dy]) => free(t.x + dx, t.y + dy) && !inField(t.x + dx, t.y + dy),
    );
    if (!nb) break;
    make(t.x + nb[0], t.y + nb[1]);
    moved++;
  }
}

// ---- checks and counts
const out = [...rest, ...added];
const seen = new Set();
for (const o of out) {
  if (!CLUTTER.has(o.type)) continue;
  const { x, y } = at(o);
  if (seen.has(idx(x, y))) throw new Error(`two markers on ${x},${y}`);
  seen.add(idx(x, y));
}
for (const o of added) {
  const { x, y } = at(o);
  if (!usable(x, y)) throw new Error(`bad tile ${x},${y}`);
}
const rocks = (list) => list.filter((o) => o.type === "rock");
const field = (list) => rocks(list).filter((o) => inField(at(o).x, at(o).y));
console.log({
  fieldTiles: pool.length,
  clumps: clumps.length,
  rocksBefore: rocks(all).length,
  rocksAfter: rocks(out).length,
  fieldBefore: field(all).length,
  fieldAfter: field(out).length,
  boulders: rocks(out).filter((o) => props(o).boulder === true).length,
  movedOut: moved,
});

if (DRY) {
  for (let y = 38; y <= 62; y++) {
    let s = "";
    for (let x = 48; x <= 79; x++) {
      const o = out.find(
        (o) => CLUTTER.has(o.type) && o.x / T === x && o.y / T === y,
      );
      s += !o
        ? inField(x, y)
          ? "."
          : ","
        : o.type === "rock"
          ? props(o).boulder
            ? "B"
            : "o"
          : o.type[0].toUpperCase();
    }
    console.log(String(y).padStart(2) + " " + s);
  }
} else {
  markersLayer.objects = out;
  map.nextobjectid = nextId;
  writeFileSync(OUT, JSON.stringify(map, null, 2) + "\n");
}
