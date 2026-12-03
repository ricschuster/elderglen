import { describe, expect, it } from "vitest";
import {
  BIRD,
  Birds,
  BUTTERFLY,
  butterflies,
  chunkSway,
  MEADOW_SWAY,
  swayChunks,
  swayFeet,
  butterfliesOut,
  butterflyAt,
  glintFrame,
  glintSpots,
  padBob,
  perchExtras,
  PERCH,
  perchSpots,
  type PerchPicture,
  seedOf,
  WIND,
  WindField,
} from "../src/core/ambient";
import { combinedOffset, MAX_OFFSET } from "../src/core/touchmotion";

const TS = 16;
const SEED = seedOf("farm");

// A 30 by 20 map with a 10 by 6 pond at 10..19, 6..11.
const W = 30;
const H = 20;
const isWater = (x: number, y: number) => x >= 10 && x < 20 && y >= 6 && y < 12;

describe("wind sway", () => {
  const wind = new WindField(SEED, W * TS, H * TS);

  it("is the same every time for the same seed", () => {
    const other = new WindField(SEED, W * TS, H * TS);
    for (let t = 0; t < 60000; t += 137)
      expect(other.sway(t, 100, 80, "tree")).toBe(
        wind.sway(t, 100, 80, "tree"),
      );
  });

  it("gives whole pixels, at most 2 for a canopy and 1 for grass", () => {
    const seen = new Set<number>();
    for (let t = 0; t < 3 * wind.cycle; t += 53)
      for (let x = 0; x < W * TS; x += 37) {
        const tree = wind.sway(t, x, 100, "tree");
        const grass = wind.sway(t, x, 100, "grass");
        expect(Number.isInteger(tree)).toBe(true);
        expect(Math.abs(tree)).toBeLessThanOrEqual(WIND.amp.tree);
        expect(Math.abs(grass)).toBeLessThanOrEqual(WIND.amp.grass);
        seen.add(tree);
      }
    // It does lean, both ways over several gusts.
    expect([...seen].some((v) => Math.abs(v) === 2)).toBe(true);
  });

  it("has calm spells between gusts", () => {
    let calm = 0;
    let gust = 0;
    for (let t = 0; t < 5 * wind.cycle; t += 100)
      if (wind.live(t)) gust++;
      else calm++;
    expect(calm).toBeGreaterThan(0);
    expect(gust).toBeGreaterThan(0);
    // In the calm nothing moves.
    for (let t = 0; t < 5 * wind.cycle; t += 100)
      if (!wind.live(t)) expect(wind.sway(t, 200, 100, "tree")).toBe(0);
    // Calm from one gust's end to the next start is at least `calmMs`.
    for (let n = 0; n < 20; n++) {
      const a = wind.gust(n);
      const b = wind.gust(n + 1);
      expect(b.start - (a.start + a.travel)).toBeGreaterThanOrEqual(
        WIND.calmMs - 1,
      );
    }
  });

  it("travels across the map: the west side leans before the east in an eastward gust", () => {
    let n = 0;
    while (wind.gust(n).dir !== 1) n++;
    const g = wind.gust(n);
    const first = (x: number) => {
      for (let t = g.start; t < g.start + g.travel; t += 20)
        if (wind.sway(t, x, 0, "tree") !== 0) return t;
      return Infinity;
    };
    expect(first(40)).toBeLessThan(first(W * TS - 40));
    expect(first(W * TS - 40)).toBeLessThan(Infinity);
  });

  it("adds to a touch wobble, never past the cap", () => {
    expect(combinedOffset(2, 1)).toBe(3);
    expect(combinedOffset(-2, 2)).toBe(0);
    expect(combinedOffset(2, 2)).toBe(MAX_OFFSET);
    expect(combinedOffset(-3, -2)).toBe(-MAX_OFFSET);
    expect(Object.is(combinedOffset(1, -1), 0)).toBe(true);
  });
});

