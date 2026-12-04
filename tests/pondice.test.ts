import { describe, expect, it } from "vitest";
import {
  ICE_BODY,
  ICE_CRACK,
  ICE_FROM,
  ICE_NONE,
  ICE_RIM,
  pondIce,
} from "../src/core/pondice";

/** A round pond of radius r in a (2r+8) square box. */
function disc(r: number) {
  const w = 2 * r + 8;
  const inside = new Uint8Array(w * w);
  for (let y = 0; y < w; y++)
    for (let x = 0; x < w; x++)
      if (Math.hypot(x - w / 2, y - w / 2) <= r) inside[y * w + x] = 1;
  return { inside, w };
}

describe("pondIce", () => {
  it("is deterministic and keeps to the pond", () => {
    const { inside, w } = disc(40);
    const a = pondIce(inside, w, w, 100, 200, 3);
    expect(pondIce(inside, w, w, 100, 200, 3)).toEqual(a);
    for (let i = 0; i < a.length; i++)
      if (!inside[i]) expect(a[i]).toBe(ICE_NONE);
  });
  it("leaves the edge piece rows to the sheet and the middle open on a big pond", () => {
    const { inside, w } = disc(40);
    const a = pondIce(inside, w, w, 0, 0);
    const c = Math.floor(w / 2);
    expect(a[c * w + c]).toBe(ICE_NONE);
    // a pixel 4 px inside the outline is not painted
    expect(a[c * w + (c - 36)]).toBe(ICE_NONE);
    // a pixel about a tile in is ice, or its rim
    const hit = [ICE_BODY, ICE_RIM, ICE_CRACK];
    expect(hit).toContain(a[c * w + (c - 40 + ICE_FROM + 3)]);
    expect(a.some((v) => v === ICE_RIM)).toBe(true);
  });
  it("freezes a small pond over", () => {
    const { inside, w } = disc(14);
    const a = pondIce(inside, w, w, 0, 0);
    const c = Math.floor(w / 2);
    expect(a[c * w + c]).not.toBe(ICE_NONE);
  });
});
