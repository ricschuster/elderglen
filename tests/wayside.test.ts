import { describe, expect, it } from "vitest";
import { FARM_TYPES } from "../src/core/farmtypes";
import { maps } from "../src/content/maps";
import { startGame } from "../src/core/toolbar";
import { sleep } from "../src/core/sleep";
import { fillBundle } from "./hall-helpers";
import { layWayside, WAYSIDE_DAYS, waysideGoods } from "../src/core/wayside";

const near = (g: ReturnType<typeof startGame>, id: string) => {
  const map = maps.get(id);
  const gate = map.exits.find((e) => e.id === "hearthwell")!;
  return [...g.forage.each()].filter(
    (s) => Math.max(Math.abs(s.x - gate.x), Math.abs(s.y - gate.y)) <= 13,
  );
};

describe("wild goods by the gate in the first days (note 148)", () => {
  it.each(FARM_TYPES.map((t) => [t.id, t.map] as const))(
    "lie there each morning on the %s farm",
    (id, map) => {
      const g = startGame(id, () => 0.5);
      layWayside(g, maps.get(map));
      for (let day = 1; day <= WAYSIDE_DAYS; day++) {
        expect(g.day.clock.day).toBe(day);
        const ids = near(g, map).map((s) => s.id);
        for (const good of waysideGoods(day)) expect(ids).toContain(good);
        sleep(g, maps.get(map).forageSpots, () => 0.5, maps.get(map));
      }
    },
  );

  it("stop once the spring shelf is full, and after the first days", () => {
    const map = maps.get(FARM_TYPES[0]!.map);
    const full = startGame(FARM_TYPES[0]!.id, () => 0.5);
    const { hall, inventory } = full;
    fillBundle(
      hall,
      inventory,
      full,
      hall.bundles.find((x) => x.id === "spring-foraging")!,
    );
    expect(full.hall.complete("spring-foraging")).toBe(true);
    layWayside(full, map);
    expect(full.forage.count).toBe(0);
    const late = startGame(FARM_TYPES[0]!.id, () => 0.5);
    late.day.clock.day = WAYSIDE_DAYS + 1;
    layWayside(late, map);
    expect(late.forage.count).toBe(0);
  });
});
