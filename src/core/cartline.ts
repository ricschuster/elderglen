/**
 * The endless line of The Runaway Cart (note 171): short pieces of road, picked by a
 * seeded generator and joined end to end, built ahead of the cart and dropped behind it.
 * Ids only count up, so what was caught stays caught. Free of Phaser and the DOM.
 */
import content from "../content/runaway-cart.json";
import { seeded } from "./rng";
import {
  BUCKET,
  buildRide,
  makeBucket,
  type Cart,
  type Ride,
  type Tuning,
} from "./runawaycart";

export interface LinePiece {
  name: string;
  /** 1 easy, 2 middling, 3 hard. */
  level: number;
  /** Which ride's scenery suits it. */
  scenery: string;
  /** A calm piece full of carrots, laid now and then. */
  rest?: boolean;
  road: string[];
}

const rules = content.endless;
export const LINE_PIECES: LinePiece[] = rules.pieces;

/** Road kept ready ahead of the cart, and left lying behind it. */
const AHEAD = 90;
const BEHIND = 40;

/** How fast the clock runs after `distance` tiles. */
export const linePace = (distance: number): number =>
  1 +
  (rules.topPace - 1) * Math.min(1, Math.max(0, distance / rules.rampTiles));

export const lineScore = (distance: number, carrots: number, pies: number) =>
  distance + carrots * rules.carrotPoints + pies * rules.piePoints;

const clamp = (n: number) => Math.min(1, Math.max(0, n));

/** Picks the pieces of one line. The same seed picks the same ones. */
export function linePicker(seed: number): () => LinePiece {
  const random = seeded(seed);
  const recent: LinePiece[] = [];
  let laid = 0;
  let travelled = 0;
  return () => {
    const last = recent.at(-1);
    const rest = laid % rules.restEvery === rules.restEvery - 1;
    const calm = recent.length === 2 && recent.every((p) => p.level === 3);
    // How likely each level is this far along.
    const share = [
      Math.max(0.15, 1 - travelled / 600),
      clamp((travelled - 150) / 400),
      calm ? 0 : 0.8 * clamp((travelled - 500) / 700),
    ];
    const open = LINE_PIECES.filter((p) => p !== last && !!p.rest === rest);
    const count = (level: number) =>
      open.filter((p) => p.level === level).length;
    // A level's share is split between its pieces.
    const weight = (p: LinePiece) =>
      rest ? 1 : share[p.level - 1]! / count(p.level);
    let at = random() * open.reduce((sum, p) => sum + weight(p), 0);
    const piece =
      open.find((p) => (at -= weight(p)) < 0) ??
      open.filter((p) => weight(p) > 0).at(-1)!;
    recent.push(piece);
    if (recent.length > 2) recent.shift();
    laid += 1;
    travelled += pieceLength(piece);
    return piece;
  };
}

/** How long a piece is, in tiles. */
export function pieceLength(piece: LinePiece): number {
  let length = 0;
  for (const word of piece.road.join(" ").split(/\s+/))
    if (/^[fudgwohv]/.test(word)) length += parseFloat(word.slice(1));
  return length;
}

/** A piece as it lies on the line. */
export interface Laid {
  piece: LinePiece;
  x0: number;
  x1: number;
  scenery: string;
  /** How much of each list of the ride it brought. */
  track: number;
  carrots: number;
  pies: number;
  bells: number;
  wheels: number;
  chains: number[];
}

export class CartLine {
  readonly ride: Ride = {
    track: [],
    carrots: [],
    pies: [],
    bells: [],
    posts: [],
    finish: Infinity,
    arcs: [],
    wheels: [],
    buckets: [],
  };
  /** The pieces lying on the road now, oldest first. */
  readonly laid: Laid[] = [];
  private next: () => LinePiece;
  private end = { x: 0, y: 0 };
  private ids = { carrots: 0, pies: 0, bells: 0, wheels: 0, chains: 0 };
  private scene = { name: "", from: 0 };
  /** The last two backdrops, the one now first. */
  private shown: string[] = [];

