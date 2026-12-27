import { describe, expect, it } from "vitest";
import { mapFiles, maps } from "../src/content/maps";
import { sceneryGlows } from "../src/core/scenerymark";
import { houseGlows } from "../src/core/villagelights";
import { markTile, pathTiles, stageNames } from "../src/core/map";
import spots from "../src/content/festival-spots.json";
import { serviceLabel } from "../src/core/labels";
import { newGame } from "../src/core/save";
import { Walker } from "../scripts/sim/world";

// The river layout pass of note 77 (#661): terrain, streets, bridges and lots.
const town = maps.get("hearthwell");
const region = (id: string) => {
  const r = town.regions.find((x) => x.id === id);
  if (!r) throw new Error(`no region ${id}`);
  return r;
};
const inside = (r: { x: number; y: number; w: number; h: number }) => {
  const out: [number, number][] = [];
  for (let y = r.y; y < r.y + r.h; y++)
    for (let x = r.x; x < r.x + r.w; x++) out.push([x, y]);
  return out;
};
const lots = town.regions.filter((r) => r.id.startsWith("lot-"));
/** The ten lot doors that #646 opened onto interiors. */
const DOORS = [
  "general-store",
  "healer",
  "inn",
  "library",
  "smithy",
  "hatter",
  "outpost",
  "burrow-gardener",
  "burrow-retired",
  "burrow-young",
];

