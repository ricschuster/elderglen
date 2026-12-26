import { describe, expect, it } from "vitest";
import roomData from "../src/content/interior-rooms.json";
import { maps } from "../src/content/maps";
import { mergeGroups, mergeTags } from "../src/core/labels";
import {
  edgeTagAnchor,
  fadeAlpha,
  hasGlimpseArt,
  hasInteriorArt,
  isWayOut,
  isAlwaysDrawn,
  isEdgeExit,
  isPicturedWay,
  isWayService,
  TAG_FADE_MS,
  TAG_NEAR,
  tagMode,
  tagWanted,
  tileGap,
} from "../src/core/nametags";

describe("name tags (note 119 step 12.5)", () => {
  it("hides only drawn object tags and fades exit tags under the glimpse art", () => {
    expect(tagMode(true, false, true)).toBe("hidden");
    expect(tagMode(true, false, false)).toBe("always");
    expect(tagMode(true, true, false)).toBe("near");
    expect(tagMode(true, true, true)).toBe("near");
    // Other maps, seasons and "Glimpse art off": every tag as before.
    expect(tagMode(false, false, true)).toBe("always");
    expect(tagMode(false, true, false)).toBe("always");
  });

  it("lists the objects drawn with glimpse art", () => {
    for (const id of ["house", "greenhouse", "cave", "coop", "barn"])
      expect(hasGlimpseArt("exit", id)).toBe(true);
    for (const kind of ["bin", "mailbox", "shrine"])
      expect(hasGlimpseArt("service", kind)).toBe(true);
    // Placeholders keep their tags.
    for (const kind of ["furnace", "cart"])
      expect(hasGlimpseArt("service", kind)).toBe(false);
    for (const id of ["forest", "hearthwell"])
      expect(hasGlimpseArt("exit", id)).toBe(false);
    // Kinds and ids do not cross: a "bin" exit is not the bin.
    expect(hasGlimpseArt("exit", "bin")).toBe(false);
  });

  it("shows a near tag within TAG_NEAR tiles, never a hidden one", () => {
    expect(tagWanted("near", 0)).toBe(true);
    expect(tagWanted("near", TAG_NEAR)).toBe(true);
    expect(tagWanted("near", TAG_NEAR + 0.1)).toBe(false);
    expect(tagWanted("hidden", 0)).toBe(false);
    expect(tagWanted("always", 99)).toBe(true);
  });

  it("measures the gap to a tile rectangle as the larger of across and down", () => {
    const r = { x: 79, y: 12, w: 1, h: 5 };
    expect(tileGap({ x: 79.5, y: 14 }, r)).toBe(0);
    expect(tileGap({ x: 77.5, y: 14 }, r)).toBe(1.5);
    expect(tileGap({ x: 77, y: 20 }, r)).toBe(3);
    expect(tileGap({ x: 70, y: 14 }, r)).toBe(9);
  });

  it("finds exits on the map's border", () => {
    expect(isEdgeExit({ x: 79, y: 12, w: 1, h: 5 }, 80, 65)).toBe(true);
    expect(isEdgeExit({ x: 44, y: 0, w: 5, h: 1 }, 80, 65)).toBe(true);
    expect(isEdgeExit({ x: 44, y: 64, w: 5, h: 1 }, 80, 65)).toBe(true);
    // The cave mouth and the cottage door are inside the map.
    expect(isEdgeExit({ x: 38, y: 3, w: 2, h: 1 }, 80, 65)).toBe(false);
    expect(isEdgeExit({ x: 62, y: 11, w: 1, h: 1 }, 80, 65)).toBe(false);
  });

  it("counts the festival's ways as exit tags", () => {
    expect(isWayService("festival")).toBe(true);
    expect(isWayService("festival-leave")).toBe(true);
    expect(isWayService("bin")).toBe(false);
    expect(isWayService("mailbox")).toBe(false);
  });

  it("puts an edge exit's tag in the middle of its path", () => {
    expect(edgeTagAnchor({ x: 79, y: 12, w: 1, h: 5 }, 0.5)).toEqual({
      x: 79.5,
      y: 14.75,
    });
    expect(edgeTagAnchor({ x: 44, y: 64, w: 5, h: 1 }, 0)).toEqual({
      x: 46.5,
      y: 64.5,
    });
  });

  it("fades in and out over TAG_FADE_MS and stays within 0 and 1", () => {
    expect(fadeAlpha(0, true, TAG_FADE_MS / 2)).toBeCloseTo(0.5);
    expect(fadeAlpha(0.5, true, TAG_FADE_MS)).toBe(1);
    expect(fadeAlpha(1, false, TAG_FADE_MS / 4)).toBeCloseTo(0.75);
    expect(fadeAlpha(0.2, false, TAG_FADE_MS)).toBe(0);
    expect(fadeAlpha(0.3, true, -5)).toBe(0.3);
  });

  it("keeps mergeTags as the mean of each mergeGroups group", () => {
    const tags = [
      { x: 0, y: 0, text: "Stall" },
      { x: 16, y: 0, text: "Stall" },
      { x: 200, y: 0, text: "Stall" },
      { x: 8, y: 0, text: "Bin" },
    ];
    expect(mergeGroups(tags, 32)).toEqual([[0, 1], [2], [3]]);
    expect(mergeTags(tags, 32)).toEqual([
      { x: 8, y: 0, text: "Stall" },
      { x: 200, y: 0, text: "Stall" },
      { x: 8, y: 0, text: "Bin" },
    ]);
  });
});

describe("isAlwaysDrawn", () => {
  it("hides the weather glass tag everywhere, not the placeholders", () => {
    expect(isAlwaysDrawn("weather-glass")).toBe(true);
    expect(isAlwaysDrawn("bin")).toBe(false);
  });
});

describe("ways out of doors in a picture of their own (note 147 M4)", () => {
  it("fades the ferry's and the broken footbridge's tags in near the player", () => {
    expect(isPicturedWay("exit", "ferry")).toBe(true);
    expect(isPicturedWay("service", "tide-bridge")).toBe(true);
    expect(isPicturedWay("exit", "elf")).toBe(false);
    const delta = maps.get("delta");
    expect(delta.exits.some((e) => e.id === "ferry")).toBe(true);
  });
});

describe("furnished interiors (note 142 F1)", () => {
  it("hides the tags of the counters, troughs and ladder drawn there", () => {
    for (const kind of ["fisher-shop", "barn-bench", "coop-bench", "shop"])
      expect(hasInteriorArt("service", kind)).toBe(true);
    for (const id of ["loft", "rooms"])
      expect(hasInteriorArt("exit", id)).toBe(true);
  });

  it("covers every counter and inner door the maps with a room plan hold", () => {
    const missing: string[] = [];
    for (const id of Object.keys(roomData.maps)) {
      const map = maps.get(id);
      for (const s of map.services)
        if (!hasInteriorArt("service", s.kind)) missing.push(`${id} ${s.kind}`);
      for (const e of map.exits)
        if (!isWayOut(e.id) && !hasInteriorArt("exit", e.id))
          missing.push(`${id} ${e.id}`);
    }
    expect(missing).toEqual([]);
  });

  it("keeps the way out's tag, near the player", () => {
    expect(isWayOut("door")).toBe(true);
    expect(hasInteriorArt("exit", "door")).toBe(false);
    expect(tagMode(true, isWayOut("door"), false)).toBe("near");
  });
});
