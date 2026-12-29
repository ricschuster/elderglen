import { describe, expect, it } from "vitest";
import {
  TRACK_FILL,
  TRACK_RIM,
  isTrackColour,
  roadCells,
  TRACK_MARK,
  TRACK_EARTH,
  TRACK_SNOW,
  trackMarks,
  trackPixel,
  trackRim,
  trodden,
} from "../src/core/wintertrack";

function image(
  w: number,
  h: number,
  inTrack: (x: number, y: number) => boolean,
) {
  const d = new Uint8ClampedArray(w * h * 4);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const c = inTrack(x, y) ? trackPixel(x, y) : [235, 245, 248];
      d.set([c[0]!, c[1]!, c[2]!, 255], (y * w + x) * 4);
    }
  return d;
}

describe("winter track", () => {
  it("pixels are pale blue track colours, mostly the body", () => {
    let body = 0;
    for (let i = 0; i < 2000; i++) {
      const c = trackPixel(i % 50, Math.floor(i / 50));
      expect(isTrackColour(...c)).toBe(true);
      expect(c[2]).toBeGreaterThan(c[0]);
      if (c === TRACK_FILL[0]) body++;
    }
    expect(body).toBeGreaterThan(1800);
  });

  it("is darker than the snow, with no brown", () => {
    for (const c of [...TRACK_FILL, ...TRACK_RIM]) {
      expect(c[0] + c[1] + c[2]).toBeLessThan(235 + 245 + 248);
      expect(c[2]).toBeGreaterThan(c[0] + 20);
    }
  });

  it("stands out from the snow in blue, the one colour the night leaves", () => {
    // The snow's blue is 245 and the night keeps under a third of it (note 129).
    for (const c of [TRACK_FILL[0]!, ...TRACK_RIM])
      expect(245 - c[2]).toBeGreaterThanOrEqual(20);
  });

  it("breaks the edge into shade, snow and a little bare earth, no line", () => {
    const seen = new Map<string, number>();
    for (let x = 0; x < 3000; x++) {
      const c = trodden(x, 40, 1)!;
      const kind = TRACK_EARTH.includes(c)
        ? "earth"
        : c === TRACK_SNOW
          ? "snow"
          : "shade";
      seen.set(kind, (seen.get(kind) ?? 0) + 1);
    }
    expect(seen.get("shade")).toBeLessThan(2100);
    expect(seen.get("snow")).toBeGreaterThan(600);
    expect(seen.get("earth")).toBeGreaterThan(60);
    expect(seen.get("earth")).toBeLessThan(900);
  });

  it("treads the edge against the snow and leaves the snow", () => {
    const w = 16;
    const d = image(w, 16, (x, y) => x >= 4 && x < 12 && y >= 4 && y < 12);
    trackRim(d, w, 16);
    const at = (x: number, y: number) => {
      const i = (y * w + x) * 4;
      return [d[i], d[i + 1], d[i + 2]];
    };
    expect(at(4, 8)).toEqual([...trodden(4, 8, 1)!]);
    expect(at(7, 7)).toEqual([...(trodden(7, 7, 3) ?? trackPixel(7, 7))]);
    expect(at(0, 0)).toEqual([235, 245, 248]);
  });

  it("does not rim the image border", () => {
    const w = 8;
    // No edge there, only what lies on the open track.
    expect([
      ...trackRim(
        image(w, 8, () => true),
        w,
        8,
      ),
    ]).toEqual(Array(w * 8).fill(3));
  });

  it("lays marks well inside the rim only, the same on every run", () => {
    const w = 400;
    const h = 200;
    const draw = () => {
      const d = image(w, h, (_, y) => y >= 80 && y < 120);
      const depth = trackRim(d, w, h);
      const before = d.slice();
      trackMarks(d, depth, w, h, 7);
      return { d, depth, before };
    };
    const { d, depth, before } = draw();
    let marked = 0;
    for (let i = 0; i < w * h; i++) {
      if (d[i * 4] === before[i * 4]) continue;
      marked++;
      expect(depth[i]).toBe(3);
      expect([TRACK_MARK.pressed[0], TRACK_MARK.crumb[0]]).toContain(d[i * 4]);
    }
    expect(marked).toBeGreaterThan(100);
    expect(marked).toBeLessThan(w * 40 * 0.2);
    expect(draw().d).toEqual(d);
  });

  it("takes a farm's paths and the earth that leads on from them as road", () => {
    // P path, e earth, . anything else.
    const rows = ["Pee.e", "...e.", "ee..."];
    const at = (c: string) => (x: number, y: number) => rows[y]![x] === c;
    const cells = roadCells(5, 3, at("P"), at("e"));
    expect([...cells]).toEqual([1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]);
    expect(roadCells(5, 3, at("P"), () => false).reduce((a, b) => a + b)).toBe(
      1,
    );
  });
});
