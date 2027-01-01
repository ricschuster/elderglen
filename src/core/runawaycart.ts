// The Runaway Cart (note 171): a one button cart ride. Pure rules on a fixed
// time step. Distances are in tiles, heights count upwards, time is in seconds.

export const STEP = 1 / 120;
/** The box that catches things: half its width, and how high it reaches. */
const REACH_X = 0.7;
const REACH_DOWN = 0.4;
const REACH_UP = 1.8;
const BUCKET = 16;
const RUN_OUT = 30; // track past the finish
const CARROT_SPACING = 1.3;

export interface Tuning {
  cruise: number;
  minSpeed: number;
  maxSpeed: number;
  /** Speed gained each second on a slope of 1 in 1. */
  slopeAccel: number;
  /** Share of the way back to cruise speed each second. */
  drift: number;
  jumpHeight: number;
  holdTime: number;
  gravity: number;
  holdGravity: number;
  fallGravity: number;
  coyoteTime: number;
  bufferTime: number;
  /** Share of a rising slope's vertical speed that a jump adds. */
  slopeJump: number;
  /** Falling speed against the track that costs nothing, and that costs most. */
  softImpact: number;
  hardImpact: number;
  maxLoss: number;
  /** How much a slope counts against the fall: downhill softens a landing. */
  slopeMatch: number;
  /** A downhill this steep takes any landing whole; gentler ones in part. */
  wholeFall: number;
  /** A landing losing less than this share is "smooth". */
  smoothLoss: number;
  /** A track end this far above the cart is still climbed. */
  ledge: number;
  easyLedge: number;
  /** A track end further above than this is passed under. */
  faceDepth: number;
  fallDepth: number;
}

export interface RunRules {
  lives: number;
  easyLives: number;
  /** The easier setting runs the clock this much slower. */
  easyPace: number;
  carrotsForLife: number;
  piesForLife: number;
}

export interface Piece {
  x0: number;
  y0: number;
  x1: number;
  y1: number;
  /** Set for bell track: only there once this bell has rung. */
  bell?: number;
  /** Track hung above the road: passing under its end is no crash. */
  shelf?: boolean;
}

/** A line of carrots along a jump, and the speed it was drawn for. */
export interface Arc {
  x: number;
  speed: number;
  held: boolean;
}

export interface Item {
  id: number;
  x: number;
  y: number;
}

export interface Post {
  x: number;
  /** The speed of a restart here. Cruise speed when not given. */
  speed?: number;
}

interface Bucket {
  track: Piece[];
  carrots: Item[];
  pies: Item[];
  bells: Item[];
  floor: number;
}

export interface Ride {
  track: Piece[];
  carrots: Item[];
  pies: Item[];
  bells: Item[];
  posts: Post[];
  finish: number;
  arcs: Arc[];
  /** What lies near each stretch of x, so a step stays cheap. */
  buckets: Bucket[];
}

export const slopeOf = (p: Piece) => (p.y1 - p.y0) / (p.x1 - p.x0);
export const lineY = (p: Piece, x: number) => p.y0 + slopeOf(p) * (x - p.x0);

/** Take off speed that makes a fully held jump reach `jumpHeight`. */
export function jumpSpeed(t: Tuning): number {
  const g = t.gravity;
  const k = t.holdGravity;
  const a = 1 / (2 * g);
  const b = t.holdTime * (1 - k);
  const c = (g * t.holdTime ** 2 * (k * k - k)) / 2 - t.jumpHeight;
  return (-b + Math.sqrt(Math.max(0, b * b - 4 * a * c))) / (2 * a);
}

/** Gravity for one step of flight, and what is left of the held rise. */
function fly(
  body: { vy: number; holdLeft: number },
  held: boolean,
  t: Tuning,
): void {
  let g = t.gravity;
  if (body.vy <= 0) g *= t.fallGravity;
  else if (held && body.holdLeft > 0) g *= t.holdGravity;
  else body.holdLeft = 0;
  body.holdLeft -= STEP;
  body.vy -= g * STEP;
}

