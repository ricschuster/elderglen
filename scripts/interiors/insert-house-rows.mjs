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
import { insertRowsAt } from "./insert-rows.mjs";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..", "..");
const file = join(ROOT, "src/content/maps/house.json");
const json = JSON.parse(readFileSync(file, "utf8"));
export const INSERT_ROWS = 2;
export const INSERT_AT = [0, 11, 21, 32];

function insertAt(R) {
  insertRowsAt(json, R, INSERT_ROWS);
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
