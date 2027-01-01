import { describe, expect, it } from "vitest";
import content from "../src/content/runaway-cart.json";
import { keepCartGame, newCartBox, cartBoard } from "../src/core/cartbox";
import { CartGame, newCartSave } from "../src/core/cartgame";
import {
  CartLine,
  LINE_PIECES,
  linePace,
  linePicker,
  type LinePiece,
} from "../src/core/cartline";
import { STEP, buildRide, newCart, stepCart } from "../src/core/runawaycart";
import { forgiveness, replay, solve } from "./runawayCartBot";
import { lineRider, lineRun, pieceWorld, planFor } from "./runawayCartLineBot";

const { tuning, endless } = content;
const seconds = 1 / 20;

describe("the pieces of the endless line", () => {
  it("are possible at every speed they are entered with, pies or not", () => {
    for (const piece of LINE_PIECES) {
      for (const speed of [5.5, 7, 9, 11, tuning.maxSpeed])
        for (const pies of [false, true])
          expect(
            solve({ ...pieceWorld(piece, speed), pies }).jumps,
            `${piece.name} at ${speed}${pies ? " with pies" : ""}`,
          ).not.toBeNull();
      // At the top pace the clock runs faster, so the same hands err more.
      const w = pieceWorld(piece, tuning.cruise);
      const plan = planFor(piece, tuning.cruise)!;
      expect(
        forgiveness(w, plan, 60 * endless.topPace, 40),
        piece.name,
      ).toBeGreaterThanOrEqual(0.5);
    }
  }, 60_000);

  it("reward a rung bell with a kinder, richer road", () => {
    const belled = LINE_PIECES.filter((p) => p.road.join(" ").includes("B"));
    expect(belled.length).toBeGreaterThan(0);
    for (const piece of belled) {
      const ride = buildRide(piece.road, tuning);
      const [rung, missed] = (["ring", "miss"] as const).map((bells) => {
        const w = { ride, tuning, bells };
        const plan = solve(w).jumps!;
        return {
          rate: forgiveness(w, plan, 60, 40),
          carrots: replay(w, plan).carrots.length,
        };
      });
      expect(rung!.rate, piece.name).toBeGreaterThanOrEqual(missed!.rate);
      expect(rung!.carrots, piece.name).toBeGreaterThan(missed!.carrots);
    }
  }, 60_000);

  it("are short, and begin and end on level track", () => {
    expect(LINE_PIECES.length).toBeGreaterThanOrEqual(18);
    for (const piece of LINE_PIECES) {
      const words = piece.road.join(" ").split(" ");
      expect([words[0]![0], words.at(-1)![0]], piece.name).toEqual(["f", "f"]);
      const { finish } = buildRide(piece.road, tuning);
      expect(finish / tuning.cruise, piece.name).toBeGreaterThan(5.5);
      expect(finish / tuning.cruise, piece.name).toBeLessThan(14);
    }
  });

  it("join in every order", () => {
    // One long line in which each piece follows each other one once.
    const order: LinePiece[] = [];
    const used = new Set<string>();
    const walk = (a: number) => {
      LINE_PIECES.forEach((_, b) => {
        if (a === b || used.has(`${a} ${b}`)) return;
        used.add(`${a} ${b}`);
        walk(b);
      });
      order.push(LINE_PIECES[a]!);
    };
    walk(0);
    order.reverse();
    const n = LINE_PIECES.length;
    expect(order).toHaveLength(n * (n - 1) + 1);

    let at = 0;
    const line = new CartLine(
      1,
      tuning,
      () => order[at++] ?? LINE_PIECES[at % 2]!,
    );
    const cart = newCart(line.ride, tuning);
    // Timing is not the point here, so the line stays at the starting pace.
    const rider = lineRider(() => ({ line, distance: 0 }));
    const end = order.reduce(
      (sum, p) => sum + buildRide(p.road, tuning).finish,
      0,
    );
    let most = 0;
    while (!cart.out && cart.x < end) {
      stepCart(line.ride, cart, rider.pilot(cart), tuning);
      line.advance(cart);
      most = Math.max(most, line.ride.track.length);
    }
    const here = line.laid.find((l) => cart.x < l.x1)?.piece.name;
    expect([cart.out, here, rider.stuck]).toEqual(["", here, []]);
    // What is behind is dropped, so the road stays small however far it goes.
    expect(end).toBeGreaterThan(20000);
    expect(most).toBeLessThan(400);
    expect(line.laid.length).toBeLessThan(8);
    expect(line.ride.carrots.length).toBeLessThan(400);
    expect(Object.keys(line.ride.buckets).length).toBeLessThan(20);
    expect(cart.carrots.length).toBeLessThan(200);
  }, 60_000);
});

