import { describe, expect, it } from "vitest";
import { hallGoals } from "../src/core/goals";
import { prospect } from "../src/core/goods";
import { newGame } from "../src/core/save";

/** A farm on spring 2 that knows the hall, with only these wild goods lying out. */
function farm(out: { area?: string; id: string }[]) {
  const g = newGame();
  g.goals.beginner = false;
  g.forage.load([]);
  for (const w of Object.values(g.areas)) w.forage.load([]);
  for (const { area, id } of out)
    (area ? g.areas[area]!.forage : g.forage).load([{ x: 10, y: 10, id }]);
  return g;
}
const line = (g: ReturnType<typeof farm>) =>
  hallGoals(g).find((o) => o.bundle === "spring-foraging")!;

describe("the wild good a goal asks for", () => {
  it("is one that lies out today, where it lies, with its picture", () => {
    const g = farm([{ area: "forest", id: "dandelion" }]);
    const goal = line(g);
    expect(goal.line).toContain("find a dandelion");
    expect(goal.where).toBe("forest");
    expect(goal.item).toBe("dandelion");
  });
  it("is looked for on the farm first", () => {
    const g = farm([{ area: "forest", id: "dandelion" }, { id: "dandelion" }]);
    expect(prospect(g, "dandelion").place).toBe("farm");
  });
  it("comes after other plans when it lies nowhere today", () => {
    const out = farm([{ area: "forest", id: "horseradish" }]);
    expect(prospect(out, "horseradish").outToday).toBe(true);
    expect(line(out).line).toContain("horseradish");
    expect(line(out).score).toBeGreaterThan(line(farm([])).score);
    expect(prospect(farm([]), "horseradish").luck).toBe(true);
  });
  it("still names one when nothing lies out", () => {
    expect(line(farm([])).line).toContain("find ");
  });
});
