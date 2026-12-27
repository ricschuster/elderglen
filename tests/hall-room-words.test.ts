import { describe, expect, it } from "vitest";
import { hallGoals } from "../src/core/goals";
import { roomsWanting, roomUntouched, roomWords } from "../src/core/hallwants";
import { newGame } from "../src/core/save";

describe("the hall's scrolls", () => {
  it("say which room they are, and which is not open yet", () => {
    const g = newGame();
    expect(roomWords(g, "foragers-shelf")).toBe("Look at the Foragers' Shelf");
    expect(roomWords(g, "water-room")).toBe("Water room: not ready yet");
  });
  it("offer to take what is in the pack", () => {
    const g = newGame();
    expect(roomsWanting(g)).toEqual([]);
    g.inventory.add("dandelion");
    expect(roomsWanting(g)).toEqual(["foragers-shelf"]);
    expect(roomWords(g, "foragers-shelf")).toBe(
      "Hand in at the Foragers' Shelf",
    );
    expect(roomUntouched(g, "foragers-shelf")).toBe(true);
    g.hall.handIn(g.inventory, g, "spring-foraging", "dandelion");
    expect(roomUntouched(g, "foragers-shelf")).toBe(false);
    expect(roomsWanting(g)).toEqual([]);
  });
  it("are named by the goal once the player is inside", () => {
    const g = newGame();
    g.goals.beginner = false;
    g.inventory.add("dandelion");
    const goal = hallGoals(g).find((o) => o.bundle === "spring-foraging")!;
    expect(goal.line).toMatch(/to the hall$/);
    expect(goal.inHall).toMatch(/to the Foragers' Shelf$/);
  });
});
