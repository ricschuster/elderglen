import { describe, expect, it } from "vitest";
import content from "../src/content/runaway-cart.json";
import {
  STEP,
  buildRide,
  cartAngle,
  crash,
  finishRide,
  lineY,
  newCart,
  newRun,
  present,
  sinkOf,
  slopeUnder,
  stepCart,
  take,
  timeScale,
  wheelAt,
  type Cart,
  type CartEvent,
  type Ride,
} from "../src/core/runawaycart";
import {
  forgiveness,
  replay,
  solve,
  spots,
  type World,
} from "./runawayCartBot";

const { tuning, rules, rides } = content;
const idle = { held: false, pressed: false };
const road = (line: string) => buildRide([line], tuning);

/** Runs without pressing until `x`, a crash or ten seconds. */
function run(ride: Ride, x: number, cart: Cart = newCart(ride, tuning)) {
  const events: CartEvent[] = [];
  for (let i = 0; i < 1200 && !cart.out && cart.x < x; i++)
    events.push(...stepCart(ride, cart, idle, tuning));
  return { cart, events };
}

/** One jump taken at `x`, held for `hold` steps, until the cart is down. */
function hop(ride: Ride, x: number, hold: number, speed = tuning.cruise) {
  const { cart } = run(ride, x);
  cart.vx = speed;
  const from = cart.x;
  const events: CartEvent[] = [];
  let top = cart.y;
  for (let i = 0; i < 600 && !cart.out && (i === 0 || !cart.grounded); i++) {
    const input = { held: i < hold, pressed: i === 0 };
    events.push(...stepCart(ride, cart, input, tuning));
    top = Math.max(top, cart.y);
  }
  return { cart, events, top, length: cart.x - from };
}

const landing = (events: CartEvent[]) => events.find((e) => e.type === "land")!;

