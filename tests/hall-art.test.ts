import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import {
  HALL_REGIONS,
  HALL_ROOM_IDS,
  hallFronts,
  hallLamps,
  HALL_PLAQUE,
  HALL_NOT_READY_WASH,
  hallMarkKey,
  hallWash,
  hallRegionKey,
  hallRegionStates,
  hallSeams,
  regionRect,
  SHARED_REGION,
} from "../src/core/hall-art";
import { mapFiles } from "../src/content/maps";

// The hall's baked region pictures (note 136 V6s1): `art-source/interiors/export.py hall`.
const ART = new URL("../art/interiors/", import.meta.url);
const sheet = (name: string) => {
  const png = readFileSync(new URL(`${name}.png`, ART));
  const file = JSON.parse(
    readFileSync(new URL(`${name}.json`, ART), "utf8"),
  ) as { cell: [number, number]; names: string[] };
  return { width: png.readUInt32BE(16), height: png.readUInt32BE(20), file };
};

describe("hall baked pictures", () => {
  it("has seven regions: six rooms and shared", () => {
    expect(HALL_REGIONS).toHaveLength(7);
    expect(HALL_REGIONS).toContain(SHARED_REGION);
    expect([...HALL_ROOM_IDS].sort()).toEqual(
      [
        "foragers-shelf",
        "guests-board",
        "hearth",
        "larder",
        "last-seat",
        "water-room",
      ].sort(),
    );
  });

  it("gives every region a restored and a ruined picture the size of its rect", () => {
    const map = mapFiles["hall"]!;
    for (const r of HALL_REGIONS) {
      const [x0, y0, x1, y1] = regionRect(r);
      const { width, height, file } = sheet(`interior-hall-${r}`);
      expect(file.cell).toEqual([x1! - x0!, y1! - y0!]);
      expect(file.names).toEqual([
        hallRegionKey(r, "restored"),
        hallRegionKey(r, "ruined"),
      ]);
      expect([width, height]).toEqual([2 * (x1! - x0!), y1! - y0!]);
      expect(x1).toBeLessThanOrEqual(map.width * 16);
      expect(y1).toBeLessThanOrEqual(map.height * 16);
    }
    expect(regionRect(SHARED_REGION)).toEqual([0, 0, 56 * 16, 37 * 16]);
  });

  it("restores a room once it is done, shared only when all are", () => {
    const none = hallRegionStates(new Set());
    expect(Object.values(none).every((s) => s === "ruined")).toBe(true);
    const two = hallRegionStates(new Set(["foragers-shelf", "larder"]));
    expect(two).toMatchObject({
      foragers: "restored",
      larder: "restored",
      hearth: "ruined",
      "last-seat": "ruined",
      water: "ruined",
      guests: "ruined",
      shared: "ruined",
    });
    const five = hallRegionStates(new Set(HALL_ROOM_IDS.slice(0, 5)));
    expect(five.shared).toBe("ruined");
    const all = hallRegionStates(new Set(HALL_ROOM_IDS));
    expect(Object.values(all).every((s) => s === "restored")).toBe(true);
  });

  it("draws seams only for restored rooms beside a ruined shared, lamps only where restored", () => {
    const two = hallRegionStates(new Set(["foragers-shelf", "larder"]));
    expect(
      hallSeams(two)
        .map((s) => s.region)
        .sort(),
    ).toEqual(["foragers", "larder"]);
    expect(hallSeams(hallRegionStates(new Set(HALL_ROOM_IDS)))).toEqual([]);
    expect(hallLamps(hallRegionStates(new Set()))).toEqual([]);
    expect(hallLamps(two).length).toBe(2);
    expect(hallLamps(hallRegionStates(new Set(HALL_ROOM_IDS))).length).toBe(10);
  });

  it("has every seam and front in the sheets, one front set per state", () => {
    const names = new Set([
      ...sheet("interior-hall-seams").file.names,
      ...sheet("interior-hall-fronts").file.names,
    ]);
    const none = hallRegionStates(new Set());
    const all = hallRegionStates(new Set(HALL_ROOM_IDS));
    const fronts = [...hallFronts(none), ...hallFronts(all)];
    expect(hallFronts(none).length).toBeGreaterThan(0);
    expect(hallFronts(all).length).toBeGreaterThan(0);
    for (const f of [...fronts, ...hallSeams(none), ...hallSeams(all)])
      expect(names.has(f.key)).toBe(true);
    for (const s of hallSeams(
      hallRegionStates(new Set(HALL_ROOM_IDS.slice(0, 4))),
    ))
      expect(names.has(s.key)).toBe(true);
  });
});

describe("hall plaque marks and wash (V6s3)", () => {
  it("has six 9 by 9 mark spots inside the plaque, in the sheet", () => {
    const [x0, y0, x1, y1] = HALL_PLAQUE.rect as [
      number,
      number,
      number,
      number,
    ];
    expect(HALL_PLAQUE.spots).toHaveLength(6);
    expect(HALL_PLAQUE.lit).toHaveLength(6);
    for (const [x, y] of HALL_PLAQUE.spots as [number, number][]) {
      expect(x).toBeGreaterThanOrEqual(x0);
      expect(y).toBeGreaterThanOrEqual(y0);
      expect(x + 9).toBeLessThanOrEqual(x1);
      expect(y + 9).toBeLessThanOrEqual(y1);
    }
    const names = new Set(sheet("interior-hall-marks").file.names);
    for (let i = 0; i < 6; i++) {
      expect(names.has(hallMarkKey(i, true))).toBe(true);
      expect(names.has(hallMarkKey(i, false))).toBe(true);
    }
  });

  it("washes only a room that is not ready", () => {
    expect(hallWash("done")).toBeUndefined();
    expect(hallWash("ready")).toBeUndefined();
    expect(hallWash("locked")).toEqual(HALL_NOT_READY_WASH);
    expect(hallWash("empty")).toEqual([0x606870, 0.35]);
  });
});
