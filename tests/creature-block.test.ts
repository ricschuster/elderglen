import { describe, expect, it } from "vitest";
import {
  boxOverlaps,
  CreaturePush,
  PUSH_MS,
  WAIT_MS,
  type Aside,
  asideTiles,
} from "../src/core/creature-block";

const none = new Set<number>();
const run = (p: CreaturePush, ms: number, id: number, ask: () => Aside) => {
  let pass: ReadonlySet<number> = none;
  for (let t = 0; t < ms; t += 50) pass = p.tick(50, id, none, ask);
  return pass;
};

describe("CreaturePush", () => {
  it("blocks for a short push and asks nothing", () => {
    const p = new CreaturePush();
    let asked = 0;
    const pass = run(p, PUSH_MS - 60, 1, () => (asked++, "ok"));
    expect(pass.has(1)).toBe(false);
    expect(asked).toBe(0);
  });
  it("asks once at 0.3 s and keeps blocking while it steps", () => {
    const p = new CreaturePush();
    let asked = 0;
    const pass = run(p, 700, 1, () => (asked++, "ok"));
    expect(asked).toBe(1);
    expect(pass.has(1)).toBe(false);
  });
  it("passes at once when there is nowhere to go", () => {
    const p = new CreaturePush();
    const pass = run(p, PUSH_MS + 50, 1, () => "stuck");
    expect(pass.has(1)).toBe(true);
  });
  it("waits for a mid-step creature, then passes at 1 s", () => {
    const p = new CreaturePush();
    expect(run(p, WAIT_MS - 100, 1, () => "moving").has(1)).toBe(false);
    expect(run(p, 150, 1, () => "moving").has(1)).toBe(true);
  });
  it("asks again once a moving creature can step", () => {
    const p = new CreaturePush();
    const answers: Aside[] = ["moving", "moving", "ok"];
    let asked = 0;
    run(p, 600, 1, () => answers[Math.min(asked++, 2)]!);
    expect(asked).toBe(3);
  });
  it("resets when the player stops pushing or the creature changes", () => {
    const p = new CreaturePush();
    run(p, 250, 1, () => "stuck");
    p.tick(50, undefined, none, () => "stuck");
    expect(run(p, 250, 1, () => "stuck").has(1)).toBe(false);
    run(p, 250, 2, () => "stuck");
    expect(run(p, 100, 1, () => "stuck").has(1)).toBe(false);
  });
  it("counts the longest wait across two creatures in turn", () => {
    const p = new CreaturePush();
    expect(run(p, 700, 1, () => "ok").has(1)).toBe(false);
    expect(run(p, 200, 2, () => "ok").has(2)).toBe(false);
    expect(run(p, 100, 2, () => "ok").has(2)).toBe(true);
  });
  it("starts the wait again once the player got on", () => {
    const p = new CreaturePush();
    run(p, 700, 1, () => "ok");
    p.tick(50, 1, none, () => "ok", true);
    expect(run(p, 400, 2, () => "ok").has(2)).toBe(false);
  });
  it("keeps a passed id until the body entered and left it", () => {
    const p = new CreaturePush();
    run(p, PUSH_MS + 50, 1, () => "stuck");
    expect(p.tick(50, undefined, none, () => "ok").has(1)).toBe(true);
    expect(p.tick(50, undefined, new Set([1]), () => "ok").has(1)).toBe(true);
    expect(p.tick(50, undefined, none, () => "ok").has(1)).toBe(false);
  });
  it("forgets a passed id the player never entered", () => {
    const p = new CreaturePush();
    run(p, PUSH_MS + 50, 1, () => "stuck");
    for (let i = 0; i < 40; i++) p.tick(50, undefined, none, () => "ok");
    expect(p.passing().has(1)).toBe(false);
  });
});

describe("boxOverlaps", () => {
  const body = { hw: 5, h: 6 };
  it("sees the tiles the feet box touches", () => {
    expect(boxOverlaps({ x: 24, y: 24 }, body, 16, 1, 1)).toBe(true);
    expect(boxOverlaps({ x: 24, y: 24 }, body, 16, 2, 1)).toBe(false);
    expect(boxOverlaps({ x: 31, y: 24 }, body, 16, 2, 1)).toBe(true);
  });
});

describe("where a pushed creature steps", () => {
  it("goes to a side first, straight ahead last, never at the player", () => {
    const t = asideTiles({ x: 5, y: 5 }, { x: 4, y: 5 });
    expect(t.slice(0, 2).every((o) => o.x === 5)).toBe(true);
    expect(t[2]).toEqual({ x: 6, y: 5 });
    const up = asideTiles({ x: 5, y: 5 }, { x: 5, y: 6 });
    expect(up.slice(0, 2).every((o) => o.y === 5)).toBe(true);
    expect(up[2]).toEqual({ x: 5, y: 4 });
  });
  it("from a corner, takes the side farther from the player first", () => {
    expect(asideTiles({ x: 5, y: 5 }, { x: 4, y: 6 })[0]).toEqual({
      x: 5,
      y: 4,
    });
  });
});
