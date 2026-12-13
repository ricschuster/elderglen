#!/usr/bin/env node
// Insert empty rows into the farm house map (note 133 ruling 5, house layout 6).
//
//   node scripts/interiors/insert-house-rows.mjs [--write]
//
// Inserts INSERT_ROWS rows before each old row in INSERT_AT (old numbering), in every layer of
// src/content/maps/house.json, tile and object layers alike (object y is in pixels). A cell of an
// inserted row in a ground or collision layer copies the cell below it (or above it) when the
// picture above and below the insertion line is the same kind there (wall over wall, floor over
// floor): side walls, stair openings and doorways continue through. Everything else stays empty,
// and `grow-top-walls.mjs house --rows 3 --write` then grows the top walls into the new rows.
// Keep INSERT_AT and INSERT_ROWS in step with `HOUSE_INSERT_AT` in src/core/house.ts. Run once on
// a layout 5 map (it refuses any other height), then `npm run format` and the map formatter
// (`formatMap` in src/layout/mapformat.ts) so the file is byte-stable.
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..", "..");
const file = join(ROOT, "src/content/maps/house.json");
const json = JSON.parse(readFileSync(file, "utf8"));
const W = json.width;
const TILE = json.tileheight ?? 16;
export const INSERT_ROWS = 2;
export const INSERT_AT = [0, 11, 21, 32];
const WALL = 7;

const grounds = () =>
  json.layers.filter((l) => l.type === "tilelayer" && /^ground/.test(l.name));
const kindAt = (y, x) => {
  let v = 0;
  for (const l of grounds())
    if (y >= 0 && l.data[y * W + x]) v = l.data[y * W + x];
  return v === 0 ? 0 : v === WALL ? 1 : 2;
};

function insertAt(R) {
  const H = json.height;
  const same = [];
  for (let x = 0; x < W; x++) {
    const a = R > 0 ? kindAt(R - 1, x) : 0;
    // 1 wall, 2 floor. Same kind continues; a floor over a wall thickens the wall downward.
    const b = kindAt(R, x);
    same.push(a !== 0 && (a === b || (a === 2 && b === 1)));
  }
  const copied = new Map(); // ground layer name -> per column copy flags
  for (const l of json.layers) {
    if (l.type === "tilelayer") {
      const rows = [];
      const isGround = /^ground/.test(l.name);
      const isCol = /^collision/.test(l.name);
      const pair = isCol
        ? copied.get(l.name.replace(/^collision/, "ground"))
        : null;
      const flags = [];
      for (let r = 0; r < INSERT_ROWS; r++)
        for (let x = 0; x < W; x++) {
          let v = 0;
          if (R > 0 && (isGround || isCol) && same[x]) {
            const dn = l.data[R * W + x];
            const up =
              kindAt(R - 1, x) === kindAt(R, x) ? l.data[(R - 1) * W + x] : 0;
            if (isGround) v = dn || up;
            else if (pair?.[x]) v = dn || up;
          }
          rows.push(v);
          if (r === 0) flags.push(v !== 0);
        }
      if (isGround) copied.set(l.name, flags);
      l.data = [...l.data.slice(0, R * W), ...rows, ...l.data.slice(R * W)];
      l.height = H + INSERT_ROWS;
    } else if (l.type === "objectgroup") {
      for (const o of l.objects) if (o.y >= R * TILE) o.y += INSERT_ROWS * TILE;
    }
  }
  json.height = H + INSERT_ROWS;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  if (json.height !== 44) {
    console.error(
      `house.json is ${json.height} rows, expected the layout 5 frame of 44`,
    );
    process.exit(1);
  }
  for (const R of [...INSERT_AT].sort((a, b) => b - a)) insertAt(R);
  console.log(
    `inserted ${INSERT_ROWS} rows at ${INSERT_AT.join(", ")}; height ${json.height}`,
  );
  if (process.argv.includes("--write"))
    writeFileSync(file, JSON.stringify(json, null, 2) + "\n");
}
