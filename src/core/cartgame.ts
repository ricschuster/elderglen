/**
 * A game of The Runaway Cart being played (note 171): the ride card, the ride, the waits
 * after a crash and at the finish, lives, the lines on the picture and the run from the
 * first ride to the win. The scene feeds it time and the one button and reads what
 * happened; it only draws and sounds. Free of Phaser and the DOM.
 */
import content from "../content/runaway-cart.json";
import { CartLine, linePace, lineScore } from "./cartline";
import {
  CELLAR_PLACE,
  STEP,
  buildRide,
  cellarOpen,
  crash,
  finishRide,
  newCart,
  newRun,
  present,
  rideNow,
  sinkOf,
  stepCart,
  take,
  timeScale,
  type Cart,
  type CartEvent,
  type Input,
  type Piece,
  type Ride,
  type RideData,
  type Run,
  type Tuning,
} from "./runawaycart";

const { rules } = content;
const rides = content.rides as RideData[];
const cellar = content.cellar as RideData;

/** Every ride there is: the six of a run, then the hidden one. */
export const CART_RIDES: RideData[] = [...rides, cellar];
/** The run with no end, as the title and the ride card name it. */
export const ENDLESS_NAME = "The Endless Line";
const ENDLESS_HINT = "One life. How far can you go?";

/** One line for each, in the same order. */
export const CART_HINTS = [
  "Tap to hop. Hold to jump higher.",
  "The faster you go, the further you jump.",
  "Ride the wheel. Jump off where you want to go.",
  "Hop into a bell to move the track.",
  "This track sinks. Keep moving.",
  "Everything at once. You know how.",
  "Nobody is looking. Eat!",
];

export const CRASH_WAIT = 1.1;
/** Seconds the cart rolls on past the finish. */
export const FINISH_WAIT = 1.2;
const LINE_TIME = 2.5;
/** A fall this many tiles before the far edge, or less, was nearly there. */
const NEARLY = 2.5;
/** A carrot arc this far before an edge was drawn for that gap. */
const ARC_NEAR = 14;

/** A run as it is kept: where to go on from. */
export interface CartSave extends Run {
  /** The last signal post passed, or -1. */
  post: number;
  /** Seconds played. */
  time: number;
  /** The ride of each life lost, as a place in CART_RIDES. */
  lost: number[];
}

export const newCartSave = (easy: boolean): CartSave => ({
  ...newRun(rules, easy),
  post: -1,
  time: 0,
  lost: [],
});

export type CartPhase = "card" | "ride" | "crash" | "done" | "over" | "won";

export type CartGameEvent =
  | { type: "hop" }
  | { type: "land"; how: "smooth" | "hard"; impact: number; loss: number }
  /** A carrot or pie caught for the first time. */
  | { type: "carrot" | "pie"; id: number }
  /** A life won, or lives filled up after a ride. */
  | { type: "life"; delta: number; why: "carrots" | "pies" | "filled" }
  | { type: "lost" }
  /** A bell rings; `swing` follows when it has track to move. */
  | { type: "bell" | "swing"; id: number }
  | { type: "wheel"; id: number; on: boolean }
  /** Hanging track begins to sink, or drops away. `x` is where it starts. */
  | { type: "sink" | "snap"; chain: number; x: number }
  | { type: "post"; id: number }
  | { type: "crash"; why: "gap" | "bump" }
  /** The cart stands at a post (or the start) again after a crash. */
  | { type: "restart" }
  | { type: "ridedone" | "cellar" | "over" | "won" | "save" };

interface Flight {
  speed: number;
  /** Where the far edge of the gap ahead is, and how high. */
  edge: number;
  height: number;
  /** Where the cart came down through that height. */
  drop?: number;
}