describe("water", () => {
  const glints = glintSpots(W, H, TS, isWater, SEED);

  it("puts glints only on open water, the same every time", () => {
    expect(glints.length).toBeGreaterThan(0);
    expect(glintSpots(W, H, TS, isWater, SEED)).toEqual(glints);
    for (const g of glints)
      for (let dx = 0; dx < 3; dx++) {
        const tx = Math.floor((g.x + dx) / TS);
        const ty = Math.floor(g.y / TS);
        expect(isWater(tx, ty)).toBe(true);
      }
  });

  it("none without water, and clear of the pads", () => {
    expect(glintSpots(W, H, TS, () => false, SEED)).toEqual([]);
    const pads = glints.map((g) => ({ x: g.x + 1, y: g.y }));
    expect(glintSpots(W, H, TS, isWater, SEED, pads)).toEqual([]);
  });

  it("glints are slow: mostly off, on for under a second each period", () => {
    for (const g of glints) {
      let on = 0;
      let full = 0;
      for (let t = 0; t < g.period; t += 10) {
        const f = glintFrame(g, t);
        if (f > 0) on++;
        if (f === 2) full++;
      }
      expect(on * 10).toBeLessThan(1000);
      expect(on * 10).toBeLessThan(g.period / 2);
      expect(full).toBeGreaterThan(0);
      expect(glintFrame(g, 12345)).toBe(glintFrame(g, 12345 + g.period));
    }
  });

  it("pads bob 1 px up and back, each on its own slow phase", () => {
    const ups = [0, 1, 2, 3].map((i) => {
      let up = 0;
      let flips = 0;
      let last = padBob(SEED, i, 0);
      for (let t = 0; t < 9000; t += 10) {
        const v = padBob(SEED, i, t);
        expect(v === 0 || v === -1).toBe(true);
        if (v === -1) up++;
        if (v !== last) flips++;
        last = v;
      }
      // 9 s holds 2 to 3 bobs of 3 to 4.5 s: a handful of changes, not a flicker.
      expect(flips).toBeGreaterThanOrEqual(3);
      expect(flips).toBeLessThanOrEqual(7);
      return up;
    });
    expect(new Set(ups).size).toBeGreaterThan(1);
  });
});

describe("butterflies", () => {
  const patches = [
    { x: 5, y: 5, r: 3 },
    { x: 20, y: 15, r: 5.5 },
    { x: 25, y: 3, r: 4 },
  ];

  it("a few, over the patches, none without patches", () => {
    expect(butterflies([], SEED)).toEqual([]);
    const many = Array.from({ length: 12 }, (_, i) => ({
      x: i * 3,
      y: 4,
      r: 3,
    }));
    expect(butterflies(many, SEED).length).toBe(BUTTERFLY.count);
    expect(butterflies(patches, SEED)).toEqual(butterflies(patches, SEED));
  });

  it("stay inside their meadow, in whole pixels, and flap", () => {
    for (const b of butterflies(patches, SEED)) {
      const cx = (b.patch.x + 0.5) * TS;
      const cy = (b.patch.y + 0.5) * TS;
      const frames = new Set<number>();
      for (let t = 0; t < 60000; t += 47) {
        const at = butterflyAt(b, TS, SEED, t);
        expect(Number.isInteger(at.x) && Number.isInteger(at.y)).toBe(true);
        expect(Math.hypot(at.x - cx, at.y - cy)).toBeLessThanOrEqual(
          b.patch.r * TS * BUTTERFLY.reach + 2,
        );
        frames.add(at.frame);
      }
      expect(frames.size).toBe(2);
    }
  });

  it("are out by day only", () => {
    expect(butterfliesOut(10 * 60)).toBe(true);
    expect(butterfliesOut(6 * 60)).toBe(false);
    expect(butterfliesOut(21 * 60)).toBe(false);
  });
});

