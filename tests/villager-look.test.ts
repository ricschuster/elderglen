import { describe, expect, it } from "vitest";
import { BODY_IDS, type BodyId, CHILD_BODY_IDS } from "../src/core/body";
import { skinTonesFor } from "../src/core/look";
import {
  villagerBody,
  villagerExtraLayers,
  villagerHairPairs,
  villagerLook,
  villagerLooks,
} from "../src/core/villager-look";
import { layerSheets } from "../src/scenes/art-sheets";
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
      skinTonesFor("halfling-f")[0],
    );
  });
  it("draws children on their people's child body (ruling 19)", () => {
    const looks = raw.looks as Record<
      string,
      { body: string; child?: boolean }
    >;
    const kids = villagerLooks().filter((l) => l.child);
    expect(kids.length).toBe(4);
    for (const l of kids) {
      expect(CHILD_BODY_IDS as readonly string[], l.id).toContain(l.body);
      expect(l.body, l.id).toBe(looks[l.id]!.body.replace("-", "-child-"));
    }
    for (const l of villagerLooks().filter((v) => !v.child))
      expect(BODY_IDS as readonly string[], l.id).toContain(l.body);
    expect(villagerBody({ body: "human-m", child: true })).toBe("human-m");
    expect(villagerBody({ body: "halfling-m", child: true })).toBe(
      "halfling-child-m",
    );
  });
  it("resolves the optional accessories and outfit colour", () => {
    expect(villagerLook("dunmar")!.extras).toEqual({
      faceItems: ["glasses-round"],
      facialHair: ["beard-long", "moustache"],
      outfit: { name: "vest", colour: expect.stringMatching(/^#/) },
      tints: { "glasses-round": expect.stringMatching(/^#/) },
    });
    const looks = raw.looks as Record<string, object>;
    const plain = villagerLooks().filter(
      (l) =>
        !["outfitColour", "faceItems", "facialHair"].some(
          (k) => k in looks[l.id]!,
        ),
    );
    expect(plain.length).toBe(villagerLooks().length - 6);
    for (const l of plain) expect(l.extras, l.id).toBeUndefined();
  });
  it("has a sheet for every accessory and garment worn", async () => {
    const layers = villagerExtraLayers();
    expect(await layerSheets(layers)).toHaveLength(layers.length);
  });
  it("lists the body and style pairs once each", () => {
    const pairs = villagerHairPairs().map((p) => `${p.body}/${p.style}`);
    expect(new Set(pairs).size).toBe(pairs.length);
  });
});
