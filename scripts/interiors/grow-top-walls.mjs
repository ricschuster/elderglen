#!/usr/bin/env node
// Grow the top walls of an interior map upward into the black void (note 133, ruling 1).
//
//   node scripts/interiors/grow-top-walls.mjs <mapId> [--rows 3] [--write]
//
// Reads src/content/maps/<mapId>.json. For every `ground*` tile layer, a top wall run is a
// horizontal run of wall tiles (7) whose cell above is empty in the layers at or below its tier
// and that has floor directly below it. A run whose wall is shorter than --rows (default 3)
// grows upward by the missing rows, the same tiles in the layer and as blocked cells (1) in the
// matching `collision*` layer, so floors, fixtures, marks, exits and furniture never move. A run
// whose new cells are not empty in its own layer and the always-on layers at or below its tier is left alone and listed:
// something else stands right above it. Without --write the file is not changed. Run
// `npm run format` after a write.
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..", "..");
const args = process.argv.slice(2);
const mapId = args.find((a) => !a.startsWith("--"));
const rowsAt = args.indexOf("--rows");
const TARGET = rowsAt >= 0 ? Number(args[rowsAt + 1]) : 3;
const WRITE = args.includes("--write");
if (!mapId || !(TARGET >= 1)) {
  console.error("usage: grow-top-walls.mjs <mapId> [--rows 3] [--write]");
  process.exit(1);
}
const file = join(ROOT, "src/content/maps", `${mapId}.json`);
const json = JSON.parse(readFileSync(file, "utf8"));
const W = json.width;
const WALL = 7;
const tierOf = (n) => {
  const m = /-t(\d+)$/.exec(n);
  return m ? Number(m[1]) : 0;
};
const grounds = json.layers.filter(
  (l) => l.type === "tilelayer" && /^ground/.test(l.name),
);
const conditional = (l) => (l.properties ?? []).some((p) => p.name === "when");
// The picture a layer is drawn into: the layers at or below its tier that always show, and itself.
const composite = (tier, own) => {
  const out = new Array(W * json.height).fill(0);
  for (const l of grounds.filter(
    (g) => tierOf(g.name) <= tier && (g === own || !conditional(g)),
  ))
    l.data.forEach((v, i) => {
      if (v) out[i] = v;
    });
  return out;
};
const solid = (v) => v !== 0 && v !== WALL;
const report = { measured: [], grown: [], skipped: [] };

for (const L of grounds) {
  const tier = tierOf(L.name);
  const comp = composite(tier, L);
  const at = (x, y) =>
    x < 0 || y < 0 || x >= W || y >= json.height ? 0 : comp[y * W + x];
  const colName = L.name.replace(/^ground/, "collision");
  const col = json.layers.find((l) => l.name === colName);
  // Cells that block growth: this layer and the always-on layers at or below its tier. A higher
  // tier or a renovation layer draws on top of the new wall, as a doorway does over the base wall.
  const blockers = grounds.filter(
    (g) => g === L || (tierOf(g.name) <= tier && !conditional(g)),
  );
  const plans = [];
  for (let y = 0; y < json.height; y++) {
    let x = 0;
    while (x < W) {
      if (L.data[y * W + x] !== WALL || at(x, y - 1) !== 0) {
        x++;
        continue;
      }
      let x1 = x;
      while (
        x1 + 1 < W &&
        L.data[y * W + x1 + 1] === WALL &&
        at(x1 + 1, y - 1) === 0
      )
        x1++;
      // Wall height above floor per column (only columns that end in floor).
      let h = 0;
      let floorCols = 0;
      for (let c = x; c <= x1; c++) {
        let r = 0;
        while (at(c, y + r) === WALL) r++;
        if (solid(at(c, y + r))) {
          floorCols++;
          h = Math.max(h, r);
        }
      }
      if (floorCols > 0) {
        const hMin = (() => {
          let m = Infinity;
          for (let c = x; c <= x1; c++) {
            let r = 0;
            while (at(c, y + r) === WALL) r++;
            if (solid(at(c, y + r))) m = Math.min(m, r);
          }
          return m;
        })();
        plans.push({ x, x1, y, h: hMin, need: Math.max(0, TARGET - hMin) });
      }
      x = x1 + 1;
    }
  }
  for (const p of plans) {
    const where = `${L.name} x${p.x}-${p.x1} y${p.y}`;
    report.measured.push(`${where}: ${p.h} row(s)`);
    if (p.need === 0) continue;
    let free = true;
    for (let r = 1; r <= p.need && free; r++)
      for (let c = p.x; c <= p.x1; c++) {
        const y = p.y - r;
        if (y < 0 || blockers.some((g) => g.data[y * W + c])) free = false;
      }
    if (!free) {
      report.skipped.push(`${where} (${p.h} rows, needs ${p.need} above)`);
      continue;
    }
    for (let r = 1; r <= p.need; r++)
      for (let c = p.x; c <= p.x1; c++) {
        const i = (p.y - r) * W + c;
        L.data[i] = WALL;
        if (col) col.data[i] = 1;
      }
    report.grown.push(`${where}: ${p.h} -> ${p.h + p.need}`);
  }
}
console.log("measured:\n  " + report.measured.join("\n  "));
console.log("grown:\n  " + report.grown.join("\n  "));
console.log("left unchanged:\n  " + report.skipped.join("\n  "));
if (WRITE) writeFileSync(file, JSON.stringify(json, null, 2) + "\n");