export class CartGame {
  readonly run: Run;
  ride!: Ride;
  cart!: Cart;
  phase: CartPhase = "card";
  /** Seconds left of the crash wait, or seconds since the finish line. */
  timer = 0;
  /** The line on the picture, or "". */
  message = "";
  /** The last change of lives, and how long ago. */
  lifeChange = { delta: 0, age: 9 };
  /** The last signal post passed, or -1. */
  post: number;
  /** Seconds played in this run. */
  time: number;
  /** The ride of each life lost, as a place in CART_RIDES. */
  readonly lost: number[];

  /** Dev and playtests: presses the button in place of the player. */
  pilot: ((cart: Cart) => Input) | null = null;
  /** Dev and playtests: the cart is not moved past this place. */
  stopAt = Infinity;
  /** Dev: a crash costs nothing. */
  cannotLose = false;

  /** The run's ride being shown. `run.ride` moves on at the finish line. */
  private at = 0;
  private data!: RideData;
  private lines: { text: string; seconds: number }[] = [];
  private lineLeft = 0;
  private spare = 0;
  private pressed = false;
  /** The run has shown what a signal post is, on this ride or an earlier one. */
  private postNamed: boolean;
  private flight: Flight | null = null;
  private short = new Map<string, number>();
  private wheel: number | undefined;
  private snapped = new Set<number>();
  private events: CartGameEvent[] = [];
  /** The endless line being run, or null on the rides. */
  private line: CartLine | null = null;
  /** Carrots and pies caught on the endless line. */
  carrotsCaught = 0;
  piesCaught = 0;

  /** A run on the endless line: one life, never saved. Each run has its own seed. */
  static endless(seed: number, tuning: Tuning = content.tuning): CartGame {
    return new CartGame({ ...newCartSave(false), lives: 1 }, tuning, seed);
  }

  constructor(
    saved: CartSave,
    private readonly tuning: Tuning = content.tuning,
    private readonly seed?: number,
  ) {
    const { post, time, lost, ...run } = saved;
    this.run = { ...run, taken: [...run.taken] };
    this.post = post;
    this.time = time;
    this.lost = [...lost];
    this.postNamed = post >= 0 || run.ride > 0;
    this.load(post);
  }

  /** The run to keep, or null when it is over or won. */
  get saved(): CartSave | null {
    if (this.isEndless) return null;
    if (this.run.lives < 1 || this.run.ride >= rules.rides) return null;
    return {
      ...this.run,
      taken: [...this.run.taken],
      post: this.post,
      time: this.time,
      lost: [...this.lost],
    };
  }

  /** The count for the picture. The last life is still 1 while the cart tumbles. */
  get lives(): number {
    return this.phase === "over" ? this.run.lives : Math.max(1, this.run.lives);
  }

  /** Leaving now would be taken as a fall (see `leave`). */
  get leavingIsFall(): boolean {
    return (
      !this.isEndless &&
      this.phase === "ride" &&
      !this.cart.done &&
      !this.cart.grounded
    );
  }

  /** The place in the run of the ride shown, from 0. */
  get rideAt(): number {
    return this.at;
  }

  get isEndless(): boolean {
    return this.seed !== undefined;
  }

  /** Tiles rolled on the endless line. */
  get distance(): number {
    return Math.max(0, Math.floor(this.cart.x - 1));
  }

  get score(): number {
    return lineScore(this.distance, this.carrotsCaught, this.piesCaught);
  }

  /** The scenery the endless line has come to. */
  get scenery(): string | undefined {
    return this.line?.sceneryAt(this.cart.x);
  }

  /** The scenery at a place on the endless line. */
  sceneryAt(x: number): string | undefined {
    return this.line?.sceneryAt(x);
  }

  /** How fast the clock runs: the setting on the rides, the distance on the line. */
  get pace(): number {
    return this.line ? linePace(this.distance) : timeScale(this.run, rules);
  }

  get rideName(): string {
    return this.data.name;
  }

  get isCellar(): boolean {
    return this.data === cellar;
  }

  get hint(): string {
    if (this.isEndless) return ENDLESS_HINT;
    return CART_HINTS[CART_RIDES.indexOf(this.data)]!;
  }

  get sunset(): boolean {
    return this.data.time === "sunset";
  }

