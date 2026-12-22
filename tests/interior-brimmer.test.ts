import { describe, expect, it } from "vitest";
import store from "../src/content/maps/general-store.json";
import smithy from "../src/content/maps/smithy.json";
import hatter from "../src/content/maps/hatter.json";
import inn from "../src/content/maps/inn.json";
import sawmill from "../src/content/maps/sawmill.json";
import burrowGardener from "../src/content/maps/burrow-gardener.json";
import burrowRetired from "../src/content/maps/burrow-retired.json";
import burrowYoung from "../src/content/maps/burrow-young.json";
import fisherHut from "../src/content/maps/fisher-hut.json";
import fisherLoft from "../src/content/maps/fisher-loft.json";
import forestFarmstead from "../src/content/maps/forest-farmstead.json";
import rims from "./fixtures/brimmer-store-rims.json";
import sheet16 from "../art/interiors/interior-brimmer-16x16.json";
import sheet32 from "../art/interiors/interior-brimmer-16x32.json";
import sheet48 from "../art/interiors/interior-brimmer-16x48.json";
import sheetW from "../art/interiors/interior-brimmer-32x48.json";
import sheet3232 from "../art/interiors/interior-brimmer-32x32.json";
import sheet4848 from "../art/interiors/interior-brimmer-48x48.json";
import sheet6448 from "../art/interiors/interior-brimmer-64x48.json";
import sheet4832 from "../art/interiors/interior-brimmer-48x32.json";
import sheet3264 from "../art/interiors/interior-brimmer-32x64.json";
import sheet3216 from "../art/interiors/interior-brimmer-32x16.json";
import sheet6416 from "../art/interiors/interior-brimmer-64x16.json";
import sheet6432 from "../art/interiors/interior-brimmer-64x32.json";
import sheet8016 from "../art/interiors/interior-brimmer-80x16.json";
import sheet8032 from "../art/interiors/interior-brimmer-80x32.json";
import sheet8048 from "../art/interiors/interior-brimmer-80x48.json";
import farm16 from "../art/interiors/interior-farm-16x16.json";
import farm1632 from "../art/interiors/interior-farm-16x32.json";
import farm3232 from "../art/interiors/interior-farm-32x32.json";
import farm3248 from "../art/interiors/interior-farm-32x48.json";
import farm4832 from "../art/interiors/interior-farm-48x32.json";
import { cobblePiece, FARM_PREFIX } from "../src/core/farm-interior";
import { layersAtTier, type TiledMapJson } from "../src/core/map";
import { composeShell, NO_RIM } from "../src/core/interior-shell";
import {
  composeRooms,
  dropAt,
  edt,
  pieceKey,
  roomsOf,
  ROOMS_VOID,
  vaultRuns,
} from "../src/core/interior-rooms";

const json = store as unknown as TiledMapJson;
const { plan, set } = roomsOf("general-store")!;
const layers = layersAtTier(json, 0, new Set()).filter(
  (l) => l.type === "tilelayer",
);
const base = composeShell(json, layers);
const rooms = composeRooms(base.grid, plan, set, base.doors);
const { width: w, height: h } = json;
const CODE = "abcdovABCDo";
const decode = (rle: string) =>
  [...rle.matchAll(/(\D)(\d+)/g)].map(([, c, n]) => c!.repeat(+n!)).join("");
const sheets = [
  sheet16,
  sheet32,
  sheet48,
  sheetW,
  sheet3232,
  sheet4848,
  sheet6448,
  sheet4832,
  sheet3264,
  sheet3216,
  sheet6416,
  sheet6432,
  sheet8016,
  sheet8032,
  sheet8048,
];
const names = new Set(sheets.flatMap((s) => s.names));
/** The farm set's sheets, whose pieces the farmstead's pen borrows by full key (note 142 N1f). */
const farmSheets = [farm16, farm1632, farm3232, farm3248, farm4832];
const allNames = new Set([...names, ...farmSheets.flatMap((s) => s.names)]);

