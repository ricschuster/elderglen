import { describe, expect, it } from "vitest";
import { CAVE_MARK } from "../src/core/cave";
import { noteFarmCall } from "../src/core/guides";
import { petArrivesNow } from "../src/core/pet";
import { newGame } from "../src/core/save";

/** Three callers stood at the door on one morning (note 148, player m2). */
describe("one caller a morning", () => {
  const morning = () => {
    const g = newGame();
    g.day.clock.day = 5;
    g.weather = "sunny";
    return g;
  };

  it("brings the pet on a dry morning with no other caller", () => {
    expect(petArrivesNow(morning())).toBe(true);
  });

  it("keeps the pet for another day when the cave is asked about", () => {
    const g = morning();
    g.cave.addEarnings(CAVE_MARK, 4);
    expect(g.cave.due(5)).toBe(true);
    expect(petArrivesNow(g)).toBe(false);
  });

  it("keeps the pet for another day after a guide has called", () => {
    const g = morning();
    g.story.guides = { farmDay: 0 };
    noteFarmCall(g);
    expect(petArrivesNow(g)).toBe(false);
  });
});
