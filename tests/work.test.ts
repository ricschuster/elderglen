import { describe, expect, it } from "vitest";
import { Memo } from "../src/core/mapcache";
import { WAIT, atOnce, finish, spend, type Work } from "../src/core/work";

function* count(to: number): Work<number> {
  let n = 0;
  while (n < to) {
    n++;
    yield;
  }
  return n;
}

describe("work done a little at a time (note 147 W3)", () => {
  it("gives the same result at once as in pieces", () => {
    expect(finish(count(5))).toBe(5);
    expect(atOnce(count)(7)).toBe(7);
  });

  it("stops when its time is up and goes on from there", () => {
    let clock = 0;
    const tick = () => clock++;
    const work = count(10);
    let turns = 1;
    while (spend(work, clock + 3, tick) === "more") turns++;
    expect(turns).toBeGreaterThan(1);
    expect(spend(count(2), clock + 100, tick)).toBe("done");
  });

  it("waits when it can, and does the thing itself when it cannot", () => {
    let there = false;
    function* needs(): Work<string> {
      while (!there) if (yield WAIT) return "made here";
      return "fetched";
    }
    const patient = needs();
    expect(spend(patient, Infinity)).toBe(WAIT);
    there = true;
    expect(spend(patient, Infinity)).toBe("done");
    there = false;
    expect(finish(needs())).toBe("made here");
  });

  it("is remembered by a memo once it is done, not before", () => {
    const memo = new Memo<number>(2);
    let made = 0;
    const make = () => {
      made++;
      return count(3);
    };
    const half = memo.work("a", make);
    half.next();
    expect(memo.size).toBe(0);
    expect(finish(half)).toBe(3);
    expect(finish(memo.work("a", make))).toBe(3);
    expect(made).toBe(1);
  });
});