  get lastRide(): boolean {
    return this.at === rules.rides - 1;
  }

  /** Whether a carrot or pie of this ride has been caught. */
  gone(kind: "carrot" | "pie", id: number): boolean {
    if (this.isEndless) return this.cart[`${kind}s`].includes(id);
    return this.run.taken.includes(`${this.at}:${kind[0]}:${id}`);
  }

  /** What the ride shown has given. */
  get tally() {
    const count = (kind: string) =>
      this.run.taken.filter((k) => k.startsWith(`${this.at}:${kind}:`)).length;
    const which = CART_RIDES.indexOf(this.data);
    return {
      carrots: count("c"),
      pies: count("p"),
      piesThere: this.ride.pies.length,
      lost: this.lost.filter((r) => r === which).length,
    };
  }

  /** Pies delivered in this run. */
  get pies(): number {
    return this.run.taken.filter((k) => k.split(":")[1] === "p").length;
  }

  get won(): boolean {
    return this.run.ride >= rules.rides;
  }

  /** Won on the standard setting with every pie. */
  get feast(): boolean {
    return (
      this.won && !this.run.easy && this.pies >= rules.rides * rules.piesForLife
    );
  }

  /** From the ride card to the ride. */
  go(): void {
    if (this.phase === "card") this.phase = "ride";
  }

  /** From the tally to the next ride's card. */
  next(): void {
    if (this.phase !== "done") return;
    this.post = -1;
    this.load(-1);
    this.phase = "card";
  }

  /** Builds the ride again, after the tuning has changed. */
  rebuild(): void {
    if (this.isEndless) return this.load(-1);
    this.ride = buildRide(this.data.road, this.tuning);
    this.place(this.post);
  }

  private load(post: number): void {
    this.at = this.run.ride;
    if (this.seed === undefined) {
      this.data = rideNow(this.run, rules, rides, cellar);
      this.ride = buildRide(this.data.road, this.tuning);
    } else {
      this.data = { name: ENDLESS_NAME, road: [] };
      this.line = new CartLine(this.seed, this.tuning);
      this.ride = this.line.ride;
      this.carrotsCaught = this.piesCaught = 0;
    }
    this.lines = [];
    this.message = "";
    this.lineLeft = 0;
    this.lifeChange = { delta: 0, age: 9 };
    this.place(Math.min(post, this.ride.posts.length - 1));
    if (this.post < 0) this.say(this.hint, 3);
  }

  /** Stands the cart at the start or a post, ready to roll. */
  private place(post: number): void {
    this.post = post;
    this.cart = newCart(this.ride, this.tuning, post);
    this.spare = 0;
    this.pressed = false;
    this.flight = null;
    this.wheel = undefined;
    this.snapped.clear();
  }

  private say(text: string, seconds = LINE_TIME): void {
    this.lines.push({ text, seconds });
    if (!this.message) this.nextLine();
  }

  private nextLine(): void {
    const line = this.lines.shift();
    this.message = line?.text ?? "";
    this.lineLeft = line?.seconds ?? 0;
  }

  /**
   * Passes `dt` seconds. `held` is the button being down, `pressed` that it went down
   * since the last call. Returns what happened. Cards and the tally wait for `go` and
   * `next`.
   */
  tick(dt: number, held = false, pressed = false): CartGameEvent[] {
    this.events = [];
    if (this.phase !== "ride" && this.phase !== "crash") return this.events;
    if (this.cart.x >= this.stopAt) return this.events;
    this.lifeChange.age += dt;
    if (this.message && (this.lineLeft -= dt) <= 0) this.nextLine();
    if (!this.cart.done) this.time += dt;
    if (this.phase === "crash") {
      this.timer -= dt;
      if (this.timer <= 0) this.afterCrash();
      return this.events;
    }
    this.pressed ||= pressed;
    this.spare += dt * this.pace;
    // The last ride ends in front of the hay wagon, however long a frame was.
    const wagon = this.lastRide ? this.ride.finish + 2 : Infinity;
    if (this.cart.x >= wagon) {
      this.spare = 0;
      this.cart.vx = 0;
    }
    while (
      this.spare >= STEP &&
      this.phase === "ride" &&
      this.cart.x < Math.min(this.stopAt, wagon)
    ) {
      this.spare -= STEP;
      this.step(held);
    }
    if (this.cart.done && (this.timer += dt) > FINISH_WAIT) {
      this.phase = this.lastRide ? "won" : "done";
      this.events.push({ type: this.lastRide ? "won" : "ridedone" });
    }
    return this.events;
  }

