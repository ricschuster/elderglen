// DRAFT ONLY (ADR 0014). A one-off move of the large stumps whose 2 by 2 block is not
// free (note 119, step 10.7). It was run on 2026-12-02; the committed maps are the
// source from then on. The same seed on the same maps gives the same moves.
//
// From step 10.7 a large stump stands on a 2 by 2 block from its marker's tile (the top
// left), as Stardew's, and blocks all four tiles. Step 5 placed the farm's large stumps
// as 1 tile markers, so some have a rock, twig, weed, tree or another stump on one of
// their other three tiles; on the Woodland farm two sit against a wall and one beside
// the Forest entry. Each such stump moves to the nearest free block: four usable tiles
// (as step 5 and `pine-stand.mjs` on the Standard farm: soil, no collision, object tile,
// path or water, clear of doors, exits, services, forage, the yard and building sites,
// not beside water; on the Woodland farm no collision, object tile or path and clear of
// entries, exits and services), no other marker on them, and no tile of another large
// stump or log in the block or the ring of 1 tile round it. Nearest by distance, ties
// broken by a seeded shuffle. Nothing else moves, so every count is kept.
//
// Run once: node scripts/drafts/large-stumps.mjs && npx prettier --write src/content/maps/farm*.json
// DRY=1 prints the moves and writes nothing.
import { readFileSync, writeFileSync } from "node:fs";

const DRY = process.env.DRY === "1";
const T = 16;
const WATER = 4;
let seed = 11913;
const rnd = () =>
  (seed = (seed * 1664525 + 1013904223) % 4294967296) / 4294967296;

const FARM_RESERVED = [
  // as pine-stand.mjs: the yard, the building sites and the cottage approach
  [58, 7, 9, 8, 1],
  [56, 6, 22, 12, 0],
  [60, 19, 4, 3, 0],
  [24, 10, 6, 6, 1],
  [52, 20, 6, 5, 1],
  [60, 20, 7, 6, 1],
  [52, 27, 3, 5, 1],
  [60, 27, 4, 3, 1],
  [50, 18, 5, 6, 0],
];

function fix(file, standard) {
  const map = JSON.parse(readFileSync(file, "utf8"));
  const W = map.width;
  const H = map.height;
  const layer = (n) => map.layers.find((l) => l.name === n);
  const data = (n) => layer(n)?.data ?? new Array(W * H).fill(0);
  const ground = data("ground");
  const objects = data("objects");
  const collision = data("collision");
  const paths = data("paths");
  const soil = layer("soil")?.data;
  const idx = (x, y) => y * W + x;
  const all = map.layers
    .filter((l) => l.type === "objectgroup")
    .flatMap((l) => l.objects);
  const tileOf = (o) => ({ x: Math.floor(o.x / T), y: Math.floor(o.y / T) });

  const reserved = new Set();
  const rect = (x0, y0, w, h, m = 0) => {
    for (let y = y0 - m; y < y0 + h + m; y++)
      for (let x = x0 - m; x < x0 + w + m; x++) reserved.add(idx(x, y));
  };
  for (const o of all) {
    const { x, y } = tileOf(o);
    if (o.type === "entry" || o.type === "service") rect(x, y, 1, 1, 2);
    else if (o.type === "exit")
      rect(x, y, Math.max(1, o.width / T), Math.max(1, o.height / T), 2);
    else if (o.type === "forage" && standard) rect(x, y, 1, 1, 1);
  }
  if (standard) for (const r of FARM_RESERVED) rect(...r);
  const nearWater = (x, y) => {
    for (let dy = -1; dy <= 1; dy++)
      for (let dx = -1; dx <= 1; dx++) {
        const nx = x + dx;
        const ny = y + dy;
        if (nx >= 0 && ny >= 0 && nx < W && ny < H)
          if (ground[idx(nx, ny)] === WATER) return true;
      }
    return false;
  };
  const usable = (x, y) => {
    if (x < 1 || y < 1 || x >= W - 1 || y >= H - 1) return false;
    const i = idx(x, y);
    if (collision[i] || objects[i] || paths[i] || reserved.has(i)) return false;
    if (standard && (!soil[i] || nearWater(x, y))) return false;
    return true;
  };

  const stumps = all.filter((o) => o.type === "stump");
  const logs = all.filter((o) => o.type === "log");
  const markerAt = new Map();
  for (const o of all) {
    if (o.type !== "stump" && o.type !== "log" && o.width && o.height) continue;
    const { x, y } = tileOf(o);
    markerAt.set(idx(x, y), o);
  }
  const block = (x, y) => [
    [x, y],
    [x + 1, y],
    [x, y + 1],
    [x + 1, y + 1],
  ];
  // tiles of large stumps and logs, by owner
  const owned = new Map();
  const own = (o) => {
    const { x, y } = tileOf(o);
    for (const [bx, by] of o.type === "stump" ? block(x, y) : [[x, y]])
      owned.set(idx(bx, by), o);
  };
  const disown = (o) => {
    for (const [k, v] of [...owned]) if (v === o) owned.delete(k);
  };
  for (const o of [...stumps, ...logs]) own(o);
  const free = (o, x, y, ring) => {
    for (const [bx, by] of block(x, y)) {
      if (!usable(bx, by)) return false;
      const m = markerAt.get(idx(bx, by));
      if (m && m !== o) return false;
    }
    const m = ring ? 1 : 0;
    for (let dy = -m; dy < 2 + m; dy++)
      for (let dx = -m; dx < 2 + m; dx++) {
        const v = owned.get(idx(x + dx, y + dy));
        if (v && v !== o && (v.type === "stump" || v.type === "log"))
          return false;
      }
    return true;
  };

  const moves = [];
  for (const o of stumps) {
    const { x, y } = tileOf(o);
    if (free(o, x, y, false)) continue;
    let best;
    for (let r = 1; r <= 10 && !best; r++) {
      const ring = [];
      for (let dy = -r; dy <= r; dy++)
        for (let dx = -r; dx <= r; dx++)
          if (Math.max(Math.abs(dx), Math.abs(dy)) === r)
            ring.push({ x: x + dx, y: y + dy, d: dx * dx + dy * dy, k: rnd() });
      ring.sort((a, b) => a.d - b.d || a.k - b.k);
      best = ring.find((c) => free(o, c.x, c.y, true));
    }
    if (!best) throw new Error(`${file}: no free block near ${x},${y}`);
    markerAt.delete(idx(x, y));
    disown(o);
    o.x += (best.x - x) * T;
    o.y += (best.y - y) * T;
    markerAt.set(idx(best.x, best.y), o);
    own(o);
    moves.push(`${x},${y} -> ${best.x},${best.y}`);
  }
  console.log(`${file}: ${stumps.length} large stumps, ${moves.length} moved`);
  for (const m of moves) console.log(`  ${m}`);
  if (!DRY) writeFileSync(file, JSON.stringify(map, null, 2) + "\n");
}

fix("src/content/maps/farm.json", true);
fix("src/content/maps/farm-woodland.json", false);
