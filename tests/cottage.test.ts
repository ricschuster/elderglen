import { describe, expect, it } from "vitest";
import {
  COTTAGE_ART,
  COTTAGE_DETAILS,
  COTTAGE_TIER_SPOTS,
  cottageBaseKey,
  cottageDraws,
  cottageOverlays,
  cottageSmokeSpots,
  cottageWindowSpots,
  cottageOpenTiles,
  houseFootprint,
  placeCottage,
} from "../src/core/cottage";
import { maps } from "../src/content/maps";
import farm from "../src/content/maps/farm.json";
import { tileKey } from "../src/core/tilekey";
import type { TiledMapJson } from "../src/core/map";

const TS = 16;
const objects = farm.layers.find((l) => l.name === "objects")!.data!;
const tileAt = (x: number, y: number) =>
  x < 0 || y < 0 || x >= farm.width || y >= farm.height
    ? 0
    : objects[y * farm.width + x]!;
const map = maps.get("farm");
const exit = map.exits.find((e) => e.id === "house")!;
const door = { x: exit.x, y: exit.y };
const at = placeCottage(door, TS, COTTAGE_ART, [80, 144]);

describe("the cottage farmhouse (note 119 step 7)", () => {
  it("stands its door on the house door tile", () => {
    expect(door).toEqual({ x: 62, y: 11 });
    // The door's centre column lands on the tile's centre.
    expect(at.left + COTTAGE_ART.doorX).toBe(door.x * TS + TS / 2);
    // The doorstep's bottom row is the door tile's bottom row.
    expect(at.y).toBe((door.y + 1) * TS);
    expect(at.top).toBe(at.y - COTTAGE_ART.height);
    expect(at.x).toBe(at.left + COTTAGE_ART.width / 2);
  });

  it("sorts a figure on the door tile in front and one behind the roof behind", () => {
    const feet = (y: number) => (y + 1) * TS - 2;
    expect(feet(door.y)).toBeGreaterThan(at.depthY);
    expect(feet(door.y - 3)).toBeLessThan(at.depthY);
    expect(at.depthY - at.top).toBe(at.fadeRow);
  });

  it("covers the placeholder house: walls, roof and door, not the yard", () => {
    const cells = houseFootprint(tileAt, door, [7, 8, 9]);
    expect(cells.size).toBe(11 * 7);
    expect(cells.has("62,11")).toBe(true);
    expect(cells.has("62,12")).toBe(false);
    expect(houseFootprint(tileAt, { x: 62, y: 12 }, [7, 8, 9]).size).toBe(0);
  });

  it("draws only on the Standard farm, at every house tier, with a sheet", () => {
    const base = { mapId: "farm", houseTier: 0, hasSheet: true };
    expect(cottageDraws(base)).toBe(true);
    expect(cottageDraws({ ...base, houseTier: undefined })).toBe(true);
    for (const t of [1, 2, 3])
      expect(cottageDraws({ ...base, houseTier: t })).toBe(true);
    expect(cottageDraws({ ...base, hasSheet: false })).toBe(false);
    expect(cottageDraws({ ...base, mapId: "farm-woodland" })).toBe(true);
    expect(cottageDraws({ ...base, mapId: "forest" })).toBe(false);
  });

  it("blocks the house below the two free rows behind its roof (note 146 G12)", () => {
    for (let y = 5; y <= 11; y++)
      for (let x = 57; x <= 67; x++)
        expect(map.isBlocked(x, y), `${x},${y}`).toBe(
          y >= 7 && (x !== door.x || y !== door.y),
        );
  });

  it("opens nothing: the solid rect touches every house tile as placed", () => {
    const open = cottageOpenTiles(farm as TiledMapJson, COTTAGE_ART, [80, 144]);
    expect(open).toEqual([]);
  });

  it("blocks the tiles the solid rect touches but the strip behind, the door tile walkable from the path", () => {
    const x0 = Math.floor((at.left + COTTAGE_ART.solid.x) / TS);
    const x1 = Math.floor(
      (at.left + COTTAGE_ART.solid.x + COTTAGE_ART.solid.w - 1) / TS,
    );
    const y0 = Math.floor((at.top + COTTAGE_ART.solid.y) / TS);
    const y1 = Math.floor(
      (at.top + COTTAGE_ART.solid.y + COTTAGE_ART.solid.h - 1) / TS,
    );
    const cells = houseFootprint(tileAt, door, [7, 8, 9]);
    const touched = new Set<string>();
    for (let y = y0; y <= y1; y++)
      for (let x = x0; x <= x1; x++) touched.add(`${x},${y}`);
    expect(cells).toEqual(touched);
    for (let y = 0; y < farm.height; y++)
      for (let x = 0; x < farm.width; x++) {
        const inside = touched.has(`${x},${y}`);
        if (x === door.x && y === door.y) continue;
        if (inside)
          expect(map.isBlocked(x, y), `${x},${y}`).toBe(!map.isBehind(x, y));
        else
          expect(houseFootprint(tileAt, door, [7, 8, 9]).has(`${x},${y}`)).toBe(
            false,
          );
      }
    expect(map.isBlocked(door.x, door.y)).toBe(false);
    const out = map.entry("from_house")!;
    expect(map.isBlocked(out.x, out.y)).toBe(false);
    const reach = map.reachable(out);
    expect(reach.has(tileKey(door.x, door.y))).toBe(true);
    expect(reach.has(tileKey(x1 + 1, door.y))).toBe(true);
    expect(reach.has(tileKey(x0 - 1, door.y))).toBe(true);
  });

  it("keeps the footprint and its ring clear of everything else", () => {
    const x0 = Math.floor((at.left + COTTAGE_ART.solid.x) / TS) - 1;
    const x1 =
      Math.floor(
        (at.left + COTTAGE_ART.solid.x + COTTAGE_ART.solid.w - 1) / TS,
      ) + 1;
    const y0 = Math.floor((at.top + COTTAGE_ART.solid.y) / TS) - 1;
    const y1 =
      Math.floor(
        (at.top + COTTAGE_ART.solid.y + COTTAGE_ART.solid.h - 1) / TS,
      ) + 1;
    const markers = farm.layers.find((l) => l.name === "markers")!.objects!;
    for (const o of markers) {
      const x = Math.floor(o.x / TS);
      const y = Math.floor(o.y / TS);
      if (x < x0 || x > x1 || y < y0 || y > y1) continue;
      // The walkable strip behind the roof is a region of the house itself (note 146 G12).
      if (o.name === "behind-house") continue;
      // Only the house door and the entry just below it stand here, and the bin and the
      // mailbox on the front row, off the path (owner, 2026-12-12).
      const allowed =
        y === y1
          ? ["house", "from_house", "bin", "mailbox"]
          : ["house", "from_house"];
      expect(allowed, `${o.name} at ${x},${y}`).toContain(o.name);
    }
  });

  it("stands the water butt and the woodpile only on tiles the cottage blocks (step 12.15)", () => {
    const cottage = map;
    for (const d of [COTTAGE_DETAILS.butt, COTTAGE_DETAILS.woodpile]) {
      const x0 = Math.floor((at.left + d.x) / TS);
      const x1 = Math.floor((at.left + d.x + d.w - 1) / TS);
      const y0 = Math.floor((at.top + d.feetY - d.h) / TS);
      const y1 = Math.floor((at.top + d.feetY - 1) / TS);
      for (let y = y0; y <= y1; y++)
        for (let x = x0; x <= x1; x++) {
          expect(cottage.isBlocked(x, y), `${x},${y}`).toBe(true);
          expect(x === door.x && y === door.y).toBe(false);
        }
    }
    // Clear of the doorstep (picture columns 69 to 91) and the mailbox tile.
    expect(COTTAGE_DETAILS.butt.x + COTTAGE_DETAILS.butt.w).toBeLessThan(69);
    expect(COTTAGE_DETAILS.woodpile.x).toBeGreaterThan(91);
    const mail = maps.get("farm").services.find((s) => s.kind === "mailbox")!;
    expect(cottage.isBlocked(mail.x, mail.y)).toBe(false);
    // Their feet sort in front of the cottage's walls, behind a figure below the step.
    for (const d of [COTTAGE_DETAILS.butt, COTTAGE_DETAILS.woodpile])
      expect(at.top + d.feetY).toBeGreaterThan(at.depthY);
    expect(at.top + COTTAGE_DETAILS.butt.feetY).toBeLessThanOrEqual(
      (door.y + 1) * TS,
    );
  });
});