  private step(held: boolean): void {
    const input = this.pilot?.(this.cart) ?? {
      held: held || this.pressed,
      pressed: this.pressed,
    };
    this.pressed = false;
    const speed = this.cart.vx;
    for (const e of stepCart(
      this.ride,
      this.cart,
      input,
      this.tuning,
      this.run.easy,
    ))
      this.happened(e, speed);
    if (this.phase !== "ride") return;
    for (const chain of this.line?.advance(this.cart) ?? [])
      this.snapped.delete(chain);
    this.watchFlight();
    this.watchMachines();
  }

  private happened(e: CartEvent, speed: number): void {
    if (e.type === "jump") {
      this.flight = this.edgeAhead(speed);
      this.events.push({ type: "hop" });
    } else if (e.type === "land") {
      this.flight = null;
      this.events.push(e);
    } else if (e.type === "carrot" || e.type === "pie")
      this.catchItem(e.type, e.id);
    else if (e.type === "bell") {
      this.events.push({ type: "bell", id: e.id });
      if (this.ride.track.some((p) => p.bell === e.id))
        this.events.push({ type: "swing", id: e.id });
    } else if (e.type === "post") {
      this.post = e.id;
      if (!this.postNamed) this.say("Signal post");
      this.postNamed = true;
      this.events.push(e, { type: "save" });
    } else if (e.type === "finish") this.finish();
    else if (e.type === "crash") this.wreck(e.why);
  }

  private catchItem(kind: "carrot" | "pie", id: number): void {
    if (this.isEndless) {
      if (kind === "carrot") this.carrotsCaught += 1;
      else this.piesCaught += 1;
      this.events.push({ type: kind, id });
      return;
    }
    // Past the finish line the ride is counted and closed.
    if (this.run.ride !== this.at || this.gone(kind, id)) return;
    const first = !this.run.taken.some((k) => k.split(":")[1] === kind[0]);
    const life = take(this.run, rules, kind, id);
    this.events.push({ type: kind, id });
    if (first)
      this.say(
        kind === "carrot"
          ? `${rules.carrotsForLife} carrots give a life.`
          : "Both pies of a ride give a life.",
      );
    if (!life) return;
    this.lifeChange = { delta: 1, age: 0 };
    const why = kind === "carrot" ? "carrots" : "pies";
    this.events.push({ type: "life", delta: 1, why }, { type: "save" });
  }

  /** The start of the road past the next gap, for judging a jump. */
  private edgeAhead(speed: number): Flight | null {
    const road = this.ride.track.filter(
      (p) => !p.shelf && present(p, this.cart),
    );
    const covered = (x: number) => road.some((p) => x >= p.x0 && x < p.x1);
    let edge: Piece | undefined;
    for (const p of road)
      if (
        p.x0 > this.cart.x &&
        (!edge || p.x0 < edge.x0) &&
        !covered(p.x0 - 0.05)
      )
        edge = p;
    return edge ? { speed, edge: edge.x0, height: edge.y0 } : null;
  }

  private watchFlight(): void {
    const f = this.flight;
    const c = this.cart;
    if (f && f.drop === undefined && c.vy < 0 && c.y < f.height) f.drop = c.x;
  }