describe("the track", () => {
  it("speeds the cart downhill, slows it uphill and drifts to cruise", () => {
    expect(run(road("d20:8"), 20).cart.vx).toBeGreaterThan(tuning.cruise + 2);
    expect(run(road("u20:5"), 20).cart.vx).toBeLessThan(tuning.cruise - 1);
    expect(run(road("d80:60"), 80).cart.vx).toBe(tuning.maxSpeed);
    expect(run(road("u80:60"), 60).cart.vx).toBe(tuning.minSpeed);
    const ride = road("f60");
    const cart = newCart(ride, tuning);
    cart.vx = 12;
    run(ride, 50, cart);
    expect(cart.vx).toBeLessThan(11);
    expect(cart.vx).toBeGreaterThan(tuning.cruise);
  });

  it("stays on over a crest and reports the slope", () => {
    const ride = road("u8:3 d8:3 f20");
    const cart = newCart(ride, tuning);
    while (cart.x < 14) {
      stepCart(ride, cart, idle, tuning);
      expect(cart.grounded).toBe(true);
    }
    expect(slopeUnder(ride, cart)).toBeCloseTo(-3 / 8);
    expect(cartAngle(ride, cart)).toBeLessThan(0);
  });

  it("jumps higher when held and further when faster", () => {
    const ride = road("f60");
    const tap = hop(ride, 5, 1);
    const full = hop(ride, 5, 60);
    expect(full.top).toBeCloseTo(tuning.jumpHeight, 0);
    expect(tap.top).toBeLessThan(full.top - 1);
    expect(hop(ride, 5, 60, 12).length).toBeGreaterThan(full.length + 3);
  });

  it("is thrown by a rising end, and a rise adds to a jump", () => {
    const ride = road("u8:4 g20 f4");
    const { cart } = run(ride, 8.05);
    expect(cart.grounded).toBe(false);
    expect(cart.vy).toBeGreaterThan(2);
    const up = hop(road("u30:15"), 5, 60);
    const flat = hop(road("f60"), 5, 60);
    expect(up.cart.out).toBe("");
    expect(up.top - (5 - 1) * 0.5).toBeGreaterThan(flat.top);
  });

  it("loses speed on a hard landing and keeps it downhill", () => {
    const flat = hop(road("f60"), 5, 60, 10);
    const hard = landing(flat.events);
    expect(hard).toMatchObject({ how: "hard" });
    expect(flat.cart.vx).toBeLessThan(10);
    expect(flat.cart.vx).toBeGreaterThanOrEqual(10 * (1 - tuning.maxLoss));
    const down = hop(road("d60:30"), 5, 1, 10);
    expect(landing(down.events)).toMatchObject({ how: "smooth" });
    expect(down.cart.vx).toBeGreaterThan(10 * (1 - tuning.smoothLoss));
    const long = hop(road("d60:30"), 5, 60, 10);
    expect(long.cart.vx).toBeGreaterThan(flat.cart.vx);
  });

  it("keeps all its speed coming down on a hill, even held right down", () => {
    for (const line of ["d90:45", "d90:30"]) {
      const { cart, events } = hop(road(line), 5, 60, 10);
      expect(landing(events), line).toMatchObject({ loss: 0 });
      expect(cart.vx, line).toBeGreaterThanOrEqual(10);
    }
    for (const line of ["f60", "u60:20"])
      expect(landing(hop(road(line), 5, 60, 10).events), line).toMatchObject({
        how: "hard",
      });
  });

  it("passes under a shelf and lands on it from above", () => {
    const under = road("f8 ^f8@1.4 f20");
    expect(run(under, 20).cart).toMatchObject({ out: "", y: 0 });
    const { cart } = hop(under, 5, 60);
    expect(cart).toMatchObject({ out: "", y: 1.4 });
  });

  it("crashes in a gap or on a track end, and forgives a small ledge", () => {
    expect(run(road("f8 g4 f8"), 20).cart.out).toBe("gap");
    expect(run(road("f8 s+1 f8"), 20).cart.out).toBe("bump");
    expect(run(road("f8 s+0.3 f8"), 14).cart).toMatchObject({
      out: "",
      y: 0.3,
    });
    expect(run(road("f8 s-2 f8"), 15).cart).toMatchObject({ out: "", y: -2 });
  });

  it("swings bell track into place only when the bell rings", () => {
    const ride = road("B3@3 f12 =f10 g10 f20");
    expect(run(ride, 30).cart.out).toBe("gap");
    const cart = newCart(ride, tuning);
    const events: CartEvent[] = [];
    for (let i = 0; i < 400; i++)
      events.push(
        ...stepCart(ride, cart, { held: true, pressed: i === 0 }, tuning),
      );
    expect(events).toContainEqual({ type: "bell", id: 0 });
    expect(run(ride, 30, cart).cart.out).toBe("");
  });

  it("restarts from the last post passed", () => {
    const ride = road("f10 S9 f10 S f10");
    const { cart, events } = run(ride, 25);
    expect(events.filter((e) => e.type === "post")).toHaveLength(2);
    expect(cart.post).toBe(1);
    expect(newCart(ride, tuning, 0)).toMatchObject({ x: 10, vx: 9 });
    expect(newCart(ride, tuning, cart.post)).toMatchObject({
      x: 20,
      vx: tuning.cruise,
      grounded: true,
    });
  });
});

describe("the water wheel", () => {
  it("sets its bucket by where the cart is, whatever the speed", () => {
    const ride = road("f8 w12:4 f20");
    for (const speed of [5, 12]) {
      const cart = newCart(ride, tuning);
      cart.vx = speed;
      run(ride, 14, cart);
      expect(cart.grounded).toBe(true);
      expect(cart.y).toBeCloseTo(wheelAt(ride.wheels[0]!, cart.x).y, 1);
      expect(cartAngle(ride, cart)).toBe(0);
      expect(slopeUnder(ride, cart)).toBe(0);
    }
    const { cart } = run(ride, 30);
    expect([cart.out, cart.y]).toEqual(["", 4]);
  });

  it("carries the cart over the top, and up there a ledge is in reach", () => {
    const ride = road("f8 o16:3.5 g-7 ^f11@4.5 g7 f20");
    expect(run(ride, 40).cart).toMatchObject({ out: "", y: 0 });
    expect(hop(ride, 15, 60).cart.y).toBe(4.5);
    expect(hop(ride, 8.5, 60).cart.y).toBeLessThan(4.5);
  });
});

