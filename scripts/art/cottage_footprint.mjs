// Note 125 step 6 C3: grow the farm's placeholder house to the new cottage's solid rect and
// clear the footprint and a one tile ring of litter, once. Edits src/content/maps/farm.json:
// the house tiles on `objects` (7 wall, 8 roof, 9 door) and `collision`, and the x and y of
// markers that stood in the footprint or the ring (they move to the nearest free grass tile
// outside it, every count kept). Run: npx tsx scripts/art/cottage_footprint.mjs [--dry]
// then npx prettier --write src/content/maps/farm.json
import { readFileSync, writeFileSync } from "node:fs";

const FILE = "src/content/maps/farm.json";
const TS = 16;
// The door tile, and the new solid rect as placed (cottage2-spec.json: x 2, y 33, w 156,
// h 112; picture 160 by 145 anchored at (80, 144)).
const DOOR = { x: 62, y: 11 };
const left = DOOR.x * TS + TS / 2 - 80;
const top = (DOOR.y + 1) * TS - 1 - 144;
const sx0 = left + 2;
const sy0 = top + 33;
const sx1 = sx0 + 156;
const sy1 = sy0 + 112;
const X0 = Math.floor(sx0 / TS);
const X1 = Math.floor((sx1 - 1) / TS);
const Y0 = Math.floor(sy0 / TS);
const Y1 = Math.floor((sy1 - 1) / TS);
const ROOF_ROWS = 3;

const json = JSON.parse(readFileSync(FILE, "utf8"));
const W = json.width;
const layer = (n) => json.layers.find((l) => l.name === n);
const objects = layer("objects").data;
const collision = layer("collision").data;
for (let y = Y0; y <= Y1; y++)
  for (let x = X0; x <= X1; x++) {
    const door = x === DOOR.x && y === DOOR.y;
    objects[y * W + x] = door ? 9 : y < Y0 + ROOF_ROWS ? 8 : 7;
    collision[y * W + x] = door ? 0 : 1;
  }

const inRing = (x, y) =>
  x >= X0 - 1 && x <= X1 + 1 && y >= Y0 - 1 && y <= Y1 + 1;
const markers = layer("markers").objects;
const at = (o) => ({ x: Math.floor(o.x / TS), y: Math.floor(o.y / TS) });
const taken = new Set(markers.map((o) => `${at(o).x},${at(o).y}`));
const ground = layer("ground").data;
const paths = layer("paths").data;
const zones = markers.filter((o) => o.type === "zone");
const free = (x, y) => {
  if (x < 0 || y < 0 || x >= W || y >= json.height || inRing(x, y))
    return false;
  const i = y * W + x;
  if (collision[i] || objects[i] || paths[i] || ground[i] !== 1) return false;
  if (collision.length && layer("collision-spouse").data[i]) return false;
  if (taken.has(`${x},${y}`)) return false;
  return !zones.some(
    (z) =>
      x * TS >= z.x - TS &&
      x * TS < z.x + z.width + TS &&
      y * TS >= z.y - TS &&
      y * TS < z.y + z.height + TS,
  );
};
const LITTER = new Set([
  "rock",
  "weed",
  "twig",
  "tree",
  "stump",
  "log",
  "forage",
]);
const moved = [];
for (const o of markers) {
  const t = at(o);
  if (!inRing(t.x, t.y)) continue;
  if (!LITTER.has(o.type)) {
    // Services, exits, entries and zones stay; report them so the ring is known clear.
    console.log(`stays: ${o.type} ${o.name} at ${t.x},${t.y}`);
    continue;
  }
  let best;
  for (let r = 1; r < 30 && !best; r++) {
    let d = Infinity;
    for (let y = t.y - r; y <= t.y + r; y++)
      for (let x = t.x - r; x <= t.x + r; x++) {
        if (Math.max(Math.abs(x - t.x), Math.abs(y - t.y)) !== r) continue;
        if (!free(x, y)) continue;
        const e = (x - t.x) ** 2 + (y - t.y) ** 2;
        if (e < d) ((d = e), (best = { x, y }));
      }
  }
  taken.add(`${best.x},${best.y}`);
  moved.push({ id: o.id, type: o.type, from: t, to: best });
  o.x = best.x * TS + (o.x % TS);
  o.y = best.y * TS + (o.y % TS);
}
console.log(`footprint x ${X0}..${X1}, y ${Y0}..${Y1}`);
for (const m of moved)
  console.log(`| ${m.type} | ${m.from.x},${m.from.y} | ${m.to.x},${m.to.y} |`);
if (!process.argv.includes("--dry")) {
  writeFileSync(FILE, JSON.stringify(json, null, 2) + "\n");
  console.log(`wrote ${FILE}`);
}