  /** A second fall just short of the same far edge gets a tip. */
  private nearMiss(why: "gap" | "bump"): void {
    const f = this.flight;
    if (!f) return;
    const miss = f.drop === undefined ? undefined : f.edge - f.drop;
    const nearly =
      why === "bump"
        ? Math.abs(this.cart.x - f.edge) < 0.5
        : miss !== undefined && miss > 0 && miss <= NEARLY;
    if (!nearly) return;
    const key = `${this.at}:${f.edge}`;
    const times = (this.short.get(key) ?? 0) + 1;
    this.short.set(key, times);
    if (times !== 2) return;
    const arc = this.ride.arcs
      .filter((a) => a.x <= f.edge && a.x > f.edge - ARC_NEAR)
      .at(-1);
    const wanted = arc?.speed ?? this.tuning.cruise;
    this.say(
      f.speed < wanted - 0.2
        ? "Faster makes it further."
        : "Jump later, right at the edge.",
    );
  }

  private watchMachines(): void {
    const { cart, ride } = this;
    const wheel = cart.grounded ? ride.track[cart.on]!.wheel : undefined;
    if (wheel !== this.wheel) {
      if (this.wheel !== undefined)
        this.events.push({ type: "wheel", id: this.wheel, on: false });
      if (wheel !== undefined)
        this.events.push({ type: "wheel", id: wheel, on: true });
      this.wheel = wheel;
    }
    cart.hung.forEach((since, chain) => {
      if (since === undefined || this.snapped.has(chain)) return;
      const piece = ride.track.find((p) => p.chain === chain)!;
      if (since === cart.time)
        this.events.push({ type: "sink", chain, x: piece.x0 });
      if (sinkOf(piece, cart) >= piece.snap!) {
        this.snapped.add(chain);
        this.events.push({ type: "snap", chain, x: piece.x0 });
      }
    });
  }

  private wreck(why: "gap" | "bump"): void {
    this.phase = "crash";
    this.timer = CRASH_WAIT;
    this.events.push({ type: "crash", why });
    this.nearMiss(why);
    this.flight = null;
    if (this.cannotLose) return;
    // The life goes now, so that leaving during the tumble does not save it.
    crash(this.run);
    if (!this.isEndless) {
      if (!this.lost.length) this.say("A crash costs a life.");
      this.lost.push(CART_RIDES.indexOf(this.data));
    }
    this.lifeChange = { delta: -1, age: 0 };
    this.events.push({ type: "lost" }, { type: "save" });
  }

  private afterCrash(): void {
    if (this.run.lives === 0) {
      this.phase = "over";
      this.events.push({ type: "over" });
      return;
    }
    this.phase = "ride";
    // Only with Debug's "cannot lose": the line behind is gone, so it starts over.
    if (this.isEndless) this.load(-1);
    else this.place(this.post);
    this.events.push({ type: "restart" });
  }

  /** The ride counts as soon as the line is crossed: the run moves on there. */
  private finish(): void {
    const before = this.run.lives;
    finishRide(this.run, rules);
    this.post = -1;
    this.timer = 0;
    const filled = this.run.lives - before;
    if (filled > 0 && !this.won) {
      this.lifeChange = { delta: filled, age: 0 };
      this.events.push({ type: "life", delta: filled, why: "filled" });
    }
    if (this.run.ride === CELLAR_PLACE && cellarOpen(this.run, rules))
      this.events.push({ type: "cellar" });
    this.events.push({ type: "save" });
  }

  /**
   * The box is left. In the air during a ride that is a fall (`byChoice`: not when the
   * night or a lost host closes the box). Otherwise nothing is lost: the run goes on
   * from the last post, or from the next ride once the line was crossed.
   */
  leave(byChoice = true): CartGameEvent[] {
    this.events = [];
    // Leaving the endless line ends the run. The score is there to be kept.
    if (this.isEndless) {
      if (this.phase !== "over") this.events.push({ type: "over" });
      this.phase = "over";
      this.events.push({ type: "save" });
    } else if (byChoice && this.leavingIsFall) this.wreck("gap");
    else this.events.push({ type: "save" });
    return this.events;
  }
}
