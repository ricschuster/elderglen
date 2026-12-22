import { describe, expect, it } from "vitest";
import library from "../src/content/maps/library.json";
import rims from "./fixtures/dwarf-library-rims.json";
import { maps } from "../src/content/maps";
import { layersAtTier, type TiledMapJson } from "../src/core/map";
import { composeShell, NO_RIM } from "../src/core/interior-shell";
import {
  bays,
  composeRooms,
  lampBuiltins,
  roomsOf,
} from "../src/core/interior-rooms";
import { narrowAisles, unreachableMarkers } from "./helpers/interior";
import s16 from "../art/interiors/interior-dwarf-16x16.json";
import s1624 from "../art/interiors/interior-dwarf-16x24.json";
import s1632 from "../art/interiors/interior-dwarf-16x32.json";
import s1636 from "../art/interiors/interior-dwarf-16x36.json";
import s1648 from "../art/interiors/interior-dwarf-16x48.json";
import s3232 from "../art/interiors/interior-dwarf-32x32.json";
import s3244 from "../art/interiors/interior-dwarf-32x44.json";
import s3248 from "../art/interiors/interior-dwarf-32x48.json";
import s4832 from "../art/interiors/interior-dwarf-48x32.json";
import s4848 from "../art/interiors/interior-dwarf-48x48.json";
import s4864 from "../art/interiors/interior-dwarf-48x64.json";
import s6440 from "../art/interiors/interior-dwarf-64x40.json";
import s6464 from "../art/interiors/interior-dwarf-64x64.json";
import s8032 from "../art/interiors/interior-dwarf-80x32.json";
import s19214 from "../art/interiors/interior-dwarf-192x14.json";

const json = library as unknown as TiledMapJson;
const { plan, set } = roomsOf("library")!;
const layers = layersAtTier(json, 0, new Set()).filter(
  (l) => l.type === "tilelayer",
);
const base = composeShell(json, layers);
const rooms = composeRooms(base.grid, plan, set, base.doors);
const { width: w, height: h } = json;
/** Rim swatch column to the fixture's code (`art-source/interiors/dwarf/rims_fixture.py`). */
const CODE = "abadovefg";
const decode = (rle: string) =>
  [...rle.matchAll(/(\D)(\d+)/g)].map(([, c, n]) => c!.repeat(+n!)).join("");
const names = new Set(
  [
    s16,
    s1624,
    s1632,
    s1636,
    s1648,
    s3232,
    s3244,
    s3248,
    s4832,
    s4848,
    s4864,
    s6440,
    s6464,
    s8032,
    s19214,
  ].flatMap((s) => s.names),
);

