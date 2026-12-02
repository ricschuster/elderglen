// DRAFT ONLY (ADR 0014). The second reshape of the Standard farm's ponds (note 119,
// step 11.5). Run once on 2026-12-02; the committed src/content/maps/farm.json is the
// source from then on (a re-run reshapes the ponds again from their current shapes).
//
// Step 10.4 gave each pond an octagon (axis and 45 degree facets), so the small pond read
// as a rounded cross and the large one as an octagon. Here each pond becomes a free,
// lopsided blob round the same middle: a polar outline r(a) = 1 + sum of low harmonics
// (k = 1 gives a fat end and a narrow end, k = 2 and 3 give lobes and a bay), each with
// its own seeded size and turn, over an ellipse with the pond's proportions. The outline
// is then grown to the scale that lands nearest the old area (within 10%). The k = 1
// term and the odd harmonics break every 4 and 8 fold symmetry; a shape is reported when
// it matches itself turned a quarter or mirrored too closely, or when it has a straight
// 45 degree run of more than 4 steps.
//
// The rest is as step 10.4 (farm-ponds.mjs): water only on grass or old water with
// nothing on it, not beside field earth or a path, clear of every marker and the ring
// round an entry, exit, service, zone or mark; every water tile in a 2 by 2 block of
// water, no holes, one group; farmland keeps its count (freed tiles become tillable for
// the tillable tiles a pond takes). Water tiles: ground 4, collision 1, every other tile
// layer 0; freed tiles: grass, no collision.
//
// Run: node scripts/drafts/farm-ponds-2.mjs && npx prettier --write src/content/maps/farm.json
// DRY=1 prints the shapes without writing; SEEDS=a,b tries other seeds per pond; IN reads
// another map file; DUMP writes the ground layer after the reshape (for scoring seeds).
import { readFileSync, writeFileSync } from "node:fs";

const OUT = "src/content/maps/farm.json";
const T = 16;
const map = JSON.parse(readFileSync(process.env.IN ?? OUT, "utf8"));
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
// One seed per pond, in map order (the small pond by the yard first, then the large one);
// picked by eye from a DRY run of several.
const SEEDS = (process.env.SEEDS ?? "8,11").split(",").map(Number);

// The small pond is drawn by hand: at about 30 tiles no seeded outline read as anything
// but a cross, a flag or a pentagon in the dual grid. A bean, wider to the east, with a
// two tile bay on its south side and a narrow tongue under the east lobe; short stairs
// of different lengths at each end, so no long straight diagonal.
const HAND = {
  "69,19": {
    x: 68,
    y: 19,
    rows: [
      "...~~~...",
      "..~~~~~..",
      ".~~~~~~~.",
      ".~~~~~~~~",
      "..~~..~~~",
      "......~~.",
    ],
  },
};

const soilBefore = soil.filter(Boolean).length;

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
const isWater = (i) => ground[i] === WATER;
const ponds = components(isWater);