/**
 * Builds a ride from lines of road words. Numbers are tiles. A word that lays
 * road moves on along x; the others stay where they are.
 *
 * - `f8` flat road, `u8:2` uphill over 8 rising 2, `d8:2` downhill
 * - `g3` gap, `s+1` and `s-2` step the height up or down
 * - `=f8`, `=u8:2`, `=d8:2` bell track for the last bell: laid from here, does
 *   not move on, so the words after it are the harder way underneath
 * - `^f8@2.5`, `^d8:2@3` a shelf hung that far above, laid like bell track but
 *   always there. `=f8@2` hangs bell track the same way
 * - `c5@0.6` a line of 5 carrots, 0.6 above the height here. The line follows the
 *   track it starts over, up and down hill
 * - `a7` carrots along a held jump taken here at speed 7, `t7` along a tap.
 *   `a7@-1` takes off 1 tile back
 * - `P4` a pie 4 up, `P4@2` the same 2 tiles on
 * - `B3` a bell 3 up, `B3@-6` the same 6 tiles back
 * - `S` a signal post, `S9` one that restarts at speed 9
 */
export function buildRide(lines: string[], t: Tuning): Ride {
  const ride: Ride = {
    track: [],
    carrots: [],
    pies: [],
    bells: [],
    posts: [],
    finish: 0,
    arcs: [],
    buckets: [],
  };
  const rows: { from: number; count: number }[] = [];
  let x = 0;
  let y = 0;
  const add = (list: Item[], ix: number, iy: number) =>
    list.push({ id: list.length, x: ix, y: iy });
  const lay = (x1: number, y1: number, bell?: number, lift = 0) => {
    const p: Piece = { x0: x, y0: y + lift, x1, y1: y1 + lift };
    if (lift > 0) p.shelf = true;
    if (bell !== undefined) p.bell = bell;
    ride.track.push(p);
  };
  const word = (w: string) => {
    const bell = w.startsWith("=");
    const shelf = w.startsWith("^");
    const body = bell || shelf ? w.slice(1) : w;
    const kind = body[0]!;
    const [main, at] = body.slice(1).split("@");
    const [n, rise] = main!.split(":").map(Number) as [number, number?];
    if (kind === "f" || kind === "u" || kind === "d") {
      const y1 = y + (kind === "u" ? rise! : kind === "d" ? -rise! : 0);
      const lift = Number(at ?? 0);
      if (bell) lay(x + n, y1, ride.bells.length - 1, lift);
      else if (shelf) lay(x + n, y1, undefined, lift);
      else {
        lay(x + n, y1);
        x += n;
        y = y1;
      }
    } else if (kind === "g") x += n;
    else if (kind === "s") y += n;
    else if (kind === "c") {
      rows.push({ from: ride.carrots.length, count: n });
      for (let i = 0; i < n; i++)
        add(ride.carrots, x + i * CARROT_SPACING, y + Number(at ?? 0.6));
    } else if (kind === "a" || kind === "t") {
      const x0 = x + Number(at ?? 0);
      ride.arcs.push({ x: x0, speed: n, held: kind === "a" });
      const arc = { vy: jumpSpeed(t), holdLeft: t.holdTime };
      let ax = x0;
      let ay = y;
      let next = x0 + CARROT_SPACING;
      while (arc.vy > 0 || ay > y + 0.3) {
        fly(arc, kind === "a", t);
        ax += n * STEP;
        ay += arc.vy * STEP;
        if (ax >= next) {
          add(ride.carrots, ax, ay + 0.6);
          next += CARROT_SPACING;
        }
      }
    } else if (kind === "P") add(ride.pies, x + Number(at ?? 0), y + n);
    else if (kind === "B") add(ride.bells, x + Number(at ?? 0), y + n);
    else if (kind === "S")
      ride.posts.push(main ? { x, speed: Number(main) } : { x });
    else throw new Error(`Unknown road word: ${w}`);
  };
  for (const line of lines) line.trim().split(/\s+/).forEach(word);
  ride.finish = x;
  word(`f${RUN_OUT}`);
  for (const row of rows)
    follow(ride.track, ride.carrots.slice(row.from, row.from + row.count));
  index(ride);
  return ride;
}