describe("birds", () => {
  const ok = (x: number, y: number) => !isWater(x, y);
  const perches = perchSpots(W, H, TS, ok, SEED);
  const far = { x: -2000, y: -2000 };

  it("perch spots are seeded, apart and on allowed cells", () => {
    expect(perches.length).toBeGreaterThanOrEqual(BIRD.count + 2);
    expect(perchSpots(W, H, TS, ok, SEED)).toEqual(perches);
    for (const p of perches)
      expect(ok(Math.floor(p.x / TS), Math.floor(p.y / TS))).toBe(true);
  });

  it("sit while the player is far", () => {
    const birds = new Birds(perches, TS, SEED);
    for (let t = 0; t < 20000; t += 100)
      for (const v of birds.step(t, far.x, far.y)) {
        expect(v.mode).toBe("perched");
        expect(v.visible).toBe(true);
      }
  });

  it("flee when the player comes near, leave, and land again away from the player", () => {
    const birds = new Birds(perches, TS, SEED);
    const p = perches[0]!;
    birds.step(0, far.x, far.y);
    // The player walks up to within 2 tiles of the first bird.
    let v = birds.step(100, p.x + 2 * TS, p.y)[0]!;
    expect(v.mode).toBe("fleeing");
    // It flies away from the player (west, the player is east) and up.
    v = birds.step(600, p.x + 2 * TS, p.y)[0]!;
    expect(v.x).toBeLessThan(p.x);
    expect(v.y).toBeLessThan(p.y);
    // Off far enough to leave a zoom 2 screen, then gone.
    v = birds.step(100 + BIRD.flyMs - 50, p.x + 2 * TS, p.y)[0]!;
    expect(Math.hypot(v.x - p.x, v.y - p.y)).toBeGreaterThan(300);
    v = birds.step(100 + BIRD.flyMs + 10, p.x + 2 * TS, p.y)[0]!;
    expect(v.mode).toBe("away");
    expect(v.visible).toBe(false);
    // The player stays; after the wait it lands on a perch at least landTiles away.
    let t = 100 + BIRD.flyMs + 10;
    let mode = v.mode;
    while (mode !== "perched" && t < 60000) {
      t += 100;
      v = birds.step(t, p.x + 2 * TS, p.y)[0]!;
      mode = v.mode;
    }
    expect(mode).toBe("perched");
    expect(Math.hypot(v.x - (p.x + 2 * TS), v.y - p.y)).toBeGreaterThanOrEqual(
      BIRD.landTiles * TS,
    );
    // Never two birds on one perch.
    const sat = birds
      .step(t + 100, p.x + 2 * TS, p.y)
      .filter((b) => b.mode === "perched")
      .map((b) => `${b.x},${b.y}`);
    expect(new Set(sat).size).toBe(sat.length);
  });

  it("the same clock and path give the same birds", () => {
    const run = () => {
      const birds = new Birds(perches, TS, SEED);
      const out: string[] = [];
      for (let t = 0; t < 30000; t += 100) {
        const px = perches[1]!.x + (t < 2000 ? 400 : 10);
        out.push(JSON.stringify(birds.step(t, px, perches[1]!.y)));
      }
      return out.join("|");
    };
    expect(run()).toBe(run());
  });
});

describe("perches on trees, fences, hedges and the roof (note 119 step 12.18)", () => {
  const ok = (x: number, y: number) => !isWater(x, y);
  // A round crown, a post, a hedge and a roof with a flat ridge and a chimney.
  const crown = Array.from({ length: 48 }, (_, c) =>
    Math.round(4 + ((c - 24) * (c - 24)) / 40),
  );
  const pic = (
    kind: PerchPicture["kind"],
    footX: number,
    footY: number,
    tops: number[],
    height: number,
    flip = false,
  ): PerchPicture => ({
    kind,
    footX,
    footY,
    width: tops.length,
    height,
    flip,
    tops,
    sortY: footY - 4,
  });
  const pics: PerchPicture[] = [
    pic("tree", 100, 300, crown, 80),
    pic("tree", 400, 330, crown, 80, true),
    pic("tree", 700, 330, crown, 80),
    pic("fence", 200, 120, [0, 0, 1, 0, 0, 2], 24),
    pic("fence", 300, 120, [0, 0, 1, 0, 0, 2], 24),
    pic("hedge", 500, 200, [2, 1, 1, 1, 2, 3], 32),
    pic("roof", 600, 160, [6, 4, 4, 4, 4, 4, 0, 0, 4, 4, 4, 4, 6], 70),
    pic("roof", 640, 160, [6, 4, 4, 4, 4, 4, 0, 0, 4, 4, 4, 4, 6], 70),
  ];
  const extras = perchExtras(pics);
  const perches = perchSpots(W, H, TS, ok, SEED, 10, extras);

  it("include tree, fence, hedge and roof perches beside the grass ones", () => {
    const kinds = new Set(perches.map((p) => p.kind));
    for (const k of ["grass", "tree", "fence", "hedge", "roof"] as const)
      expect(kinds.has(k)).toBe(true);
    // The first birds sit on a mix.
    expect(new Set(perches.slice(0, 4).map((p) => p.kind)).size).toBe(4);
  });

  it("sit on a picture's top edge, whole pixels, above the map's top, capped and spaced", () => {
    for (const p of perches) {
      expect(Number.isInteger(p.x) || p.kind === "grass").toBe(true);
      if (p.kind === "grass") continue;
      expect(Number.isInteger(p.y)).toBe(true);
      expect(p.y).toBeGreaterThanOrEqual(PERCH.top);
      expect(p.sortY).toBeDefined();
    }
    for (const k of ["tree", "fence", "hedge", "roof"] as const) {
      const of = perches.filter((p) => p.kind === k);
      expect(of.length).toBeLessThanOrEqual(PERCH.cap[k]);
      for (const a of of)
        for (const b of of)
          if (a !== b)
            expect(Math.hypot(a.x - b.x, a.y - b.y)).toBeGreaterThanOrEqual(
              PERCH.spacing[k],
            );
    }
    // A tree perch is near its crown's top (rows 4 to 6 of an 80 row picture).
    const t = perches.find((p) => p.kind === "tree")!;
    expect(t.y).toBeGreaterThanOrEqual(300 - 80);
    expect(t.y).toBeLessThanOrEqual(330 - 80 + 8);
  });

  it("are seeded and the same every time, and a flip mirrors the crown", () => {
    expect(perchSpots(W, H, TS, ok, SEED, 10, extras)).toEqual(perches);
    const a = perchExtras([pic("tree", 100, 300, [9, 5, 5, 8, 9, 9], 80)]);
    const b = perchExtras([
      pic("tree", 100, 300, [9, 5, 5, 8, 9, 9], 80, true),
    ]);
    // Width 6 on foot 100: columns 0 to 5 at x 97 to 102, mirrored x to 199 - x.
    const xs = (e: typeof a) => e.tree!.map((p) => p.x).sort((m, n) => m - n);
    expect(xs(b)).toEqual(
      xs(a)
        .map((x) => 199 - x)
        .reverse(),
    );
    expect(perchSpots(W, H, TS, ok, SEED + 1, 10, extras)).not.toEqual(perches);
  });

  it("birds on an object just sit, never two on one perch, and land on any free one", () => {
    const birds = new Birds(perches, TS, SEED);
    const seen = new Set<string>();
    for (let t = 0; t < 120000; t += 100) {
      // The player wanders across the map, so the birds flee and land again.
      const px = 8 * TS + ((t / 25) % (W * TS - 16 * TS));
      const views = birds.step(t, px, 12 * TS);
      const on = views.filter((v) => v.mode === "perched");
      for (const v of on) {
        seen.add(v.kind);
        if (v.kind !== "grass") {
          expect(v.frame).toBe("sit");
          expect(v.sortY).toBeDefined();
        }
      }
      const spots = on.map((v) => `${v.x},${v.y}`);
      expect(new Set(spots).size).toBe(spots.length);
    }
    // Over two minutes they land on kinds beyond the open grass.
    expect(seen.size).toBeGreaterThan(1);
  });
});