describe("the cottage by house tier (note 125 step 6 A4)", () => {
  it("draws the low base at tiers 0 and 1 and the tall base at 2 and 3", () => {
    expect([0, 1, 2, 3].map((t) => cottageBaseKey("spring", t))).toEqual([
      "building-cottage-low-spring",
      "building-cottage-low-spring",
      "building-cottage-spring",
      "building-cottage-spring",
    ]);
    expect(cottageBaseKey("winter", undefined)).toBe(
      "building-cottage-low-winter",
    );
  });

  it("adds overlays tier by tier", () => {
    const names = (t: number) => cottageOverlays(t).map((o) => o.name);
    expect(names(0)).toEqual([]);
    expect(cottageOverlays(1)).toEqual([
      { name: "chimney2", x: 34, y: 46 },
      { name: "windowbox", x: 111, y: 126 },
    ]);
    expect(cottageOverlays(2)).toEqual([
      { name: "chimney2", x: 34, y: 4 },
      { name: "windowbox", x: 111, y: 126 },
    ]);
    expect(names(3)).toEqual(["chimney2", "windowbox", "hatch", "plinth"]);
    expect(cottageOverlays(3)[3]).toEqual({ name: "plinth", x: 4, y: 134 });
    expect(COTTAGE_TIER_SPOTS.cellarHatch.tier).toBe(3);
  });

  it("starts smoke at one chimney at tier 0 and two from tier 1, low or tall", () => {
    expect(cottageSmokeSpots(0)).toEqual([{ x: 106, y: 43 }]);
    expect(cottageSmokeSpots(1)).toEqual([
      { x: 106, y: 43 },
      { x: 38, y: 45 },
    ]);
    expect(cottageSmokeSpots(2)).toEqual([
      { x: 106, y: 1 },
      { x: 38, y: 3 },
    ]);
    expect(cottageSmokeSpots(3)).toEqual(cottageSmokeSpots(2));
  });

  it("lights the two ground windows always and the dormers from tier 2", () => {
    expect(cottageWindowSpots(0)).toEqual(COTTAGE_DETAILS.windows);
    expect(cottageWindowSpots(1)).toHaveLength(2);
    expect(cottageWindowSpots(2)).toEqual([
      { x: 33, y: 114 },
      { x: 113, y: 114 },
      { x: 33, y: 83 },
      { x: 113, y: 83 },
    ]);
    expect(cottageWindowSpots(3)).toHaveLength(4);
  });

  it("keeps one footprint: the blocked tiles are the same at every tier", () => {
    // The map's collision and the open tiles read only the solid rect, never the tier.
    const open = cottageOpenTiles(farm as TiledMapJson, COTTAGE_ART, [80, 144]);
    expect(open).toEqual([]);
    for (const t of [0, 1, 2, 3])
      expect(
        cottageDraws({ mapId: "farm", houseTier: t, hasSheet: true }),
      ).toBe(true);
    expect(map.isBlocked(58, 8)).toBe(true);
  });
});
