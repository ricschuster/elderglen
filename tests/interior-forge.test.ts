import { describe, expect, it } from "vitest";
import forge from "../src/content/maps/forge.json";
import { maps } from "../src/content/maps";
import { layersAtTier, type TiledMapJson } from "../src/core/map";
import { composeShell } from "../src/core/interior-shell";
import {
  composeRooms,
  lampBuiltins,
  pieceKey,
  roomsOf,
  windowBuiltins,
} from "../src/core/interior-rooms";
import { narrowAisles, unreachableMarkers } from "./helpers/interior";
import floors from "../art/interiors/interior-floor-48x48.json";

const sheets = Object.values(
  import.meta.glob<{ cell: [number, number]; names: string[] }>(
    "../art/interiors/interior-dwarf-*.json",
    { eager: true, import: "default" },
  ),
);
const size = new Map(
  sheets.flatMap((s) => s.names.map((n) => [n, s.cell] as const)),
);
const json = forge as unknown as TiledMapJson;
const { plan, set } = roomsOf("forge")!;
const layers = layersAtTier(json, 0, new Set()).filter(
  (l) => l.type === "tilelayer",
);
const base = composeShell(json, layers);
const rooms = composeRooms(base.grid, plan, set, base.doors);
const { width: w, height: h } = json;
const m = maps.get("forge");
/** Pieces that lie flat, and pieces that hang on a wall: neither blocks a tile. */
const FLAT = ["forged-rug-0", "mat-worn-long", "nook-sill"];
const HUNG = ["dwarf-wall-lamp-0", "first-hammer"];
/** The floor cells a standing piece covers: its columns, on its foot row. */
const feet = plan.builtins
  .filter(([n]) => !FLAT.includes(n) && !HUNG.includes(n))
  .flatMap(([n, x, foot]) =>
    Array.from(
      { length: size.get(pieceKey(set.prefix, n))![0] / 16 },
      (_, i) => ({ n, x: x + i, y: foot }),
    ),
  );

describe("the forge's rooms (note 142 N3b)", () => {
  it("names only pieces the sheets hold", () => {
    const used = new Set<string>();
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        const a = rooms.pick(x, y);
        if (!a) continue;
        if (a.base) used.add(a.base);
        a.overlays.forEach((o) => used.add(o));
        if (a.face) used.add(`${a.face.strip}-${a.face.row}`);
        if (a.dim) used.add(`${a.face!.strip}-dn-${a.face!.row}`);
        if (a.cover) expect(floors.names).toContain(a.cover.key);
      }
    plan.builtins.forEach(([n]) => used.add(n));
    expect([...used].filter((n) => !size.has(pieceKey(set.prefix, n)))).toEqual(
      [],
    );
  });

  it("is dressed stone in the shop, bare rock in the workshop and the nook", () => {
    const strip = (x: number, y: number) => rooms.pick(x, y)?.face?.strip;
    for (const x of [1, 2, 3, 4, 7, 8, 9, 10])
      expect(strip(x, 8), `${x}`).toMatch(/^face-(plain|carved)/);
    for (let x = 1; x <= 8; x++)
      expect(strip(x, 1), `${x}`).toMatch(/^face-rock-/);
    expect(strip(12, 5)).toBe("face-join-l");
    for (let x = 13; x <= 18; x++)
      expect(strip(x, 5), `${x}`).toMatch(/^face-rock-/);
    // the boulders run on across the columns: the strips stay in order
    for (const [y, x0, x1] of [
      [1, 1, 8],
      [5, 13, 18],
    ] as const)
      for (let x = x0; x < x1; x++)
        expect((Number(strip(x, y)!.slice(-1)) + 1) % 6).toBe(
          Number(strip(x + 1, y)!.slice(-1)),
        );
    // pilasters only on the dressed walls, both inner ones flanking the nook's gate
    expect(rooms.pilasters.map((p) => p.px / 16)).toEqual([1, 5, 7, 11]);
  });

  it("gives each floor its own kind, and the wall over the side passage no face", () => {
    expect(rooms.pick(2, 13)!.base).toMatch(/^flag-/);
    expect(rooms.pick(14, 9)!.base).toMatch(/^rough-/);
    // the nook's passage is the shop's square flags, up to the doorstep (N3c)
    for (const y of [7, 8, 9])
      for (const x of [5, 6]) expect(rooms.pick(x, y)!.base).toMatch(/^flag-/);
    expect(plan.builtins).toContainEqual(["nook-sill", 5, 7]);
    expect(rooms.pick(5, 5)!.cover?.key).toBe("int-floor-rune");
    expect(rooms.pick(5, 19)!.base).toBe("doorway");
    for (const y of [9, 10, 11])
      expect(rooms.pick(11, y)?.face).toBeUndefined();
  });

  it("covers every fixture cell and stands only on blocked tiles", () => {
    for (const f of feet)
      expect(m.isBlocked(f.x, f.y), `${f.n} ${f.x},${f.y}`).toBe(true);
    const drawn = new Set(
      plan.builtins.flatMap(([n, x, foot]) => {
        const [pw, ph] = size.get(pieceKey(set.prefix, n))!;
        const out: string[] = [];
        for (let i = 0; i < pw / 16; i++)
          for (let j = 0; j < Math.ceil(ph / 16); j++)
            out.push(`${x + i},${foot - j}`);
        return out;
      }),
    );
    const fixtures = layers.find((l) => l.name === "fixtures")!.data!;
    const bare = fixtures
      .map((v, i) => (v ? `${i % w},${Math.floor(i / w)}` : ""))
      .filter((k) => k && !drawn.has(k));
    expect(bare).toEqual([]);
  });

  it("lights the furnace and the lamps, and has no window, as the outside shows none", () => {
    const lamps = lampBuiltins(plan, set, () => undefined).map((l) => l.name);
    expect(lamps.sort()).toEqual([
      "dwarf-wall-lamp-0",
      "dwarf-wall-lamp-0",
      "dwarf-wall-lamp-0",
      "dwarf-wall-lamp-0",
      "furnace",
    ]);
    expect(size.has("int-dwarf-furnace-lit")).toBe(true);
    // the main light of the workshop: centred on the fire, wide enough for the anvil
    const furnace = lampBuiltins(plan, set, () => 4).find(
      (l) => l.name === "furnace",
    )!;
    expect(furnace).toMatchObject({ radius: 7, light: { x: 14, y: 6.5 } });
    expect(windowBuiltins(plan)).toEqual([]);
  });

  it("hangs every wall piece on a wall, clear of the openings (N3c)", () => {
    for (const [n, x, foot] of plan.builtins)
      if (HUNG.includes(n))
        for (const c of [Math.floor(x), Math.ceil(x)])
          expect(rooms.pick(c, foot)?.face, `${n} ${c},${foot}`).toBeDefined();
    const shop = plan.builtins.filter(
      ([n, , foot]) => n === "dwarf-wall-lamp-0" && foot === 9,
    );
    expect(shop.map(([, x]) => x)).toEqual([7.5, 9.5]);
  });

  it("keeps the strip before the furnace and every marker free", () => {
    for (const x of [13, 14, 15]) expect(m.isBlocked(x, 8), `${x}`).toBe(false);
    expect(unreachableMarkers("forge")).toEqual([]);
    expect(narrowAisles("forge")).toEqual([]);
  });
});
