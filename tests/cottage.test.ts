import { describe, expect, it } from "vitest";
import {
  COTTAGE_ART,
  COTTAGE_DETAILS,
  cottageDraws,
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
const at = placeCottage(door, TS, COTTAGE_ART, [59, 69]);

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
    expect(cells.size).toBe(9 * 5);
    expect(cells.has("62,11")).toBe(true);
    expect(cells.has("62,12")).toBe(false);
    expect(houseFootprint(tileAt, { x: 62, y: 12 }, [7, 8, 9]).size).toBe(0);
  });

  it("draws only on the Standard farm, at the first tier, with a sheet", () => {
    const base = { mapId: "farm", houseTier: 0, hasSheet: true };
    expect(cottageDraws(base)).toBe(true);
    expect(cottageDraws({ ...base, houseTier: undefined })).toBe(true);
    expect(cottageDraws({ ...base, houseTier: 1 })).toBe(false);
    expect(cottageDraws({ ...base, hasSheet: false })).toBe(false);
    expect(cottageDraws({ ...base, mapId: "farm-woodland" })).toBe(false);
  });

  it("keeps the placeholder house's whole block in the map", () => {
    for (let y = 7; y <= 11; y++)
      for (let x = 58; x <= 66; x++)
        expect(map.isBlocked(x, y), `${x},${y}`).toBe(
          x !== door.x || y !== door.y,
        );
  });

  it("opens the upper roof's rows and the column beside the cottage", () => {
    const open = cottageOpenTiles(farm as TiledMapJson, COTTAGE_ART, [59, 69]);
    const keys = new Set(open.map((t) => tileKey(t.x, t.y)));
    for (let x = 58; x <= 66; x++) {
      expect(keys.has(tileKey(x, 7))).toBe(true);
      expect(keys.has(tileKey(x, 8))).toBe(true);
    }
    for (let y = 9; y <= 11; y++) expect(keys.has(tileKey(66, y))).toBe(true);
    expect(keys.size).toBe(9 * 2 + 3);
    const cottage = map.withOpen(open);
    // Every tile the walls stand on (picture rows 41 to 65, columns 5 to 112) stays blocked.
    const x0 = Math.floor((at.left + 5) / TS);
    const x1 = Math.floor((at.left + 112) / TS);
    const y0 = Math.floor((at.top + 41) / TS);
    const y1 = Math.floor((at.top + COTTAGE_ART.baseRow) / TS);
    for (let y = y0; y <= y1; y++)
      for (let x = x0; x <= x1; x++)
        if (x !== door.x || y !== door.y)
          expect(cottage.isBlocked(x, y), `${x},${y}`).toBe(true);
    expect(cottage.isBlocked(door.x, door.y)).toBe(false);
    const out = cottage.entry("from_house")!;
    expect(cottage.isBlocked(out.x, out.y)).toBe(false);
    // The upper roof can be walked behind, from the yard.
    const reach = cottage.reachable(out);
    expect(reach.has(tileKey(door.x, door.y))).toBe(true);
    expect(reach.has(tileKey(door.x, door.y - 3))).toBe(true);
    expect(reach.has(tileKey(x1 + 1, door.y))).toBe(true);
    // The map itself is unchanged.
    expect(map.isBlocked(door.x, door.y - 3)).toBe(true);
  });

  it("stands the water butt and the woodpile only on tiles the cottage blocks (step 12.15)", () => {
    const open = cottageOpenTiles(farm as TiledMapJson, COTTAGE_ART, [59, 69]);
    const cottage = map.withOpen(open);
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
    // Clear of the doorstep (picture columns 60 to 82) and the mailbox tile.
    expect(COTTAGE_DETAILS.butt.x + COTTAGE_DETAILS.butt.w).toBeLessThan(60);
    expect(COTTAGE_DETAILS.woodpile.x).toBeGreaterThan(82);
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
