import { describe, expect, it } from "vitest";
import content from "../src/content/runaway-cart.json";
import {
  CART_RIDES,
  CartGame,
  newCartSave,
  type CartGameEvent,
  type CartPhase,
  type CartSave,
} from "../src/core/cartgame";
import { STEP, type Cart, type Tuning } from "../src/core/runawaycart";
import { solve, type Jump, type World } from "./runawayCartBot";

const { tuning } = content;
const DT = 1 / 60;

const game = (more: Partial<CartSave> = {}, t: Tuning = tuning) => {
  const g = new CartGame({ ...newCartSave(more.easy === true), ...more }, t);
  g.go();
  return g;
};

/** Ticks with no button until a phase, and returns what happened. */
function until(g: CartGame, phase: CartPhase) {
  const seen: CartGameEvent[] = [];
  for (let i = 0; i < 60 * 200 && g.phase !== phase; i++)
    seen.push(...g.tick(DT));
  expect(g.phase).toBe(phase);
  return seen;
}

/** Plays the bot's jumps to the end of the ride. */
function ridden(g: CartGame, world: Partial<World> = {}) {
  const jumps = solve({ ride: g.ride, tuning, ...world }).jumps!;
  let next = 0;
  let steps = 0;
  let release = 0;
  g.pilot = (cart: Cart) => {
    const j: Jump | undefined = jumps[next];
    const pressed = !!j && cart.x >= j.x - 1e-9;
    if (pressed) {
      release = steps + j!.hold;
      next++;
    }
    return { held: steps++ < release, pressed };
  };
  return until(g, g.lastRide ? "won" : "done");
}

const types = (events: CartGameEvent[]) => events.map((e) => e.type);

