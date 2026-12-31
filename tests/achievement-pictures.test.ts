import { describe, expect, it } from "vitest";
import { ACHIEVEMENTS, GOAL_PICTURE } from "../src/core/achievements";
import { itemById } from "../src/core/items";
import { MARKS } from "../src/core/marks";

describe("achievement badges", () => {
  it("names a real item or mark for every goal picture", () => {
    for (const { mark, item } of Object.values(GOAL_PICTURE)) {
      if (item) expect(itemById(item), item).toBeDefined();
      if (mark) expect(MARKS).toContain(mark);
    }
    for (const a of ACHIEVEMENTS)
      expect(GOAL_PICTURE[a.kind], a.kind).toBeDefined();
  });
});