/** Keeps a line of carrots as high over the track as its first one is. */
function follow(track: Piece[], row: Item[]): void {
  let rail: number | undefined;
  let above = 0;
  for (const c of row) {
    const here = track
      .filter((p) => c.x >= p.x0 && c.x <= p.x1)
      .map((p) => lineY(p, c.x));
    if (rail === undefined) {
      const under = here.filter((h) => h < c.y);
      if (!under.length) return;
      rail = Math.max(...under);
      above = c.y - rail;
    } else {
      const last = rail;
      const near = here.filter((h) => Math.abs(h - last) < 1.5);
      near.sort((a, b) => Math.abs(a - last) - Math.abs(b - last));
      rail = near[0] ?? last; // over a gap the line goes on level
    }
    c.y = rail + above;
  }
}

function index(ride: Ride): void {
  const count = Math.ceil(ride.track.at(-1)!.x1 / BUCKET) + 1;
  for (let i = 0; i < count; i++) {
    const lo = i * BUCKET - 2;
    const hi = (i + 1) * BUCKET + 2;
    const near = (o: Item) => o.x > lo && o.x < hi;
    const around = ride.track.filter((p) => p.x1 > lo - 12 && p.x0 < hi + 12);
    ride.buckets.push({
      track: ride.track.filter((p) => p.x1 > lo && p.x0 < hi),
      carrots: ride.carrots.filter(near),
      pies: ride.pies.filter(near),
      bells: ride.bells.filter(near),
      floor: Math.min(...around.map((p) => Math.min(p.y0, p.y1))),
    });
  }
}

export interface Cart {
  x: number;
  y: number;
  /** Horizontal speed. */
  vx: number;
  vy: number;
  grounded: boolean;
  /** The track under the cart while grounded, as an index into `track`. */
  on: number;
  coyote: number;
  buffer: number;
  holdLeft: number;
  /** The slope's vertical speed when the cart last ran off an end. */
  offRise: number;
  /** The last signal post passed, or -1. */
  post: number;
  /** Caught this attempt. These lists are replaced, never changed. */
  carrots: number[];
  pies: number[];
  bells: number[];
  out: "" | "gap" | "bump";
  done: boolean;
}

/** A cart at the start, or standing at a signal post. */
export function newCart(ride: Ride, t: Tuning, post = -1): Cart {
  const from = ride.posts[post];
  const x = from?.x ?? 1;
  const on = ride.track.findIndex(
    (p) => p.bell === undefined && !p.shelf && x >= p.x0 && x < p.x1,
  );
  return {
    x,
    y: lineY(ride.track[on]!, x),
    vx: from?.speed ?? t.cruise,
    vy: 0,
    grounded: true,
    on,
    coyote: 0,
    buffer: 0,
    holdLeft: 0,
    offRise: 0,
    post,
    carrots: [],
    pies: [],
    bells: [],
    out: "",
    done: false,
  };
}

export interface Input {
  /** The button is down. */
  held: boolean;
  /** The button went down since the last step. */
  pressed: boolean;
}

export type CartEvent =
  | { type: "jump" }
  | { type: "land"; how: "smooth" | "hard"; impact: number; loss: number }
  | { type: "carrot" | "pie" | "bell"; id: number }
  | { type: "post"; id: number }
  | { type: "finish" }
  | { type: "crash"; why: "gap" | "bump" };

export const present = (p: Piece, cart: Cart) =>
  p.bell === undefined || cart.bells.includes(p.bell);

const bucketAt = (ride: Ride, x: number) =>
  ride.buckets[
    Math.min(ride.buckets.length - 1, Math.max(0, Math.floor(x / BUCKET)))
  ]!;