describe("hanging track", () => {
  const first = (ride: Ride) => ride.track.find((p) => p.chain !== undefined)!;

  it("sinks slowly, then faster, once the cart is on it", () => {
    const ride = road("f8 h12 f8");
    const { cart } = run(ride, 8);
    const sunk: number[] = [];
    for (const x of [11, 14, 17]) {
      run(ride, x, cart);
      sunk.push(sinkOf(first(ride), cart));
    }
    expect(sunk[0]!).toBeGreaterThan(0);
    expect(sunk[2]! - sunk[1]!).toBeGreaterThan(sunk[1]! - sunk[0]!);
    expect(cart.y).toBeCloseTo(-sunk[2]!);
  });

  it("drops away under a lingering cart and hangs again after a crash", () => {
    const ride = road("f8 h30 f8");
    const { cart } = run(ride, 45);
    expect(cart.out).toBe("gap");
    expect(present(first(ride), cart)).toBe(false);
    const again = newCart(ride, tuning);
    expect(present(first(ride), again)).toBe(true);
    expect(sinkOf(first(ride), again)).toBe(0);
  });

  it("pays for hopping early with the ledge above", () => {
    const ride = road("f8 h11 g-5 ^f10@2.6 g5 g2 f20");
    expect(hop(ride, 10, 60).cart.y).toBe(2.6);
    expect(hop(ride, 17, 60).cart.y).toBeLessThan(2.6);
  });

  it("sags in short slopes that sink as one", () => {
    const ride = road("f8 v12:1.5 f8");
    const parts = ride.track.filter((p) => p.chain === 0);
    expect(parts.length).toBeGreaterThan(5);
    expect(Math.min(...parts.map((p) => p.y1))).toBeCloseTo(-1.5);
    expect(parts.at(-1)!.y1).toBeCloseTo(0);
  });
});

describe("a run", () => {
  it("gives a life for carrots and for both pies, once each", () => {
    const r = newRun(rules, false);
    for (let i = 0; i < rules.carrotsForLife - 1; i++)
      expect(take(r, rules, "carrot", i)).toBe(false);
    expect(take(r, rules, "carrot", 0)).toBe(false); // already counted
    expect(take(r, rules, "carrot", 99)).toBe(true);
    expect(take(r, rules, "pie", 0)).toBe(false);
    expect(take(r, rules, "pie", 0)).toBe(false);
    expect(take(r, rules, "pie", 1)).toBe(true);
    expect(r.lives).toBe(rules.lives + 2);
  });

  it("ends without lives and fills them after a ride", () => {
    const r = newRun(rules, false);
    expect(crash(r)).toBe(false);
    expect(crash(r)).toBe(false);
    finishRide(r, rules);
    expect([r.ride, r.lives]).toEqual([1, rules.lives]);
    for (let i = 1; i < rules.lives; i++) expect(crash(r)).toBe(false);
    expect(crash(r)).toBe(true);
    const easy = newRun(rules, true);
    expect(easy.lives).toBe(rules.easyLives);
    expect(timeScale(easy, rules)).toBeLessThan(1);
  });
});