describe("meadow flower sway (note 119 step 12.23)", () => {
  const wind = new WindField(SEED, W * TS, H * TS);
  const pics = Array.from({ length: 60 }, (_, i) => ({
    x: (i * 37) % (W * TS - 8),
    y: (i * 53) % (H * TS - 9),
    width: 4 + (i % 4),
    height: 4 + (i % 6),
  }));

  it("puts every picture in one chunk, the chunk under its foot, within the pad", () => {
    const chunks = swayChunks(pics);
    const seen = chunks.flatMap((c) => c.items).sort((a, b) => a - b);
    expect(seen).toEqual(pics.map((_, i) => i));
    const { size, pad } = MEADOW_SWAY;
    for (const c of chunks)
      for (const i of c.items) {
        const p = pics[i]!;
        expect(p.x - c.x).toBeGreaterThanOrEqual(-pad);
        expect(p.x + p.width - c.x).toBeLessThanOrEqual(size + pad);
        expect(p.y - c.y).toBeGreaterThanOrEqual(-pad);
        expect(p.y + p.height - c.y).toBeLessThanOrEqual(size + pad);
      }
    // Far fewer chunks than pictures on a dense meadow.
    expect(chunks.length).toBeLessThan(pics.length);
  });

  it("keeps the stem feet still and the heads lean at most 1 px, only in a gust", () => {
    expect(swayFeet(3)).toBe(1);
    expect(swayFeet(8)).toBe(MEADOW_SWAY.feet);
    const c = { x: 128, y: 64 };
    const g = wind.gust(1);
    expect(chunkSway(wind, g.start - 10, c)).toBe(0);
    let moved = 0;
    for (let t = g.start; t < g.start + g.travel; t += 25) {
      const dx = chunkSway(wind, t, c);
      expect(Number.isInteger(dx)).toBe(true);
      expect(Math.abs(dx)).toBeLessThanOrEqual(WIND.amp.grass);
      if (dx) {
        moved++;
        expect(Math.sign(dx)).toBe(g.dir);
      }
    }
    expect(moved).toBeGreaterThan(0);
  });
});
