import { readdirSync, readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";

/** Tiled gives every object of a map its own id; a hand edit or a script can use one twice. */
const DIR = new URL("../src/content/maps/", import.meta.url);

interface Layer {
  objects?: { id: number }[];
  layers?: Layer[];
}
const objectsOf = (layers: Layer[]): { id: number }[] =>
  layers.flatMap((l) => [...(l.objects ?? []), ...objectsOf(l.layers ?? [])]);

describe("object ids in the maps", () => {
  const files = readdirSync(DIR, { recursive: true, encoding: "utf8" }).filter(
    (f) => f.endsWith(".json"),
  );
  it.each(files)("%s uses each id once", (file) => {
    const map = JSON.parse(readFileSync(new URL(file, DIR), "utf8")) as {
      layers?: Layer[];
      nextobjectid?: number;
    };
    const ids = objectsOf(map.layers ?? []).map((o) => o.id);
    expect(ids.filter((id, i) => ids.indexOf(id) !== i)).toEqual([]);
    if (map.nextobjectid !== undefined)
      expect(map.nextobjectid).toBeGreaterThan(Math.max(0, ...ids));
  });
});