const marked = new Uint8Array(W * H);
for (const l of objectLayers)
  for (const o of l.objects) {
    const x0 = Math.floor(o.x / T);
    const y0 = Math.floor(o.y / T);
    const x1 = Math.max(x0, Math.ceil((o.x + (o.width ?? 0)) / T) - 1);
    const y1 = Math.max(y0, Math.ceil((o.y + (o.height ?? 0)) / T) - 1);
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

let mayTill = false;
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
    for (const g of components((i) => water[i] === 0)) {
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

/** The pond's outline: an ellipse (hx, hy) bent by seeded harmonics, at a scale. */
function blob(shape, scale) {
  const water = new Uint8Array(W * H);
  for (let y = 0; y < H; y++)
    for (let x = 0; x < W; x++) {
      if (!allowed(x, y)) continue;
      const u = (x + 0.5 - shape.cx) / (shape.hx * scale);
      const v = (y + 0.5 - shape.cy) / (shape.hy * scale);
      const a = Math.atan2(v, u);
      let r = 1;
      for (const h of shape.harmonics) r += h.amp * Math.cos(h.k * a - h.turn);
      if (Math.hypot(u, v) <= r) water[idx(x, y)] = 1;
    }
  return clean(water);
}

function tilesOf(water) {
  const out = [];
  for (let i = 0; i < W * H; i++) if (water[i]) out.push(i);
  return out;
}

/** How unlike itself the shape is turned a quarter, a half and mirrored (0 to 1). */
function asymmetry(water) {
  const t = tilesOf(water);
  const xs = t.map((i) => i % W);
  const ys = t.map((i) => Math.floor(i / W));
  const mx = (Math.min(...xs) + Math.max(...xs)) / 2;
  const my = (Math.min(...ys) + Math.max(...ys)) / 2;
  const set = new Set(t.map((i, k) => `${xs[k] - mx},${ys[k] - my}`));
  const moves = [
    (x, y) => [-y, x],
    (x, y) => [-x, -y],
    (x, y) => [-x, y],
    (x, y) => [x, -y],
  ];
  return Math.min(
    ...moves.map((m) => {
      let miss = 0;
      for (let k = 0; k < t.length; k++) {
        const [a, b] = m(xs[k] - mx, ys[k] - my);
        if (!set.has(`${a},${b}`)) miss++;
      }
      return miss / t.length;
    }),
  );
}

/** The longest one to one stair along the outline (tiles), each row's end one apart. */
function longestStair(water) {
  const t = tilesOf(water);
  const ys = t.map((i) => Math.floor(i / W));
  let best = 0;
  for (const side of ["min", "max"])
    for (const dir of [-1, 1]) {
      let run = 0;
      let prev;
      for (let y = Math.min(...ys); y <= Math.max(...ys); y++) {
        const row = t.filter((i) => Math.floor(i / W) === y).map((i) => i % W);
        const end = Math[side](...row);
        run = prev !== undefined && end - prev === dir ? run + 1 : 0;
        best = Math.max(best, run);
        prev = end;
      }
    }
  return best;
}

const report = [];
ponds.forEach((pond, n) => {
  let seed = SEEDS[n];
  const rnd = () =>
    (seed = (seed * 1664525 + 1013904223) % 4294967296) / 4294967296;
  const xs = pond.map((i) => i % W);
  const ys = pond.map((i) => Math.floor(i / W));
  const x0 = Math.min(...xs);
  const x1 = Math.max(...xs);
  const y0 = Math.min(...ys);
  const y1 = Math.max(...ys);
  const area = pond.length;
  const mine = new Uint8Array(W * H);
  for (const i of pond) mine[i] = 1;
  const cx = xs.reduce((a, b) => a + b, 0) / area + 0.5;
  const cy = ys.reduce((a, b) => a + b, 0) / area + 0.5;
  const shape = {
    cx,
    cy,
    hx: (x1 - x0 + 1) / 2,
    hy: (y1 - y0 + 1) / 2,
    harmonics: [
      { k: 1, amp: 0.18 + rnd() * 0.1, turn: rnd() * Math.PI * 2 },
      { k: 2, amp: 0.12 + rnd() * 0.12, turn: rnd() * Math.PI * 2 },
      { k: 3, amp: 0.14 + rnd() * 0.12, turn: rnd() * Math.PI * 2 },
      { k: 4, amp: rnd() * 0.06, turn: rnd() * Math.PI * 2 },
    ],
  };
  let best;
  // The small pond sits in tillable land, so it may take tillable tiles from the start
  // (it gives as many back); without that it can only refill its old shape.
  for (const till of area <= 60 ? [true] : [false, true]) {
    mayTill = till;
    best = undefined;
    for (let s = 0.6; s <= 1.6; s += 0.01) {
      const w = blob(shape, s);
      const count = tilesOf(w).length;
      if (!count) continue;
      let give = 0;
      for (let i = 0; i < W * H; i++)
        if (w[i] && soil[i]) give++;
        else if (!w[i] && mine[i]) give--;
      if (give > 0) continue;
      if (!best || Math.abs(count - area) < Math.abs(best.n - area))
        best = { w, n: count, s };
    }
    if (best && Math.abs(best.n - area) <= area * 0.1) break;
  }
  if (!best || Math.abs(best.n - area) > area * 0.1)
    throw new Error(`pond at ${x0},${y0}: no shape within 10% of ${area}`);
  // A hand drawn outline replaces the seeded one where HAND has the pond (its old top
  // left corner): every tile must still be allowed water.
  const hand = HAND[`${x0},${y0}`];
  if (hand) {
    mayTill = true;
    const w = new Uint8Array(W * H);
    hand.rows.forEach((row, dy) =>
      [...row].forEach((c, dx) => {
        if (c !== "~") return;
        const [x, y] = [hand.x + dx, hand.y + dy];
        if (!allowed(x, y)) throw new Error(`hand pond: ${x},${y} not allowed`);
        w[idx(x, y)] = 1;
      }),
    );
    if (clean(w.slice()).some((v, i) => v !== w[i]))
      throw new Error("hand pond: not clean (2 by 2 blocks, no holes)");
    best = { w, n: tilesOf(w).length, s: 0 };
  }
  const water = best.w;
  const asym = asymmetry(water);
  const stair = longestStair(water);
  if (asym < 0.15 || stair > 4)
    console.warn(
      `pond at ${x0},${y0}: seed ${SEEDS[n]} too even (${asym.toFixed(2)}) or a long stair (${stair})`,
    );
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
    throw new Error(`pond at ${x0},${y0}: ${taken} tillable taken`);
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
  const t = tilesOf(water);
  report.push({
    seed: SEEDS[n],
    was: `${area} tiles in ${x0}..${x1}, ${y0}..${y1}`,
    now: `${t.length} tiles in ${Math.min(...t.map((i) => i % W))}..${Math.max(...t.map((i) => i % W))}, ${Math.min(...t.map((i) => Math.floor(i / W)))}..${Math.max(...t.map((i) => Math.floor(i / W)))}`,
    scale: best.s.toFixed(2),
    asymmetry: asym.toFixed(2),
    longestStair: stair,
    tillableTaken: taken,
  });
});

const soilAfter = soil.filter(Boolean).length;
if (soilAfter !== soilBefore)
  throw new Error(`farmland moved: ${soilBefore} to ${soilAfter}`);
if (process.env.DUMP)
  writeFileSync(process.env.DUMP, JSON.stringify({ W, ground }));
if (process.env.DRY !== "1")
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
