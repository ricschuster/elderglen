import { describe, expect, it } from "vitest";
import healer from "../src/content/maps/healer.json";
import rims from "./fixtures/elf-healer-rims.json";
import sheet16 from "../art/interiors/interior-elf-16x16.json";
import sheet32 from "../art/interiors/interior-elf-16x32.json";
import sheet48 from "../art/interiors/interior-elf-16x48.json";
import sheetB from "../art/interiors/interior-elf-32x48.json";
import sheet3232 from "../art/interiors/interior-elf-32x32.json";
import sheet4832 from "../art/interiors/interior-elf-48x32.json";
import sheet6416 from "../art/interiors/interior-elf-64x16.json";
import { maps } from "../src/content/maps";
import { layersAtTier, type TiledMapJson } from "../src/core/map";
import { composeShell, NO_RIM } from "../src/core/interior-shell";
import {
  bays,
  composeRooms,
  lampBuiltins,
  pyRound,
  roomsOf,
  vaultRuns,
} from "../src/core/interior-rooms";
import { narrowAisles, unreachableMarkers } from "./helpers/interior";

const json = healer as unknown as TiledMapJson;
const { plan, set } = roomsOf("healer")!;
const layers = layersAtTier(json, 0, new Set()).filter(
  (l) => l.type === "tilelayer",
);
const base = composeShell(json, layers);
const rooms = composeRooms(base.grid, plan, set, base.doors);
const { width: w, height: h } = json;
/** Rim swatch column to the fixture's code (`art-source/interiors/elf/rims_fixture.py`). */
const CODE = "abcdovefgh";
const decode = (rle: string) =>
  [...rle.matchAll(/(\D)(\d+)/g)].map(([, c, n]) => c!.repeat(+n!)).join("");
const names = new Set(
  [sheet16, sheet32, sheet48, sheetB, sheet3232, sheet4832, sheet6416].flatMap(
    (s) => s.names,
  ),
);

describe("elf rooms picker (note 136 V4e)", () => {
  it("draws every wall top, rim, arch and rib of the healer as the key frame does, cell by cell", () => {
    const cells = rims.cells as Record<string, string>;
    expect(rims.width).toBe(w);
    const bad: string[] = [];
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        if (base.grid.cells[y * w + x] === ".") continue;
        const want = cells[`${x},${y}`]
          ? decode(cells[`${x},${y}`]!)
          : ".".repeat(256);
        const cls = rooms.classes(x, y);
        const rib = rooms.pick(x, y)?.rib;
        const got = Array.from(cls, (v, i) => {
          const r = rib?.[i] ?? NO_RIM;
          const c = r !== NO_RIM ? r : v;
          return c === NO_RIM ? "." : CODE[c];
        }).join("");
        if (got !== want) bad.push(`${x},${y}`);
      }
    expect(bad).toEqual([]);
    // the rule is really there: ribs with their vines, arch tops on the faces
    expect(Object.values(cells).some((c) => c.includes("e"))).toBe(true);
  });

  it("ports the seed's rounding and bays", () => {
    expect([pyRound(2.5), pyRound(3.5), pyRound(-0.5), pyRound(1.2)]).toEqual([
      2, 4, 0, 1,
    ]);
    expect(bays(5, 0, 3)).toEqual([0, 2, 5]);
    const b = bays(9, 211, 3);
    expect(b[0]).toBe(0);
    expect(b[b.length - 1]).toBe(9);
    // the shelf runs keep the trim rows as boards; a drop moves the cap zone down
    expect(vaultRuns(0, 0, 13, true)).toEqual([
      [0, 0, 8],
      [8, 14, 2],
      [10, 16, 3],
      [13, 13, 3],
    ]);
    expect(vaultRuns(0, 3, 13)[0]).toEqual([3, 0, 13]);
  });

  it("names only pieces the sheets hold, one look, the key frame's boards", () => {
    const used = new Set<string>();
    let arched = 0;
    let flat = 0;
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        const a = rooms.pick(x, y);
        if (!a) continue;
        if (a.base) used.add(a.base);
        a.overlays.forEach((o) => used.add(o));
        if (a.face) {
          for (let r = 0; r < 3; r++) used.add(`${a.face.strip}-${r}`);
          if (a.face.drops) arched++;
          if (a.face.noTrim) flat++;
          expect(a.face.cover).toBe(false);
        }
      }
    expect([...used].filter((n) => !names.has(`int-elf-${n}`))).toEqual([]);
    expect(arched).toBeGreaterThan(20);
    expect(flat).toBeGreaterThan(20);
    expect(rooms.pick(5, 27)!.base).toBe("doorway");
    expect(rooms.pick(4, 5)!.base).toMatch(/^board-[abcd]-\d$/);
    for (const [piece] of plan.builtins)
      expect(names.has(`int-elf-${piece}`), piece).toBe(true);
    for (const piece of Object.keys(set.lamps ?? {}))
      expect(names.has(`int-elf-${piece}-lit`), piece).toBe(true);
    expect(names.has("int-elf-window-night")).toBe(true);
  });

  it("lights the healer's built-in lamps and its hearth", () => {
    const lamps = lampBuiltins(plan, set, (id) =>
      id === "grown-hearth" ? 4 : undefined,
    );
    expect(lamps.map((l) => l.name).sort()).toEqual([
      "elf-wall-lamp-0",
      "elf-wall-lamp-0",
      "hearth-healer",
      "moonpetal-lamp-0",
      "moonpetal-lamp-0",
    ]);
    expect(lamps.find((l) => l.name === "hearth-healer")!.radius).toBe(4);
  });
});

describe("healer ward collision (note 136 V4e)", () => {
  const m = maps.get("healer");
  const reach = m.reachable(m.entry("door")!);

  it("blocks the upper ward's bed aisles (rows 15 to 17) and stands the beds where they are drawn", () => {
    for (let y = 15; y <= 17; y++)
      for (let x = 12; x <= 20; x++)
        expect(m.isBlocked(x, y), `${x},${y}`).toBe(true);
    for (const y of [18, 19])
      for (let x = 12; x <= 20; x++)
        expect(reach.has(`${x},${y}`), `${x},${y}`).toBe(true);
    for (const y of [23, 24])
      for (const x of [13, 14, 17, 18, 19, 20])
        expect(m.isBlocked(x, y), `${x},${y}`).toBe(true);
    // every bed and screen block stands on solid tiles
    const fx = json.layers.find((l) => l.name === "fixtures")!.data!;
    const col = json.layers.find((l) => l.name === "collision")!.data!;
    for (let i = 0; i < w * h; i++)
      if (fx[i] && i >= 15 * w) expect(col[i], `fixture at ${i}`).not.toBe(0);
  });

  it("leaves every door, the counter and Aurelle's rooms reachable", () => {
    expect(unreachableMarkers("healer")).toEqual([]);
    expect(narrowAisles("healer")).toEqual([]);
    for (const e of m.exits)
      expect(reach.has(`${e.x},${e.y}`) || reach.has(`${e.x},${e.y - 1}`)).toBe(
        true,
      );
    // the gated bedroom door, the counter's front, the ward aisle and the bedroom floor
    for (const t of ["11,10", "4,22", "5,22", "15,23", "16,24", "15,7", "4,5"])
      expect(reach.has(t), t).toBe(true);
  });
});
