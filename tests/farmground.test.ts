import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import farmJson from "../src/content/maps/farm.json";
import { SOIL_LAYER } from "../src/core/map";
import { grassBesideBeds, SoilBeds } from "../src/core/soilbeds";
import { startGame } from "../src/core/toolbar";
import { useHeld } from "../src/core/tools";
import type { Held } from "../src/core/toolbar";

/**
 * Note 119 step 9, more grass: what can be tilled is the map's `soil` layer, apart
 * from what the ground draws (grass, id 1, or field earth, id 5). The farm is mostly
 * grass now; the farmland is the same tiles as before.
 */
const GRASS = 1;
const FLOWERS = 2;
const EARTH = 5;
const W = farmJson.width;
const H = farmJson.height;
const layer = (name: string) =>
  farmJson.layers.find((l) => l.name === name)!.data!;
const ground = layer("ground");
const soil = layer(SOIL_LAYER);
const farm = maps.get("farm");

describe("the Standard farm's ground and farmland (note 119 step 9)", () => {
  it("keeps the same farmland: 3,513 tillable tiles (the earth strip added 2026-12-05)", () => {
    expect(farm.tillableTiles()).toHaveLength(3513);
    expect(soil.filter((v) => v !== 0)).toHaveLength(3513);
  });

  it("tills by the soil flag, not the ground look", () => {
    let grassSoil = 0;
    let earthSoil = 0;
    for (let i = 0; i < W * H; i++) {
      const x = i % W;
      const y = Math.floor(i / W);
      expect(farm.isTillable(x, y)).toBe(soil[i] !== 0);
      if (soil[i] && (ground[i] === GRASS || ground[i] === FLOWERS))
        grassSoil++;
      if (soil[i] && ground[i] === EARTH) earthSoil++;
    }
    // Most farmland draws as grass; some as worn earth.
    expect(grassSoil).toBeGreaterThan(earthSoil);
    expect(earthSoil).toBeGreaterThan(0);
  });

  it("draws earth on 15 to 20% of the map, in patches and no specks", () => {
    const earth = (x: number, y: number) =>
      x >= 0 && y >= 0 && x < W && y < H && ground[y * W + x] === EARTH;
    const count = ground.filter((v) => v === EARTH).length;
    expect(count / (W * H)).toBeGreaterThanOrEqual(0.15);
    expect(count / (W * H)).toBeLessThanOrEqual(0.2);
    // Every earth tile sits in a 2 by 2 block of earth.
    for (let y = 0; y < H; y++)
      for (let x = 0; x < W; x++) {
        if (!earth(x, y)) continue;
        const inBlock = [
          [0, 0],
          [-1, 0],
          [0, -1],
          [-1, -1],
        ].some(
          ([ox, oy]) =>
            earth(x + ox!, y + oy!) &&
            earth(x + ox! + 1, y + oy!) &&
            earth(x + ox!, y + oy! + 1) &&
            earth(x + ox! + 1, y + oy! + 1),
        );
        expect(inBlock, `earth speck at ${x},${y}`).toBe(true);
      }
  });

  it("hoes a farmable grass tile into soil", () => {
    const g = startGame();
    const hoe: Held = { kind: "tool", tool: "hoe" };
    const grassTiles = farm
      .tillableTiles()
      .filter((t) => ground[t.y * W + t.x] === GRASS);
    const dug = grassTiles.find((t) => useHeld(g, farm, hoe, t.x, t.y).ok);
    expect(dug).toBeDefined();
    expect(g.farm.plotAt(dug!.x, dug!.y)).toBeDefined();
  });
});

describe("grassBesideBeds", () => {
  it("takes tilled cells out of the grass and gives them back when cleared", () => {
    const beds = new SoilBeds(6, 4);
    const grass = grassBesideBeds(() => true, beds);
    beds.update([{ x: 2, y: 1, wet: false }]);
    expect(grass(2, 1)).toBe(false);
    expect(grass(3, 1)).toBe(true);
    beds.update([]);
    expect(grass(2, 1)).toBe(true);
  });

  it("never makes earth into grass", () => {
    const beds = new SoilBeds(4, 4);
    const grass = grassBesideBeds((x) => x < 2, beds);
    beds.update([{ x: 1, y: 1, wet: true }]);
    expect(grass(1, 1)).toBe(false);
    expect(grass(0, 1)).toBe(true);
    expect(grass(3, 1)).toBe(false);
  });
});
