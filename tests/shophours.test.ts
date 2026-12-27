import { describe, expect, it } from "vitest";
import { GOALS } from "../src/core/goals";
import { newGame } from "../src/core/save";
import { maps } from "../src/content/maps";
import {
  counterShutLine,
  doorShutLine,
  shopDoor,
  shopDoorOpen,
} from "../src/core/shophours";

const at = (h: number) => h * 60;
// Day 1 is Mon spring 1. Spring 21 (day 21) is a Sun with a noon to 6 pm festival.
function when(day: number, h: number, weather: "sunny" | "rainy" = "sunny") {
  const g = newGame();
  g.day.clock.day = day;
  g.day.clock.minutes = at(h);
  g.weather = weather;
  return g;
}

describe("counter hours", () => {
  it("opens the general store counter in the day and shuts it before and after", () => {
    expect(counterShutLine(when(1, 10), "general-store", "shop")).toBe("");
    expect(counterShutLine(when(1, 7), "general-store", "shop")).toMatch(
      /opens at 9:00 am/,
    );
    expect(counterShutLine(when(1, 18), "general-store", "shop")).toMatch(
      /Only the door is open/,
    );
    expect(counterShutLine(when(1, 22), "general-store", "shop")).toMatch(
      /shut for the day/,
    );
  });

  it("shuts a counter on its closed weekday and opens some in rain", () => {
    // Wed is day 3: the store is closed, the sawmill (Tue, day 2) opens in rain.
    expect(counterShutLine(when(3, 10), "general-store", "shop")).toMatch(
      /shut today/,
    );
    expect(counterShutLine(when(2, 10), "sawmill", "carpenter")).toMatch(
      /shut today/,
    );
    expect(counterShutLine(when(2, 10, "rainy"), "sawmill", "carpenter")).toBe(
      "",
    );
  });

  it("shuts every shop during festival hours", () => {
    expect(counterShutLine(when(21, 11), "library", "counter-library")).toBe(
      "",
    );
    expect(counterShutLine(when(21, 13), "library", "counter-library")).toMatch(
      /shut for the/,
    );
  });

  it("keeps no hours for a counter that has none listed", () => {
    expect(counterShutLine(when(1, 3), "hall", "hall")).toBe("");
  });

  it("keeps the forge open daily and long", () => {
    expect(counterShutLine(when(3, 12), "forge", "smith")).toBe("");
    expect(counterShutLine(when(1, 20), "forge", "smith")).not.toBe("");
  });
});

describe("shop doors", () => {
  it("lock a Hearthwell shop door outside its door hours only", () => {
    expect(doorShutLine(when(1, 18), "hearthwell", "general-store")).toBe("");
    expect(doorShutLine(when(1, 22), "hearthwell", "general-store")).toMatch(
      /shut for the day/,
    );
    expect(doorShutLine(when(1, 7), "hearthwell", "general-store")).toMatch(
      /opens at/,
    );
    expect(doorShutLine(when(3, 12), "hearthwell", "general-store")).toMatch(
      /shut today/,
    );
    expect(doorShutLine(when(1, 22), "hearthwell", "somewhere-else")).toBe("");
  });

  // Day 1 is a Monday: the farmstead is closed Mondays, the fisher Saturdays.
  const OUTLYING = [
    // map, exit, hours: counter opens, door closes, a closed weekday (day number)
    ["delta", "fisher", 9, 17, 6],
    ["forest", "farmstead", 9, 18, 1],
    ["delta", "elf", 10, 20, undefined],
    ["mountain", "forge", 9, 20, undefined],
  ] as const;

  it.each(OUTLYING)(
    "lock the outlying %s %s door by its hours",
    (map, exit, open, doorClose, closedDay) => {
      const day = closedDay === 1 ? 2 : 1;
      expect(doorShutLine(when(day, open + 1), map, exit)).toBe("");
      expect(shopDoorOpen(when(day, open + 1), map, exit)).toBe(true);
      expect(doorShutLine(when(day, open - 2), map, exit)).toMatch(/opens at/);
      expect(shopDoorOpen(when(day, open - 2), map, exit)).toBe(false);
      expect(doorShutLine(when(day, doorClose + 1), map, exit)).toMatch(
        /shut for the day/,
      );
      if (closedDay !== undefined) {
        const d = closedDay;
        expect(doorShutLine(when(d, open + 1), map, exit)).toMatch(
          /shut today/,
        );
      }
    },
  );

  it("keeps the door open after the counter, until the door time", () => {
    expect(shopDoorOpen(when(1, 19.5), "mountain", "forge")).toBe(true);
    expect(doorShutLine(when(1, 19.5), "mountain", "forge")).toBe("");
    expect(shopDoorOpen(when(1, 20.5), "mountain", "forge")).toBe(false);
  });

  it("treats exits that are not shop doors as plain doors", () => {
    expect(shopDoorOpen(when(1, 12), "farm", "barn")).toBeUndefined();
    expect(shopDoorOpen(when(1, 12), "delta", "farm")).toBeUndefined();
    expect(doorShutLine(when(1, 3), "farm", "farmhouse")).toBe("");
    expect(shopDoorOpen(when(1, 12), "hearthwell", "general-store")).toBe(true);
  });

  it("puts every shop door on an exit that exists", () => {
    for (const [map, exit] of OUTLYING)
      expect(
        maps.get(map).exits.some((e) => e.id === exit),
        `${map}:${exit}`,
      ).toBe(true);
  });

  it("leaves each shop door tile steppable, so an open door is walked onto", () => {
    for (const [map, exit] of OUTLYING) {
      const m = maps.get(map);
      const e = m.exits.find((x) => x.id === exit)!;
      expect(m.isBlocked(e.x, e.y), `${map}:${exit}`).toBe(false);
    }
  });
});

describe("the way to a shop (note 148)", () => {
  it("knows the front door of every shop a goal sends the player to", () => {
    const shops = GOALS.flatMap((g) => g.shop ?? []);
    expect(shops.length).toBeGreaterThan(0);
    for (const shop of shops) {
      const door = shopDoor(shop)!;
      const ids = maps.get(door.map).exits.map((e) => e.id);
      expect(ids, shop).toContain(door.exit);
    }
    expect(shopDoor("no-such-shop")).toBeUndefined();
  });
});