describe("the Hearthwell river layout (note 77, #661)", () => {
  it("is 120 by 110, rideable, river water, and meets the contract", () => {
    expect(town.width).toBe(120);
    expect(town.height).toBe(110);
    expect(town.rideable).toBe(true);
    expect(town.traits.waterKind).toBe("river");
    expect(maps.problems()).toEqual([]);
    expect(mapFiles["hearthwell"]).toBeDefined();
  });

  it("has a meandering 6 to 8 wide main arm, straight at the three revision 2 bridges (note 127, RV1 and RV3)", () => {
    const bridges = ["bridge-north", "bridge-middle", "bridge-south"].map(
      region,
    );
    const rows = new Set(bridges.flatMap((b) => inside(b).map(([, y]) => y)));
    // Straight at each crossing: x 56 to 62 for the deck rows and 2 rows each side (RV3).
    const straight = new Set<number>();
    for (const y of rows) for (let d = -2; d <= 2; d++) straight.add(y + d);
    const widths = new Set<number>();
    for (let y = 0; y < 94; y++) {
      let n = 0;
      for (let x = 50; x <= 70; x++) if (town.isWater(x, y)) n++;
      if (rows.has(y)) expect(n).toBe(0);
      else widths.add(n);
      for (let x = 56; x <= 62; x++) {
        if (straight.has(y)) expect(town.isWater(x, y)).toBe(!rows.has(y));
        // The third row is the front wall (note 146 G14).
        if (rows.has(y))
          expect(town.isBlocked(x, y)).toBe(bridges.some((b) => y === b.y + 2));
      }
    }
    // Every row is one run 6 to 8 tiles wide (a bend never splits it) and it does bend.
    expect(Math.min(...widths)).toBeGreaterThanOrEqual(6);
    expect(Math.max(...widths)).toBeLessThanOrEqual(8);
    expect(widths.size).toBeGreaterThan(1);
    expect(bridges.map((b) => [b.w, b.h])).toEqual([
      [7, 3],
      [7, 3],
      [7, 3],
    ]);
    // North street, cart road and south street; each deck is a road.
    expect(bridges.map((b) => b.y)).toEqual([44, 60, 90]);
    for (const b of bridges)
      for (const [x, y] of inside(b)) expect(town.isPath(x, y)).toBe(true);
    // The old north bridge (rows 29 to 31) and the old 5 row deck are gone.
    for (const y of [29, 30, 31, 63, 64])
      expect(town.isWater(59, y)).toBe(true);
    // Land on both sides of the arm, so the bridges are the only crossings.
    expect(town.isWater(53, 10)).toBe(false);
    expect(town.isWater(70, 10)).toBe(false);
    // The east bank beside the square wiggles a tile out (rows 72 to 75) and in (rows 78 to 82), RV6.
    for (let y = 72; y <= 75; y++) expect(town.isWater(62, y)).toBe(false);
    for (let y = 78; y <= 82; y++) expect(town.isWater(63, y)).toBe(true);
  });

  it("bends the main arm once, east, under the festival green", () => {
    expect(town.isWater(56, 94)).toBe(true);
    expect(town.isWater(60, 99)).toBe(true);
    expect(town.isWater(72, 102)).toBe(true);
    // The north bank wiggles a tile in and out (note 127 RV6): water takes row 99 for x 70 to 75
    // and 93 to 99, and gives row 100 back for x 81 to 87; row 106 stays water.
    const inBump = (x: number) => (x >= 70 && x <= 75) || (x >= 93 && x <= 99);
    const outBump = (x: number) => x >= 81 && x <= 87;
    for (let x = 69; x <= 113; x++) {
      expect(town.isWater(x, 100)).toBe(!outBump(x));
      expect(town.isWater(x, 101)).toBe(true);
      expect(town.isWater(x, 106)).toBe(true);
    }
    for (let x = 70; x <= 105; x++) expect(town.isWater(x, 99)).toBe(inBump(x));
    const green = region("festival-green");
    expect([green.w, green.h]).toEqual([36, 22]);
    for (const [x, y] of inside(green)) expect(town.isWater(x, y)).toBe(false);
  });

  it("has a 10 to 11 wide meandering east arm whose broken bridge is still water (note 127 RV2)", () => {
    const broken = region("broken-bridge");
    expect([broken.x, broken.y, broken.w, broken.h]).toEqual([109, 60, 10, 5]);
    const lefts = new Set<number>();
    for (let y = 0; y < 100; y++) {
      const xs = [];
      for (let x = 100; x < 120; x++) if (town.isWater(x, y)) xs.push(x);
      // One unbroken run, 10 to 12 wide, never on the Ring 2 exit column (x 119).
      expect(xs[xs.length - 1]! - xs[0]! + 1).toBe(xs.length);
      expect(xs.length).toBeGreaterThanOrEqual(10);
      expect(xs.length).toBeLessThanOrEqual(12);
      expect(town.isWater(119, y)).toBe(false);
      lefts.add(xs[0]!);
      // Straight at the broken bridge (rows 58 to 64) and between the lots.
      if (y >= 50 && y <= 78)
        expect([xs[0], xs[xs.length - 1]]).toEqual([109, 118]);
    }
    expect(lefts.size).toBeGreaterThanOrEqual(4);
    for (const [x, y] of inside(broken)) expect(town.isWater(x, y)).toBe(true);
  });

  it("joins the arms into one river that leaves by the south edge", () => {
    // Flood the water from below the south bridge (the main arm) only.
    const seen = new Set<string>();
    const stack: [number, number][] = [[59, 93]];
    while (stack.length > 0) {
      const [x, y] = stack.pop()!;
      const k = `${x},${y}`;
      if (seen.has(k) || !town.isWater(x, y)) continue;
      seen.add(k);
      for (const [dx, dy] of [
        [1, 0],
        [-1, 0],
        [0, 1],
        [0, -1],
      ] as const)
        if (x + dx >= 0 && y + dy >= 0 && x + dx < 120 && y + dy < 110)
          stack.push([x + dx, y + dy]);
    }
    // The main arm's last reach joins the east arm's whole length.
    expect(seen.has("111,0")).toBe(true);
    expect(seen.has("111,99")).toBe(true);
    const edge = [];
    for (let x = 0; x < 120; x++) if (town.isWater(x, 109)) edge.push(x);
    expect(edge).toEqual([
      104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115,
    ]);
  });

  it("keeps each street and avenue on the paths layer (revision 2 earth tracks)", () => {
    for (const [x, y] of [
      [10, 62],
      [100, 61],
      [59, 62],
      [25, 45],
      [75, 45],
      [31, 50],
      [31, 100],
      [53, 10],
      [73, 10],
      [88, 40],
      [87, 70],
      [40, 91],
      [50, 76],
    ])
      expect(town.isPath(x!, y!), `${x},${y}`).toBe(true);
  });

  it("keeps every road at most three rows wide", () => {
    const run = (x: number, y: number, dx: number, dy: number) => {
      let n = 0;
      while (town.isPath(x + n * dx, y + n * dy)) n++;
      return n;
    };
    const upDown = (x: number, y: number) =>
      run(x, y, 0, 1) + run(x, y, 0, -1) - 1;
    const leftRight = (x: number, y: number) =>
      run(x, y, 1, 0) + run(x, y, -1, 0) - 1;
    for (const x of [5, 12, 20, 40, 100])
      expect(upDown(x, 62)).toBeLessThanOrEqual(3);
    for (const x of [25, 45, 75]) expect(upDown(x, 45)).toBeLessThanOrEqual(3);
    for (const y of [10, 25, 100]) {
      for (const x of [31, 52, 74, 87])
        if (town.isPath(x, y)) expect(leftRight(x, y)).toBeLessThanOrEqual(3);
    }
  });

  it("reserves twelve lots on dry land that do not overlap or touch the water", () => {
    expect(lots).toHaveLength(12);
    const taken = new Set<string>();
    for (const lot of lots) {
      expect(lot.x).toBeGreaterThan(0);
      expect(lot.x + lot.w).toBeLessThan(119);
      for (const [x, y] of inside(lot)) {
        expect(town.isWater(x, y)).toBe(false);
        expect(town.isPath(x, y)).toBe(false);
        expect(taken.has(`${x},${y}`)).toBe(false);
        taken.add(`${x},${y}`);
      }
    }
  });

  it("gives every lot an entry on a street below its door, all reachable from the Farm", () => {
    const from = town.entry("from_farm")!;
    const walkable = town.reachable(from);
    for (const lot of lots) {
      const id = lot.id.slice("lot-".length);
      const e = town.entry(`from_${id}`);
      expect(e, id).toBeDefined();
      expect(e!.y).toBe(lot.y + lot.h);
      expect(e!.x).toBeGreaterThanOrEqual(lot.x);
      expect(e!.x).toBeLessThan(lot.x + lot.w);
      expect(town.isBlocked(e!.x, e!.y)).toBe(false); // road check returns in B2
      expect(walkable.has(`${e!.x},${e!.y}`)).toBe(true);
    }
    for (const name of ["from_mountain", "from_delta"]) {
      const e = town.entry(name)!;
      expect(walkable.has(`${e.x},${e.y}`)).toBe(true);
    }
  });

  it("puts the hall, the Outpost and the square on the island, the sawmill and the rest on the west bank", () => {
    const west = [
      "general-store",
      "healer",
      "library",
      "burrow-young",
      "sawmill",
      "smithy",
      "hatter",
    ];
    const island = [
      "inn",
      "burrow-gardener",
      "outpost",
      "hall",
      "burrow-retired",
    ];
    for (const id of west)
      expect(region(`lot-${id}`).x + region(`lot-${id}`).w).toBeLessThanOrEqual(
        56,
      );
    for (const id of island) expect(region(`lot-${id}`).x).toBeGreaterThan(62);
    const sq = region("town-square");
    expect([sq.x, sq.y, sq.w, sq.h]).toEqual([64, 63, 22, 13]);
    // The mill wheel stands in the main arm against the sawmill's east facade (WH2).
    const wheel = region("mill-wheel");
    for (const [x, y] of inside(wheel)) expect(town.isWater(x, y)).toBe(true);
    // The mill race: the wheel stands in unwalkable water that runs on past it.
    for (const [x, y] of inside(wheel)) expect(town.isBlocked(x, y)).toBe(true);
    for (let y = wheel.y; y < wheel.y + wheel.h; y++)
      expect(town.isBlocked(wheel.x + wheel.w, y)).toBe(true);
    // Note 127: the lot takes in the old yard and ends at the bank, west of the wheel.
    const mill = region("lot-sawmill");
    expect(mill.x + mill.w).toBeLessThanOrEqual(wheel.x);
    expect(mill.y).toBeLessThanOrEqual(wheel.y);
  });

  it("keeps the far bank and the ring 2 gate apart from the town", () => {
    const walkable = town.reachable(town.entry("from_farm")!);
    expect(walkable.has("116,60")).toBe(false);
    expect(walkable.has("100,62")).toBe(true);
    const gate = region("exit-ring2");
    expect([gate.x, gate.y, gate.w, gate.h]).toEqual([119, 60, 1, 3]);
  });

  it("puts the three edge exits on dry land of the right bank", () => {
    const walkable = town.reachable(town.entry("from_farm")!);
    for (const id of ["exit-farm", "exit-mountain", "exit-delta"])
      // the hall exit is below
      for (const [x, y] of inside(region(id)))
        expect(walkable.has(`${x},${y}`)).toBe(true);
    // Revision 2 exits sit on the layout's edge rows, each reached by its road.
    const at = (id: string) => {
      const r = region(id);
      return [r.x, r.y, r.w, r.h];
    };
    expect(at("exit-farm")).toEqual([0, 60, 1, 3]);
    expect(at("exit-mountain")).toEqual([50, 0, 5, 1]);
    expect(at("exit-mountain-hall")).toEqual([72, 0, 5, 1]);
    expect(at("exit-delta")).toEqual([30, 109, 7, 1]);
    for (const [x, y] of inside(region("exit-mountain-hall")))
      expect(walkable.has(`${x},${y}`)).toBe(true);
    for (const name of ["from_mountain", "from_mountain_hall", "from_delta"]) {
      const e = town.entry(name)!;
      expect(town.isPath(e.x, e.y), name).toBe(true);
    }
  });
});

