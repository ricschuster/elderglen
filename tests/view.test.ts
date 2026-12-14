import { describe, expect, it } from "vitest";
import {
  barInsetH,
  barRoom,
  baseZoom,
  cameraBounds,
  clampPercent,
  cornerScroll,
  hudScale,
  hudSlot,
  topRowW,
  barWidth,
  marginPad,
  menuZoom,
  padRect,
  pinchPercent,
  stepPercent,
  worldZoom,
  UI_MAX,
  UI_MIN,
  ZOOM_MAX,
  ZOOM_MIN,
} from "../src/core/view";

describe("percent settings", () => {
  it("rounds to 5 percent steps and clamps to the range", () => {
    expect(clampPercent(102, ZOOM_MIN, ZOOM_MAX)).toBe(100);
    expect(clampPercent(10, ZOOM_MIN, ZOOM_MAX)).toBe(75);
    expect(clampPercent(999, ZOOM_MIN, ZOOM_MAX)).toBe(200);
    expect(clampPercent(999, UI_MIN, UI_MAX)).toBe(150);
  });
  it("falls back to 100 on bad input", () => {
    expect(clampPercent("big", ZOOM_MIN, ZOOM_MAX)).toBe(100);
    expect(clampPercent(NaN, UI_MIN, UI_MAX)).toBe(100);
  });
  it("steps and stops at the ends", () => {
    expect(stepPercent(100, 1, ZOOM_MIN, ZOOM_MAX)).toBe(105);
    expect(stepPercent(75, -1, ZOOM_MIN, ZOOM_MAX)).toBe(75);
    expect(stepPercent(150, 1, UI_MIN, UI_MAX)).toBe(150);
  });
});

describe("world zoom", () => {
  it("is a whole number from 2 to 3 on a window big enough for 2", () => {
    expect(baseZoom(960, 540)).toBe(2);
    expect(baseZoom(1280, 800)).toBe(2);
    expect(baseZoom(1600, 900)).toBe(3);
    expect(baseZoom(1920, 1080)).toBe(3);
    expect(baseZoom(3440, 1440)).toBe(3);
  });
  it("keeps the fit under 2 a little short of a whole number", () => {
    expect(baseZoom(900, 500)).toBeCloseTo(500 / 272);
  });
  it("shrinks on a window too small for 30 by 17 tiles", () => {
    expect(baseZoom(480, 800)).toBe(1);
    expect(baseZoom(960, 272)).toBe(1);
  });
  it("shows at least 30 by 17 tiles at 100 percent", () => {
    for (const [w, h] of [
      [960, 540],
      [1000, 1000],
      [600, 400],
    ] as const) {
      const z = worldZoom(100, w, h);
      // A whole number zoom may come a row or so short (2 percent snap).
      expect(w / z / 16).toBeGreaterThanOrEqual(30 * 0.98 - 1e-9);
      expect(h / z / 16).toBeGreaterThanOrEqual(17 * 0.98 - 1e-9);
    }
  });
  it("scales with the percent at both caps", () => {
    expect(worldZoom(75, 1920, 1080)).toBeCloseTo(2.25);
    expect(worldZoom(200, 1920, 1080)).toBeCloseTo(6);
  });
});

describe("HUD and menu scale", () => {
  it("lifts a touch HUD to 100 percent", () => {
    expect(hudScale(75, true)).toBe(1);
    expect(hudScale(75, false)).toBe(0.75);
    expect(hudScale(150, true)).toBe(1.5);
  });
  it("shrinks the HUD until its toolbar fits the window", () => {
    expect(hudScale(150, false, 1920, 870)).toBe(1.5);
    expect(hudScale(150, true, 900, 900)).toBe(1);
    expect(hudScale(100, true, 640, 880)).toBeCloseTo(640 / 880);
  });
  it("keeps the menu box inside the window", () => {
    expect(menuZoom(150, 1920, 1080)).toBe(1.5);
    expect(menuZoom(150, 960, 540)).toBe(1);
    expect(menuZoom(100, 480, 540)).toBe(0.5);
    expect(menuZoom(75, 1920, 1080)).toBe(0.75);
  });
});

describe("camera bounds", () => {
  it("scrolls inside a map bigger than the view", () => {
    expect(cameraBounds(1000, 800, 400, 300)).toEqual({
      x: 0,
      y: 0,
      w: 1000,
      h: 800,
    });
  });
  it("centres a map smaller than the view, with black round it", () => {
    expect(cameraBounds(200, 100, 400, 300)).toEqual({
      x: -100,
      y: -100,
      w: 400,
      h: 300,
    });
  });
  it("centres on one axis only for a wide window", () => {
    const b = cameraBounds(1000, 100, 400, 300);
    expect(b.x).toBe(0);
    expect(b.y).toBe(-100);
  });
  it("stops at a built part that sits away from the map corner", () => {
    // A 176 by 160 start room at (144, 32) in a bigger map, in a small view.
    expect(cameraBounds(176, 160, 100, 100, 144, 32)).toEqual({
      x: 144,
      y: 32,
      w: 176,
      h: 160,
    });
  });
  it("centres a built part on the room, so a big window shows black bars", () => {
    const b = cameraBounds(176, 160, 480, 270, 144, 32);
    // The view is centred on the room: its middle is the room's middle.
    expect(b.x + b.w / 2).toBe(144 + 88);
    expect(b.y + b.h / 2).toBe(32 + 80);
    expect(b.w).toBe(480);
  });
});

