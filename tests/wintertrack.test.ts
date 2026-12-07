import { describe, expect, it } from "vitest";
import {
  TRACK_FILL,
  TRACK_RIM,
  isTrackColour,
  trackMask,
  trackPixel,
  trackRim,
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

  it("rims the edge against snow, soft inside, leaving the middle", () => {
    const w = 16;
    const d = image(w, 16, (x, y) => x >= 4 && x < 12 && y >= 4 && y < 12);
    trackRim(d, w, 16);
    const at = (x: number, y: number) => {
      const i = (y * w + x) * 4;
      return [d[i], d[i + 1], d[i + 2]];
    };
    expect(at(4, 8)).toEqual([...TRACK_RIM[0]!]);
    expect(at(7, 7)).not.toEqual([...TRACK_RIM[0]!]);
    expect(isTrackColour(...(at(7, 7) as [number, number, number]))).toBe(true);
    expect(at(0, 0)).toEqual([235, 245, 248]);
    expect(trackMask(d, w, 16)[8 * w + 4]).toBe(1);
  });

  it("does not rim the image border", () => {
    const w = 8;
    const d = image(w, 8, () => true);
    trackRim(d, w, 8);
    expect(d[0]).toBe(trackPixel(0, 0)[0]);
  });
});