describe("the Hearthwell shell (note 77, #645)", () => {
  const farmIds = ["farm", "farm-woodland"];

  it("joins the farm, the Mountain and the delta both ways", () => {
    const to = (id: string) => town.exits.find((e) => e.id === id);
    expect(to("to_farm")).toMatchObject({
      map: "farm",
      entry: "from_hearthwell",
    });
    expect(to("to_mountain")).toMatchObject({
      map: "mountain",
      entry: "from_hearthwell",
    });
    expect(to("to_delta")).toMatchObject({
      map: "delta",
      entry: "from_hearthwell",
    });
    // Each exit stands on its reserved edge region.
    for (const [exit, reserved] of [
      ["to_farm", "exit-farm"],
      ["to_mountain", "exit-mountain"],
      ["to_delta", "exit-delta"],
      ["to_mountain_hall", "exit-mountain-hall"],
    ] as const) {
      const e = to(exit)!;
      const r = region(reserved);
      expect([e.x, e.y, e.w, e.h]).toEqual([r.x, r.y, r.w, r.h]);
    }
    // No ring 2 exit until ring 2 has a map.
    expect(town.exits.find((e) => e.map === "")).toBeUndefined();
    expect(town.exits.map((e) => e.id).sort()).toEqual(
      [
        ...DOORS,
        "hall",
        "sawmill",
        "to_delta",
        "to_farm",
        "to_green",
        "to_hedge",
        "to_mountain",
        "to_mountain_hall",
      ].sort(),
    );
    for (const id of farmIds)
      expect(
        maps.get(id).exits.find((e) => e.id === "hearthwell"),
      ).toMatchObject({
        map: "hearthwell",
        entry: "from_farm",
      });
    expect(
      maps.get("mountain").exits.find((e) => e.id === "to_hearthwell"),
    ).toMatchObject({ map: "hearthwell", entry: "from_mountain" });
    expect(
      maps.get("delta").exits.find((e) => e.id === "to_hearthwell"),
    ).toMatchObject({ map: "hearthwell", entry: "from_delta" });
    expect(to("to_mountain_hall")).toMatchObject({
      map: "mountain",
      entry: "from_hearthwell_hall",
    });
    expect(
      maps.get("mountain").exits.find((e) => e.id === "to_hearthwell_hall"),
    ).toMatchObject({ map: "hearthwell", entry: "from_mountain_hall" });
    expect(maps.get("mountain").entry("from_hearthwell_hall")).toMatchObject({
      x: 60,
      y: 66,
    });
    expect(maps.get("delta").entry("from_hearthwell")).toMatchObject({
      x: 33,
      y: 3,
    });
    expect(maps.get("farm").entry("from_hearthwell")).toBeDefined();
  });

  it("takes the hall and sawmill doors off both farms and points the interiors here", () => {
    for (const id of farmIds) {
      const farm = maps.get(id);
      for (const gone of ["hall", "sawmill"])
        expect(farm.exits.find((e) => e.id === gone)).toBeUndefined();
      for (const gone of ["from_hall", "from_sawmill"])
        expect(farm.entry(gone)).toBeUndefined();
      // The two building sites are open ground again.
      expect(farm.isBlocked(6, 23)).toBe(false);
      expect(farm.isBlocked(33, 9)).toBe(false);
      // The shop, Orders and Request counters are gone: all of it is in town.
      for (const kind of ["shop", "orders", "requests"])
        expect(farm.services.some((s) => s.kind === kind)).toBe(false);
    }
    expect(town.exits.find((e) => e.id === "hall")).toMatchObject({
      map: "hall",
    });
    expect(maps.get("hall").exits[0]).toMatchObject({
      map: "hearthwell",
      entry: "from_hall",
    });
    expect(maps.get("sawmill").exits[0]).toMatchObject({
      map: "hearthwell",
      entry: "from_sawmill",
    });
  });

  it("stands the hall and sawmill doors on their lots, above the entries", () => {
    for (const id of ["hall", "sawmill"]) {
      const door = town.exits.find((e) => e.id === id)!;
      const lot = region(`lot-${id}`);
      const entry = town.entry(`from_${id}`)!;
      expect(door.y).toBe(lot.y + lot.h - 1);
      expect(door.x).toBeGreaterThanOrEqual(lot.x);
      expect(door.x).toBeLessThan(lot.x + lot.w);
      expect([entry.x, entry.y]).toEqual([door.x, door.y + 1]);
      expect(town.isBlocked(door.x, door.y)).toBe(false);
    }
  });

  it("builds every lot as a solid building with one open door tile on the bottom row, and a free strip behind", () => {
    for (const lot of lots) {
      let solid = 0;
      let open = 0;
      for (const [x, y] of inside(lot)) {
        if (town.isBlocked(x, y)) solid++;
        else open++;
      }
      const id = lot.id.slice(4);
      // Every lot has one walkable door now (#646 opened the other ten), and the rows its
      // roof hides are free ground (note 146 G12).
      const behind = region(`behind-${id}`);
      expect(behind.w, id).toBe(lot.w);
      expect(open, id).toBe(1 + behind.w * behind.h);
      expect(solid + open, id).toBe(lot.w * lot.h);
    }
  });

  it("keeps the Help Wanted board on the store's wall and moves the shop and smith counters inside", () => {
    expect(town.services.find((s) => s.kind === "shop")).toBeUndefined();
    expect(town.services.find((s) => s.kind === "smith")).toBeUndefined();
    const help = town.services.find((s) => s.kind === "requests")!;
    expect(help.y).toBe(59);
    expect(help.x).toBeGreaterThanOrEqual(region("lot-general-store").x);
    expect(help.x).toBeLessThan(region("lot-general-store").x + 10);
    const walkable = town.reachable(town.entry("from_farm")!);
    expect(walkable.has(`${help.x},${help.y + 1}`)).toBe(true);
    expect(maps.get("general-store").services[0]).toMatchObject({
      kind: "shop",
    });
    expect(maps.get("smithy").services[0]).toMatchObject({ kind: "smithy" });
  });

  it("hangs the one working Special Orders board on the Outpost wall", () => {
    // Notes 57 and 65 (owner, 2026-11-10): one board, at the Outpost, not at the store.
    const boards = town.services.filter((s) => s.kind === "orders");
    expect(boards.map((s) => s.id)).toEqual(["special-orders"]);
    const orders = boards[0]!;
    const outpost = region("lot-outpost");
    expect(orders.y).toBe(outpost.y + outpost.h - 1);
    expect(orders.x).toBeGreaterThanOrEqual(outpost.x);
    expect(orders.x).toBeLessThan(outpost.x + outpost.w);
    expect(serviceLabel("orders", orders.id)).toBeDefined();
    expect(
      town
        .reachable(town.entry("from_farm")!)
        .has(`${orders.x},${orders.y + 1}`),
    ).toBe(true);
  });

  it("hangs the road news board on the Outpost wall", () => {
    const outpost = region("lot-outpost");
    const s = town.services.find((x) => x.id === "road-news")!;
    expect(s.kind).toBe("board-news");
    expect(s.y).toBe(outpost.y + outpost.h - 1);
    expect(serviceLabel(s.kind, s.id)).toBeDefined();
  });

  it("answers where the boards are painted (note 148: a new player found them dead)", () => {
    const at = (id: string) => town.services.find((s) => s.id === id)!.x;
    expect([at("help-wanted"), at("help-wanted-2")]).toEqual([52, 53]);
    expect([at("special-orders"), at("road-news")]).toEqual([99, 100]);
  });

  it("reaches the hall, sawmill and shop from the house through Hearthwell", () => {
    const seen = new Map<string, string[]>([["house", ["house"]]]);
    const queue = ["house"];
    for (let i = 0; i < queue.length; i++) {
      const at = queue[i]!;
      for (const e of maps.get(at).exits) {
        const to = e.map === "farm" ? "farm" : e.map;
        if (!to || seen.has(to) || !mapFiles[to]) continue;
        seen.set(to, [...seen.get(at)!, to]);
        queue.push(to);
      }
    }
    expect(seen.get("hall")).toEqual(["house", "farm", "hearthwell", "hall"]);
    expect(seen.get("sawmill")).toEqual([
      "house",
      "farm",
      "hearthwell",
      "sawmill",
    ]);
    expect(seen.get("hearthwell")).toBeDefined();
    // The sim's walker finds them the same way and the carpenter is reachable.
    const g = newGame();
    const walker = new Walker(g);
    expect(walker.goToService("hall", "larder")).toBe(true);
    expect(walker.mapId).toBe("hall");
    expect(walker.goToService("sawmill", "carpenter")).toBe(true);
    expect(walker.goToService("general-store", "shop")).toBe(true);
    expect(walker.mapId).toBe("general-store");
    expect(walker.goToService("farm", "bin")).toBe(true);
    expect(walker.mapId).toBe("farm");
  });

  it("passes the map check with every edge exit reachable", () => {
    expect(maps.problems()).toEqual([]);
    for (const e of ["from_farm", "from_mountain", "from_delta", "from_hall"]) {
      const walkable = town.reachable(town.entry(e)!);
      for (const x of town.exits) {
        const any = inside(x).some(([tx, ty]) => walkable.has(`${tx},${ty}`));
        expect(any, `${x.id} from ${e}`).toBe(true);
      }
    }
  });
});