/** One fixed step. Changes `cart`. */
export function stepCart(
  ride: Ride,
  cart: Cart,
  input: Input,
  t: Tuning,
  easy = false,
): CartEvent[] {
  const events: CartEvent[] = [];
  if (cart.out) return events;
  const ledge = easy ? t.easyLedge : t.ledge;

  cart.buffer = input.pressed ? t.bufferTime : cart.buffer - STEP;
  if (cart.buffer > 0 && (cart.grounded || cart.coyote > 0)) {
    const rise = cart.grounded
      ? slopeOf(ride.track[cart.on]!) * cart.vx
      : cart.offRise;
    cart.vy = jumpSpeed(t) + t.slopeJump * Math.max(0, rise);
    cart.grounded = false;
    cart.coyote = 0;
    cart.buffer = 0;
    cart.holdLeft = t.holdTime;
    events.push({ type: "jump" });
  }

  if (cart.grounded) {
    const s = slopeOf(ride.track[cart.on]!);
    const vx =
      cart.vx + (-s * t.slopeAccel + (t.cruise - cart.vx) * t.drift) * STEP;
    cart.vx = Math.min(t.maxSpeed, Math.max(t.minSpeed, vx));
  }
  const prevX = cart.x;
  const prevY = cart.y;
  cart.x += cart.vx * STEP;
  const bucket = bucketAt(ride, cart.x);
  const over = (p: Piece) =>
    cart.x >= p.x0 && cart.x < p.x1 && present(p, cart);

  let under: Piece | undefined;
  if (cart.grounded) {
    const now = ride.track[cart.on]!;
    const expected = lineY(now, cart.x);
    if (cart.x < now.x1) under = now;
    else
      for (const p of bucket.track)
        if (
          over(p) &&
          Math.abs(lineY(p, cart.x) - expected) <= ledge &&
          (!under || lineY(p, cart.x) > lineY(under, cart.x))
        )
          under = p;
    if (under) {
      cart.y = lineY(under, cart.x);
      cart.on = ride.track.indexOf(under);
    } else {
      // Off the end: the cart keeps the vertical speed of the slope.
      cart.vy = cart.offRise = slopeOf(now) * cart.vx;
      cart.y = expected;
      cart.grounded = false;
      cart.coyote = t.coyoteTime;
      cart.holdLeft = 0;
    }
  } else {
    cart.coyote -= STEP;
    fly(cart, input.held, t);
    cart.y += cart.vy * STEP;
    for (const p of bucket.track) {
      if (!over(p)) continue;
      const line = lineY(p, cart.x);
      if (cart.y > line || prevY - lineY(p, prevX) < -ledge) continue;
      // Rising through from just under a lip also counts as getting on.
      const lip = prevX < p.x0 && cart.y >= line - ledge;
      if (!lip && cart.vy > slopeOf(p) * cart.vx) continue;
      if (!under || line > lineY(under, cart.x)) under = p;
    }
    if (under) {
      const along = t.slopeMatch * slopeOf(under) * cart.vx;
      const impact = Math.max(0, along - cart.vy);
      const hardness = (impact - t.softImpact) / (t.hardImpact - t.softImpact);
      // Coming down on a downhill is the reward: it keeps the speed.
      const taken = 1 + slopeOf(under) / t.wholeFall;
      const loss =
        t.maxLoss *
        Math.min(1, Math.max(0, hardness)) *
        Math.min(1, Math.max(0, taken));
      cart.vx = Math.max(t.minSpeed, cart.vx * (1 - loss));
      cart.y = lineY(under, cart.x);
      cart.vy = 0;
      cart.grounded = true;
      cart.on = ride.track.indexOf(under);
      events.push({
        type: "land",
        how: loss < t.smoothLoss ? "smooth" : "hard",
        impact,
        loss,
      });
    }
  }

  // The face of a track end hit from below.
  if (!under)
    for (const p of bucket.track)
      if (
        prevX < p.x0 &&
        cart.x >= p.x0 &&
        !p.shelf &&
        present(p, cart) &&
        cart.y < p.y0 - ledge &&
        cart.y > p.y0 - t.faceDepth
      )
        cart.out = "bump";
  if (!cart.grounded && cart.y < bucket.floor - t.fallDepth) cart.out = "gap";
  if (cart.out) {
    events.push({ type: "crash", why: cart.out });
    return events;
  }

  const catches = (kind: "carrot" | "pie" | "bell", list: Item[]) => {
    const key = `${kind}s` as const;
    for (const o of list) {
      if (
        Math.abs(cart.x - o.x) < REACH_X &&
        o.y > cart.y - REACH_DOWN &&
        o.y < cart.y + REACH_UP &&
        !cart[key].includes(o.id)
      ) {
        cart[key] = [...cart[key], o.id];
        events.push({ type: kind, id: o.id });
      }
    }
  };
  catches("carrot", bucket.carrots);
  catches("pie", bucket.pies);
  catches("bell", bucket.bells);

  const next = ride.posts[cart.post + 1];
  if (next && cart.x >= next.x) {
    cart.post += 1;
    events.push({ type: "post", id: cart.post });
  }
  if (!cart.done && cart.x >= ride.finish) {
    cart.done = true;
    events.push({ type: "finish" });
  }
  return events;
}

