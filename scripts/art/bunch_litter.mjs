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
const SEED = 125;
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
