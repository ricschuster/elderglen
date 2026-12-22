import { describe, expect, it } from "vitest";
import {
  BEDROOM_BED_TILE,
  bedroomBedFlag,
  giveBedroomBeds,
} from "../src/core/bedroombed";
import { maps } from "../src/content/maps";
import { finishBuild } from "../src/core/debug";
import { bedsIn, defaultBed, wakeStand } from "../src/core/homes";
import { HOUSE_MAP } from "../src/core/house";
import { deserialize, newGame, serialize } from "../src/core/save";

const at = (beds: { x: number; y: number }[]) => beds.map((b) => [b.x, b.y]);
const bedroomBed = (g: ReturnType<typeof newGame>) =>
  bedsIn(g, HOUSE_MAP).filter((b) => b.x >= 44);

describe("the first upgrade's bed (note 134)", () => {
  it("stands where the map drew the double bed, and the start bed stays", () => {
    const g = newGame();
    const before = at(bedsIn(g, HOUSE_MAP));
    giveBedroomBeds(g);
    expect(at(bedsIn(g, HOUSE_MAP))).toEqual(before);
    g.houseBuild = { tier: 1, daysLeft: 1 };
    finishBuild(g);
    expect(at(bedsIn(g, HOUSE_MAP))).toEqual([
      ...before,
      [BEDROOM_BED_TILE.x, BEDROOM_BED_TILE.y],
    ]);
    // Waking there stands on the old wake tile.
    expect(wakeStand(g, HOUSE_MAP, BEDROOM_BED_TILE)).toMatchObject(
      defaultBed(1),
    );
  });

  it("leaves no drawn bed in the map", () => {
    const map = maps.getWith(HOUSE_MAP, new Set(), 1);
    for (const x of [46, 47, 48]) expect(map.isBlocked(x, 29)).toBe(false);
  });

  it("comes once: a bed taken up stays taken up", () => {
    const g = newGame();
    g.houseTier = 2;
    giveBedroomBeds(g);
    const bed = bedroomBed(g)[0]!;
    g.furniture.removeRecord(
      [...g.furniture.each(HOUSE_MAP)].find(
        (f) => f.x === bed.x && f.y === bed.y,
      )!,
    );
    giveBedroomBeds(g);
    expect(bedroomBed(g)).toHaveLength(0);
    expect(g.flags).toContain(bedroomBedFlag("p1"));
  });

  it("takes the nearest free place when a piece is in the way", () => {
    const g = newGame();
    g.houseTier = 1;
    g.furniture.add(HOUSE_MAP, 46, 28, "farmhouse-table", 0);
    giveBedroomBeds(g);
    expect(bedroomBed(g)).toHaveLength(1);
    expect(g.furniture.pieceAt(HOUSE_MAP, 46, 28)?.id).toBe("farmhouse-table");
  });

  it("goes to the pack when the bedroom is full", () => {
    const g = newGame();
    g.houseTier = 1;
    for (let y = 28; y <= 36; y++)
      for (let x = 44; x <= 51; x++)
        g.furniture.add(HOUSE_MAP, x, y, "rush-chair", 0);
    giveBedroomBeds(g);
    expect(bedroomBed(g)).toHaveLength(0);
    expect(g.inventory.count("oak-bed")).toBe(1);
  });

  it("adds none where the player already stands a bed in the bedroom", () => {
    const g = newGame();
    g.houseTier = 1;
    g.furniture.add(HOUSE_MAP, 49, 32, "oak-bed", 0);
    giveBedroomBeds(g);
    expect(bedroomBed(g)).toHaveLength(1);
  });
});

describe("an old save past the first upgrade", () => {
  it("gets the bed once on load, and keeps what stands there", () => {
    const g = newGame();
    g.houseTier = 1;
    g.furniture.add(HOUSE_MAP, 46, 28, "farmhouse-table", 0);
    const loaded = deserialize(serialize(g))!;
    expect(bedroomBed(loaded)).toHaveLength(1);
    expect(loaded.furniture.pieceAt(HOUSE_MAP, 46, 28)?.id).toBe(
      "farmhouse-table",
    );
    expect(bedroomBed(deserialize(serialize(loaded))!)).toHaveLength(1);
  });
});
