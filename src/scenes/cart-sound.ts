/**
 * What The Runaway Cart sounds like (note 171, note 107): a sound for each event of the game, the
 * rolling wheels, and the goat. The tune is the director's, from the scene's key.
 */
import { audio, type AudioEngine } from "../audio/engine";
import type { CartGameEvent, CartPhase } from "../core/cartgame";
import type { Cart, Piece } from "../core/runawaycart";

type Engine = Pick<AudioEngine, "sfx" | "loop" | "hushMusic">;

interface Ridden {
  cart: Cart;
  phase: CartPhase;
  ride: { track: readonly Piece[] };
}
interface Events {
  on(event: string, fn: () => void): unknown;
  once(event: string, fn: () => void): unknown;
  off(event: string, fn: () => void): unknown;
}

/** Events with no sound of their own. */
export const SILENT: Partial<Record<CartGameEvent["type"], string>> = {
  lost: "the crash and the offended goat say it",
  restart: "the wheels start again",
  save: "nothing happens in the picture",
};

/** A landing this hard (tiles a second into the track) gets the heavy thud. */
export const HARD_IMPACT = 17;
const CARROT_GAP = 50;
/** Carrots closer together than this are one run, each a step higher. */
const RUN_GAP = 600;
const RUN_STEP = 0.02;
const RUN_STEPS = 8;
const OFFENDED_AFTER = 550;
/** Seconds in the air that make a jump a big one, and how seldom the goat says so. */
export const BIG_AIR = 0.8;
export const BLEAT_EVERY = 12000;
const CREAK_EVERY = 800;
/** Cart speeds (tiles a second) at the low and high end of the rolling sound. */
const SLOW = 5;
const FAST = 13;
const PAUSED_MUSIC = 0.4;
/** The roll stays low this long after a landing, so the landing is heard. */
const LAND_ROOM = 220;
const LAND_ROLL = 0.35;

/** The rolling wheels' pitch and level at a speed. */
export function rollAt(speed: number): { rate: number; level: number } {
  const k = Math.min(1, Math.max(0, (speed - SLOW) / (FAST - SLOW)));
  return { rate: 0.8 + 0.5 * k, level: 0.6 + 0.4 * k };
}

export class CartSound {
  private roll: ReturnType<Engine["loop"]> | undefined;
  private lastCarrot = -Infinity;
  private run = 0;
  private lastBleat = -Infinity;
  private offendedAt: number | undefined;
  private creakAt = 0;
  private air = 0;
  private landedAt = -Infinity;

  constructor(
    private readonly engine: Engine = audio,
    private readonly now: () => number = () => performance.now(),
  ) {}

  hear(e: CartGameEvent): void {
    const play = (id: string) => this.engine.sfx(`cart.${id}`);
    switch (e.type) {
      case "hop":
        return play("hop");
      case "land":
        this.landedAt = this.now();
        if (e.how === "smooth") return play("land-smooth");
        return play(e.impact >= HARD_IMPACT ? "land-hard" : "land");
      case "carrot":
        return this.carrot();
      case "pie":
      case "bell":
      case "post":
      case "over":
      case "cellar":
        return play(e.type);
      case "life":
        if (e.delta > 0) play("life");
        return;
      case "swing":
        return play("track-swing");
      case "wheel":
        return play("wheel-water");
      case "sink":
        this.creakAt = this.now() + CREAK_EVERY;
        return play("chain");
      case "snap":
        return play("chain-snap");
      case "crash":
        this.offendedAt = this.now() + OFFENDED_AFTER;
        return play("crash");
      case "ridedone":
        // The bell of a post and a pleased goat: the box has no tune for one ride.
        play("post");
        return play("goat");
      case "won":
        return play("win");
      case "lost":
      case "restart":
      case "save":
        return;
    }
  }

  private carrot(): void {
    const now = this.now();
    const since = now - this.lastCarrot;
    if (since < CARROT_GAP) return;
    this.run = since < RUN_GAP ? Math.min(RUN_STEPS, this.run + 1) : 0;
    this.lastCarrot = now;
    this.engine.sfx("cart.carrot", 1, 1 + this.run * RUN_STEP);
  }

  /** Goes quiet when the scene is paused under a menu, and stops with it. */
  follow(events: Events): this {
    const hush = () => this.stop();
    events.on("pause", hush);
    events.once("shutdown", () => {
      events.off("pause", hush);
      this.stop();
    });
    return this;
  }

  /** Once a frame, `dt` in seconds: the run (none at the title) and the scene's page. */
  frame(game: Ridden | null, page: string, dt: number): void {
    if (!game) return this.stop();
    const { cart } = game;
    const track = game.ride.track;
    const phase =
      page === "game" ? game.phase : page === "paused" ? "paused" : "card";
    const now = this.now();
    this.engine.hushMusic(phase === "paused" ? PAUSED_MUSIC : 1);
    if (phase === "card") this.offendedAt = undefined;
    if (this.offendedAt !== undefined && now >= this.offendedAt) {
      this.offendedAt = undefined;
      this.engine.sfx("cart.goat-offended");
    }
    const riding = phase === "ride";
    const on = riding && cart.grounded ? track[cart.on] : undefined;
    if (on?.chain !== undefined && now >= this.creakAt) {
      this.creakAt = now + CREAK_EVERY;
      this.engine.sfx("cart.chain", 0.8);
    }
    if (riding && !cart.grounded) {
      const before = this.air;
      this.air += dt;
      if (
        before < BIG_AIR &&
        this.air >= BIG_AIR &&
        now - this.lastBleat >= BLEAT_EVERY
      ) {
        this.lastBleat = now;
        this.engine.sfx("cart.goat");
      }
    } else this.air = 0;
    // A wheel's bucket carries the cart: its own wheels stand still.
    const rolling = !!on && on.wheel === undefined && cart.vx > 0.5;
    const { rate, level } = rollAt(cart.vx);
    this.roll ??= this.engine.loop("cart.roll");
    const room = now - this.landedAt < LAND_ROOM ? LAND_ROLL : 1;
    this.roll.set(rolling ? level * room : 0, rate);
  }

  /** The box is left: the wheels stop and the music is no longer held down. */
  stop(): void {
    this.roll?.stop();
    this.roll = undefined;
    this.offendedAt = undefined;
    this.engine.hushMusic(1);
  }
}
