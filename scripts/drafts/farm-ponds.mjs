// DRAFT ONLY (ADR 0014). A one-off reshape of the Standard farm's ponds (note 119,
// step 10.4). It was run on 2026-12-02; the committed src/content/maps/farm.json is the
// source from then on, and a re-run on that file reshapes the ponds again from their
// current shapes (so run it once). The same seed on the same map gives the same ponds.
//
// Each pond (a 4-connected group of water tiles, ground id 4) was a rectangle. It becomes
// a rounded, irregular blob of about the same area round the same middle: an octagon
// with the rectangle's proportions (half the way to a square), each facet pushed in or
// out at random, and on a larger pond four smaller octagon lobes on its rim; only axis
// and 45 degree facets, so the dual grid's diagonal pieces round the outline. All grown
// together to the scale that lands nearest the old area. Then the shape is cleaned: every water
// tile sits in a 2 by 2 block of water (so the dual grid bank reads, no one tile inlets),
// holes are filled and only the largest group stays.
//
// Water only goes where nothing else is: grass or flowers ground (or old water), no
// object, collision (other than the old water's own), path, spouse layer tile or marker,
// and not beside field earth or a path, so the bank sits in grass. Tiles the pond leaves
// become grass with no collision. Water keeps off tillable tiles unless the pond cannot
// keep its area (within 8%) and round its corners without them. Farmland stays the same count: a pond that takes
// tillable tiles gives as many of its freed tiles back as tillable (those beside tillable
// land first), and the script stops if the count moved.
//
// Water layers per tile, as the old water: ground 4, collision 1, every other tile layer
// 0. The farm has no `water` zones (its water kind is the map default, farm-pond).
//
// Run: node scripts/drafts/farm-ponds.mjs && npx prettier --write src/content/maps/farm.json
import { readFileSync, writeFileSync } from "node:fs";

const OUT = "src/content/maps/farm.json";
const T = 16;
const map = JSON.parse(readFileSync(OUT, "utf8"));
const W = map.width;
const H = map.height;
const layer = (n) => map.layers.find((l) => l.name === n);
const ground = layer("ground").data;
const collision = layer("collision").data;
const soil = layer("soil").data;
const tileLayers = map.layers.filter((l) => l.type === "tilelayer");
const objectLayers = map.layers.filter((l) => l.type === "objectgroup");
const GRASS = 1;
const FLOWERS = 2;
const PATH = 3;
const WATER = 4;
const EARTH = 5;
const idx = (x, y) => y * W + x;
const inside = (x, y) => x >= 1 && y >= 1 && x < W - 1 && y < H - 1;
const N4 = [
  [1, 0],
  [-1, 0],
  [0, 1],
  [0, -1],
];

let seed = 11910;
const rnd = () =>
  (seed = (seed * 1664525 + 1013904223) % 4294967296) / 4294967296;

const soilBefore = soil.filter(Boolean).length;

// ---- the ponds as they are
const isWater = (i) => ground[i] === WATER;
function components(has) {
  const seen = new Uint8Array(W * H);
  const out = [];
  for (let s = 0; s < W * H; s++) {
    if (seen[s] || !has(s)) continue;
    const group = [];
    const stack = [s];
    seen[s] = 1;
    while (stack.length) {
      const i = stack.pop();
      group.push(i);
      const x = i % W;
      const y = Math.floor(i / W);
      for (const [dx, dy] of N4) {
        const nx = x + dx;
        const ny = y + dy;
        if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
        const j = idx(nx, ny);
        if (!seen[j] && has(j)) {
          seen[j] = 1;
          stack.push(j);
        }
      }
    }
    out.push(group);
  }
  return out;
}
const ponds = components(isWater);