describe("Brimmer rooms picker (note 136 V2)", () => {
  it("draws every wall top and rim of the store shop as the key frame does, cell by cell", () => {
    // The key frame is the approved store (V1) in its old coordinates; the shop part moved by
    // (-2, +7) when the family part was re-planned (note 136 P2d). Cells outside the old shop
    // block are not compared: five wall cells beside the new rooms (the bay's top corner and the
    // west wall end), whose neighbours changed.
    const edge = new Set(["19,23", "20,23", "21,23", "0,24", "17,24"]);
    const cells = rims.cells as Record<string, string>;
    const bad: string[] = [];
    for (let oy = 16; oy < 34; oy++)
      for (let ox = 2; ox < 24; ox++) {
        const x = ox - 2;
        const y = oy + 7;
        if (base.grid.cells[y * w + x] === ".") continue;
        if (edge.has(`${x},${y}`)) continue;
        const want = cells[`${ox},${oy}`]
          ? decode(cells[`${ox},${oy}`]!)
          : ".".repeat(256);
        const got = Array.from(rooms.classes(x, y), (v) =>
          v === NO_RIM ? "." : CODE[v],
        ).join("");
        if (got !== want) bad.push(`${x},${y}`);
      }
    expect(bad).toEqual([]);
  });

  it("puts every floor cell in a room or a passage", () => {
    const loose: string[] = [];
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        if (base.grid.cells[y * w + x] !== "F") continue;
        const inside = (r: number[]) =>
          r[0]! <= x && x <= r[2]! && r[1]! <= y && y <= r[3]!;
        if (
          !plan.rooms.some((r) => inside(r.rect)) &&
          !plan.passages.some((p) => inside(p.rect))
        )
          loose.push(`${x},${y}`);
      }
    expect(loose).toEqual([]);
  });

  it("names the rounded corners and vault ends, and every piece it names is in the sheets", () => {
    const used = new Set<string>();
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        const a = rooms.pick(x, y);
        if (!a) continue;
        if (a.base) used.add(a.base);
        a.overlays.forEach((o) => used.add(o));
        if (a.face && !a.face.cover)
          for (let r = 0; r < 3; r++) used.add(`${a.face.strip}-${r}`);
      }
    expect([...used].filter((n) => !names.has(`int-brimmer-${n}`))).toEqual([]);
    expect(used).toContain("bvault-left");
    expect([...used].some((n) => n.startsWith("bcorner-"))).toBe(true);
    expect(used).toContain("tcap-top");
    for (const [piece] of plan.builtins)
      expect(names.has(`int-brimmer-${piece}`)).toBe(true);
  });

  it("papers and floors the private rooms in their coverings", () => {
    expect(rooms.pick(30, 6)!.cover?.key).toBe("int-floor-rush");
    expect(rooms.pick(3, 19)!.cover?.key).toBe("int-floor-checker");
    // the parents' top wall: face rows above floor row 3
    expect(rooms.pick(30, 2)!.face?.strip).toBe("int-wallpaper-sprig");
    expect(rooms.pick(3, 29)!.base).toMatch(/^plank-[abcd]-\d$/);
    expect(rooms.pick(12, 19)!.base).toMatch(/^quarry-[abcd]-\d$/);
  });

  it("mixes the plank blocks with flips and the quarry per cell", () => {
    const flips = new Set<boolean>();
    const blocks = new Set<string>();
    for (let y = 26; y <= 36; y++)
      for (let x = 1; x <= 16; x++) {
        const a = rooms.pick(x, y)!;
        if (!a.base.startsWith("plank")) continue;
        flips.add(!!a.flipX);
        blocks.add(a.base.slice(0, 7));
      }
    expect(flips.size).toBe(2);
    expect(blocks.size).toBe(4);
    // a plank block is one block over its 3 by 3 group
    const g = [0, 1, 2].map((d) => rooms.pick(3 + d, 28)!);
    expect(new Set(g.map((a) => a.base.slice(0, 7))).size).toBe(1);
  });

  it("places shelves and bins so no two neighbours match", () => {
    const row = (p: string) => plan.builtins.filter(([n]) => n.startsWith(p));
    for (const p of ["shelf-", "bin-"]) {
      const list = row(p);
      for (const a of list)
        for (const b of list)
          if (a !== b && Math.abs(a[1] - b[1]) + Math.abs(a[2] - b[2]) === 1)
            expect(a[0]).not.toBe(b[0]);
    }
  });

  it("drops the vault 14 px at a room's end and none past the haunch", () => {
    expect(dropAt(0.5)).toBe(14);
    expect(dropAt(40)).toBe(0);
    // the top row at the end drop: empty rows above the shifted cap, then the strip
    expect(vaultRuns(0, 14)).toEqual([[14, 0, 2]]);
    expect(vaultRuns(1, 14)).toEqual([
      [0, 2, 13],
      [13, 29, 3],
    ]);
    expect(vaultRuns(1, 0)).toEqual([[0, 16, 16]]);
  });

  it("measures distances as the brute force does", () => {
    const W = 23;
    const H = 17;
    const m = new Uint8Array(W * H);
    for (let i = 0; i < m.length; i++) m[i] = (i * 7919) % 13 === 0 ? 1 : 0;
    const d = edt(m, W, H);
    for (let y = 0; y < H; y++)
      for (let x = 0; x < W; x++) {
        let best = 1e20;
        for (let j = 0; j < m.length; j++)
          if (m[j])
            best = Math.min(
              best,
              (x - (j % W)) ** 2 + (y - Math.floor(j / W)) ** 2,
            );
        expect(d[y * W + x]).toBe(best);
      }
  });
});

