// DRAFT ONLY (ADR 0014). A one-off rewrite of the Standard farm's ground look (note 119,
// step 9, "more grass"). It was run on 2026-12-02; the committed
// src/content/maps/farm.json is the source from then on, and a re-run replaces any hand
// edits to the ground layer made since. Rerunning it with the same seed gives the same map.
//
// It changes only which open tiles of the `ground` layer draw as field earth (tile id 5)
// and which as grass (id 1; flowers, id 2, are kept where they stay grass). The `soil`
// layer, which says what can be tilled, is not touched: farmland stays the same tiles.
//
// Earth stays in worn places, about 15 to 20% of the map: around the house yard and
// door, along the paths, through the stone field, under debris clusters, and a few
// scattered blobs. Each anchor is a noise-bent ellipse whose strength falls off from its
// middle; a smooth noise is added and the result cut at a threshold chosen to land on the
// target share. Then the shapes are cleaned: an earth tile must sit in a 2 by 2 block of
// earth, a grass tile in a 2 by 2 block of not earth (so the dual grid lips read and no
// tile is a speck), and earth patches or grass holes under MIN_PATCH tiles go.
// Earth is never placed on water, its banks, paths, walls, edge woods or collision tiles.
//
// Run: node scripts/drafts/farm-ground-look.mjs && npx prettier --write src/content/maps/farm.json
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
const markers = layer("markers").objects;
const GRASS = 1;
const FLOWERS = 2;
const PATH = 3;
const WATER = 4;
const EARTH = 5;
const idx = (x, y) => y * W + x;
const inside = (x, y) => x >= 0 && y >= 0 && x < W && y < H;

/** Target share of the whole map that draws as earth. */
const TARGET = 0.17;
/** The smallest earth patch or grass hole kept, in tiles. */
const MIN_PATCH = 8;

let seed = 11909;
const rnd = () =>
  (seed = (seed * 1664525 + 1013904223) % 4294967296) / 4294967296;

// ---- smooth value noise, as zone-farm-markers.mjs
const lattice = new Map();
const corner = (cx, cy, cell) => {
  const k = `${cell}:${cx},${cy}`;
  if (!lattice.has(k)) lattice.set(k, rnd() * 2 - 1);
  return lattice.get(k);
};
const noise = (x, y, cell = 5) => {
  const c = (cx, cy) => corner(cx, cy, cell);
  const fx = x / cell;
  const fy = y / cell;
  const x0 = Math.floor(fx);
  const y0 = Math.floor(fy);
  const sx = (fx - x0) ** 2 * (3 - 2 * (fx - x0));
  const sy = (fy - y0) ** 2 * (3 - 2 * (fy - y0));
  const a = c(x0, y0) + (c(x0 + 1, y0) - c(x0, y0)) * sx;
  const b = c(x0, y0 + 1) + (c(x0 + 1, y0 + 1) - c(x0, y0 + 1)) * sx;
  return a + (b - a) * sy;
};

// ---- which tiles may draw as earth
const nearWater = (x, y) => {
  for (let dy = -1; dy <= 1; dy++)
    for (let dx = -1; dx <= 1; dx++)
      if (inside(x + dx, y + dy) && ground[idx(x + dx, y + dy)] === WATER)
        return true;
  return false;
};
const open = new Uint8Array(W * H);
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++) {
    const i = idx(x, y);
    const g = ground[i];
    open[i] =
      (g === GRASS || g === FLOWERS || g === EARTH) &&
      objects[i] === 0 &&
      collision[i] === 0 &&
      !nearWater(x, y)
        ? 1
        : 0;
  }

// ---- anchors: where the ground is worn
const anchors = [];
/** A worn place: centre, radii in tiles, strength (1 is a full patch). */
const anchor = (cx, cy, rx, ry, w = 1) => anchors.push({ cx, cy, rx, ry, w });

