import { describe, expect, it } from "vitest";
import { newGame } from "../src/core/save";
import {
  clearFarmLitter,
  debugSearch,
  finishBundle,
  growPack,
  raiseSkill,
  setHearts,
  setToolTier,
} from "../src/core/debugedit";
import { allItems } from "../src/core/items";

describe("debug search", () => {
  it("looks in every group by name or id, all words", () => {
    const found = debugSearch(allItems(), "parsnip seed", "Fruit");
    expect(found.map((i) => i.id)).toContain("parsnip-seed");
    expect(found.map((i) => i.id)).not.toContain("parsnip");
  });

  it("filters by group with no words", () => {
    const found = debugSearch(allItems(), " ", "Fruit");
    expect(found.length).toBeGreaterThan(0);
    expect(found.every((i) => i.group === "Fruit")).toBe(true);
  });
});

describe("debug edits", () => {
  it("sets a tool grade within the list", () => {
    const g = newGame();
    setToolTier(g, "axe", 99);
    expect(g.toolTiers.axe).toBe(4);
    setToolTier(g, "axe", -1);
    expect(g.toolTiers.axe).toBe(0);
  });

  it("grows the pack up to the biggest", () => {
    const g = newGame();
    expect(growPack(g)).toBe(true);
    expect(growPack(g)).toBe(true);
    expect(growPack(g)).toBe(false);
    expect(g.inventory.size).toBe(36);
  });

  it("sets hearts up and down, with the bouquet past 8", () => {
    const g = newGame();
    setHearts(g, "linnet", 10);
    expect(g.friendship.hearts("linnet")).toBe(10);
    setHearts(g, "linnet", 3);
    expect(g.friendship.hearts("linnet")).toBe(3);
    g.friendship.talk("linnet", 1);
    g.friendship.resetLimits("linnet");
    expect(g.friendship.talkedOn("linnet", 1)).toBe(false);
  });

  it("raises a skill one level", () => {
    const g = newGame();
    raiseSkill(g, "mining");
    expect(g.skills.level("mining")).toBe(g.skills.level("fishing") + 1);
  });

  it("clears the farm litter and finishes an open bundle", () => {
    const g = newGame();
    expect(clearFarmLitter(g)).toBeGreaterThan(0);
    expect(clearFarmLitter(g)).toBe(0);
    const open = g.hall.bundles.find((b) => b.room === g.hall.rooms[0]!.id)!;
    expect(finishBundle(g, open.id)).toBeUndefined();
    expect(g.hall.complete(open.id)).toBe(true);
  });
});
