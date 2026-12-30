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
import { seeded } from "../src/core/rng";
import {
  forgiveness,
  replay,
  solve,
  type Jump,
  type World,
} from "./lamplighterBot";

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

  it("gives a life the moment a part's third moth is caught, once", () => {
    const r = newRun(rules, false);
    for (let i = 0; i < 2; i++) {
      expect(takeMoth(r, rules, 0)).toEqual({ caught: true, life: false });
      expect(takeMoth(r, rules, 0)).toEqual({ caught: false, life: false });
      expect(lightLamp(r, rules, 12)).toBeNull();
    }
    expect(takeMoth(r, rules, 0)).toEqual({ caught: true, life: true });
    expect(r.lives).toBe(rules.lives + 1);
    // A lost life and the same moth again give nothing more.
    flameOut(r);
    expect(takeMoth(r, rules, 0).life).toBe(false);
    expect(r.lives).toBe(rules.lives);
  });

  it("only refills lives at the end of a part", () => {
    const r = newRun(rules, false);
    r.lamps = 2;
    r.lives = 1;
    expect(lightLamp(r, rules, 12)).toEqual({ part: 0, refilled: 2 });
    expect(r.lives).toBe(rules.lives);
    r.lamps = 5;
    r.lives = 7;
    expect(lightLamp(r, rules, 12)).toEqual({ part: 1, refilled: 0 });
    expect(r.lives).toBe(7);
  });

  it("changes lives only for a flame out, a flask, moths or a part's end", () => {
    for (let seed = 1; seed <= 300; seed++) {
      const rng = seeded(seed);
      const r = newRun(rules, seed % 2 === 0);
      const base = r.easy ? rules.easyLives : rules.lives;
      for (let n = 0; n < 400 && r.lives > 0 && r.lamps < 12; n++) {
        const before = r.lives;
        const oil = r.oil;
        const roll = rng();
        if (roll < 0.1) {
          flameOut(r);
          expect(r.lives).toBe(before - 1);
        } else if (roll < 0.6) {
          const full = takeOil(r, rules, Math.floor(rng() * 9));
          expect(r.lives).toBe(before + (full ? 1 : 0));
          if (full) expect([oil, r.oil]).toEqual([rules.oilForLife - 1, 0]);
        } else if (roll < 0.85) {
          const got = takeMoth(r, rules, Math.floor(rng() * 3));
          expect(r.lives).toBe(before + (got.life ? 1 : 0));
        } else {
          const end = lightLamp(r, rules, 12);
          const refill = end && r.lamps < 12 ? Math.max(0, base - before) : 0;
          expect(end?.refilled ?? 0).toBe(refill);
          expect(r.lives).toBe(before + refill);
        }
      }
    }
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

const { paces } = content;
const normal = paces.find((p) => p.key === "normal")!.speed;
const settings = [
  { name: "standard", pace: normal, wind: 1 },
  { name: "easier", pace: normal * rules.easyPace, wind: rules.easyWind },
];

/** Presses as the page sees them: on the frames of a 60 Hz screen. */
function onFrames(jumps: Jump[], speed: number): Jump[] {
  const q = speed / (60 * STEP);
  const snap = (s: number) => Math.round(Math.ceil(s / q - 1e-9) * q);
  return jumps.map((j) => ({
    at: snap(j.at),
    hold: Math.max(1, snap(j.at + j.hold) - snap(j.at)),
  }));
}

describe("every stretch can be finished", () => {
  const report: Record<string, Record<string, string>> = {};
  it("keeps every stretch short", () => {
    for (const s of stretches)
      expect(
        lampX(buildStretch(s.road)) / (tuning.runSpeed * normal),
        s.name,
      ).toBeLessThanOrEqual(45);
  });

  for (const [i, s] of stretches.entries()) {
    it(`stretch ${i + 1}`, () => {
      const level = buildStretch(s.road);
      const row: Record<string, string> = {
        seconds: (lampX(level) / (tuning.runSpeed * normal)).toFixed(0),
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
      // Every moth too, and with presses on screen frames at every pace.
      for (const set of settings) {
        const w: World = { level, tuning, wind: set.wind, goal: lampX(level) };
        for (const moths of [false, true]) {
          const plan = solve({ ...w, moths }, newHero());
          expect(plan, `${set.name}: moth`).not.toBeNull();
          for (const p of paces) {
            const speed = p.speed * (set.wind < 1 ? rules.easyPace : 1);
            expect(
              replay({ ...w, moths }, newHero(), onFrames(plan!, speed)),
              `${set.name} ${p.name} moths ${moths}`,
            ).toBe(true);
          }
        }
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
      for (const p of paces) {
        const top = p.speed * rules.endlessTopPace;
        expect(
          replay(w, newHero(), onFrames(plan!, top)),
          `seed ${seed} ${p.name}`,
        ).toBe(true);
      }
      // 33 ms of hand error is 50 ms of game time at top pace.
      rates.push(
        forgiveness(
          w,
          newHero(),
          plan!,
          33 * normal * rules.endlessTopPace,
          40,
        ),
      );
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