  constructor(
    seed: number,
    private readonly tuning: Tuning,
    pick: () => LinePiece = linePicker(seed),
  ) {
    this.next = pick;
    this.extend(AHEAD);
  }

  sceneryAt(x: number): string {
    return (this.laid.find((l) => x < l.x1) ?? this.laid.at(-1)!).scenery;
  }

  /** Lays road ahead and takes it up behind. Returns the hanging track gone. */
  advance(cart: Cart): number[] {
    if (this.end.x < cart.x + AHEAD) this.extend(cart.x + AHEAD);
    const gone: number[] = [];
    const { ride, laid } = this;
    while (laid.length > 1 && laid[0]!.x1 < cart.x - BEHIND) {
      const old = laid.shift()!;
      ride.track.splice(0, old.track);
      cart.on = Math.max(0, cart.on - old.track);
      ride.carrots.splice(0, old.carrots);
      ride.pies.splice(0, old.pies);
      ride.bells.splice(0, old.bells);
      ride.wheels.splice(0, old.wheels);
      while (ride.arcs.length && ride.arcs[0]!.x < old.x1 - 2)
        ride.arcs.shift();
      gone.push(...old.chains);
      for (const chain of old.chains) delete cart.hung[chain];
      for (const key of ["carrots", "pies", "bells"] as const) {
        const first = ride[key][0]?.id ?? this.ids[key];
        cart[key] = cart[key].filter((id) => id >= first);
      }
      for (let i = Math.floor(old.x0 / BUCKET); i >= 0; i--) {
        if (!(i in ride.buckets)) break;
        delete ride.buckets[i];
      }
    }
    return gone;
  }

  private extend(to: number): void {
    const from = this.end.x;
    while (this.end.x < to) this.lay(this.next());
    const last = Math.floor(this.end.x / BUCKET) + 1;
    for (let i = Math.max(0, Math.floor((from - 14) / BUCKET)); i <= last; i++)
      this.ride.buckets[i] = makeBucket(this.ride, i);
  }

  private lay(piece: LinePiece): void {
    const part = buildRide(piece.road, this.tuning);
    // The run out past a ride's finish is not part of a piece.
    const out = part.track.pop()!;
    const { x, y } = this.end;
    const { ride, ids } = this;
    const chains: number[] = [];
    for (const p of part.track) {
      p.x0 += x;
      p.x1 += x;
      p.y0 += y;
      p.y1 += y;
      if (p.bell !== undefined) p.bell += ids.bells;
      if (p.wheel !== undefined) p.wheel += ids.wheels;
      if (p.chain !== undefined) {
        p.chain += ids.chains;
        if (!chains.includes(p.chain)) chains.push(p.chain);
      }
      ride.track.push(p);
    }
    for (const key of ["carrots", "pies", "bells"] as const)
      for (const o of part[key])
        ride[key].push({ id: ids[key] + o.id, x: o.x + x, y: o.y + y });
    for (const w of part.wheels)
      ride.wheels.push({ ...w, x0: w.x0 + x, x1: w.x1 + x, y0: w.y0 + y });
    for (const a of part.arcs) ride.arcs.push({ ...a, x: a.x + x });
    ids.carrots += part.carrots.length;
    ids.pies += part.pies.length;
    ids.bells += part.bells.length;
    ids.wheels += part.wheels.length;
    ids.chains += chains.length;
    // The backdrop changes now and then, to one that suits the road and was not
    // one of the last two: it waits for a piece that brings such a one.
    const due = x - this.scene.from >= rules.sceneTiles;
    if (!this.scene.name || (due && !this.shown.includes(piece.scenery))) {
      this.scene = { name: piece.scenery, from: x };
      this.shown = [piece.scenery, ...this.shown].slice(0, 2);
    }
    this.laid.push({
      piece,
      x0: x,
      x1: x + part.finish,
      scenery: this.scene.name,
      track: part.track.length,
      carrots: part.carrots.length,
      pies: part.pies.length,
      bells: part.bells.length,
      wheels: part.wheels.length,
      chains,
    });
    this.end = { x: x + part.finish, y: y + out.y0 };
  }
}
