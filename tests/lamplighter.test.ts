import { describe, expect, it } from "vitest";
import content from "../src/content/lamplighter.json";
import {
  STEP,
  addRoad,
  buildStretch,
  emptyLevel,
  endlessPace,
  extendEndless,
  flameOut,
  endlessScore,
  lightLamp,
  takeMoth,
  jumpSpeed,
  lampX,
  newEndless,
  newHero,
  newRun,
  parseRun,
  stepHero,
  takeOil,
  type Hero,
  type Level,
  type Tuning,
} from "../src/core/lamplighter";
import { forgiveness, replay, solve, type World } from "./lamplighterBot";

const { tuning, rules, stretches, pieces } = content;
const idle = { held: false, pressed: false };

function run(level: Level, hero: Hero, steps: number, t: Tuning = tuning) {
  for (let i = 0; i < steps && !hero.out; i++) stepHero(level, hero, idle, t);
  return hero;
}

/** Highest point and air time of one jump on flat road. */
function hop(hold: number) {
  const level = addRoad(emptyLevel(), "r40");
  const hero = newHero();
  let top = 0;
  let steps = 0;
  do {
    stepHero(level, hero, { held: steps < hold, pressed: steps === 0 }, tuning);
    top = Math.max(top, hero.y);
    steps++;
  } while (!hero.grounded);
  return { top, air: steps * STEP, x: hero.x };
}

describe("jumping", () => {
  it("goes higher the longer the button is held", () => {
    const tap = hop(1);
    const full = hop(120);
    expect(full.top).toBeCloseTo(tuning.jumpHeight, 0);
    expect(tap.top).toBeLessThan(full.top - 1);
    expect(full.air).toBeGreaterThan(tap.air);
    expect(jumpSpeed(tuning)).toBeGreaterThan(0);
  });

  it("allows a late jump just past the edge", () => {
    const level = addRoad(emptyLevel(), "r4 g20");
    const hero = newHero();
    while (hero.grounded) stepHero(level, hero, idle, tuning);
    run(level, hero, 6);
    const events = stepHero(level, hero, { held: true, pressed: true }, tuning);
    expect(events).toContain("jump");
  });

  it("remembers a press made just before landing", () => {
    const level = addRoad(emptyLevel(), "r40");
    const hero = newHero();
    stepHero(level, hero, { held: false, pressed: true }, tuning);
    while (hero.vy > 0 || hero.y > 0.5) stepHero(level, hero, idle, tuning);
    stepHero(level, hero, { held: false, pressed: true }, tuning);
    const events: string[] = [];
    for (let i = 0; i < 14; i++)
      events.push(...stepHero(level, hero, idle, tuning));
    expect(events).toEqual(expect.arrayContaining(["land", "jump"]));
  });

  it("goes out in a gap, on a stone and on cracked ground", () => {
    const out = (road: string) =>
      run(addRoad(emptyLevel(), road), newHero(), 2000).out;
    expect(out("r5 g3 r20")).toBe("gap");
    expect(out("r5 s r20")).toBe("trip");
    expect(out("r5 u2 r20")).not.toBe("");
    expect(out("r5 c6 r20")).toBe("gap");
  });
});

describe("the twelve lamps", () => {
  it("counts lives and turns oil into one more", () => {
    const r = newRun(rules, false);
    for (let i = 0; i < rules.oilForLife - 1; i++)
      expect(takeOil(r, rules, i)).toBe(false);
    expect(takeOil(r, rules, 0)).toBe(false); // already taken
    expect(takeOil(r, rules, 99)).toBe(true);
    expect(r.lives).toBe(rules.lives + 1);
    expect(flameOut(r)).toBe(false);
    expect(newRun(rules, true).lives).toBe(rules.easyLives);
  });

  it("refills lives after a part and rewards all its moths", () => {
    const r = newRun(rules, false);
    r.lives = 1;
    for (let i = 0; i < 2; i++) {
      expect(takeMoth(r, 0)).toBe(true);
      expect(takeMoth(r, 0)).toBe(false);
      expect(lightLamp(r, rules, 12)).toBeNull();
    }
    takeMoth(r, 0);
    expect(lightLamp(r, rules, 12)).toEqual({ part: 0, refilled: 2, bonus: 1 });
    expect(r.lives).toBe(4);
    r.lamps = 5;
    r.lives = 7;
    expect(lightLamp(r, rules, 12)).toEqual({ part: 1, refilled: 0, bonus: 0 });
    expect(r.lives).toBe(7);
  });

  it("has three moths in each part", () => {
    for (let part = 0; part < content.parts.length; part++)
      expect(
        stretches
          .slice(part * rules.partSize, (part + 1) * rules.partSize)
          .reduce((n, s) => n + buildStretch(s.road).moths.length, 0),
      ).toBe(rules.partMoths);
  });

  it("reads a saved run and refuses bad text", () => {
    const r = newRun(rules, true);
    r.lamps = 4;
    expect(parseRun(JSON.stringify(r), 12)).toEqual(r);
    for (const bad of [null, "", "{}", '{"lamps":99}', "nonsense"])
      expect(parseRun(bad, 12)).toBeNull();
  });
});

