import { describe, expect, it } from "vitest";
import { BODY_IDS, type BodyId } from "../src/core/body";
import { skinTonesFor } from "../src/core/look";
import {
  villagerHairPairs,
  villagerLook,
  villagerLooks,
} from "../src/core/villager-look";
import villagers from "../src/content/villagers.json";
import raw from "../src/content/villager-looks.json";

describe("villager looks", () => {
  it("gives every villager a look", () => {
    for (const v of villagers.villagers)
      expect(villagerLook(v.id), v.id).toBeDefined();
    expect(villagerLooks().length).toBe(villagers.villagers.length);
  });
  it("uses a valid body, skin index and colours", () => {
    const looks = raw.looks as Record<string, { body: string; skin: number }>;
    for (const [id, l] of Object.entries(looks)) {
      expect(BODY_IDS as readonly string[], id).toContain(l.body);
      expect(l.skin, id).toBeGreaterThanOrEqual(0);
      expect(l.skin, id).toBeLessThan(skinTonesFor(l.body as BodyId).length);
    }
    for (const l of villagerLooks())
      for (const c of Object.values(l.colours))
        expect(c).toMatch(/^#[0-9a-f]{6}$/i);
  });
  it("resolves the skin hex from the index", () => {
    expect(villagerLook("odette")!.colours.skin).toBe(
      skinTonesFor("halfling-f")[1],
    );
  });
  it("lists the body and style pairs once each", () => {
    const pairs = villagerHairPairs().map((p) => `${p.body}/${p.style}`);
    expect(new Set(pairs).size).toBe(pairs.length);
  });
});
