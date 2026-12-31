import { existsSync, readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { BODY_IDS } from "../src/core/body";
import {
  bodyLayers,
  FACE_ITEMS,
  FACIAL_HAIR,
  type FacialHair,
} from "../src/scenes/art-body";
import { artSheets } from "../src/scenes/art-sheets";

// Note 121, package A2: six facial hair items on every body, one slot apart from the face
// item, on the hair ramp, exported but not loaded at boot (the picker package loads one).
const BODIES = [...BODY_IDS, "halfling-child-m", "halfling-child-f"];
const sheet = (b: string, id: string) =>
  `art/people/${b}/people-${b}-acc-${id}`;

describe("people facial hair", () => {
  it("has the six items of the note and the villager's thin sideburns", () => {
    expect([...FACIAL_HAIR]).toEqual([
      "stubble",
      "moustache",
      "beard-short",
      "beard-long",
      "beard-braided",
      "sideburns",
      "sideburns-thin",
    ]);
    for (const id of FACIAL_HAIR) expect(id in FACE_ITEMS).toBe(false);
  });
  it("exports every item on every body, loaded at boot on none", () => {
    for (const b of BODIES)
      for (const id of FACIAL_HAIR)
        expect(existsSync(`${sheet(b, id)}.png`), `${b} ${id}`).toBe(true);
    const names = artSheets().map((s) => s.name);
    expect(names.filter((n) => n.includes("-acc-"))).toEqual([]);
  });
  it("is on the hair ramp, so the game recolours it to the hair colour", () => {
    const hair = JSON.parse(
      readFileSync(
        "art/people/human-m/people-human-m-hair-short-front.json",
        "utf8",
      ),
    ) as { ramp: string; tones: string[] };
    for (const b of BODIES)
      for (const id of FACIAL_HAIR) {
        const j = JSON.parse(readFileSync(`${sheet(b, id)}.json`, "utf8")) as {
          ramp: string;
          tones: string[];
          names: string[];
        };
        expect(j.ramp, `${b} ${id}`).toBe(hair.ramp);
        expect(j.tones).toEqual(hair.tones);
        expect(j.names).toHaveLength(12);
      }
  });
  it("sits over the shirt and under the hair front, apart from the face item", () => {
    for (const id of FACIAL_HAIR) {
      const layers = bodyLayers("bob", undefined, id as FacialHair);
      const i = layers.indexOf(`acc-${id}`);
      expect(i).toBeGreaterThan(layers.indexOf("shirt"));
      expect(i).toBeLessThan(layers.indexOf("hair-bob-front"));
    }
    const both = bodyLayers("bob", "freckles", "beard-short");
    expect(both.indexOf("acc-freckles")).toBeLessThan(
      both.indexOf("acc-beard-short"),
    );
    const glasses = bodyLayers("bob", "glasses-round", "beard-short");
    expect(glasses.indexOf("acc-glasses-round")).toBeGreaterThan(
      glasses.indexOf("acc-beard-short"),
    );
    expect(bodyLayers("bob")).not.toContain("acc-beard-short");
  });
});
