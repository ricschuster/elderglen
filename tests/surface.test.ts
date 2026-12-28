import { describe, expect, it } from "vitest";
import { FarmMap, type TiledMapJson } from "../src/core/map";
import { surfaceAt, type SurfaceQuery } from "../src/core/surface";
import cove from "../src/content/maps/cove.json";
import delta from "../src/content/maps/delta.json";
import farm from "../src/content/maps/farm.json";
import store from "../src/content/maps/general-store.json";
import hearthwell from "../src/content/maps/hearthwell.json";
import house from "../src/content/maps/house.json";
import mine from "../src/content/maps/mine.json";
import quarry from "../src/content/maps/quarry.json";
import rooms from "../src/content/interior-rooms.json";

const load = (json: unknown) => FarmMap.fromTiled(json as TiledMapJson);
const MAPS: Record<string, FarmMap> = {
  cove: load(cove),
  delta: load(delta),
  farm: load(farm),
  "general-store": load(store),
  hearthwell: load(hearthwell),
  house: load(house),
  mine: load(mine),
  quarry: load(quarry),
};

const at = (
  mapId: string,
  x: number,
  y: number,
  more: Partial<SurfaceQuery> = {},
) =>
  surfaceAt({
    mapId,
    season: "spring",
    x,
    y,
    map: MAPS[mapId]!,
    ...more,
  });

/** The first cell of a ground tile id on a map. */
function cell(mapId: string, id: number): [number, number] {
  const m = MAPS[mapId]!;
  for (let y = 0; y < m.height; y++)
    for (let x = 0; x < m.width; x++)
      if (m.groundAt(x, y) === id) return [x, y];
  throw new Error(`no tile ${id} on ${mapId}`);
}

describe("the ground underfoot", () => {
  it("reads the farm: grass, path, tilled soil, snow and water", () => {
    const grass = cell("farm", 1);
    const path = cell("farm", 3);
    const winter = { season: "winter" as const };
    expect(at("farm", ...grass)).toBe("grass");
    expect(at("farm", ...path)).toBe("dirt");
    expect(at("farm", ...grass, { tilled: true })).toBe("dirt");
    expect(at("farm", ...grass, winter)).toBe("snow");
    expect(at("farm", ...path, winter)).toBe("snow");
    expect(at("farm", ...cell("farm", 4))).toBe("water");
  });

  it("reads Hearthwell: road, square, timber bridge and the market pier", () => {
    const road = cell("hearthwell", 5);
    expect(at("hearthwell", ...road)).toBe("dirt");
    expect(at("hearthwell", ...road, { season: "winter" })).toBe("dirt");
    expect(at("hearthwell", 59, 61)).toBe("wood");
    expect(at("hearthwell", 63, 67, { marketPier: true })).toBe("wood");
  });

  it("reads the shore: sand, pier, footbridge and stepping stones", () => {
    expect(at("delta", ...cell("delta", 5))).toBe("sand");
    expect(at("delta", 81, 52)).toBe("wood");
    expect(at("delta", 82, 57)).toBe("wood");
    expect(at("cove", 9, 9)).toBe("wood");
    expect(at("cove", 15, 9)).toBe("wood");
    expect(at("cove", 36, 10)).toBe("stone");
    expect(at("quarry", ...cell("quarry", 5))).toBe("stone");
  });

  it("reads indoor floors: boards, tiles, flags and the mine", () => {
    const plan = rooms.maps["general-store"].rooms;
    const boards = plan.find((r) => r.look === "t")!.rect;
    const tiles = plan.find((r) => r.look === "b" && !("floor" in r))!.rect;
    expect(at("general-store", boards[0]!, boards[1]!)).toBe("wood");
    expect(at("general-store", tiles[0]!, tiles[1]!)).toBe("stone");
    expect(at("house", ...cell("house", 3))).toBe("stone");
    expect(at("mine", ...cell("mine", 3), { floor: 4 })).toBe("stone");
  });

  it("follows the flooring the player has laid", () => {
    const c = cell("house", 3);
    expect(at("house", ...c, { covering: "floor-planks" })).toBe("wood");
    expect(at("house", ...c, { covering: "floor-earth" })).toBe("dirt");
  });
});
