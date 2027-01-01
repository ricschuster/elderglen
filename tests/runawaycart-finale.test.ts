import { describe, expect, it } from "vitest";
import {
  buildRide,
  finishRide,
  newRun,
  rideNow,
  take,
} from "../src/core/runawaycart";
import {
  cellar,
  checkRide,
  rateOf,
  rides,
  rules,
  tuning,
} from "./runawayCartChecks";
import { replay, solve, type World } from "./runawayCartBot";

describe("the last ride and the hidden one", () => {
  checkRide("The Last Mile");
  checkRide("The Root Cellar");

  it("has the hardest ride last", () => {
    expect(rateOf("The Last Mile").rate).toBeLessThan(
      rateOf("The Hanging Track").rate,
    );
  }, 60_000);

  it("does not pile up lives over a clean run", () => {
    // With all pies on the first two rides the cellar opens by itself.
    for (const pies of [false, true]) {
      const run = newRun(rules, false);
      while (run.ride < rules.rides) {
        const data = rideNow(run, rules, rides, cellar);
        const ride = buildRide(data.road, tuning);
        const w: World = { ride, tuning, pies };
        const end = replay(w, solve(w).jumps!);
        expect(end.out, data.name).toBe("");
        for (const id of end.carrots) take(run, rules, "carrot", id);
        // A pie picked up by chance does not count in the run without them.
        if (pies) for (const id of end.pies) take(run, rules, "pie", id);
        finishRide(run, rules);
      }
      console.log(
        `clean run ${pies ? "with" : "without"} pies: ${run.lives} lives, ${run.carrots} over`,
      );
      if (!pies) expect(run.lives).toBeLessThanOrEqual(6);
      else expect(run.lives).toBeLessThanOrEqual(6 + rules.rides);
    }
  }, 60_000);
});
