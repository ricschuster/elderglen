import "../src/core/items";
import { describe, expect, it } from "vitest";
import fs from "node:fs";
import fish from "../src/content/fish.json";
import items from "../src/content/item-table.json";
import pots from "../src/content/pots.json";
import { FISH_IDS, fishKey } from "../src/scenes/art-fish";
import { GOOD_IDS, goodKey } from "../src/scenes/art-goods";
import { SHELL_IDS, shellKey } from "../src/scenes/art-shell";

/** Every key named by the item sheets' name files (note 115 step 2). */
function itemKeys(): Set<string> {
  const out = new Set<string>();
  for (const f of fs.readdirSync("art/items"))
    if (f.endsWith(".json"))
      for (const n of JSON.parse(fs.readFileSync(`art/items/${f}`, "utf8"))
        .names)
        out.add(n);
  return out;
}

describe("fish, shellfish and goods pictures", () => {
  it("has a fish id for every fish and none for a missing one", () => {
    expect([...FISH_IDS].sort()).toEqual(fish.map((f) => f.id).sort());
  });

  it("has a shell id for every shellfish and none for a missing one", () => {
    expect([...SHELL_IDS].sort()).toEqual(pots.catches.map((c) => c.id).sort());
  });

  it("uses only real items for the goods", () => {
    const ids = new Set(items.map((i) => i.id));
    for (const id of GOOD_IDS) expect(ids.has(id), id).toBe(true);
  });

  it("finds every key in an item sheet's name file", () => {
    const keys = itemKeys();
    for (const id of FISH_IDS) expect(keys.has(fishKey(id)), id).toBe(true);
    for (const id of SHELL_IDS) expect(keys.has(shellKey(id)), id).toBe(true);
    for (const id of GOOD_IDS) expect(keys.has(goodKey(id)), id).toBe(true);
  });
});