// ---- tiles a marker stands on (points and rectangles, every object layer), and the
// ring round an entry, exit, service, zone or mark
const marked = new Uint8Array(W * H);
for (const l of objectLayers)
  for (const o of l.objects) {
    const x0 = Math.floor(o.x / T);
    const y0 = Math.floor(o.y / T);
    const x1 = Math.max(x0, Math.ceil((o.x + (o.width ?? 0)) / T) - 1);
    const y1 = Math.max(y0, Math.ceil((o.y + (o.height ?? 0)) / T) - 1);
    // Entries, exits, services and zones keep a tile of land round them too.
    const pad = ["entry", "exit", "service", "zone", "mark"].includes(
      o.type ?? o.class,
    )
      ? 1
      : 0;
    for (let y = y0 - pad; y <= y1 + pad; y++)
      for (let x = x0 - pad; x <= x1 + pad; x++)
        if (x >= 0 && y >= 0 && x < W && y < H) marked[idx(x, y)] = 1;
  }

const oldWater = new Uint8Array(W * H);
for (const p of ponds) for (const i of p) oldWater[i] = 1;

/** Whether new water may take tillable tiles (only when it cannot keep its area without). */
let mayTill = false;

/** True where new water may go. */
function allowed(x, y) {
  if (!inside(x, y)) return false;
  const i = idx(x, y);
  if (marked[i]) return false;
  if (!mayTill && soil[i] !== 0 && !oldWater[i]) return false;
  if (!oldWater[i]) {
    const g = ground[i];
    if (g !== GRASS && g !== FLOWERS) return false;
    for (const l of tileLayers)
      if (l.name !== "ground" && l.name !== "soil" && l.data[i] !== 0)
        return false;
  }
  for (let dy = -1; dy <= 1; dy++)
    for (let dx = -1; dx <= 1; dx++) {
      const g = ground[idx(x + dx, y + dy)];
      if (g === EARTH || g === PATH) return false;
    }
  return true;
}

/** Every water tile in a 2 by 2 block of water, holes filled, the largest group kept. */
function clean(water) {
  const has = (x, y) =>
    x >= 0 && y >= 0 && x < W && y < H && water[idx(x, y)] === 1;
  for (let pass = 0; pass < 6; pass++) {
    let changed = false;
    for (let y = 0; y < H; y++)
      for (let x = 0; x < W; x++) {
        if (!has(x, y)) continue;
        const block = [
          [0, 0],
          [-1, 0],
          [0, -1],
          [-1, -1],
        ].some(
          ([ox, oy]) =>
            has(x + ox, y + oy) &&
            has(x + ox + 1, y + oy) &&
            has(x + ox, y + oy + 1) &&
            has(x + ox + 1, y + oy + 1),
        );
        if (!block) {
          water[idx(x, y)] = 0;
          changed = true;
        }
      }
    // Fill holes: dry tiles not reached from the map edge through dry tiles.
    const dry = components((i) => water[i] === 0);
    for (const g of dry) {
      const edge = g.some((i) => {
        const x = i % W;
        const y = Math.floor(i / W);
        return x === 0 || y === 0 || x === W - 1 || y === H - 1;
      });
      if (!edge)
        for (const i of g)
          if (allowed(i % W, Math.floor(i / W))) {
            water[i] = 1;
            changed = true;
          }
    }
    const wet = components((i) => water[i] === 1).sort(
      (a, b) => b.length - a.length,
    );
    for (const g of wet.slice(1))
      for (const i of g) {
        water[i] = 0;
        changed = true;
      }
    if (!changed) break;
  }
  return water;
}

/**
 * True when (px, py) lies in an octagon round (cx, cy): half sizes hx and hy along the
 * axes, the corners cut on 45 degree lines at `cut` times hx + hy, each of the eight
 * facets pushed in or out by its own factor in `f`. Only axis and 45 degree facets, so
 * the tile outline is straight runs and one to one stairs, which the dual grid draws as
 * its diagonal pieces (a run of 3 or more spots): the pond reads round, not stepped.
 */
function inOctagon(px, py, o) {
  const dx = px - o.cx;
  const dy = py - o.cy;
  const d = o.cut * (o.hx + o.hy);
  const f = o.f;
  return (
    dx <= o.hx * f[0] &&
    -dx <= o.hx * f[1] &&
    dy <= o.hy * f[2] &&
    -dy <= o.hy * f[3] &&
    dx + dy <= d * f[4] &&
    dx - dy <= d * f[5] &&
    -dx + dy <= d * f[6] &&
    -dx - dy <= d * f[7]
  );
}

