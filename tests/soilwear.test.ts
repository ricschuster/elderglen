import { describe, expect, it } from "vitest";
import {
  addPrint,
  clodAt,
  clodsFor,
  HOP_MS,
  PRINT_CAP,
  printAlpha,
  printAt,
} from "../src/core/soilwear";

describe("clods", () => {
  it("throws 4 to 7, small, deterministic", () => {
    for (let t = 0; t < 60; t++) {
      const a = clodsFor(5 + t, 9, t * 130);
      expect(a.length).toBeGreaterThanOrEqual(4);
      expect(a.length).toBeLessThanOrEqual(7);
      for (const c of a) {
        expect(c.size).toBeGreaterThanOrEqual(1);
        expect(c.size).toBeLessThanOrEqual(3);
        expect(c.life).toBeGreaterThanOrEqual(1500);
        expect(c.life).toBeLessThan(3000);
      }
      expect(clodsFor(5 + t, 9, t * 130)).toEqual(a);
    }
    expect(clodsFor(5, 9, 0)).not.toEqual(clodsFor(6, 9, 0));
  });
  it("hops, settles on whole pixels, then fades out", () => {
    const c = clodsFor(3, 4, 1000)[0]!;
    const mid = clodAt(c, HOP_MS / 2)!;
    const landed = clodAt(c, HOP_MS)!;
    expect(Number.isInteger(mid.x) && Number.isInteger(mid.y)).toBe(true);
    expect(landed.x).toBe(c.x1);
    expect(landed.y).toBe(c.y1);
    expect(clodAt(c, c.life - 1)!.alpha).toBeLessThan(0.01);
    expect(clodAt(c, c.life)).toBeUndefined();
  });
});

describe("prints", () => {
  it("alternate feet and fade within 6 to 10 s", () => {
    const a = printAt(100, 100, 0, 1, 0, 0);
    const b = printAt(100, 106, 0, 1, 1, 0);
    expect(a.x).not.toBe(b.x);
    expect(a.life).toBeGreaterThanOrEqual(6000);
    expect(a.life).toBeLessThan(10000);
    expect(printAlpha(a, 0)).toBeGreaterThan(0.5);
    expect(printAlpha(a, a.life - 100)).toBeLessThan(0.1);
    expect(printAlpha(a, a.life)).toBe(0);
  });
  it("sideways steps leave 3 by 2 prints, up and down 2 by 2", () => {
    expect(printAt(0, 0, 1, 0, 0, 0).w).toBe(3);
    expect(printAt(0, 0, 0, 1, 0, 0).w).toBe(2);
  });
  it("keeps at most the cap, oldest dropped", () => {
    let list: ReturnType<typeof printAt>[] = [];
    for (let i = 0; i < 100; i++)
      list = addPrint(list, printAt(i * 6, 0, 1, 0, i, i), i);
    expect(list.length).toBe(PRINT_CAP);
    expect(list[list.length - 1]!.born).toBe(99);
    expect(list[0]!.born).toBe(60);
  });
});