describe("the rides", () => {
  const built = rides.map((r) => ({ ...r, ride: buildRide(r.road, tuning) }));
  const report: Record<string, object> = {};
  const rates: number[] = [];

  for (const [i, { name, ride }] of built.entries()) {
    it(`${name} can be finished every way`, () => {
      const row: Record<string, string> = {};
      const bells = ride.bells.length
        ? (["ring", "miss"] as const)
        : [undefined];
      for (const easy of [false, true])
        for (const bell of bells)
          for (const pies of [false, true]) {
            const w: World = { ride, tuning, easy, bells: bell, pies };
            const label = `${easy ? "easier" : "standard"} ${bell ?? ""} ${pies ? "pies" : ""}`;
            const { jumps, stuck } = solve(w);
            expect(jumps, `${label}: stuck at ${stuck}`).not.toBeNull();
            let steps = 0;
            const end = replay(w, jumps!, undefined, Infinity, () => steps++);
            expect(end.out, label).toBe("");
            expect(end.x).toBeGreaterThanOrEqual(ride.finish);
            if (pies) expect(end.pies).toHaveLength(2);
            const seconds = steps * STEP;
            expect(seconds, label).toBeGreaterThan(60);
            expect(seconds, label).toBeLessThan(76);
            if (!easy && !pies) row[`${bell ?? ""} s`] = seconds.toFixed(0);
          }
      for (let post = 0; post < ride.posts.length; post++)
        expect(
          solve({ ride, tuning, post }).jumps,
          `from post ${post}`,
        ).not.toBeNull();

      const w: World = { ride, tuning, bells: bells.at(-1) };
      const plan = solve(w).jumps!;
      rates[i] = forgiveness(w, plan, 60);
      const worst = spots(w, plan, 60)
        .sort((a, b) => b.fail - a.fail)
        .slice(0, 2);
      const floors: Record<string, number> = {
        "The Pit Head": 0.9,
        "The Water Wheels": 0.5,
        "The Hanging Track": 0.4,
      };
      expect(rates[i]).toBeGreaterThanOrEqual(floors[name] ?? 0.45);
      expect(worst[0]!.fail, `spot ${worst[0]!.x}`).toBeLessThanOrEqual(0.25);
      row["60ms"] = `${Math.round(rates[i]! * 100)}%`;
      row.worst = worst
        .map((s) => `x${s.x}: ${Math.round(s.fail * 100)}%`)
        .join(", ");
      report[name] = row;
    }, 30_000);
  }

  it("draws each carrot arc for the speed the cart has there", () => {
    for (const { name, ride } of built) {
      const w: World = {
        ride,
        tuning,
        bells: ride.bells.length ? "miss" : undefined,
      };
      const speeds: number[] = [];
      replay(w, solve(w).jumps!, undefined, Infinity, (c) =>
        ride.arcs.forEach((a, i) => {
          if (speeds[i] === undefined && c.x >= a.x) speeds[i] = c.vx;
        }),
      );
      ride.arcs.forEach((a, i) =>
        expect(
          Math.abs(a.speed / speeds[i]! - 1),
          `${name} at ${a.x}: ${a.speed} for ${speeds[i]!.toFixed(1)}`,
        ).toBeLessThan(0.15),
      );
    }
  });

  it("is most forgiving on the first ride", () => {
    console.table(report);
    for (const rate of rates.slice(1))
      expect(rates[0]!).toBeGreaterThan(rate + 0.2);
  });

  it("has two pies and two posts each, and no long dull stretch", () => {
    for (const { name, ride } of built) {
      expect(ride.pies).toHaveLength(2);
      expect(ride.posts).toHaveLength(2);
      const marks = [
        ...ride.track.flatMap((p) => [p.x0, p.x1]),
        ...[...ride.carrots, ...ride.pies, ...ride.bells].map((o) => o.x),
        ...ride.posts.map((p) => p.x),
      ]
        .filter((x) => x <= ride.finish)
        .sort((a, b) => a - b);
      // About three seconds at normal speed.
      for (let i = 1; i < marks.length; i++)
        expect(
          marks[i]! - marks[i - 1]!,
          `${name} at ${marks[i - 1]}`,
        ).toBeLessThanOrEqual(3 * tuning.cruise + 1);
    }
  });

  it("hangs no carrot in the rails", () => {
    for (const { name, road: lines } of rides) {
      const ride = buildRide(lines, tuning);
      const sunk = ride.carrots.flatMap((c) =>
        ride.track
          .filter((p) => c.x >= p.x0 && c.x <= p.x1)
          .map((p) => c.y - lineY(p, c.x))
          .filter((above) => above > -0.9 && above < 0.25)
          .map((above) => `${c.x.toFixed(1)}: ${above.toFixed(2)}`),
      );
      expect(sunk, name).toEqual([]);
    }
  });

  it("needs the speed of the hills on the Long Drop", () => {
    const flat = { ...tuning, slopeAccel: 0 };
    const ride = buildRide(rides[1]!.road, flat);
    expect(solve({ ride, tuning: flat }).jumps).toBeNull();
  });
});