/** The pond's octagons (a body and its lobes) at a scale and shift, as tiles; then cleaned. */
function blob(parts, scale, sx = 0, sy = 0) {
  const water = new Uint8Array(W * H);
  const scaled = parts.map((o) => ({
    ...o,
    hx: o.hx * scale,
    hy: o.hy * scale,
    cx: o.cx0 + (o.cx - o.cx0) * scale + sx,
    cy: o.cy0 + (o.cy - o.cy0) * scale + sy,
  }));
  for (let y = 0; y < H; y++)
    for (let x = 0; x < W; x++) {
      if (!allowed(x, y)) continue;
      if (scaled.some((o) => inOctagon(x + 0.5, y + 0.5, o)))
        water[idx(x, y)] = 1;
    }
  return clean(water);
}

/**
 * True when each corner of the shape's bounding box is cut by at least a two step stair:
 * the corner tile and the tile next to it each way are dry. A one tile notch reads as a
 * cross, and the dual grid draws a 45 degree piece only on a run of 3 spots.
 */
function rounded(water) {
  const xs = [];
  const ys = [];
  for (let i = 0; i < W * H; i++)
    if (water[i]) {
      xs.push(i % W);
      ys.push(Math.floor(i / W));
    }
  const [ax, bx, ay, by] = [
    Math.min(...xs),
    Math.max(...xs),
    Math.min(...ys),
    Math.max(...ys),
  ];
  return [
    [ax, ay, 1, 1],
    [bx, ay, -1, 1],
    [ax, by, 1, -1],
    [bx, by, -1, -1],
  ].every(
    ([x, y, ix, iy]) =>
      !water[idx(x, y)] && !water[idx(x + ix, y)] && !water[idx(x, y + iy)],
  );
}

/** Shifts of the pond's middle to try, in tiles, nearest first. */
const SHIFTS = [
  [0, 0],
  [-0.5, 0],
  [0.5, 0],
  [0, 0.5],
  [0, -0.5],
  [-0.5, 0.5],
  [0.5, 0.5],
  [-1, 0.5],
  [0, 1],
  [-1, 1],
  [1, 1],
];