const settings = [
  { name: "standard", pace: 1, wind: 1 },
  { name: "easier", pace: rules.easyPace, wind: rules.easyWind },
];

describe("every stretch can be finished", () => {
  const report: Record<string, Record<string, string>> = {};
  for (const [i, s] of stretches.entries()) {
    it(`stretch ${i + 1}`, () => {
      const level = buildStretch(s.road);
      const row: Record<string, string> = {
        seconds: (lampX(level) / tuning.runSpeed).toFixed(0),
        oil: String(level.oils.length),
      };
      for (const set of settings) {
        const w: World = { level, tuning, wind: set.wind, goal: lampX(level) };
        const plan = solve(w, newHero());
        expect(plan, `${set.name}: no way through`).not.toBeNull();
        expect(replay(w, newHero(), plan!)).toBe(true);
        row.jumps = String(plan!.length);
        // A slower run turns the same human error into less game time.
        for (const ms of [50, 100])
          row[`${set.name} ${ms}ms`] = `${Math.round(
            forgiveness(w, newHero(), plan!, ms * set.pace) * 100,
          )}%`;
      }
      for (const set of settings) {
        const w: World = {
          level,
          tuning,
          wind: set.wind,
          goal: lampX(level),
          moths: true,
        };
        expect(solve(w, newHero()), `${set.name}: moth`).not.toBeNull();
      }
      report[`stretch ${i + 1}`] = row;
      if (i === stretches.length - 1) console.table(report);
    }, 60_000);
  }
});

describe("the endless road", () => {
  it("adds oil and moths to the distance for one score", () => {
    expect(endlessScore(100.7, 2, 1, rules)).toBe(135);
  });

  it("speeds up to a top pace", () => {
    expect(endlessPace(0, 1.5, 900)).toBe(1);
    expect(endlessPace(5000, 1.5, 900)).toBe(1.5);
  });

  it("gives the same road for the same seed", () => {
    const a = newEndless(3, pieces);
    const b = newEndless(3, pieces);
    extendEndless(a, 500);
    extendEndless(b, 200);
    extendEndless(b, 500);
    expect(a.level).toEqual(b.level);
  });

  it("can always be passed, also with top pace timing", () => {
    const rates: number[] = [];
    for (let seed = 1; seed <= 30; seed++) {
      const e = newEndless(seed, pieces);
      extendEndless(e, 700);
      const w: World = {
        level: e.level,
        tuning,
        wind: 1,
        goal: e.level.length - 1,
      };
      const plan = solve(w, newHero());
      expect(plan, `seed ${seed}`).not.toBeNull();
      // 33 ms of hand error is 50 ms of game time at top pace.
      rates.push(forgiveness(w, newHero(), plan!, 50, 40));
    }
    const mean = rates.reduce((a, b) => a + b, 0) / rates.length;
    console.log(`endless 700 paces, 33 ms error at top pace: ${mean}`);
  }, 120_000);

  it("can be passed for each pair of pieces", () => {
    for (const a of pieces)
      for (const b of pieces) {
        const level = addRoad(addRoad(emptyLevel(), "r8"), a.road);
        addRoad(addRoad(level, b.road), "r8");
        const w: World = { level, tuning, wind: 1, goal: level.length - 1 };
        expect(solve(w, newHero()), `${a.road} | ${b.road}`).not.toBeNull();
      }
  }, 60_000);
});
