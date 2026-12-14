#!/usr/bin/env node
// Insert empty rows into an interior map (note 133 ruling 1, note 136 V0).
//
//   node scripts/interiors/insert-rows.mjs <mapId> --at <row,row,...> [--rows N] [--write]
//
// Inserts N rows (default 1) before each old row in --at (old numbering), in every layer of
// src/content/maps/<mapId>.json, tile and object layers alike (object y is in pixels). A cell of
// an inserted row in a ground or collision layer copies the cell below it (or above it) when the
// picture above and below the insertion line is the same kind there (wall over wall, floor over
// floor, a floor under a wall thickens the wall downward): side walls, stair openings and doorways
// continue through, and a wall over a floor grows down (a room's top wall thickens). Row 0 (the top of the map) never copies: one uniform shift. Everything else
// stays empty, and `grow-top-walls.mjs <mapId> --write` then grows the top walls into the new
// rows. Run `npm run format` after a write. `insert-house-rows.mjs` calls `insertRowsAt` here.
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const WALL = 7;

/** Insert `n` rows before old row R of a parsed map (mutates it). */
export function insertRowsAt(json, R, n, opts = {}) {
  const W = json.width;
  const TILE = json.tileheight ?? 16;
  const grounds = json.layers.filter(
    (l) => l.type === "tilelayer" && /^ground/.test(l.name),
  );
  const kindAt = (y, x) => {
    let v = 0;
    for (const l of grounds)
      if (y >= 0 && l.data[y * W + x]) v = l.data[y * W + x];
    return v === 0 ? 0 : v === WALL ? 1 : 2;
  };
  const H = json.height;
  const same = [];
  const wallUp = [];
  for (let x = 0; x < W; x++) {
    const a = R > 0 ? kindAt(R - 1, x) : 0;
    const b = kindAt(R, x);
    same.push(a !== 0 && (a === b || (a === 2 && b === 1)));
    // A wall over a floor (a room's top wall, seen from the room below): the wall grows downward
    // when `wallOverFloor` is set, so the room below moves down and its top wall gets thicker.
    wallUp.push(!!opts.wallOverFloor && a === 1 && b === 2);
  }
  const copied = new Map();
  for (const l of json.layers) {
    if (l.type === "tilelayer") {
      const rows = [];
      const isGround = /^ground/.test(l.name);
      const isCol = /^collision/.test(l.name);
      const pair = isCol
        ? copied.get(l.name.replace(/^collision/, "ground"))
        : null;
      const flags = [];
      for (let r = 0; r < n; r++)
        for (let x = 0; x < W; x++) {
          let v = 0;
          if (R > 0 && (isGround || isCol) && wallUp[x]) {
            if (isGround) v = l.data[(R - 1) * W + x];
            else if (pair?.[x]) v = l.data[(R - 1) * W + x];
          } else if (R > 0 && (isGround || isCol) && same[x]) {
            const dn = l.data[R * W + x];
            const up =
              kindAt(R - 1, x) === kindAt(R, x) ? l.data[(R - 1) * W + x] : 0;
            if (isGround) v = dn || up;
            else if (pair?.[x]) v = dn || up;
          }
          // A tall piece on a stretched floor (fixtures on both sides of the line) is continued.
          if (
            R > 0 &&
            !isGround &&
            !isCol &&
            l.name === "fixtures" &&
            same[x] &&
            !wallUp[x] &&
            l.data[(R - 1) * W + x] &&
            l.data[R * W + x]
          )
            v = l.data[R * W + x];
          rows.push(v);
          if (r === 0) flags.push(v !== 0);
        }
      if (isGround) copied.set(l.name, flags);
      l.data = [...l.data.slice(0, R * W), ...rows, ...l.data.slice(R * W)];
      l.height = H + n;
    } else if (l.type === "objectgroup") {
      for (const o of l.objects) if (o.y >= R * TILE) o.y += n * TILE;
    }
  }
  json.height = H + n;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const args = process.argv.slice(2);
  const mapId = args.find((a) => !a.startsWith("--"));
  const atAt = args.indexOf("--at");
  const rowsAt = args.indexOf("--rows");
  const at = atAt >= 0 ? args[atAt + 1].split(",").map(Number) : [];
  const n = rowsAt >= 0 ? Number(args[rowsAt + 1]) : 1;
  if (!mapId || !at.length || at.some((r) => !(r >= 0)) || !(n >= 1)) {
    console.error(
      "usage: insert-rows.mjs <mapId> --at <row,row,...> [--rows N] [--write]",
    );
    process.exit(1);
  }
  const root = join(dirname(fileURLToPath(import.meta.url)), "..", "..");
  const file = join(root, "src/content/maps", `${mapId}.json`);
  const json = JSON.parse(readFileSync(file, "utf8"));
  for (const R of [...at].sort((a, b) => b - a))
    insertRowsAt(json, R, n, { wallOverFloor: true });
  console.log(
    `${mapId}: inserted ${n} row(s) at ${at.join(", ")}; height ${json.height}`,
  );
  if (args.includes("--write"))
    writeFileSync(file, JSON.stringify(json, null, 2) + "\n");
}