const V3A: Record<string, unknown> = {
  smithy,
  hatter,
  inn,
  sawmill,
  "burrow-gardener": burrowGardener,
  "burrow-retired": burrowRetired,
  "burrow-young": burrowYoung,
  "fisher-hut": fisherHut,
  "fisher-loft": fisherLoft,
  "forest-farmstead": forestFarmstead,
};

describe.each(Object.keys(V3A))("Brimmer map %s (note 136 V3a)", (id) => {
  const mj = V3A[id] as unknown as TiledMapJson;
  const mlayers = layersAtTier(mj, 0, new Set()).filter(
    (l) => l.type === "tilelayer",
  );
  const shell = composeShell(mj, mlayers);
  const mp = roomsOf(id)!;

  it("composes with the Brimmer set without throwing and draws every cell", () => {
    const r = composeRooms(shell.grid, mp.plan, mp.set, shell.doors);
    for (let y = 0; y < mj.height; y++)
      for (let x = 0; x < mj.width; x++) r.pick(x, y);
    expect(mp.plan.set).toBe("brimmer");
  });

  it("draws the blank cells beside a room as margin, so no corner shows a black notch", () => {
    const r = composeRooms(shell.grid, mp.plan, mp.set, shell.doors);
    const blank = (x: number, y: number) =>
      x < 0 || y < 0 || x >= mj.width || y >= mj.height
        ? true
        : shell.grid.cells[y * mj.width + x] === ".";
    const holes: string[] = [];
    for (let y = 0; y < mj.height; y++)
      for (let x = 0; x < mj.width; x++) {
        if (!blank(x, y)) continue;
        let near = false;
        for (let dy = -1; dy <= 1; dy++)
          for (let dx = -1; dx <= 1; dx++)
            if (!blank(x + dx, y + dy)) near = true;
        if (near && !r.pick(x, y)) holes.push(`${x},${y}`);
      }
    expect(holes).toEqual([]);
  });

  it("runs the outline up beside every face, so no wall top corner has a hole", () => {
    const r = composeRooms(shell.grid, mp.plan, mp.set, shell.doors);
    const holes: string[] = [];
    for (let y = 0; y < mj.height; y++)
      for (let x = 0; x < mj.width; x++) {
        if (shell.grid.cells[y * mj.width + x] !== ".") continue;
        const face = (fx: number) =>
          fx >= 0 && fx < mj.width && !!r.pick(fx, y)?.face;
        if (!face(x - 1) && !face(x + 1)) continue;
        const a = r.pick(x, y);
        const flat = (v: number) => v === ROOMS_VOID || v === NO_RIM;
        if (!a || (a.base === "void" && (!a.rule || a.rule.every(flat))))
          holes.push(`${x},${y}`);
      }
    expect(holes).toEqual([]);
  });

  it("puts every floor cell in a room or a passage", () => {
    const loose: string[] = [];
    for (let y = 0; y < mj.height; y++)
      for (let x = 0; x < mj.width; x++) {
        if (shell.grid.cells[y * mj.width + x] !== "F") continue;
        const inside = (r: number[]) =>
          r[0]! <= x && x <= r[2]! && r[1]! <= y && y <= r[3]!;
        if (
          !mp.plan.rooms.some((r) => inside(r.rect)) &&
          !mp.plan.passages.some((p) => inside(p.rect))
        )
          loose.push(`${x},${y}`);
      }
    expect(loose).toEqual([]);
  });

  it("names only pieces in the sheets and places no two neighbouring shelves or bins alike", () => {
    for (const [piece] of mp.plan.builtins)
      expect(allNames.has(pieceKey(mp.set.prefix, piece))).toBe(true);
    for (const p of ["shelf-", "bin-"]) {
      const list = mp.plan.builtins.filter(([n]) => n.startsWith(p));
      for (const a of list)
        for (const b of list)
          if (a !== b && Math.abs(a[1] - b[1]) + Math.abs(a[2] - b[2]) === 1)
            expect(a[0]).not.toBe(b[0]);
    }
  });

  it("has every built-in the trade maps name in a sheet (note 136 V3b)", () => {
    for (const id of ["smithy", "hatter", "inn", "sawmill"]) {
      const { plan: p } = roomsOf(id)!;
      const missing = p.builtins
        .map(([n]) => n)
        .filter((n) => !names.has(`int-brimmer-${n}`));
      expect(missing).toEqual([]);
      expect(p.builtins.length).toBeGreaterThan(14);
    }
  });
});

