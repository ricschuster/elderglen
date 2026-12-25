import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { ACTIONS, keyLabel } from "../src/core/bindings";

const text = JSON.parse(readFileSync("docs/wiki-text/howto.json", "utf8")) as {
  keys: Record<string, string>;
};

describe("the wiki's How to play page", () => {
  it("names the keys the game starts with", () => {
    for (const [id, label] of Object.entries(text.keys))
      expect(keyLabel(ACTIONS.find((b) => b.id === id)!.key)).toBe(label);
  });
});
