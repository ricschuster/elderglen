// Dumps the rooms picker's picks of a map (env MAP, default general-store, run from the repo root) as JSON on stdout, for
// `brimmer/review_v2.py` (note 136 V2). Bundled and run by that script; not part of the game.
import { readFileSync } from "node:fs";
import { composeRooms, roomsOf } from "../../src/core/interior-rooms";
import { composeShell } from "../../src/core/interior-shell";
import { layersAtTier, type TiledMapJson } from "../../src/core/map";

const mapId = process.env.MAP ?? "general-store";
const json = JSON.parse(
  readFileSync(`src/content/maps/${mapId}.json`, "utf8"),
) as TiledMapJson;
const { plan, set } = roomsOf(mapId)!;
const layers = layersAtTier(json, 0, new Set()).filter(
  (l) => l.type === "tilelayer",
);
const shell = composeShell(json, layers);
const rooms = composeRooms(shell.grid, plan, set, shell.doors);
const cells: Record<string, unknown> = {};
for (let y = 0; y < json.height; y++)
  for (let x = 0; x < json.width; x++) {
    const a = rooms.pick(x, y);
    if (a)
      cells[`${x},${y}`] = {
        ...a,
        face: a.face && {
          ...a.face,
          drops: a.face.drops ? Array.from(a.face.drops) : null,
        },
        rule: a.rule ? Array.from(a.rule) : null,
        shade: a.shade ? Array.from(a.shade) : null,
      };
  }
const fixtures = layers.find((l) => l.name === "fixtures")?.data ?? [];
console.log(
  JSON.stringify({
    width: json.width,
    height: json.height,
    cells,
    builtins: plan.builtins,
    fixtures,
  }),
);