/** Each sheet piece's cell size in px. */
const sizes = new Map(
  [...sheets, ...farmSheets].flatMap((s) =>
    s.names.map((n) => [n, s.cell] as const),
  ),
);

describe.each(["fisher-hut", "fisher-loft", "forest-farmstead"])(
  "outlying map %s (note 142)",
  (id) => {
    const mj = V3A[id] as unknown as TiledMapJson;
    const fixtures = (
      layersAtTier(mj, 0, new Set()).find((l) => l.name === "fixtures") as {
        data: number[];
      }
    ).data;
    const { plan: p, set: s } = roomsOf(id)!;

    it("covers every fixture cell with a piece", () => {
      const drawn = new Set<number>();
      for (const [n, x, foot] of p.builtins) {
        const [cw, ch] = sizes.get(pieceKey(s.prefix, n))!;
        for (let y = foot - ch! / 16 + 1; y <= foot; y++)
          for (let c = x; c < x + cw! / 16; c++) drawn.add(y * mj.width + c);
      }
      expect(
        fixtures.flatMap((v, i) => (v && !drawn.has(i) ? [i] : [])),
      ).toEqual([]);
    });
  },
);

describe("the fisher's ladder (note 142)", () => {
  it("draws the gate to the loft as floor, not as a doorway", () => {
    const mj = fisherHut as unknown as TiledMapJson;
    const shell = composeShell(
      mj,
      layersAtTier(mj, 0, new Set()).filter((l) => l.type === "tilelayer"),
    );
    const { plan: p, set: s } = roomsOf("fisher-hut")!;
    const r = composeRooms(shell.grid, p, s, shell.doors);
    for (const [x, y] of p.floorExits!) {
      expect(shell.doors.has(y * mj.width + x)).toBe(true);
      expect(r.pick(x, y)!.base).toMatch(/^plank-/);
    }
    expect(r.pick(5, 12)!.base).toBe("doorway");
  });
});

