import { describe, expect, it } from "vitest";
import { besideFarmer, type Box } from "../src/core/besidefarmer";

const view: Box = { x: 8, y: 8, w: 944, h: 524 };
const bar = { w: 84, h: 264 };
const card = { w: 280, h: 96 };
const hits = (a: Box, b: Box) =>
  a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
const STEP = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };

describe("the fishing pieces beside the farmer (note 168)", () => {
  it("stands the bar behind the farmer's back and the card over the head", () => {
    const farmer = { x: 460, y: 240, w: 40, h: 64 };
    const float = { x: 700, y: 270, w: 30, h: 30 };
    const at = besideFarmer(bar, view, farmer, float, "right", "side");
    expect(at.x + bar.w).toBeLessThan(farmer.x);
    const c = besideFarmer(card, view, farmer, undefined, "right", "over");
    expect(c.y + card.h).toBeLessThan(farmer.y);
  });

  it("covers neither float nor farmer and stays in view, anywhere on the screen", () => {
    for (const facing of ["up", "down", "left", "right"] as const)
      for (let x = 8; x <= 900; x += 60)
        for (let y = 8; y <= 460; y += 60)
          for (const d of [40, 120, 240]) {
            const farmer = { x, y, w: 40, h: 64 };
            const [dx, dy] = STEP[facing] as [number, number];
            const float = {
              x: x + 5 + dx * d,
              y: y + 40 + dy * d,
              w: 30,
              h: 30,
            };
            for (const [size, likes] of [
              [bar, "side"],
              [card, "over"],
            ] as const) {
              const at = besideFarmer(size, view, farmer, float, facing, likes);
              const box = { ...at, ...size };
              expect(hits(box, float)).toBe(false);
              expect(hits(box, farmer)).toBe(false);
              expect(box.x).toBeGreaterThanOrEqual(view.x);
              expect(box.y).toBeGreaterThanOrEqual(view.y);
              expect(box.x + box.w).toBeLessThanOrEqual(view.x + view.w);
              expect(box.y + box.h).toBeLessThanOrEqual(view.y + view.h);
            }
          }
  });
});
