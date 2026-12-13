// Dumps the shell picks of the farm house at tier 2 with every condition on, as JSON on
// stdout, for `review_house_t2.py` (I2a). Bundled and run by that script; not part of the game.
import cellar from "../../src/content/maps/cellar.json";
import house from "../../src/content/maps/house.json";
import { composeShell } from "../../src/core/interior-shell";
import { layersAtTier, type TiledMapJson } from "../../src/core/map";

// MAP=cellar dumps the cellar (I2e) at tier 0; anything else the house.
const isCellar = process.env.MAP === "cellar";
const json = (isCellar ? cellar : house) as unknown as TiledMapJson;
const holds = new Set<string>();
for (const l of json.layers)
  for (const p of (l as { properties?: { name: string; value: unknown }[] })
    .properties ?? [])
    if (p.name === "when") holds.add(String(p.value));
const layers = layersAtTier(json, isCellar ? 0 : 2, holds).filter(
  (l) => l.type === "tilelayer",
);
const shell = composeShell(json, layers);
const cells: Record<string, unknown> = {};
for (let y = 0; y < json.height; y++)
  for (let x = 0; x < json.width; x++) {
    const a = shell.pick(x, y);
    if (a)
      cells[`${x},${y}`] = {
        base: a.base,
        overlays: a.overlays,
        rule: a.rule ? Array.from(a.rule) : null,
        shade: a.shade ? Array.from(a.shade) : null,
      };
  }
console.log(JSON.stringify({ width: json.width, height: json.height, cells }));
