// Note 125 step 5a (K3, S4): gather the farm's starting weeds, twigs and small stones into
// clumps at edges, once. Rewrites only the moved markers' x and y in farm.json; every other
// byte stays. Run: npx tsx scripts/art/bunch_litter.mjs [--dry]
import { readFileSync, writeFileSync } from "node:fs";
import { FarmMap } from "../../src/core/map.ts";
import {
  bunchLitter,
  edgeDistance,
  litterGridOf,
} from "../../src/core/litterbunch.ts";

const FILE = "src/content/maps/farm.json";
const SEED = Number(process.env.LITTER_SEED ?? 126);
/** Ground tiles: 2 is the built patch (brick), 5 the field earth. */
const BUILT = 2;
const EARTH = 5;

const text = readFileSync(FILE, "utf8");
const json = JSON.parse(text);
const map = FarmMap.fromTiled(json);
const grid = litterGridOf(map);
const { width: w } = json;
for (const layer of json.layers) {
  if (layer.type !== "tilelayer") continue;
  const name = layer.name;
  layer.data.forEach((id, i) => {
    if (id === 0) return;
    // Drawn objects and the spouse's collision are built things: edges, never litter.
    if (name.startsWith("objects") || name.startsWith("collision")) {
      grid.feature[i] = 1;
      grid.forbidden[i] = 1;
    }
    if (name === "ground" && id === BUILT) {
      grid.feature[i] = 1;
      grid.forbidden[i] = 1;
    }
    if (name === "ground" && id === EARTH) grid.feature[i] = 1;
  });
}

// Reserved ground: litter there stays put and none moves in. The coop, barn and
// greenhouse sites with a tile round them, the pond stage spot (tests/weeds.test.ts),
// zone markers (the spouse corner) and the Standard farm's stone field
// (tests/clutterlook.test.ts): its rocks stay where they are.
grid.keep = new Uint8Array(w * json.height);
const reserve = (x0, y0, rw, rh) => {
  for (let y = Math.max(0, y0); y < Math.min(json.height, y0 + rh); y++)
    for (let x = Math.max(0, x0); x < Math.min(w, x0 + rw); x++)
      grid.keep[y * w + x] = 1;
};
// Copied from COOP_SITES, BARN_SITES (src/core/animals.ts) and GREENHOUSE_SITE
// (src/core/greenhouse.ts): those modules load the maps through Vite, so a plain
// script cannot import them.
reserve(52 - 1, 20 - 1, 6 + 2, 3 + 2); // coop, 6 by 3
reserve(60 - 1, 20 - 1, 7 + 2, 4 + 2); // barn, 7 by 4
reserve(24 - 1, 10 - 1, 6 + 2, 4 + 2); // greenhouse, 6 by 4
reserve(50, 18, 5, 6);
for (const o of json.layers.find((l) => l.name === "markers").objects)
  if (o.type === "zone")
    reserve(o.x / 16, o.y / 16, (o.width ?? 16) / 16, (o.height ?? 16) / 16);
for (let y = 0; y < json.height; y++)
  for (let x = 0; x < w; x++)
    if (((x - 64) / 10) ** 2 + ((y - 50) / 7) ** 2 < 1.35)
      grid.keep[y * w + x] = 1;

// The cottage footprint (x 57 to 67, y 5 to 11, C3) and its one tile ring: no litter lies
// there (tests/cottage.test.ts). The footprint itself is already blocked ground.
for (let y = 4; y <= 12; y++)
  for (let x = 56; x <= 68; x++) grid.forbidden[y * w + x] = 1;

// Service, exit and entry tiles hold no litter (the map's own check), and the open
// ground the tea bush and building placement tests use (tests/teabush.test.ts,
// tests/placement.test.ts) stays clear.
for (const o of json.layers.find((l) => l.name === "markers").objects)
  if (o.type === "service" || o.type === "exit" || o.type === "entry")
    for (let y = o.y / 16; y < (o.y + (o.height || 16)) / 16; y++)
      for (let x = o.x / 16; x < (o.x + (o.width || 16)) / 16; x++)
        grid.forbidden[Math.floor(y) * w + Math.floor(x)] = 1;
for (let y = 1; y <= 5; y++)
  for (let x = 3; x <= 9; x++) grid.forbidden[y * w + x] = 1;

const KINDS = { twig: "twig", weed: "weed", rock: "stone" };
const markers = json.layers.find((l) => l.name === "markers").objects;
const litter = markers.filter(
  (o) =>
    o.type in KINDS &&
    !(o.properties ?? []).some((p) => p.name === "boulder" && p.value),
);
const items = litter.map((o) => ({
  x: Math.floor(o.x / 16),
  y: Math.floor(o.y / 16),
  kind: KINDS[o.type],
}));
const out = bunchLitter(grid, items, SEED);
const dist = edgeDistance(grid);
// The rule hands back pieces in the same order; a moved piece may change kind (clumps
// mix), so each kind's markers take the new places of that kind.
const moved = new Map();
for (const kind of Object.values(KINDS)) {
  const from = litter.filter((o, n) => items[n].kind === kind);
  const to = out.filter((t) => t.kind === kind);
  const stay = new Set(
    to.filter((t) => from.some((o) => o.x === t.x * 16 && o.y === t.y * 16)),
  );
  const go = from.filter(
    (o) => ![...stay].some((t) => o.x === t.x * 16 && o.y === t.y * 16),
  );
  const land = to.filter((t) => !stay.has(t));
  go.forEach((o, k) =>
    moved.set(o.id, { x: land[k].x * 16, y: land[k].y * 16 }),
  );
}
const share = (d) =>
  Math.round(
    (100 * out.filter((t) => dist[t.y * w + t.x] <= d).length) / out.length,
  );
console.log(
  `litter ${out.length}, moved ${moved.size}, touching an edge ${share(1)}%, within two tiles ${share(2)}%`,
);

if (!process.argv.includes("--dry")) {
  const re =
    /("id": (\d+),\s*"name": "[^"]*",\s*"type": "(?:twig|weed|rock)",\s*"x": )(\d+)(,\s*"y": )(\d+)/g;
  let n = 0;
  const next = text.replace(re, (all, a, id, x, b, y) => {
    const m = moved.get(Number(id));
    if (!m) return all;
    n++;
    return `${a}${m.x}${b}${m.y}`;
  });
  if (n !== moved.size) throw new Error(`rewrote ${n} of ${moved.size}`);
  writeFileSync(FILE, next);
  console.log(`wrote ${FILE}`);
}
