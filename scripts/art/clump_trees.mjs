// Note 125 step 6 T3 (K5): gather the farm's free standing trees into clumps of 2 to 4, once.
// Rewrites only the moved tree markers' x and y in farm.json (and the few litter pieces
// that a tree lands on); counts per kind are kept. Run: npx tsx scripts/art/clump_trees.mjs [--dry]
// Then run bunch_litter.mjs again so litter gathers at the new clump feet.
import { readFileSync, writeFileSync } from "node:fs";
import { FarmMap } from "../../src/core/map.ts";
import {
  clumpGroups,
  clumpTrees,
  CLUMP_GAP_TREES,
} from "../../src/core/treeclumps.ts";

const FILE = "src/content/maps/farm.json";
const SEED = 1256;
const GRASS = 1;
const text = readFileSync(FILE, "utf8");
const json = JSON.parse(text);
const { width: w, height: h } = json;
const map = FarmMap.fromTiled(json);
const markers = json.layers.find((l) => l.name === "markers").objects;
const ground = json.layers.find((l) => l.name === "ground").data;
const kindOf = (o) =>
  (o.properties ?? []).find((p) => p.name === "kind")?.value ?? "oak";
const trees = markers.filter((o) => o.type === "tree");
const tile = (o) => ({ x: Math.floor(o.x / 16), y: Math.floor(o.y / 16) });

// Where a tree may never stand.
const allowed = new Uint8Array(w * h);
const open = new Uint8Array(w * h);
for (let y = 0; y < h; y++)
  for (let x = 0; x < w; x++) {
    const i = y * w + x;
    const ok = !map.isBlocked(x, y) && !map.isWater(x, y);
    open[i] = ok ? 1 : 0;
    allowed[i] =
      ok && ground[i] === GRASS && !map.isPath(x, y) && !map.serviceAt(x, y)
        ? 1
        : 0;
  }
const ban = (x0, y0, rw, rh) => {
  for (let y = Math.max(0, y0); y < Math.min(h, y0 + rh); y++)
    for (let x = Math.max(0, x0); x < Math.min(w, x0 + rw); x++)
      allowed[y * w + x] = 0;
};
ban(57 - 1, 5 - 1, 11 + 2, 7 + 2); // cottage footprint (x 57 to 67, y 5 to 11) and its ring
// Copied from COOP_SITES, BARN_SITES, GREENHOUSE_SITE (as bunch_litter.mjs) with a ring.
ban(52 - 1, 20 - 1, 6 + 2, 3 + 2);
ban(60 - 1, 20 - 1, 7 + 2, 4 + 2);
ban(24 - 1, 10 - 1, 6 + 2, 4 + 2);
ban(50, 18, 5, 6); // the pond and the stage spot
for (const o of markers) {
  const t = tile(o);
  const tw = Math.max(1, Math.round((o.width || 16) / 16));
  const th = Math.max(1, Math.round((o.height || 16) / 16));
  if (o.type === "zone") ban(t.x, t.y, tw, th);
  else if (o.type === "exit") ban(t.x - 2, t.y - 2, tw + 4, th + 4);
  else if (o.type === "entry") ban(t.x - 2, t.y - 2, 5, 5);
  else if (o.type === "service") ban(t.x - 1, t.y - 1, 3, 3);
  else if (o.type === "forage") ban(t.x, t.y, 1, 1);
  // A large stump holds a 2 by 2 block from its tile (tests/largestumps.test.ts).
  else if (o.type === "stump") ban(t.x, t.y, 2, 2);
  else if (o.type === "log") ban(t.x, t.y, 1, 1);
  else if (
    o.type === "rock" &&
    (o.properties ?? []).some((p) => p.name === "boulder" && p.value)
  )
    ban(t.x, t.y, 2, 2);
}
for (let y = 0; y < h; y++)
  for (let x = 0; x < w; x++)
    if (((x - 64) / 10) ** 2 + ((y - 50) / 7) ** 2 < 1.35)
      allowed[y * w + x] = 0; // the stone field

const before = trees.map((o) => ({ ...tile(o), kind: kindOf(o) }));
const after = clumpTrees({ width: w, height: h, allowed, open }, before, SEED);

