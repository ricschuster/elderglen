import { describe, expect, it } from "vitest";
import {
  BOULDER_LOOKS,
  BRANCH_LOOKS,
  PEBBLE_LOOKS,
  clutterOffset,
  OFFSET_ACROSS,
  OFFSET_UP,
  mailboxLookKey,
  STONE_LOOKS,
  stoneLookKey,
  TWIG_LOOKS,
  twigLookKey,
  WEED_LOOKS,
  GRASS_LOOKS,
  GRASS_STANCES,
  grassLookKey,
  weedLookKey,
} from "../src/core/clutterlook";
import objectSheet from "../art/objects/objects-spring.json";
import tallGrassSheet from "../art/objects/tallgrass-spring.json";
import { maps } from "../src/content/maps";
import { newGame } from "../src/core/save";

// Note 119 step 10.6: field stones and weeds draw one of a few pictures, chosen by a
// stable hash of the tile, with a small look-only offset; the stone field is clumped
// and some of its stones are marked as boulders.

const tiles: [number, number][] = [];
for (let y = 0; y < 40; y++) for (let x = 0; x < 40; x++) tiles.push([x, y]);

describe("clutter looks", () => {
  it("picks the same picture and offset for a tile every time", () => {
    for (const [x, y] of tiles.slice(0, 200)) {
      expect(stoneLookKey(x, y, false, "spring")).toBe(
        stoneLookKey(x, y, false, "spring"),
      );
      expect(weedLookKey(x, y, "spring")).toBe(weedLookKey(x, y, "spring"));
      expect(clutterOffset(x, y)).toEqual(clutterOffset(x, y));
    }
  });

  it("uses every picture, from the sheet's names", () => {
    const stones = new Set(
      tiles.map(([x, y]) => stoneLookKey(x, y, false, "spring")),
    );
    const boulders = new Set(
      tiles.map(([x, y]) => stoneLookKey(x, y, true, "spring")),
    );
    const weeds = new Set(tiles.map(([x, y]) => weedLookKey(x, y, "spring")));
    expect([...stones].sort()).toEqual(
      [...STONE_LOOKS, ...PEBBLE_LOOKS]
        .map((l) => `rock-stone-spring-${l}`)
        .sort(),
    );
    expect([...boulders].sort()).toEqual(
      BOULDER_LOOKS.map((l) => `rock-boulder-spring-${l}`),
    );
    expect([...weeds].sort()).toEqual(
      WEED_LOOKS.map((l) => `weed-spring-${l}`),
    );
  });

  it("picks a tall grass picture by tile (note 120 W2): stable, every one used", () => {
    const grass = tiles.map(([x, y]) => grassLookKey(x, y, "winter"));
    expect(grass).toEqual(tiles.map(([x, y]) => grassLookKey(x, y, "winter")));
    expect([...new Set(grass)].sort()).toEqual(
      GRASS_LOOKS.flatMap((l) =>
        [...Array(GRASS_STANCES).keys()].map(
          (k) => `grass-winter-${l}${k + 1}`,
        ),
      ),
    );
    expect(tallGrassSheet.names).toEqual(
      [...new Set(grass)].sort().map((n) => n.replace("winter", "spring")),
    );
  });

  it("picks a twig picture by tile (step 11.8a): stable, every one used, not following the weed", () => {
    const twigs = tiles.map(([x, y]) => twigLookKey(x, y, "spring"));
    expect(twigs).toEqual(tiles.map(([x, y]) => twigLookKey(x, y, "spring")));
    expect([...new Set(twigs)].sort()).toEqual(
      [...TWIG_LOOKS, ...BRANCH_LOOKS].map((l) => `twig-spring-${l}`).sort(),
    );
    const same = tiles.filter(
      ([x, y]) =>
        twigLookKey(x, y, "s").slice(-1) === weedLookKey(x, y, "s").slice(-1),
    ).length;
    expect(same / tiles.length).toBeLessThan(0.4);
  });

  it("mixes pebble clusters into the small stones (step 12.13): old keys stay, more where crowded", () => {
    const share = (crowded: boolean) =>
      tiles.filter(([x, y]) =>
        stoneLookKey(x, y, false, "spring", crowded).includes("pebbles"),
      ).length / tiles.length;
    expect(share(false)).toBeGreaterThan(0.15);
    expect(share(false)).toBeLessThan(0.25);
    expect(share(true)).toBeGreaterThan(0.3);
    expect(share(true)).toBeLessThan(0.4);
    // Stable per tile, every cluster used, and a tile that keeps a stone keeps its picture.
    for (const [x, y] of tiles.slice(0, 200))
      expect(stoneLookKey(x, y, false, "spring", true)).toBe(
        stoneLookKey(x, y, false, "spring", true),
      );
    const kept = tiles.filter(
      ([x, y]) => !stoneLookKey(x, y, false, "spring").includes("pebbles"),
    );
    expect(
      new Set(kept.map(([x, y]) => stoneLookKey(x, y, false, "spring"))).size,
    ).toBe(STONE_LOOKS.length);
    // Open ground and crowded ground draw the same picture wherever both keep a stone.
    for (const [x, y] of kept)
      if (!stoneLookKey(x, y, false, "spring", true).includes("pebbles"))
        expect(stoneLookKey(x, y, false, "spring", true)).toBe(
          stoneLookKey(x, y, false, "spring"),
        );
    // Boulders never turn into pebbles.
    expect(stoneLookKey(3, 4, true, "spring", true)).toMatch(/boulder/);
  });

  it("mixes fallen branches into the twigs (step 12.13): about a third near trees", () => {
    const share = (wooded: boolean) =>
      tiles.filter(([x, y]) =>
        twigLookKey(x, y, "spring", wooded).includes("branch"),
      ).length / tiles.length;
    expect(share(false)).toBeGreaterThan(0.25);
    expect(share(false)).toBeLessThan(0.35);
    expect(share(true)).toBeGreaterThan(0.4);
    expect(share(true)).toBeLessThan(0.5);
    for (const [x, y] of tiles.slice(0, 200))
      expect(twigLookKey(x, y, "spring", true)).toBe(
        twigLookKey(x, y, "spring", true),
      );
  });

  it("finds every picture key in the exported objects sheet", () => {
    const names = new Set(objectSheet.names);
    for (const l of PEBBLE_LOOKS)
      expect(names.has(`rock-stone-spring-${l}`)).toBe(true);
    for (const l of BRANCH_LOOKS)
      expect(names.has(`twig-spring-${l}`)).toBe(true);
    for (const [x, y] of tiles.slice(0, 100)) {
      expect(names.has(twigLookKey(x, y, "spring"))).toBe(true);
      expect(names.has(stoneLookKey(x, y, true, "spring"))).toBe(true);
    }
    expect(names.has(mailboxLookKey(false, "spring"))).toBe(true);
    expect(names.has(mailboxLookKey(true, "spring"))).toBe(true);
  });

  it("keeps the offset small, whole pixels, never below the tile", () => {
    const seen = new Set<string>();
    for (const [x, y] of tiles) {
      const { dx, dy } = clutterOffset(x, y);
      expect(Number.isInteger(dx) && Number.isInteger(dy)).toBe(true);
      expect(Math.abs(dx)).toBeLessThanOrEqual(OFFSET_ACROSS);
      expect(dy).toBeLessThanOrEqual(0);
      expect(-dy).toBeLessThanOrEqual(OFFSET_UP);
      seen.add(`${dx},${dy}`);
    }
    expect(seen.size).toBe((2 * OFFSET_ACROSS + 1) * (OFFSET_UP + 1));
  });
});

describe("the Standard farm's stone field", () => {
  const map = maps.get("farm");
  const inField = (x: number, y: number) =>
    ((x - 64) / 10) ** 2 + ((y - 50) / 7) ** 2 < 1.35;

  it("keeps the farm's stones and thins the field (162 to 100)", () => {
    expect(map.rocks).toHaveLength(347);
    expect(map.rocks.filter((r) => inField(r.x, r.y))).toHaveLength(100);
  });

  it("marks 11 boulders in the field, none side by side", () => {
    const boulders = map.rocks.filter((r) => r.boulder);
    expect(boulders).toHaveLength(11);
    for (const b of boulders) {
      expect(inField(b.x, b.y)).toBe(true);
      for (const o of boulders)
        if (o !== b)
          expect(
            Math.max(Math.abs(o.x - b.x), Math.abs(o.y - b.y)),
          ).toBeGreaterThan(1);
    }
  });

  it("gives a boulder the rules of a plain stone on one tile", () => {
    const g = newGame();
    expect(g.rocks.count).toBe(347);
    const b = map.rocks.find((r) => r.boulder)!;
    expect(g.rocks.at(b.x, b.y)).toEqual({
      x: b.x,
      y: b.y,
      kind: "stone",
      hits: 0,
    });
  });
});