// The house yard and its door: the doorstep and the yard in front, worn corners.
const door = markers.find(
  (o) => (o.type ?? o.class) === "exit" && o.name === "house",
);
const dx0 = door ? Math.floor(door.x / T) : 62;
const dy0 = door ? Math.floor(door.y / T) : 11;
anchor(dx0, dy0 + 2.5, 4, 2.6, 1.1);
anchor(dx0 - 5, dy0 + 5, 3, 2.2, 0.85);
anchor(dx0 + 6, dy0 + 5, 3.4, 2.2, 0.8);
anchor(dx0 - 1, dy0 + 9, 4.5, 2.6, 0.9); // the worn ground south of the yard

// Along the paths: worn edges every few tiles, alternating strength.
const pathTiles = [];
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++)
    if (ground[idx(x, y)] === PATH) pathTiles.push({ x, y });
for (let i = 0; i < pathTiles.length; i += 4) {
  const p = pathTiles[i];
  if (rnd() < 0.55) anchor(p.x, p.y, 2.4 + rnd() * 1.6, 2 + rnd(), 0.8);
}

// Through the stone field (zone-farm-markers.mjs STONE: 64, 50, 10 by 7).
anchor(64, 50, 8.5, 5.5, 1.05);
anchor(58, 47, 3.5, 2.5, 0.8);
anchor(70, 54, 3.5, 2.5, 0.8);

// Under debris clusters: the densest spots of rocks, stumps, weeds and twigs.
const DEBRIS = new Set(["rock", "stump", "weed", "twig"]);
const debris = new Float32Array(W * H);
for (const o of markers) {
  if (!DEBRIS.has(o.type ?? o.class)) continue;
  const ox = Math.floor(o.x / T);
  const oy = Math.floor(o.y / T);
  for (let y = oy - 3; y <= oy + 3; y++)
    for (let x = ox - 3; x <= ox + 3; x++)
      if (inside(x, y)) debris[idx(x, y)] += 1;
}
const peaks = [...debris.keys()]
  .filter(
    (i) =>
      soil[i] &&
      !(Math.abs((i % W) - 64) < 12 && Math.abs(Math.floor(i / W) - 50) < 9),
  )
  .sort((a, b) => debris[b] - debris[a]);
const clusters = [];
for (const i of peaks) {
  const x = i % W;
  const y = Math.floor(i / W);
  if (clusters.some((c) => Math.hypot(c.x - x, c.y - y) < 10)) continue;
  clusters.push({ x, y });
  if (clusters.length === 7) break;
}
for (const c of clusters)
  anchor(c.x, c.y, 3 + rnd() * 1.5, 2.2 + rnd() * 1.2, 0.85);

// A few scattered blobs on farmland.
const soilTiles = [...soil.keys()].filter((i) => soil[i] && open[i]);
for (let n = 0; n < 6; n++) {
  const i = soilTiles[Math.floor(rnd() * soilTiles.length)];
  anchor(i % W, Math.floor(i / W), 2 + rnd() * 1.2, 1.7 + rnd(), 0.75);
}

// ---- the score of a tile: the strongest anchor, bent by noise, plus a softer noise
const score = new Float32Array(W * H);
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++) {
    let s = 0;
    for (const a of anchors) {
      const d = Math.hypot((x - a.cx) / a.rx, (y - a.cy) / a.ry);
      if (d > 2) continue;
      const bend = 0.4 * noise(x + a.cx * 7, y + a.cy * 3, 3);
      s = Math.max(s, a.w * (1 - d + bend));
    }
    score[idx(x, y)] = s + 0.22 * noise(x, y, 4);
  }