describe("camera past the farm edge (note 119 step 11.8b)", () => {
  const farm = { x: 0, y: 0, w: 80 * 16, h: 65 * 16 };
  const drawn = { left: 6, right: 6, top: 3, bottom: 12 };

  it("grows a rect by a pad on each side", () => {
    expect(
      padRect(farm, { left: 96, right: 96, top: 48, bottom: 100 }),
    ).toEqual({ x: -96, y: -48, w: 1280 + 192, h: 1040 + 148 });
  });

  it("measures the desktop toolbar from the window's foot", () => {
    expect(barInsetH(64)).toBe(72);
    expect(barInsetH(48)).toBe(56);
  });

  it("lets the camera show the drawn sides and top, and the south rows over the bar", () => {
    // Zoom 2, big slots at UI 100%: 72 window px, 36 world px.
    const pad = marginPad(drawn, 16, 72 / 2, 4);
    expect(pad).toEqual({ left: 96, right: 96, top: 48, bottom: 64 + 36 });
    const r = padRect(farm, pad);
    const b = cameraBounds(r.w, r.h, 640, 400, r.x, r.y);
    // At the bottom scroll the view's foot is the map's plus 4 rows plus the bar, so the
    // south row (64) ends 4 rows and the bar's height above the window's foot.
    expect(b.y + b.h).toBe(1040 + 64 + 36);
    expect(b.x).toBe(-96);
    expect(b.y).toBe(-48);
  });

  it("never lets the camera past the drawn woods under a tall bar", () => {
    // UI 150% at zoom 0.75: 108 px over 0.75 is 144 world px; 4 rows plus that is 208,
    // more than 12 drawn rows (192), so it stops at the drawn edge.
    expect(marginPad(drawn, 16, 144, 4).bottom).toBe(192);
    expect(marginPad(drawn, 16, -5, 4).bottom).toBe(64);
  });
});

describe("corner scroll", () => {
  it("is zero at zoom 1 and puts the corner at the origin otherwise", () => {
    expect(cornerScroll(960, 540, 1)).toEqual({ x: 0, y: 0 });
    const s = cornerScroll(960, 540, 2);
    // Visible left = scroll + w/2 - w/(2 zoom).
    expect(s.x + 480 - 960 / 4).toBeCloseTo(0);
    expect(s.y + 270 - 540 / 4).toBeCloseTo(0);
  });
});

describe("pinch zoom", () => {
  it("scales with the finger distance, in steps", () => {
    expect(pinchPercent(100, 100, 150)).toBe(150);
    expect(pinchPercent(100, 100, 103)).toBe(105);
    expect(pinchPercent(100, 100, 50)).toBe(75);
  });
  it("stops at the caps", () => {
    expect(pinchPercent(150, 100, 900)).toBe(200);
    expect(pinchPercent(80, 100, 1)).toBe(75);
  });
  it("ignores a zero start distance", () => {
    expect(pinchPercent(120, 0, 80)).toBe(120);
  });
});

describe("hudSlot (note 102)", () => {
  it("is 64 on a desktop window wide enough for the top row, else 48", () => {
    expect(barWidth(64)).toBe(812);
    expect(topRowW(64)).toBe(1152);
    expect(topRowW(48)).toBe(960);
    expect(hudSlot(100, false, 1920)).toBe(64);
    expect(hudSlot(100, false, topRowW(64))).toBe(64);
    expect(hudSlot(100, false, topRowW(64) - 1)).toBe(48);
  });
  it("needs a wider window at a bigger UI size", () => {
    expect(hudSlot(150, false, 1700)).toBe(48);
    expect(hudSlot(150, false, 1728)).toBe(64);
    expect(hudSlot(75, false, 900)).toBe(64);
  });
  it("is 64 on touch, and 48 only in a window too short for six slots", () => {
    expect(hudSlot(100, true, 3000)).toBe(64);
    expect(hudSlot(100, true, 1280, 800)).toBe(64);
    expect(hudSlot(100, true, 800, 420)).toBe(64);
    expect(hudSlot(100, true, 800, 419)).toBe(48);
    // The touch scale floor makes the HUD bigger, so fewer units fit.
    expect(hudSlot(150, true, 1280, 800)).toBe(64);
    expect(hudSlot(150, true, 1280, 600)).toBe(48);
  });
  it("the chosen top row always fits at the scale used", () => {
    for (const w of [500, 700, 900, 1280, 1920]) {
      const slot = hudSlot(100, false, w);
      expect(
        topRowW(slot) * hudScale(100, false, w, topRowW(slot)),
      ).toBeLessThanOrEqual(w + 1e-6);
    }
  });
});

describe("barRoom (note 119 step 12.22)", () => {
  it("gives only the bar's height at the foot of an outdoor map", () => {
    expect(barRoom(36)).toEqual({ left: 0, right: 0, top: 0, bottom: 36 });
  });

  it("lets a 1280 by 1040 map scroll its last row clear of a 72 px bar at zoom 2", () => {
    const bar = (barInsetH(64) * 1) / 2;
    const world = padRect({ x: 0, y: 0, w: 1280, h: 1040 }, barRoom(bar));
    const b = cameraBounds(world.w, world.h, 640, 400, world.x, world.y);
    expect(b.y + b.h).toBe(1040 + 36);
  });

  it("gives none on touch, where the bar is 0", () => {
    expect(barRoom(0).bottom).toBe(0);
    expect(barRoom(-4).bottom).toBe(0);
  });
});