// Note 147 W2: the trees stand for good, as scenery on closed tiles, and a wood frames the map.
const standing = town.scenery.filter((m) => /^tree-|^giant-oak$/.test(m.art));

describe("village trees (note 77 decision 6, note 147 W2)", () => {
  it("are fixed scenery, with none left to chop or shake", () => {
    expect(town.trees).toEqual([]);
    expect(standing.length).toBeGreaterThanOrEqual(80);
    expect(standing.filter((t) => t.art === "giant-oak")).toHaveLength(1);
    expect(maps.problems()).toEqual([]);
  });
  it("stand on closed tiles off the streets, and every door stays in reach", () => {
    for (const t of standing) {
      expect(town.isBlocked(t.x, t.y), `${t.x},${t.y}`).toBe(true);
      expect(town.isPath(t.x, t.y), `${t.x},${t.y}`).toBe(false);
    }
    const seen = town.reachable(town.entry("from_farm")!);
    for (const id of DOORS) {
      const e = town.entry(`from_${id}`);
      expect(seen.has(`${e?.x},${e?.y}`)).toBe(true);
    }
  });
  it("leaves no open tile shut in", () => {
    const seen = town.reachable(town.entry("from_farm")!);
    const shut: string[] = [];
    // The far bank, past the broken bridge, is closed by the story.
    const farBank = 119;
    for (let y = 0; y < town.height; y++)
      for (let x = 0; x < farBank; x++)
        if (!town.isBlocked(x, y) && !seen.has(`${x},${y}`))
          shut.push(`${x},${y}`);
    expect(shut).toEqual([]);
  });
});

