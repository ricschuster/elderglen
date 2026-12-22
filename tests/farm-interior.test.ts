import { describe, expect, it } from "vitest";
import barn from "../src/content/maps/barn.json";
import coop from "../src/content/maps/coop.json";
import {
  cobblePiece,
  drawnTier,
  farmFixtures,
  farmLantern,
  farmPlan,
  farmShell,
  farmStraw,
  farmStrip,
  farmWindows,
  filledPlaces,
  troughRun,
} from "../src/core/farm-interior";
import type { Animal } from "../src/core/animals";
import { layersAtTier, type TiledMapJson } from "../src/core/map";

const sheets = import.meta.glob<{ names: string[] }>(
  "../art/interiors/interior-{farm,human}-*.json",
  { eager: true, import: "default" },
);
const ART = new Set(Object.values(sheets).flatMap((s) => s.names));

const MAPS = {
  barn: barn as unknown as TiledMapJson,
  coop: coop as unknown as TiledMapJson,
};
type Id = keyof typeof MAPS;
const IDS: Id[] = ["barn", "coop"];

const layersOf = (id: Id, tier: number) =>
  layersAtTier(MAPS[id], tier, new Set()).filter((l) => l.type === "tilelayer");
const shellOf = (id: Id, tier: number) =>
  farmShell(MAPS[id], layersOf(id, tier), farmPlan(id)!);
const benches = (id: Id) =>
  MAPS[id].layers
    .flatMap((l) => l.objects ?? [])
    .filter((o) => o.name.startsWith("bench-"))
    .map((o) => ({ x: o.x / 16, y: o.y / 16 }));
/** A row of face cells as strip names. */
const faces = (id: Id, tier: number, from: number, to: number) => {
  const shell = shellOf(id, tier);
  const out: string[] = [];
  for (let x = from; x <= to; x++)
    out.push(shell.pick(x, 1)!.base.replace(/^int-farm-face-|-1$/g, ""));
  return out.join(" ");
};