// Litter a tree now stands on goes to the nearest free grass tile (counts kept); the
// bunch_litter.mjs run after this gathers it at the new feet.
const litter = markers.filter(
  (o) =>
    ["twig", "weed", "rock"].includes(o.type) &&
    !(o.properties ?? []).some((p) => p.name === "boulder" && p.value),
);
const treeAt = new Set(after.map((t) => t.y * w + t.x));
const litterAt = new Set(litter.map((o) => tile(o).y * w + tile(o).x));
const movedLitter = new Map();
for (const o of litter) {
  const t = tile(o);
  if (!treeAt.has(t.y * w + t.x)) continue;
  search: for (let r = 1; r < 10; r++)
    for (let dy = -r; dy <= r; dy++)
      for (let dx = -r; dx <= r; dx++) {
        const x = t.x + dx;
        const y = t.y + dy;
        const i = y * w + x;
        if (
          Math.max(Math.abs(dx), Math.abs(dy)) !== r ||
          x < 0 ||
          y < 0 ||
          x >= w ||
          y >= h ||
          !allowed[i] ||
          treeAt.has(i) ||
          litterAt.has(i)
        )
          continue;
        litterAt.delete(t.y * w + t.x);
        litterAt.add(i);
        movedLitter.set(o.id, { x: x * 16, y: y * 16 });
        break search;
      }
}

// Reachability: nothing reachable before may be cut off, every tree keeps a chopping tile.
const next = JSON.parse(text);
const nm = next.layers.find((l) => l.name === "markers").objects;
trees.forEach((o, n) => {
  const t = nm.find((q) => q.id === o.id);
  t.x = after[n].x * 16;
  t.y = after[n].y * 16;
});
const map2 = FarmMap.fromTiled(next);
const door = { x: 62, y: 12 };
const r1 = map.reachable(door);
const r2 = map2.reachable(door);
const treeSet = new Set(after.map((t) => `${t.x},${t.y}`));
const lost = [...r1].filter((k) => !r2.has(k) && !treeSet.has(k));
const noChop = after.filter(
  (t) =>
    ![
      [1, 0],
      [-1, 0],
      [0, 1],
      [0, -1],
    ].some(([dx, dy]) => r2.has(`${t.x + dx},${t.y + dy}`)),
);
const exitsCut = map2.exits.filter(
  (e) =>
    ![...r2].some((k) => {
      const [x, y] = k.split(",").map(Number);
      return x >= e.x - 1 && x <= e.x + e.w && y >= e.y - 1 && y <= e.y + e.h;
    }),
);
console.log(
  `cut off tiles ${lost.length}, trees without a chopping tile ${noChop.length}, exits cut ${exitsCut.length}`,
);
if (lost.length || noChop.length || exitsCut.length)
  throw new Error("a clump cuts the farm: " + lost.slice(0, 10));

const d = before.map((b, n) => Math.hypot(b.x - after[n].x, b.y - after[n].y));
const moved = d.filter((v) => v > 0);
const groups = clumpGroups(after);
const bySize = {};
for (const g of groups) bySize[g.length] = (bySize[g.length] ?? 0) + 1;
const kinds = (a) =>
  Object.entries(
    a.reduce((m, t) => ((m[t.kind] = (m[t.kind] ?? 0) + 1), m), {}),
  ).join(" ");
console.log(
  `trees ${after.length} (${kinds(before)} -> ${kinds(after)}), moved ${moved.length}, mean ${(moved.reduce((s, v) => s + v, 0) / Math.max(1, moved.length)).toFixed(1)}, max ${Math.max(...d).toFixed(1)} tiles`,
);
console.log(
  `clumps by size ${JSON.stringify(bySize)}, singles ${bySize[1] ?? 0}, litter moved ${movedLitter.size}, gap ${CLUMP_GAP_TREES}`,
);

if (!process.argv.includes("--dry")) {
  const ids = new Map(trees.map((o, n) => [o.id, after[n]]));
  const re =
    /("id": (\d+),\s*"name": "[^"]*",\s*"type": "(tree|twig|weed|rock)",\s*"x": )(\d+)(,\s*"y": )(\d+)/g;
  let n = 0;
  const out = text.replace(re, (all, a, id, type, x, b, y) => {
    const t = ids.get(Number(id));
    const l = movedLitter.get(Number(id));
    const p = t ? { x: t.x * 16, y: t.y * 16 } : l;
    if (!p || (p.x === Number(x) && p.y === Number(y))) return all;
    n++;
    return `${a}${p.x}${b}${p.y}`;
  });
  writeFileSync(FILE, out);
  console.log(`wrote ${FILE} (${n} markers)`);
}
