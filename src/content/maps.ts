import type { TiledMapJson } from "../core/map";
import { INSCRIPTIONS } from "../core/lore";
import { MapRegistry } from "../core/maps";

const files = import.meta.glob<TiledMapJson>("./maps/*.json", {
  eager: true,
  import: "default",
});

/** Every map file in `./maps`, by id (the file name without extension). */
export const mapFiles: Record<string, TiledMapJson> = Object.fromEntries(
  Object.entries(files).map(([path, json]) => [
    path.replace(/^.*\/(.*)\.json$/, "$1"),
    json,
  ]),
);

// Inscriptions on open ground stand as solid stones (note 144).
for (const c of INSCRIPTIONS) {
  const json = c.block ? mapFiles[c.map] : undefined;
  const solid = json?.layers.find((l) => l.name === "collision")?.data;
  if (json && solid) solid[c.y * json.width + c.x] = 1;
}

export const maps = MapRegistry.fromTiled(mapFiles);