// ---- clean shapes
const block2 = (earth, x, y, want) => {
  for (const [ox, oy] of [
    [0, 0],
    [-1, 0],
    [0, -1],
    [-1, -1],
  ]) {
    let ok = true;
    for (const [bx, by] of [
      [0, 0],
      [1, 0],
      [0, 1],
      [1, 1],
    ]) {
      const xx = x + ox + bx;
      const yy = y + oy + by;
      const e = inside(xx, yy) ? earth[idx(xx, yy)] === 1 : false;
      if (e !== want) {
        ok = false;
        break;
      }
    }
    if (ok) return true;
  }
  return false;
};
const components = (earth, value) => {
  const seen = new Uint8Array(W * H);
  const out = [];
  for (let i = 0; i < W * H; i++) {
    if (seen[i] || earth[i] !== value || (value === 0 && !open[i])) continue;
    const comp = [];
    const stack = [i];
    seen[i] = 1;
    while (stack.length) {
      const j = stack.pop();
      comp.push(j);
      const x = j % W;
      const y = Math.floor(j / W);
      for (const [ddx, ddy] of [
        [1, 0],
        [-1, 0],
        [0, 1],
        [0, -1],
      ]) {
        const xx = x + ddx;
        const yy = y + ddy;
        if (!inside(xx, yy)) continue;
        const k = idx(xx, yy);
        if (seen[k] || earth[k] !== value || (value === 0 && !open[k]))
          continue;
        seen[k] = 1;
        stack.push(k);
      }
    }
    out.push(comp);
  }
  return out;
};
const clean = (earth) => {
  for (let pass = 0; pass < 6; pass++) {
    let changed = 0;
    // No earth speck or one tile strip.
    for (let i = 0; i < W * H; i++)
      if (earth[i] && !block2(earth, i % W, Math.floor(i / W), true)) {
        earth[i] = 0;
        changed++;
      }
    // No grass speck or one tile strip inside earth (only open tiles can turn).
    for (let i = 0; i < W * H; i++)
      if (
        !earth[i] &&
        open[i] &&
        !block2(earth, i % W, Math.floor(i / W), false)
      ) {
        earth[i] = 1;
        changed++;
      }
    for (const c of components(earth, 1))
      if (c.length < MIN_PATCH) for (const j of c) ((earth[j] = 0), changed++);
    // Grass holes: a grass component of open tiles that touches no other ground.
    for (const c of components(earth, 0)) {
      if (c.length >= MIN_PATCH) continue;
      const enclosed = c.every((j) => {
        const x = j % W;
        const y = Math.floor(j / W);
        return [
          [1, 0],
          [-1, 0],
          [0, 1],
          [0, -1],
        ].every(([ddx, ddy]) => {
          const xx = x + ddx;
          const yy = y + ddy;
          if (!inside(xx, yy)) return false;
          const k = idx(xx, yy);
          return earth[k] === 1 || (open[k] && earth[k] === 0);
        });
      });
      if (enclosed) for (const j of c) ((earth[j] = 1), changed++);
    }
    if (!changed) break;
  }
  return earth;
};
const cut = (t) => {
  const earth = new Uint8Array(W * H);
  for (let i = 0; i < W * H; i++) earth[i] = open[i] && score[i] > t ? 1 : 0;
  return clean(earth);
};
const count = (earth) => earth.reduce((n, v) => n + v, 0);

// The threshold that lands nearest the target share.
let lo = 0;
let hi = 1.5;
for (let k = 0; k < 30; k++) {
  const mid = (lo + hi) / 2;
  if (count(cut(mid)) > TARGET * W * H) lo = mid;
  else hi = mid;
}
const earth = cut((lo + hi) / 2);

// ---- check and write
for (let i = 0; i < W * H; i++) {
  const x = i % W;
  const y = Math.floor(i / W);
  if (earth[i] && !block2(earth, x, y, true))
    throw new Error(`earth speck at ${x},${y}`);
}
let soilEarth = 0;
for (let i = 0; i < W * H; i++) {
  const g = ground[i];
  if (earth[i]) ground[i] = EARTH;
  else if (g === EARTH) ground[i] = GRASS;
  if (earth[i] && soil[i]) soilEarth++;
}
writeFileSync(OUT, JSON.stringify(map, null, 2) + "\n");
const total = count(earth);
const patches = components(earth, 1).map((c) => c.length);
console.log({
  anchors: anchors.length,
  clusters,
  earth: total,
  share: (total / (W * H)).toFixed(3),
  soil: soil.filter(Boolean).length,
  soilEarth,
  soilGrass: soil.filter(Boolean).length - soilEarth,
  patches: patches.length,
  smallest: Math.min(...patches),
  largest: Math.max(...patches),
});