describe("the village's light (note 147 W2)", () => {
  it("lights every house, and the hall only once it is restored", () => {
    const dark = houseGlows(town, "hearthwell", false);
    const lit = houseGlows(town, "hearthwell", true);
    expect(lit.length).toBe(dark.length + 4);
    for (const id of DOORS.filter((d) => d !== "hall")) {
      const door = town.exits.find((e) => e.id === id)!;
      expect(
        dark.some((l) => Math.hypot(l.x - door.x, l.y - door.y) < 9),
        id,
      ).toBe(true);
    }
  });
  it("lights the homes that stand alone on the wild maps", () => {
    for (const [map, ids] of [
      ["forest", ["farmstead", "hermit"]],
      ["mountain", ["forge"]],
      ["delta", ["fisher", "elf"]],
    ] as const) {
      const wild = maps.get(map);
      const glows = houseGlows(wild, map, false);
      for (const id of ids) {
        const door = wild.exits.find((e) => e.id === id)!;
        expect(
          glows.filter((l) => Math.hypot(l.x - door.x, l.y - door.y) < 9)
            .length,
          id,
        ).toBeGreaterThanOrEqual(2);
      }
    }
    expect(houseGlows(town, "farm", true)).toEqual([]);
  });
  it("keeps the middle of the square dark enough for its festivals", () => {
    const pools = [
      ...houseGlows(town, "hearthwell", true, true),
      ...sceneryGlows(town.scenery),
    ];
    // On any other evening the lamps round it leave a faint light there.
    const faint = houseGlows(town, "hearthwell", true).filter(
      (l) => l.strength !== undefined,
    );
    expect(faint).toHaveLength(1);
    expect(faint[0]!.strength).toBeLessThan(0.5);
    for (const [x, y] of [
      [74, 70],
      [70, 70],
      [78, 71],
    ] as const)
      for (const l of pools)
        expect(Math.hypot(l.x - x, l.y - y)).toBeGreaterThan(l.radius);
  });
});