describe("the forest farmstead (note 142 N1f)", () => {
  const mj = forestFarmstead as unknown as TiledMapJson;
  const tiles = layersAtTier(mj, 0, new Set()).filter(
    (l) => l.type === "tilelayer",
  );
  const { plan: p, set: s } = roomsOf("forest-farmstead")!;
  const shell = composeShell(mj, tiles);
  const r = composeRooms(shell.grid, p, s, shell.doors);
  const at = (x: number, y: number) => r.pick(x, y)!;

  it("draws the pen with the farm set, its cobbles laid as in the barn", () => {
    for (let y = 11; y <= 19; y++)
      for (let x = 20; x <= 30; x++)
        expect(at(x, y).base).toBe(FARM_PREFIX + cobblePiece(x, y));
    for (let x = 20; x <= 30; x++)
      for (let k = 0; k < 3; k++) {
        const f = at(x, 8 + k).face!;
        expect(f.drops).toBeUndefined();
        const key = pieceKey(s.prefix, `${f.strip}-${f.row}`);
        expect(key.startsWith(FARM_PREFIX) && allNames.has(key)).toBe(true);
      }
  });

  it("keeps the shop a rounded burrow room", () => {
    expect(at(12, 14).base).toMatch(/^quarry-/);
    expect(at(14, 9).face!.strip).toMatch(/^bface-/);
    expect(at(18, 9).face!.drops).toBeDefined();
  });

  it("leaves no sliver of wall face above the passages through a side wall (note 142 N1g)", () => {
    const blind = p.passages.filter((q) => q.blind);
    expect(blind.length).toBe(4);
    for (const { rect } of blind)
      for (let k = 1; k <= 3; k++) {
        const c = at(rect[0], rect[1] - k);
        expect(c.face).toBeUndefined();
      }
    // the living room's own wall runs whole to its last column
    expect(at(16, 3).face!.strip).toMatch(/^bface-/);
  });

  it("keeps the floor before the hearth clear", () => {
    const solid = (
      tiles.find((l) => l.name === "collision") as { data: number[] }
    ).data;
    for (let x = 9; x <= 12; x++) {
      expect(solid[5 * mj.width + x]).toBeFalsy();
      const over = p.builtins.filter(([n, bx, foot]) => {
        const [cw, ch] = sizes.get(pieceKey(s.prefix, n))!;
        return (
          n === "hearth-bench" &&
          x >= bx &&
          x < bx + cw! / 16 &&
          foot - ch! / 16 + 1 <= 5
        );
      });
      expect(over).toEqual([]);
    }
  });

  it("stands no piece on a walkable cell, only flat ones", () => {
    const solid = (
      tiles.find((l) => l.name === "collision") as { data: number[] }
    ).data;
    const flat = /rug|runner|straw|sill|window|lamp/;
    const loose = p.builtins.filter(([n, x, foot]) => {
      if (flat.test(n)) return false;
      const cw = sizes.get(pieceKey(s.prefix, n))![0]! / 16;
      return Array.from({ length: cw }, (_, i) => x + i).some(
        (c) => !solid[foot * mj.width + c],
      );
    });
    expect(loose).toEqual([]);
  });

  it("gives no other map the pen's look", () => {
    for (const id of ["general-store", ...Object.keys(V3A)]) {
      if (id === "forest-farmstead") continue;
      const { plan: o } = roomsOf(id)!;
      const looks = [...o.rooms, ...o.passages].map((q) => q.look);
      expect(looks).not.toContain("y");
    }
  });
});
