import { withArticle } from "../src/core/itemwords";
import { goalView } from "../src/core/journal";
import { hallGoals, HALL_SPOT, HALL_WAY } from "../src/core/goals";
import { describe, expect, it } from "vitest";
import { dateOf } from "../src/core/calendar";
import { keeperBehind, talksAcross } from "../src/core/counters";
import { plainLine } from "../src/core/dialoguepages";
import { iconWords } from "../src/core/hudpanel";
import { maps } from "../src/content/maps";
import { serviceThere } from "../src/core/presence";
import { newGame } from "../src/core/save";
import { signpostText } from "../src/core/signposts";

describe("signposts", () => {
  it("say where the ways lead", () => {
    const farm = maps.get("farm")!;
    const post = farm.scenery.find((m) => m.art === "signpost")!;
    const text = signpostText(farm, post.x, post.y)!;
    expect(text).toBe("North: Forest.  East: Hearthwell.  South: River delta.");
    expect(signpostText(farm, post.x + 3, post.y)).toBeUndefined();
  });
});

describe("places with nothing drawn", () => {
  it("are there only while they can be used", () => {
    const g = newGame();
    g.weather = "sunny";
    expect(serviceThere(g, "cart", "cart-farm")).toBe(false);
    expect(serviceThere(g, "rain-seller", "rain-seller-stall")).toBe(false);
    expect(serviceThere(g, "bin", "bin")).toBe(true);
    g.flags = [...(g.flags ?? []), "carts-running"];
    expect(serviceThere(g, "cart", "cart-farm")).toBe(true);
    expect(serviceThere(g, "cart", "cart-mine")).toBe(false);
  });
});

describe("talking across a counter", () => {
  const at = { x: 5, y: 5 };
  const keeper = { x: 5, y: 3 };

  it("finds who stands behind it, and only behind", () => {
    expect(keeperBehind([keeper], at, "up")).toBe(keeper);
    expect(keeperBehind([keeper], at, "down")).toBeUndefined();
    expect(keeperBehind([{ x: 5, y: 2 }], at, "up")).toBeUndefined();
    expect(keeperBehind([{ x: 6, y: 4 }, keeper], at, "up")).toBe(keeper);
  });

  it("is for counters with no screen of their own", () => {
    expect(talksAcross("counter-inn")).toBe(true);
    expect(talksAcross("counter-library")).toBe(false);
    expect(talksAcross("shop")).toBe(false);
  });
});

describe("small words", () => {
  it("gives a short notice no gilded letter", () => {
    const text = "The general store opens at 9:00.";
    expect(plainLine("", undefined, text, 60)?.initial).toBe("");
    expect(plainLine("Hester", undefined, text, 60)).toBeUndefined();
    expect(plainLine("", undefined, text, 20)).toBeUndefined();
    expect(plainLine("", undefined, "a\nb", 60)).toBeUndefined();
  });

  it("names the clock panel's pictures", () => {
    expect(iconWords("weather", 1, "rainy")).toBe("Rain");
    expect(iconWords("season", 1, "sunny").toLowerCase()).toBe(
      dateOf(1).season,
    );
  });
});

describe("finding the hall again", () => {
  it("stands on both of Hearthwell's signposts, and on the farm's not", () => {
    const village = maps.get("hearthwell");
    for (const [x, y] of [
      [106, 64],
      [27, 66],
    ] as const)
      expect(signpostText(village, x, y)).toContain("Village hall: over");
    const farm = maps.get("farm");
    const post = farm.scenery.find((m) => m.art === "signpost")!;
    expect(signpostText(farm, post.x, post.y)).not.toContain("Village hall:");
  });

  it("is told by every hall goal that ends in the hall", () => {
    const g = newGame();
    g.goals.beginner = false;
    g.inventory.add("dandelion");
    const goal = hallGoals(g).find((o) => o.line.includes("to the hall"))!;
    expect(goal.spot).toBe(HALL_SPOT);
    expect(goal.how[0]).toBe(HALL_WAY);
    const text = goalView(g, [goal], new Set([goal.id])).map((l) => l.text);
    expect(text.some((t) => t.includes(`Where: ${HALL_SPOT}`))).toBe(true);
  });
});

describe("a name with its article", () => {
  it("says an iron bar and a copper bar", () => {
    expect(withArticle("iron bar")).toBe("an iron bar");
    expect(withArticle("copper bar")).toBe("a copper bar");
    expect(withArticle("Eel")).toBe("an Eel");
  });
});