/** The slope of the highest track at or below the cart, for drawing. */
export function slopeUnder(ride: Ride, cart: Cart): number | undefined {
  if (cart.grounded) return slopeOf(ride.track[cart.on]!);
  let best: Piece | undefined;
  for (const p of bucketAt(ride, cart.x).track) {
    if (cart.x < p.x0 || cart.x >= p.x1 || !present(p, cart)) continue;
    const y = lineY(p, cart.x);
    if (y <= cart.y && (!best || y > lineY(best, cart.x))) best = p;
  }
  return best && slopeOf(best);
}

/** How the cart is tipped, in radians. Positive is nose up. */
export function cartAngle(ride: Ride, cart: Cart): number {
  if (cart.grounded) return Math.atan(slopeOf(ride.track[cart.on]!));
  return Math.atan((cart.vy / cart.vx) * 0.3);
}

// A run over the rides: lives, carrots and pies.

export interface Run {
  easy: boolean;
  /** The ride being run, from 0. */
  ride: number;
  lives: number;
  /** Carrots counted towards the next life. */
  carrots: number;
  /** Carrots and pies already counted, as "ride:c:id" and "ride:p:id". */
  taken: string[];
}

export function newRun(rules: RunRules, easy: boolean): Run {
  return {
    easy,
    ride: 0,
    lives: easy ? rules.easyLives : rules.lives,
    carrots: 0,
    taken: [],
  };
}

/** How fast the clock runs: the page steps this share of real time. */
export const timeScale = (run: Run, rules: RunRules) =>
  run.easy ? rules.easyPace : 1;

/**
 * Counts a carrot or a pie, once per run. Returns true when it gave a life:
 * the last of enough carrots, or the last pie of a ride.
 */
export function take(
  run: Run,
  rules: RunRules,
  kind: "carrot" | "pie",
  id: number,
): boolean {
  const key = `${run.ride}:${kind[0]}:${id}`;
  if (run.taken.includes(key)) return false;
  run.taken.push(key);
  if (kind === "carrot") {
    run.carrots += 1;
    if (run.carrots < rules.carrotsForLife) return false;
    run.carrots -= rules.carrotsForLife;
  } else {
    const pies = run.taken.filter((k) => k.startsWith(`${run.ride}:p:`));
    if (pies.length !== rules.piesForLife) return false;
  }
  run.lives += 1;
  return true;
}

/** Loses a life. Returns true when none are left and the run is over. */
export function crash(run: Run): boolean {
  run.lives = Math.max(0, run.lives - 1);
  return run.lives === 0;
}

/** Goes on to the next ride, with lives filled up to the starting number. */
export function finishRide(run: Run, rules: RunRules): void {
  run.ride += 1;
  run.lives = Math.max(run.lives, run.easy ? rules.easyLives : rules.lives);
}