const report = [];
for (const pond of ponds) {
  const xs = pond.map((i) => i % W);
  const ys = pond.map((i) => Math.floor(i / W));
  const x0 = Math.min(...xs);
  const x1 = Math.max(...xs);
  const y0 = Math.min(...ys);
  const y1 = Math.max(...ys);
  const cx = (x0 + x1 + 1) / 2;
  const cy = (y0 + y1 + 1) / 2;
  const area = pond.length;
  const mine = new Uint8Array(W * H);
  for (const i of pond) mine[i] = 1;
  const hx = (x1 - x0 + 1) / 2;
  const hy = (y1 - y0 + 1) / 2;
  const facets = () => Array.from({ length: 8 }, () => 0.86 + rnd() * 0.28);
  // The body: the rectangle's proportions, half the way to a square.
  const r = Math.sqrt(area) / 2;
  const body = {
    cx,
    cy,
    cx0: cx,
    cy0: cy,
    hx: (hx + r) / 2,
    hy: (hy + r) / 2,
    cut: 0.6 + rnd() * 0.06,
    f: facets(),
  };
  // A small pond is a plain octagon, a touch wider than tall: pushed facets there make
  // one tile nubs, which read as a cross. The seeded numbers are still drawn, so the
  // larger ponds after it keep their shapes.
  if (area <= 60) {
    body.f = body.f.map(() => 1);
    body.cut = 0.6;
    body.hx = Math.max(body.hx, body.hy) * 1.15;
  }
  const parts = [body];
  // A pond of more than about 60 tiles gets four lobes round its rim, each a small
  // octagon half out of the body, so the outline breaks into short straight and
  // diagonal runs of different lengths; a smaller pond is all body (a lobe there would
  // be a tile or two).
  if (area > 60) {
    const turn = rnd() * Math.PI * 2;
    for (let k = 0; k < 4; k++) {
      const a = turn + (k * Math.PI) / 2 + (rnd() - 0.5) * 0.9;
      const lx = cx + Math.cos(a) * body.hx * 0.78;
      const ly = cy + Math.sin(a) * body.hy * 0.78;
      parts.push({
        cx: lx,
        cy: ly,
        cx0: cx,
        cy0: cy,
        hx: body.hx * (0.3 + rnd() * 0.15),
        hy: body.hy * (0.3 + rnd() * 0.15),
        cut: 0.55 + rnd() * 0.1,
        f: facets(),
      });
    }
  }
  let best;
  for (const till of [false, true]) {
    mayTill = till;
    best = undefined;
    // The pond may slide a tile or so when its own place is too tight to round.
    for (const [sx, sy] of SHIFTS)
      for (let s = 0.7; s <= 1.6; s += 0.01) {
        const w = blob(parts, s, sx, sy);
        const n = w.reduce((a, b) => a + b, 0);
        if (!rounded(w)) continue;
        // Farmland must balance: no more tillable tiles taken than old water freed.
        let give = 0;
        for (let i = 0; i < W * H; i++)
          if (w[i] && soil[i]) give++;
          else if (!w[i] && mine[i]) give--;
        if (give > 0) continue;
        if (!best || Math.abs(n - area) < Math.abs(best.n - area))
          best = { w, n, s, sx, sy };
      }
    if (best && Math.abs(best.n - area) <= area * 0.08) break;
  }
  if (!best) throw new Error(`pond at ${x0},${y0}: no rounded shape fits`);
  const water = best.w;
  // Farmland: tillable tiles the pond takes, given back from its freed tiles.
  let taken = 0;
  const freed = [];
  for (const i of pond) if (!water[i]) freed.push(i);
  for (let i = 0; i < W * H; i++) if (water[i] && soil[i]) taken++;
  const besideSoil = (i) =>
    N4.some(([dx, dy]) => {
      const j = idx((i % W) + dx, Math.floor(i / W) + dy);
      return soil[j] !== 0 && !water[j];
    });
  freed.sort((a, b) => Number(besideSoil(b)) - Number(besideSoil(a)));
  if (freed.length < taken)
    throw new Error(
      `pond at ${x0},${y0}: ${taken} tillable taken, ${freed.length} freed`,
    );
  for (const i of pond)
    if (!water[i]) {
      ground[i] = GRASS;
      collision[i] = 0;
    }
  for (let i = 0; i < W * H; i++)
    if (water[i]) {
      for (const l of tileLayers) l.data[i] = 0;
      ground[i] = WATER;
      collision[i] = 1;
    }
  for (const i of freed.slice(0, taken)) soil[i] = 1;
  const nx = [];
  const ny = [];
  for (let i = 0; i < W * H; i++)
    if (water[i]) {
      nx.push(i % W);
      ny.push(Math.floor(i / W));
    }
  report.push({
    was: `${x1 - x0 + 1} by ${y1 - y0 + 1} at ${x0},${y0}, ${area} tiles`,
    now: `${best.n} tiles in ${Math.min(...nx)}..${Math.max(...nx)}, ${Math.min(...ny)}..${Math.max(...ny)}`,
    scale: best.s.toFixed(2),
    shift: [best.sx, best.sy],
    tillableTaken: taken,
  });
}

const soilAfter = soil.filter(Boolean).length;
if (soilAfter !== soilBefore)
  throw new Error(`farmland moved: ${soilBefore} to ${soilAfter}`);
writeFileSync(OUT, JSON.stringify(map, null, 2) + "\n");
console.log(report, { farmland: soilAfter });
for (const pond of components(isWater)) {
  const xs = pond.map((i) => i % W);
  const ys = pond.map((i) => Math.floor(i / W));
  for (let y = Math.min(...ys) - 1; y <= Math.max(...ys) + 1; y++) {
    let row = "";
    for (let x = Math.min(...xs) - 1; x <= Math.max(...xs) + 1; x++)
      row += isWater(idx(x, y)) ? "~" : soil[idx(x, y)] ? "s" : ".";
    console.log(row);
  }
  console.log();
}