describe("a ride of the cart", () => {
  it("waits on the ride card, then hops on the button", () => {
    const g = new CartGame(newCartSave(false));
    expect(g.tick(DT, true, true)).toEqual([]);
    expect([g.phase, g.cart.x]).toEqual(["card", 1]);
    g.go();
    expect(types(g.tick(DT, true, true))).toContain("hop");
    expect(g.message).toBe("Tap to hop. Hold to jump higher.");
  });

  it("keeps a press that falls between two steps", () => {
    const g = game();
    expect(g.tick(STEP / 4, false, true)).toEqual([]);
    expect(types(g.tick(STEP * 2))).toContain("hop");
  });

  it("has moved the saved run on before the tally shows", () => {
    const g = game();
    const seen: CartGameEvent[] = [];
    const jumps = ridden(g);
    seen.push(...jumps);
    expect(types(seen)).toContain("post");
    expect(types(seen).at(-1)).toBe("ridedone");
    expect([g.rideName, g.saved!.ride, g.saved!.post]).toEqual([
      "The Pit Head",
      1,
      -1,
    ]);
    // Leaving from the tally and coming back goes on with the next ride.
    g.leave();
    expect(new CartGame(g.saved!).rideName).toBe("The Long Drop");
    expect(g.tally.carrots).toBeGreaterThan(20);
    g.next();
    expect([g.phase, g.rideName]).toEqual(["card", "The Long Drop"]);
  });

  it.each([
    [false, content.rules.lives],
    [true, content.rules.easyLives],
  ])("gives a try for every life (easy %s)", (easy, tries) => {
    const g = game({ easy });
    const shown: number[] = [];
    let crashes = 0;
    for (let i = 0; i < 60 * 300 && g.phase !== "over"; i++) {
      for (const e of g.tick(DT)) if (e.type === "crash") crashes++;
      if ((g.phase as CartPhase) !== "over") shown.push(g.lives);
    }
    expect([g.phase, crashes]).toEqual(["over", tries]);
    expect(Math.min(...shown)).toBe(1);
    expect(g.lives).toBe(0);
    expect(g.saved).toBeNull();
  });

  it("says what carrots, pies and a crash do, one line at a time", () => {
    const g = game();
    const seen = new Set<string>();
    const add = () => g.message && seen.add(g.message);
    const jumps = solve({ ride: g.ride, tuning, pies: true }).jumps!;
    let next = 0;
    let steps = 0;
    let release = 0;
    g.pilot = (cart) => {
      const pressed = next < jumps.length && cart.x >= jumps[next]!.x - 1e-9;
      if (pressed) release = steps + jumps[next++]!.hold;
      return { held: steps++ < release, pressed };
    };
    while (g.phase === "ride") {
      g.tick(DT);
      add();
    }
    expect([...seen]).toEqual([
      "Tap to hop. Hold to jump higher.",
      "200 carrots give a life.",
      "Signal post",
      "Both pies of a ride give a life.",
    ]);

    // A crash while the hint is up waits its turn.
    const h = game();
    h.cart.y -= 20;
    h.cart.grounded = false;
    h.tick(DT);
    expect([h.phase, h.message]).toEqual([
      "crash",
      "Tap to hop. Hold to jump higher.",
    ]);
    const lines: string[] = [];
    for (let i = 0; i < 60 * 6; i++) {
      h.tick(DT);
      if (h.message && lines.at(-1) !== h.message) lines.push(h.message);
    }
    expect(lines).toContain("A crash costs a life.");
  });

  /** Taps once at `x`, runs until the cart is back after a crash, and gives the lines. */
  function tapAt(g: CartGame, x: number) {
    let done = false;
    g.pilot = (cart) => {
      const pressed = !done && cart.x >= x;
      done ||= pressed;
      return { held: false, pressed };
    };
    const lines = new Set<string>();
    let crashed = false;
    let was = g.message;
    for (let i = 0; i < 60 * 30; i++) {
      const seen = types(g.tick(DT));
      // Only lines that newly came up.
      if (g.message !== was) lines.add((was = g.message));
      crashed ||= seen.includes("crash");
      if (seen.includes("restart") || g.cart.x > x + 15) break;
    }
    return { crashed, lines };
  }

  it.each([
    [6, "Faster makes it further."],
    [11, "Jump later, right at the edge."],
  ])(
    "tips a second fall just short of the same edge (speed %s)",
    (cruise, tip) => {
      const t = { ...tuning, cruise, slopeAccel: 0 };
      const fresh = () => {
        const g = game({}, t);
        g.cannotLose = true;
        return g;
      };
      const edge = fresh().ride.track.find(
        (p, i, all) => i > 0 && p.x0 > all[i - 1]!.x1 + 0.5,
      )!.x0;
      // A place to press from that falls just short.
      let from = 0;
      for (let x = edge - 12; x < edge && !from; x += 0.25) {
        const g = fresh();
        tapAt(g, x);
        if ([...tapAt(g, x).lines].includes(tip)) from = x;
      }
      expect(from).toBeGreaterThan(0);
      const g = fresh();
      const first = tapAt(g, from);
      expect([first.crashed, first.lines.has(tip)]).toEqual([true, false]);
      expect(tapAt(g, from).lines.has(tip)).toBe(true);
      expect(tapAt(g, from).lines.has(tip)).toBe(false);
    },
  );

  it("takes being left in the air as the fall", () => {
    const g = game();
    g.tick(DT, true, true);
    expect(g.cart.grounded).toBe(false);
    expect(g.leavingIsFall).toBe(true);
    expect(types(g.leave())).toEqual(["crash", "lost", "save"]);
    expect(g.saved!.lives).toBe(content.rules.lives - 1);
  });

  it("loses nothing when left on the ground or closed on the player", () => {
    const h = game({ ride: 1, post: 0 });
    expect(h.cart.x).toBe(h.ride.posts[0]!.x);
    expect(types(h.leave())).toEqual(["save"]);
    h.tick(DT, true, true);
    expect(types(h.leave(false))).toEqual(["save"]);
    expect([h.saved!.lives, h.saved!.post]).toEqual([content.rules.lives, 0]);
  });

  it("names the signal post the first time in a run", () => {
    const named = (g: CartGame) => {
      const jumps = solve({ ride: g.ride, tuning }).jumps!;
      let next = 0;
      let steps = 0;
      let release = 0;
      g.pilot = (cart: Cart) => {
        const j = jumps[next];
        const pressed = !!j && cart.x >= j.x - 1e-9;
        if (pressed) {
          release = steps + j!.hold;
          next++;
        }
        return { held: steps++ < release, pressed };
      };
      const posts = new Set<number>();
      let shown = 0;
      let last = "";
      for (let i = 0; i < 60 * 200 && g.phase !== "done"; i++) {
        g.tick(DT);
        if (g.message !== last && g.message === "Signal post") shown++;
        last = g.message;
        if (g.cart.post >= 0) posts.add(g.cart.post);
      }
      // The kept post is reset at the finish; the cart's own stays, for the top bar.
      expect([g.post, g.cart.post]).toEqual([-1, g.ride.posts.length - 1]);
      return [shown, posts.size > 0];
    };
    expect(named(game())).toEqual([1, true]);
    expect(named(game({ ride: 1 }))).toEqual([0, true]);
  });

  it("tells of the machines as they are used", () => {
    const happened = (ride: number) => {
      const g = game({ ride });
      return ridden(g, g.ride.bells.length ? { bells: "ring" } : {});
    };
    const wheels = happened(2).filter((e) => e.type === "wheel");
    expect(wheels.length).toBeGreaterThan(1);
    expect(wheels[0]).toMatchObject({ id: 0, on: true });
    expect(wheels[1]).toMatchObject({ id: 0, on: false });
    expect(types(happened(3))).toEqual(
      expect.arrayContaining(["bell", "swing"]),
    );
    expect(types(happened(4))).toEqual(
      expect.arrayContaining(["sink", "snap"]),
    );
  }, 60_000);

  it("opens the cellar as the second ride is finished", () => {
    const g = game({ ride: 1, taken: ["0:p:0", "0:p:1"] });
    const seen = ridden(g, { pies: true });
    expect(types(seen)).toContain("cellar");
    g.next();
    expect([g.rideName, g.isCellar]).toEqual(["The Root Cellar", true]);
    expect(CART_RIDES).toHaveLength(content.rules.rides + 1);
  });

  it("is won on the last ride, with the feast for every pie", () => {
    const pies = [0, 1, 2, 3, 4].flatMap((r) => [`${r}:p:0`, `${r}:p:1`]);
    const g = game({ ride: 5, taken: pies });
    const seen = ridden(g, { pies: true });
    expect(types(seen).at(-1)).toBe("won");
    expect([g.won, g.feast, g.pies, g.saved]).toEqual([true, true, 12, null]);
    const easy = game({ ride: 5, taken: pies, easy: true });
    ridden(easy, { pies: true, easy: true });
    expect([easy.won, easy.feast]).toEqual([true, false]);
  }, 60_000);

  it("stops in front of the hay wagon after a long frame too", () => {
    const g = game({ ride: 5 });
    const wagon = g.ride.finish + 2;
    const tick = g.tick.bind(g);
    // The last stretch in one frame of a second.
    g.tick = (dt, held, pressed) =>
      tick(g.cart.x >= g.ride.finish - 1 ? 1 : dt, held, pressed);
    ridden(g);
    expect(g.cart.x).toBeGreaterThanOrEqual(wagon);
    expect(g.cart.x).toBeLessThan(wagon + 0.5);
  }, 60_000);
});
