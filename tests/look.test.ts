import { describe, expect, it } from "vitest";
import {
  BOOT_COLOURS,
  canStart,
  DEFAULT_LOOK,
  HAIR_STYLES,
  hexToHsv,
  hsvToHex,
  parseLook,
  peopleOf,
  randomLook,
  skinTonesFor,
  startingHair,
  withBody,
} from "../src/core/look";

describe("the player look", () => {
  it("falls back to the default for bad data", () => {
    expect(parseLook(undefined)).toEqual(DEFAULT_LOOK);
    expect(parseLook(7)).toEqual(DEFAULT_LOOK);
    const l = parseLook({
      body: "ogre",
      hair: "red",
      pet: { kind: "cow", coat: 9 },
    });
    expect(l.body).toBe("human-m");
    expect(l.hair).toBe(DEFAULT_LOOK.hair);
    expect(l.pet).toEqual({ kind: "cat", coat: 0 });
  });

  it("keeps a known hairstyle and gives an old save the short one", () => {
    expect(parseLook({ body: "elf-f" }).hairStyle).toBe("short");
    expect(parseLook({ hairStyle: "braids-two" }).hairStyle).toBe("braids-two");
    for (const bad of ["hooded", "", 7, null, {}, "../short"])
      expect(parseLook({ hairStyle: bad }).hairStyle).toBe("short");
  });

  it("starts the two bodies on different hairstyles from the list", () => {
    const ids = HAIR_STYLES.map((s) => s.id);
    expect(new Set(ids).size).toBe(ids.length);
    expect(startingHair("dwarf-f")).not.toBe(startingHair("dwarf-m"));
    for (const b of ["elf-f", "elf-m"] as const)
      expect(ids).toContain(startingHair(b));
  });

  it("trims names to 12 characters and gates OK on name and farm name", () => {
    const l = parseLook({
      name: "  Bartholomew Longname ",
      farmName: " Hill ",
    });
    expect(l.name).toBe("Bartholomew");
    expect(l.name.length).toBeLessThanOrEqual(12);
    expect(l.farmName).toBe("Hill");
    expect(canStart(l)).toBe(true);
    expect(canStart({ ...l, farmName: "  " })).toBe(false);
    expect(canStart(DEFAULT_LOOK)).toBe(false);
  });

  it("keeps skin on the people's list and snaps it to the same index on a body change", () => {
    expect(skinTonesFor("elf-f")).toHaveLength(8);
    const human = { ...DEFAULT_LOOK, skin: skinTonesFor("human-m")[3]! };
    const dwarf = withBody(human, "dwarf-m");
    expect(dwarf.skin).toBe(skinTonesFor("dwarf-m")[3]);
    expect(parseLook({ body: "elf-f", skin: "#f0c8a0" }).skin).toBe(
      skinTonesFor("elf-f")[0],
    );
  });

  it("randomises the look only", () => {
    let n = 0;
    const rand = () => ((n = (n * 7 + 3) % 11) + 0.5) / 11 + 0;
    const base = {
      ...DEFAULT_LOOK,
      name: "A",
      farmName: "B",
      favourite: "pie",
    };
    const r = randomLook(base, rand);
    expect(r.name).toBe("A");
    expect(r.farmName).toBe("B");
    expect(r.favourite).toBe("pie");
    expect(r.pet).toEqual(base.pet);
    expect(skinTonesFor(r.body)).toContain(r.skin);
    expect(peopleOf(r.body)).toBeTruthy();
    expect(BOOT_COLOURS).toContain(r.boots);
    expect(HAIR_STYLES.map((s) => s.id)).toContain(r.hairStyle);
    expect(r.hair).toMatch(/^#[0-9a-f]{6}$/);
  });

  it("converts hsv and hex both ways", () => {
    expect(hsvToHex(hexToHsv("#3f6fb8"))).toBe("#3f6fb8");
    expect(hsvToHex({ h: 0, s: 1, v: 1 })).toBe("#ff0000");
  });
});