// Note 127 (TP1): the settled town plan, lot by lot.
describe("the Hearthwell town plan (note 127)", () => {
  // Revision 2 (B2): the earth track roads and the square are built.
  const ROADS_REV2_BUILT = true;
  const PLAN: Record<string, [number, number, number, number, number]> = {
    "general-store": [45, 52, 10, 8, 50],
    hatter: [34, 52, 10, 8, 39],
    "burrow-young": [32, 38, 8, 6, 36],
    smithy: [41, 36, 10, 8, 46],
    library: [20, 36, 10, 8, 25],
    sawmill: [42, 78, 14, 10, 49],
    healer: [45, 67, 10, 8, 50],
    inn: [71, 50, 14, 10, 78],
    "burrow-gardener": [63, 54, 8, 6, 67],
    "burrow-retired": [89, 54, 8, 6, 93],
    outpost: [97, 52, 12, 8, 103],
    hall: [77, 6, 20, 10, 87],
  };
  const walkable = town.reachable(town.entry("from_farm")!);

  it("puts every lot and its door at the table's tiles, with a road tile directly south", () => {
    expect(lots.map((l) => l.id.slice(4)).sort()).toEqual(
      Object.keys(PLAN).sort(),
    );
    for (const [id, [x, y, w, h, dx]] of Object.entries(PLAN)) {
      const lot = region(`lot-${id}`);
      expect([lot.x, lot.y, lot.w, lot.h], id).toEqual([x, y, w, h]);
      const door = town.exits.find((e) => e.id === id)!;
      expect([door.x, door.y], id).toEqual([dx, y + h - 1]);
      expect(town.isBlocked(dx, y + h - 1), id).toBe(false);
      if (ROADS_REV2_BUILT) expect(town.isPath(dx, y + h), id).toBe(true);
      expect(town.isBlocked(dx, y + h), id).toBe(false);
      const entry = town.entry(`from_${id}`)!;
      expect([entry.x, entry.y], id).toEqual([dx, y + h]);
    }
  });

  it("reaches every door on foot from the farm exit", () => {
    for (const [id, [, y, , h, dx]] of Object.entries(PLAN))
      expect(walkable.has(`${dx},${y + h}`), id).toBe(true);
  });

  it("sets the yard, the forecourt and the island avenue as drawn", () => {
    const yard = region("stall-yard");
    expect([yard.x, yard.y, yard.w, yard.h]).toEqual([96, 64, 11, 8]);
    const fc = region("forecourt");
    expect([fc.x, fc.y, fc.w, fc.h]).toEqual([79, 16, 16, 3]);
    if (ROADS_REV2_BUILT)
      for (const [x, y] of inside(fc)) expect(town.isPath(x, y)).toBe(true);
    // The roads: every door's entry lies on the road network, which joins the farm exit,
    // both Mountain roads, the Delta road and the forecourt, and the square is paved.
    const net = new Set<string>();
    const queue: [number, number][] = [[3, 61]];
    while (queue.length) {
      const [x, y] = queue.pop()!;
      const k = `${x},${y}`;
      if (net.has(k) || !town.isPath(x, y)) continue;
      net.add(k);
      queue.push([x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]);
    }
    for (const [id, [, y, , h, dx]] of Object.entries(PLAN))
      expect(net.has(`${dx},${y + h}`), id).toBe(true);
    for (const t of [
      "52,5",
      "74,5",
      "31,107",
      "87,17",
      "80,17",
      "88,40",
      "31,50",
    ])
      expect(net.has(t), t).toBe(true);
    const sqr = region("town-square");
    let paved = 0;
    for (const [x, y] of inside(sqr)) if (net.has(`${x},${y}`)) paved++;
    expect(paved).toBeGreaterThan(sqr.w * sqr.h * 0.6);
    // The square meets the cart road along its north edge.
    for (const x of [72, 75, 78]) {
      expect(net.has(`${x},62`), `${x}`).toBe(true);
      expect(net.has(`${x},63`), `${x}`).toBe(true);
    }
  });
});

