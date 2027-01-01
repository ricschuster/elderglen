// The bot on the endless line: it plans one piece at a time, for the speed it
// enters with, and keeps the plans. Timing errors are as in `forgiveness`.
import content from "../src/content/runaway-cart.json";
import { CartGame } from "../src/core/cartgame";
import { CartLine, linePace, type LinePiece } from "../src/core/cartline";
import {
  STEP,
  buildRide,
  type Cart,
  type Input,
} from "../src/core/runawaycart";
import { seeded } from "../src/core/rng";
import { solve, type Jump, type World } from "./runawayCartBot";

const { tuning } = content;
const plans = new Map<string, Jump[] | null>();

/** A piece on its own, entered at a speed. */
export function pieceWorld(piece: LinePiece, speed: number): World {
  const ride = buildRide(piece.road, tuning);
  ride.posts = [{ x: 1, speed }];
  return { ride, tuning, post: 0 };
}

export function planFor(piece: LinePiece, speed: number): Jump[] | null {
  const key = `${piece.name} ${Math.round(speed * 4)}`;
  let plan = plans.get(key);
  if (plan === undefined)
    plans.set(key, (plan = solve(pieceWorld(piece, speed)).jumps));
  return plan;
}

/**
 * Presses the button on a game of the endless line. Each press and release is off
 * by up to `ms` of real time. `stuck` names the pieces it found no way through.
 */
export function lineRider(
  of: () => { line: CartLine; distance: number },
  ms = 0,
  errorSeed = 1,
) {
  const random = seeded(errorSeed);
  const off = () => ((random() * 2 - 1) * ms * linePace(of().distance)) / 1000;
  const stuck: string[] = [];
  const jumps: Jump[] = [];
  let planned = 0;
  let release = 0;
  let step = 0;
  return {
    stuck,
    pilot(cart: Cart): Input {
      // The next piece is planned as the cart comes onto it, with the speed it has.
      const { line } = of();
      const at = line.laid.find((l) => l.x0 >= planned && cart.x >= l.x0);
      if (at) {
        planned = at.x0 + 1;
        const plan = planFor(at.piece, cart.vx);
        if (!plan) stuck.push(`${at.piece.name} at ${cart.vx.toFixed(1)}`);
        for (const j of plan ?? [])
          jumps.push({
            x: at.x0 + j.x + off() * j.speed,
            speed: j.speed,
            hold: Math.max(
              1,
              j.hold + (j.hold > 1 ? Math.round(off() / STEP) : 0),
            ),
          });
      }
      const j = jumps[0];
      const pressed = !!j && cart.x >= j.x - 1e-9;
      if (pressed) {
        release = step + j!.hold;
        jumps.shift();
      }
      return { held: step++ < release, pressed };
    },
  };
}

/** What the rider reads of a game on the endless line. */
export const lineOf = (game: CartGame) => () => ({
  line: game["line"]!,
  distance: game.distance,
});

/** Plays a seed until the crash or `seconds` of real time. */
export function lineRun(
  seed: number,
  ms = 0,
  seconds = 180,
  each?: (g: CartGame) => void,
) {
  const game = CartGame.endless(seed);
  const rider = lineRider(lineOf(game), ms, seed * 31 + ms);
  game.pilot = rider.pilot;
  game.go();
  for (let i = 0; i < seconds * 20 && game.phase === "ride"; i++) {
    game.tick(1 / 20);
    each?.(game);
  }
  return { game, stuck: rider.stuck, out: game.cart.out };
}