describe("dwarf rooms picker (note 136 V5e)", () => {
  it("draws every wall top, rim and pilaster of the library as the key frame does, cell by cell", () => {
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
        const a = rooms.pick(x, y);
        const got = Array.from(cls, (v, i) => {
          const r = a?.rib?.[i] ?? NO_RIM;
          const c = r !== NO_RIM ? r : v;
          if (c !== NO_RIM) return CODE[c];
          return a?.dim?.[i] ? "x" : ".";
        }).join("");
        if (got !== want) bad.push(`${x},${y}`);
      }
    expect(bad).toEqual([]);
    // the rule is really there: pilaster shafts, capitals, bases and their shade
    const all = Object.values(cells).join("");
    for (const c of "efgx") expect(all.includes(c), c).toBe(true);
  });

  it("cuts the face runs into the seed's bays", () => {
    expect(bays(5, 0, 3)).toEqual([0, 2, 5]);
    expect(bays(8, 0, 3)).toEqual([0, 3, 5, 8]);
    // a pilaster on every bay edge of every run: the library has 31
    expect(rooms.pilasters.length).toBe(31);
  });

  it("hangs a brass lamp on each inner pilaster the key frame does, and nowhere else", () => {
    const want = rims.lamps
      .map(([c, fy]) => [(c! - 8) / 16, fy! - 1])
      .sort((a, b) => a[1]! - b[1]! || a[0]! - b[0]!);
    const got = plan.builtins
      .filter(([n]) => n === "lamp")
      .map(([, x, foot]) => [x, foot])
      .sort((a, b) => a[1]! - b[1]! || a[0]! - b[0]!);
    expect(got).toEqual(want);
    expect(got.length).toBe(13);
    for (const [x, foot] of got)
      expect(
        rooms.pilasters.some(
          (p) => p.px / 16 === x! + 0.5 && p.fy === foot! + 1,
        ),
        `${x},${foot}`,
      ).toBe(true);
  });

  it("names only pieces the sheets hold, one look, the key frame's flags", () => {
    const used = new Set<string>();
    let dimmed = 0;
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        const a = rooms.pick(x, y);
        if (!a) continue;
        if (a.base) used.add(a.base);
        a.overlays.forEach((o) => used.add(o));
        if (a.face) {
          for (let r = 0; r < 3; r++) used.add(`${a.face.strip}-${r}`);
          expect(a.face.cover).toBe(false);
          if (a.dim) {
            dimmed++;
            for (let r = 0; r < 3; r++) used.add(`${a.face.strip}-dn-${r}`);
          }
        }
      }
    expect([...used].filter((n) => !names.has(`int-dwarf-${n}`))).toEqual([]);
    expect(dimmed).toBeGreaterThan(20);
    expect(rooms.pick(14, 32)!.base).toBe("doorway");
    expect(rooms.pick(10, 20)!.base).toMatch(/^flag-[abcd]-\d$/);
    for (const [piece] of plan.builtins)
      expect(names.has(`int-dwarf-${piece}`), piece).toBe(true);
    for (const piece of Object.keys(set.lamps ?? {}))
      expect(names.has(`int-dwarf-${piece}-lit`), piece).toBe(true);
    expect(names.has("int-dwarf-window-night")).toBe(true);
    // the hand placed order of the north cases: 18 cases, seven pictures
    const cases = plan.builtins.filter(
      ([n, , foot]) => /^shelf-/.test(n) && foot === 18,
    );
    expect(cases.length).toBe(18);
    expect(new Set(cases.map(([n]) => n)).size).toBe(7);
    expect(plan.builtins.filter(([n]) => n.startsWith("stack-")).length).toBe(
      16,
    );
  });

  it("lights the pilaster lamps and the hearths", () => {
    const lamps = lampBuiltins(plan, set, (id) =>
      id === "stone-hearth-screen" ? 4 : undefined,
    );
    const count = (n: string) => lamps.filter((l) => l.name === n).length;
    expect(count("lamp")).toBe(13);
    expect(count("hearth")).toBe(1);
    expect(count("hearth-wide")).toBe(1);
    expect(count("dwarf-wall-lamp-0")).toBe(1);
    expect(count("forge-lamp-0")).toBe(2);
    expect(lamps.find((l) => l.name === "hearth")!.radius).toBe(4);
  });
});

describe("library collision (note 136 V5e)", () => {
  const m = maps.get("library");
  const reach = m.reachable(m.entry("door")!);

  it("blocks every piece that stands on the floor where it is drawn", () => {
    // the nook hearth, the bedroom shelf and lamp, and the moss plants (the pockets in front of the
    // shelf and the east plant, against the south wall, are shut too: a 1 wide dead end otherwise)
    for (const t of [
      [3, 20],
      [4, 20],
      [28, 9],
      [28, 13],
      [29, 13],
      [16, 10],
      [33, 13],
      [28, 14],
      [29, 14],
      [33, 14],
    ] as const)
      expect(m.isBlocked(t[0], t[1]), t.join(",")).toBe(true);
    // every case, stack, counter, table and hearth foot cell
    for (const [name, x, foot] of plan.builtins)
      if (
        /^(shelf-|stack-|counter-|kcounter|ksink|kstove|klarder|pantry|low-shelf|reading-table|display-case|hearth|stone-bed|slab-table)/.test(
          name,
        )
      )
        expect(m.isBlocked(Math.floor(x), foot), `${name} ${x},${foot}`).toBe(
          true,
        );
  });

  it("leaves every door, marker and the counter reachable", () => {
    expect(unreachableMarkers("library")).toEqual([]);
    expect(narrowAisles("library")).toEqual([]);
    for (const e of m.exits)
      expect(reach.has(`${e.x},${e.y}`) || reach.has(`${e.x},${e.y - 1}`)).toBe(
        true,
      );
    // the counter's front and back, the nook, the reading corner, the hall, the flat and the bedroom
    for (const t of [
      "19,25",
      "14,19",
      "3,21",
      "10,27",
      "18,13",
      "10,10",
      "28,11",
      "31,12",
    ])
      expect(reach.has(t), t).toBe(true);
  });
});