describe("the line a seed gives", () => {
  const pieces = (seed: number, count = 300) => {
    const pick = linePicker(seed);
    return Array.from({ length: count }, pick);
  };

  it("is the same for the same seed", () => {
    expect(pieces(5)).toEqual(pieces(5));
    expect(pieces(5)).not.toEqual(pieces(6));
  });

  it("starts easy, calms down after two hard pieces and breathes", () => {
    for (let seed = 1; seed <= 50; seed++) {
      const line = pieces(seed);
      expect(line[0]!.level).toBe(1);
      expect(line[1]!.level).toBe(1);
      line.forEach((p, i) => {
        expect(p).not.toBe(line[i - 1]);
        expect(!!p.rest).toBe(i % endless.restEvery === endless.restEvery - 1);
        if (i > 1 && line[i - 1]!.level === 3 && line[i - 2]!.level === 3)
          expect(p.level).toBeLessThan(3);
      });
      expect(line.filter((p) => p.level === 3).length).toBeGreaterThan(60);
    }
  });

  it("changes its scenery soon enough, and not back to the one before", () => {
    for (let seed = 1; seed <= 100; seed++) {
      const line = new CartLine(seed * 7919, tuning);
      const cart = newCart(line.ride, tuning);
      const shown: string[] = [];
      let since = 0;
      let longest = 0;
      for (; cart.x < 2500; cart.x += 10) {
        line.advance(cart);
        const now = line.sceneryAt(cart.x);
        if (now !== shown.at(-1)) {
          expect(shown.slice(-2)).not.toContain(now);
          shown.push(now);
          since = cart.x;
        }
        longest = Math.max(longest, cart.x - since);
      }
      expect(new Set(shown).size).toBeGreaterThan(3);
      expect(longest).toBeLessThan(700);
    }
  }, 60_000);

  it("can be run for three minutes, whatever the seed", () => {
    for (let seed = 1; seed <= 200; seed++) {
      const { game, out, stuck } = lineRun(seed);
      expect([seed, out, stuck]).toEqual([seed, "", []]);
      expect(game.distance).toBeGreaterThan(1400);
    }
  }, 60_000);
});

describe("a run on the endless line", () => {
  it("speeds up slowly to a top pace", () => {
    expect(linePace(0)).toBe(1);
    expect(linePace(endless.rampTiles / 2)).toBeCloseTo(
      (1 + endless.topPace) / 2,
    );
    expect(linePace(1e6)).toBe(endless.topPace);
  }, 60_000);

  it("has one life, and scores distance, carrots and pies", () => {
    const g = CartGame.endless(9);
    expect([g.phase, g.isEndless, g.score, g.saved]).toEqual([
      "card",
      true,
      0,
      null,
    ]);
    g.go();
    const seen: string[] = [];
    for (let i = 0; i < 20 * 120 && g.phase !== "over"; i++)
      seen.push(...g.tick(seconds).map((e) => e.type));
    expect(g.phase).toBe("over");
    expect(seen.filter((t) => t === "crash")).toHaveLength(1);
    expect(g.carrotsCaught).toBeGreaterThan(0);
    expect(g.score).toBe(
      g.distance +
        g.carrotsCaught * endless.carrotPoints +
        g.piesCaught * endless.piePoints,
    );
  });

  it("ends when left, and the box keeps only a better score", () => {
    const box = newCartBox();
    keepCartGame(box, new CartGame({ ...newCartSave(false), ride: 2 }));
    const { game } = lineRun(2, 0, 20);
    expect(game.leave().map((e) => e.type)).toEqual(["over", "save"]);
    expect(game.phase).toBe("over");
    expect(game.tick(STEP * 4)).toEqual([]);
    keepCartGame(box, game);
    expect([box.best, box.standard!.ride]).toEqual([game.score, 2]);
    keepCartGame(box, CartGame.endless(1));
    expect(box.best).toBe(game.score);
  });

  it("has villagers to beat, from a short first try to a very long run", () => {
    const board = cartBoard(0).filter((e) => !e.you);
    const scores = board.map((e) => e.score);
    expect(Math.min(...scores)).toBeLessThanOrEqual(200);
    expect(Math.max(...scores)).toBeGreaterThanOrEqual(7000);
  });
});