// Note 127 C9 (C-P2): the square's props are solid markers that block nothing the town needs.
type Tile = [number, number];
interface Fest {
  map: string;
  hold: string;
  starts: Tile[];
  spots: Record<string, Tile>;
  props?: { lanterns?: Tile[]; bonfire?: Tile };
}
describe("the square props (note 127 C9)", () => {
  const json = mapFiles["hearthwell"]!;
  const objects = json.layers.flatMap((l) => l.objects ?? []);
  const props = ["well", "stall", "fence-sq"].map((n) => {
    const o = objects.find((x) => x.name === n && x.class === "prop");
    if (!o) throw new Error(`no prop ${n}`);
    return {
      id: n,
      x: o.x / 16,
      y: o.y / 16,
      w: (o.width ?? 0) / 16,
      h: (o.height ?? 0) / 16,
    };
  });
  const from = town.entry("from_farm")!;
  const walkable = town.reachable(from);
  const propTiles = new Set(
    props.flatMap((p) => inside(p).map(([x, y]) => `${x},${y}`)),
  );

  it("has the well, the stall and the fence run, every foot tile solid", () => {
    expect(props.map((p) => p.id)).toEqual(["well", "stall", "fence-sq"]);
    expect(propTiles.size).toBe(1 + 2 + 5);
    for (const t of propTiles) {
      const [x, y] = t.split(",").map(Number) as Tile;
      expect(town.isBlocked(x, y), t).toBe(true);
    }
  });

  it("leaves every stage mark, path waypoint, service, entry and festival tile open and reachable", () => {
    const need: [string, number, number][] = [];
    const stage = stageNames(json);
    // The bridge scene's marks reach over the river, shut until the bridge is whole
    // (`heartstage.test.ts` walks them with it open).
    const marks = stage.marks.filter((n) => !n.startsWith("br_"));
    const paths = stage.paths.filter((n) => !n.startsWith("br_"));
    for (const n of marks) {
      const t = markTile(json, n)!;
      need.push([`mark ${n}`, t.x, t.y]);
    }
    for (const n of paths)
      for (const t of pathTiles(json, n)!) need.push([`path ${n}`, t.x, t.y]);
    for (const l of json.layers)
      if (l.name.startsWith("markers-"))
        for (const o of l.objects ?? [])
          need.push([
            `${l.name} ${o.name}`,
            Math.floor(o.x / 16),
            Math.floor(o.y / 16),
          ]);
    for (const sv of town.services) need.push([`service ${sv.id}`, sv.x, sv.y]);
    for (const e of town.entries) need.push([`entry ${e.name}`, e.x, e.y]);
    for (const f of Object.values(
      spots.festivals as unknown as Record<string, Fest>,
    )) {
      if (f.map !== "hearthwell") continue;
      for (const [x, y] of f.starts) need.push([`${f.hold} start`, x, y]);
      for (const [n, [x, y]] of Object.entries(f.spots))
        need.push([`${f.hold} ${n}`, x, y]);
      const p = f.props;
      for (const [x, y] of p?.lanterns ?? [])
        need.push([`${f.hold} lamp`, x, y]);
      if (p?.bonfire) need.push([`${f.hold} fire`, p.bonfire[0], p.bonfire[1]]);
    }
    for (const [what, x, y] of need)
      expect(propTiles.has(`${x},${y}`), `${what} at ${x},${y}`).toBe(false);
    // Reachability: nothing that was open and reachable without the props is cut off.
    const lost = need.filter(([, x, y]) => {
      const open = !town.isBlocked(x, y);
      return open && !walkable.has(`${x},${y}`);
    });
    expect(lost.map(([w, x, y]) => `${w} ${x},${y}`)).toEqual([]);
  });
});
