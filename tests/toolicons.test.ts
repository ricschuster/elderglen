import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { TOOLS, toolItemId } from "../src/core/toolitems";
import { MAX_TIER, UPGRADABLE } from "../src/core/upgrades";
import { gradedIconKey, iconKey } from "../src/scenes/art";

const sheet = JSON.parse(
  readFileSync("art/items/items-tools.json", "utf8"),
) as { names: string[] };

describe("tool pictures by grade (#1194)", () => {
  it("every grade of every upgradable tool has its own picture on the sheet", () => {
    for (const tool of UPGRADABLE) {
      const keys = Array.from({ length: MAX_TIER + 1 }, (_, tier) =>
        gradedIconKey(toolItemId(tool), { [tool]: tier }),
      );
      expect(new Set(keys).size, tool).toBe(MAX_TIER + 1);
      for (const key of keys) expect(sheet.names).toContain(key);
    }
  });

  it("a tool without grades, and any other item, keeps its plain picture", () => {
    for (const tool of TOOLS.filter((t) => !UPGRADABLE.some((u) => u === t)))
      expect(gradedIconKey(toolItemId(tool), {})).toBe(
        iconKey(toolItemId(tool)),
      );
    expect(gradedIconKey("copper-ore", { hoe: 4 })).toBe(iconKey("copper-ore"));
  });
});