describe("barn and coop inside (note 142 N2f)", () => {
  it("reads the drawn tier from the layers", () => {
    for (const tier of [0, 1, 2])
      expect(drawnTier(layersOf("barn", tier))).toBe(tier);
  });

  it("has art for every cell, straw, fixture and trough at every tier", () => {
    for (const id of IDS)
      for (const tier of [0, 1, 2]) {
        const shell = shellOf(id, tier);
        const json = MAPS[id];
        const keys: string[] = [];
        for (let y = 0; y < json.height; y++)
          for (let x = 0; x < json.width; x++) {
            const art = shell.pick(x, y);
            if (shell.grid.cells[y * json.width + x] !== ".")
              expect(art).toBeTruthy();
            if (art) keys.push(art.base, ...art.overlays);
          }
        const plan = farmPlan(id)!;
        keys.push(...farmStraw(plan, tier).map((s) => s.key));
        for (const egg of [false, true])
          keys.push(
            ...farmFixtures(plan, tier, true, 2, egg).map((f) => f.key),
          );
        for (const filled of [0, 2, 6])
          keys.push(
            ...troughRun(benches(id), filled, plan.low).map((t) => t.key),
          );
        keys.push("int-farm-window-night", "int-human-rim");
        expect(keys.filter((k) => !ART.has(k))).toEqual([]);
      }
  });

  it("picks barn tier 1 as the key frame composes it", () => {
    expect(faces("barn", 1, 1, 19)).toBe(
      "plain-1 plain-0 plain-1 plain-0 plain-1 window plain-1 plain-0 plain-1 " +
        "brace-left post brace-right patch window plain-1 brace-left post brace-right plain-1",
    );
    const shell = shellOf("barn", 1);
    expect(shell.pick(1, 3)!.base).toBe("int-farm-cobble-c-1");
    expect(shell.pick(5, 4)!.base).toBe("int-farm-cobble-d-5");
    expect(shell.pick(10, 12)!.base).toBe("int-farm-doorway");
    expect(shell.pick(1, 0)!.overlays.every((o) => ART.has(o))).toBe(true);
  });

  it("picks coop tier 2 as the key frame composes it", () => {
    expect(faces("coop", 2, 1, 19)).toBe(
      "plain-1 plain-0 plain-1 plain-0 window plain-0 plain-1 plain-0 " +
        "brace-left post brace-right plain-0 plain-1 plain-0 window brace-left post brace-right plain-1",
    );
    expect(shellOf("coop", 2).pick(7, 4)!.base).toBe(
      `int-farm-${cobblePiece(7, 4)}`,
    );
    expect(cobblePiece(7, 4)).toBe("cobble-e-4");
    expect(shellOf("coop", 2).pick(1, 7)!.base).toBe("int-farm-doorway");
  });

  it("gives the coop its windows with its tiers", () => {
    const plan = farmPlan("coop")!;
    expect(farmWindows(plan, 0)).toEqual([]);
    expect(farmWindows(plan, 1)).toEqual([5]);
    expect(farmWindows(plan, 2)).toEqual([5, 15]);
    expect(farmStrip(plan, 0, 5)).toBe("plain-1");
  });

  it("draws the barn's stall cells as floor and leaves the map alone", () => {
    const before = JSON.stringify(barn);
    const stall = farmPlan("barn")!.stall;
    for (const tier of [0, 1, 2]) {
      const shell = shellOf("barn", tier);
      for (const [x, y] of stall) {
        expect(shell.grid.cells[y * shell.grid.width + x]).toBe("F");
        expect(shell.pick(x, y)!.base).toMatch(/^int-farm-cobble-/);
      }
    }
    expect(JSON.stringify(barn)).toBe(before);
  });

  it("shows the hopper only with a silo and mirrors the second perch", () => {
    const plan = farmPlan("coop")!;
    const keys = (silo: boolean) =>
      farmFixtures(plan, 2, silo, 2).map((f) => f.key);
    expect(keys(false)).not.toContain("int-farm-hopper");
    expect(keys(true)).toContain("int-farm-hopper");
    const perches = farmFixtures(plan, 2, false, 2).filter((f) =>
      f.key.endsWith("perch"),
    );
    expect(perches.map((f) => f.flip)).toEqual([false, true]);
  });

  it("stands the incubator on its tile from the big coop, with an egg's own picture", () => {
    const plan = farmPlan("coop")!;
    const at = (tier: number, egg: boolean) =>
      farmFixtures(plan, tier, false, 2, egg).filter((f) =>
        f.key.includes("incubator"),
      );
    expect(at(0, true)).toEqual([]);
    expect(ART.has("int-farm-incubator")).toBe(true);
    expect(ART.has("int-farm-incubator-egg")).toBe(true);
    for (const tier of [1, 2]) {
      expect(at(tier, false)).toEqual([
        { key: "int-farm-incubator", x: 192, foot: 48, flip: false },
      ]);
      expect(at(tier, true).map((f) => f.key)).toEqual([
        "int-farm-incubator-egg",
      ]);
      // No brace or post behind it.
      expect(farmStrip(plan, tier, 12)).toMatch(/^plain-/);
    }
  });

  it("fills a place for each animal of the building that is in and fed", () => {
    const hen = (fed: boolean, outside = false) =>
      ({ species: "chicken", fed, outside }) as Animal;
    const herd = [
      hen(true),
      hen(true, true),
      hen(false),
      { species: "cow", fed: true, outside: false } as Animal,
    ];
    expect(filledPlaces(herd, "coop", 4)).toBe(1);
    expect(filledPlaces(herd, "barn", 6)).toBe(1);
    expect(filledPlaces([hen(true), hen(true)], "coop", 1)).toBe(1);
  });

  it("lays the trough run with the two hay middles in turn", () => {
    const run = troughRun(benches("barn"), 4, false);
    expect(run.map((t) => t.key.replace("int-farm-trough-", ""))).toEqual([
      "left-hay",
      "mid-hay",
      "mid-hay-b",
      "mid-hay",
      "mid",
      "right",
    ]);
    expect(run[0]).toMatchObject({ x: 48, foot: 48 });
  });

  it("hangs one lantern at every tier, clear of the hopper, its light over the middle of the floor", () => {
    expect(ART.has("int-farm-lantern")).toBe(true);
    for (const id of IDS)
      for (const tier of [0, 1, 2]) {
        const plan = farmPlan(id)!;
        const { x, y, radius } = farmLantern(plan, tier);
        expect(
          plan.fixtures.map((f) => f.piece === "hopper" && f.x),
        ).not.toContain(x);
        expect(farmWindows(plan, tier)).not.toContain(x);
        const floor = shellOf(id, tier);
        const row = [...Array(MAPS[id].width).keys()].filter((c) =>
          floor.pick(c, y)?.base.includes("cobble"),
        );
        const middle = (row[0]! + row.at(-1)!) / 2;
        expect(Math.abs(x - middle), `${id} ${tier}`).toBeLessThan(radius / 3);
      }
  });
});
