/**
 * The picture of a ride of The Runaway Cart (note 171): scenery, track, the things on it,
 * the goat in its cart and the top bar, on a 384 by 216 canvas. The camera and what moves
 * only in the picture are the prototype's. Anchors, draw order, timings and layer speeds
 * are those of `art-source/runaway-cart/README.md`. The sheets (`art/cart/`, from
 * `scripts/art/export_cart.py`) load only when the box is opened.
 */
import type Phaser from "phaser";
import content from "../content/runaway-cart.json";
import { cellRect, type NameFile } from "../core/artsheets";
import {
  CART_RIDES,
  type CartGame,
  type CartGameEvent,
} from "../core/cartgame";
import { seeded } from "../core/rng";
import {
  cartAngle,
  heightAt,
  lineY,
  present,
  sinkOf,
  slopeOf,
  wheelHeight,
  type Piece,
  type Ride,
  type Wheel,
} from "../core/runawaycart";

export const PICTURE_W = 384;
export const PICTURE_H = 216;
const W = PICTURE_W;
const H = PICTURE_H;
const TILE = 18;
const VIEW_H = H / TILE;
/** Tiles a second under the title. */
const DRIFT = 1.2;

// ---- the sheets

const pngs = import.meta.glob<string>("/art/cart/*.png", {
  query: "?url",
  import: "default",
  eager: true,
});
const metas = import.meta.glob<NameFile>("/art/cart/*.json", {
  import: "default",
  eager: true,
});
const sheetKey = (path: string) => `rc-sheet:${path}`;

/** Queue the box's sheets; call from the scene's `preload`. */
export function loadCartSheets(scene: Phaser.Scene): void {
  for (const [path, url] of Object.entries(pngs))
    if (!scene.textures.exists(sheetKey(path)))
      scene.load.image(sheetKey(path), url);
}

/** A picture: a box in one of the sheets. */
interface Pic {
  img: CanvasImageSource;
  x: number;
  y: number;
  w: number;
  h: number;
}

function pictures(scene: Phaser.Scene): Map<string, Pic> {
  const out = new Map<string, Pic>();
  for (const path of Object.keys(pngs)) {
    const file = metas[path.replace(/\.png$/, ".json")]!;
    const img = scene.textures
      .get(sheetKey(path))
      .getSourceImage() as HTMLImageElement;
    file.names.forEach((key, i) => {
      const r = cellRect(i, file.cell, img.width);
      const [w, h] = file.sizes?.[key] ?? [r.w, r.h];
      out.set(key.slice(3), { img, x: r.x, y: r.y, w, h });
    });
  }
  return out;
}

// ---- what goes on the picture

/** Words over the picture, in picture pixels: `y` is the line the letters stand on. */
export interface Word {
  text: string;
  x: number;
  y: number;
  size: number;
  colour: string;
  align: "left" | "center";
}

const numbered = (name: string, n: number) =>
  Array.from({ length: n }, (_, i) => `${name}-${i}`);
const RIMS = [54, 59, 65, 76, 81, 86];
const SLOPES = ["down-2", "down-1", "level", "up-1", "up-2"];
const SLEEPERS = SLOPES.map((s) => `sleeper-${s}`);
const PLANKS = SLOPES.map((s) => `plank-${s}`);
const HANG = SLOPES.map((s) => `hang-plank-${s}`);
const BROKEN = SLOPES.map((s) => `hang-plank-broken-${s}`);
/** Dust fades as it goes. */
const DUST_ALPHA = [0.85, 0.65, 0.4];
const RIDE = numbered("goat-ride", 2);
const FAST = numbered("goat-fast", 2);
const EAT = numbered("goat-eat", 2);
const EAT_PIE = numbered("goat-eat-pie", 2);
const TUMBLE = numbered("goat-tumble", 3);
const HAY = numbered("goat-hay", 3);
const LOOK = numbered("goat-look", 2);
const TURNS = numbered("wheel", 4);
const CARROT = numbered("carrot", 2);
const STEAM = numbered("pie-steam", 3);
const SWING = [0, 1, 2, 1].map((i) => `bell-swing-${i}`);
const WATER = numbered("water", 3);
const FALLS = numbered("gorge-fall", 3);
const FOAM = numbered("gorge-foam", 3);
const CRYSTAL = numbered("cave-crystal", 3);
const SHARD = numbered("cave-shard", 3);

/** Short pictures that play once at a place in the world. */
const FX = {
  dust: { names: numbered("dust", 3), ms: [80, 80, 80], ax: 10, ay: 11 },
  spark: { names: numbered("spark", 2), ms: [60, 60], ax: 3, ay: 3 },
  star: { names: numbered("star", 2), ms: [120, 80], ax: 6, ay: 6 },
  straw: { names: numbered("straw", 3), ms: [90, 90, 90], ax: 24, ay: 31 },
  carrot: { names: numbered("carrot-pop", 3), ms: [60, 60, 60], ax: 11, ay: 7 },
  pie: { names: numbered("pie-pop", 3), ms: [80, 80, 80], ax: 15, ay: 8 },
  splash: { names: numbered("splash", 3), ms: [90, 90, 90], ax: 13, ay: 17 },
} as const;

interface Fx {
  kind: keyof typeof FX;
  /** World tiles. */
  x: number;
  y: number;
  vx: number;
  vy: number;
  age: number;
  live: boolean;
}

// ---- the scenery

/** Single pieces of a layer, placed by a seeded rule along it. */
interface Spots {
  /** Share of the camera's movement. */
  s: number;
  /** Screen row at the road's first height. */
  y: number;
  /** Where the first stands and how far apart they come, in layer pixels. No `every`: once. */
  first: number;
  every?: number;
  /** Width, for keeping clear of carrots, pies and bells. */
  w: number;
  max?: number;
  draw: (x: number, y: number, i: number) => void;
}

type Layer =
  | { sky: string }
  | { wall: string; s: number }
  | {
      strip: string;
      s: number;
      row: number;
      fill: string;
      roof?: boolean;
    }
  | { spots: Spots };

/** What of a wheel's trough can stand: legs and ends that hit nothing. */
export interface Trough {
  /** Each leg's middle, in pixels from the hub. */
  legs: number[];
  brace: boolean;
  left: boolean;
  right: boolean;
}

/**
 * The trough's legs and ends stand below and beside a wheel. One that would cross track,
 * a post or a pie's rock is left out. `r` is the rim's radius in pixels.
 */
export function troughParts(ride: Ride, w: Wheel, r: number): Trough {
  const hx = ((w.x0 + w.x1) / 2) * TILE;
  // The water line, in pixels of height.
  const water = (w.y0 + w.rise / 2) * TILE - (r - 2);
  /** Whether any track between two columns has its line between two heights. */
  const track = (a: number, b: number, low: number, high: number) =>
    ride.track.some((p) => {
      if (p.wheel !== undefined) return false;
      const x0 = Math.max(p.x0, (hx + a) / TILE);
      const x1 = Math.min(p.x1, (hx + b) / TILE);
      if (x0 > x1) return false;
      const y0 = lineY(p, x0) * TILE - water;
      const y1 = lineY(p, x1) * TILE - water;
      return Math.max(y0, y1) >= low && Math.min(y0, y1) <= high;
    });
  const held = (a: number, b: number) =>
    ride.pies.some((o) => {
      const x = o.x * TILE - hx;
      return x + 23 > a && x - 23 < b && o.y * TILE - water < 40;
    }) ||
    ride.bells.some((o) => {
      const x = o.x * TILE - hx;
      return x + 27 > a && x + 20 < b && o.y * TILE - water < 20;
    });
  const legs = (r >= RIMS[3]! ? [-81, -27, 27, 81] : [-27, 27]).filter(
    (at) => !track(at - 5, at + 5, -Infinity, 6) && !held(at - 5, at + 5),
  );
  const end = (a: number) => !track(a, a + 9, -24, 10) && !held(a, a + 9);
  return {
    legs,
    brace:
      legs.includes(-27) && legs.includes(27) && !track(-23, 23, -Infinity, 6),
    left: end(-r - 15),
    right: end(r + 6),
  };
}

/** The rim a wheel of the rules is drawn with. */
export function rimOf(w: Wheel): number {
  const radius = Math.max(Math.abs(w.rise) / 2 + 1, (w.x1 - w.x0) * 0.3) * TILE;
  return RIMS.reduce((a, b) =>
    Math.abs(b - radius) < Math.abs(a - radius) ? b : a,
  );
}

/** Wheel sizes, worked out once a wheel. */
interface WheelLook {
  rim: string;
  r: number;
  /** How far the big bucket goes to each side of the hub. */
  travel: number;
  /** Length of the fixed landing at each end of the span. */
  stage: number;
  trough: Trough;
  /** The eighth of a turn last seen, for the splashes. */
  step: number;
}

/** The single pieces of one layer: where they stand, the first of them being `base`. */
interface Standing {
  xs: number[];
  base: number;
  /** Where the layer was when the scenery came in, on the endless line. */
  from: number;
}

interface Wreck {
  age: number;
  x: number;
  y: number;
  vx: number;
  vy: number;
  goatX: number;
  goatY: number;
  goatVx: number;
  goatVy: number;
  sat: boolean;
}

const LIGHTS = ["day", "gold", "dusk"] as const;
const mile = (name: string) => LIGHTS.map((l) => `mile-${l}-${name}`);
const MILE_FAR = mile("far");
const MILE_MID = mile("mid");
const MILE_NEAR = mile("near");
const MILE_SKY = mile("sky");
const MILE_SUN = mile("sun");
const MILE_FARM = mile("farm");
const MILE_PINES = mile("pines");
const MILE_CROW = mile("scarecrow");
const MILE_FILL = {
  far: ["#728b9e", "#72627a", "#484057"],
  mid: ["#53787a", "#704360", "#332433"],
  near: ["#2f4a52", "#484057", "#16242e"],
};
/** Rides under the mountain, by their place in `CART_RIDES`: other holders for bells and pies. */
const INSIDE = new Set([3, 4, 6]);

/** The endless line's names for the sceneries, as places in `CART_RIDES`. */
const SCENERY: Record<string, number> = {
  pit: 0,
  drop: 1,
  wheel: 2,
  bell: 3,
  hang: 4,
  mile: 5,
  cellar: 6,
};
/** Seconds one backdrop takes to give way to the next. */
const CROSSFADE = 3;
/** Pixels of road a second at which the wheels blur, and below which they are sharp. */
const BLUR_FROM = 180;
const BLUR_TO = 162;
const CRAG = LIGHTS.map((l) => `pie-crag-${l}`);
const CRAG_DOWN = LIGHTS.map((l) => `pie-crag-down-${l}`);
const BLURRED = numbered("wheel-fast", 2);
const FLAG = numbered("finish-flag", 2);
const TROUGH_WIDE = 36;

const SCREEN_KEY = "cart-screen";
const clamp = (v: number, lo: number, hi: number) =>
  Math.min(hi, Math.max(lo, v));
const mod = (v: number, n: number) => ((v % n) + n) % n;

export class CartArt {
  readonly key = SCREEN_KEY;
  private readonly tex: Phaser.Textures.CanvasTexture;
  private ctx: CanvasRenderingContext2D;
  /** The backdrop that is coming in is drawn here first. */
  private readonly back: CanvasRenderingContext2D;
  private readonly pics: Map<string, Pic>;
  /** The spoke and arm strips turned, for lines steeper than 45 degrees. */
  private readonly turned = new Map<string, HTMLCanvasElement>();

  // The camera and what moves only in the picture, as in the prototype.
  time = 0;
  /** World position of the left and bottom edge of the view. */
  left = 0;
  bottom = 0;
  private at = 0.3;
  private angle = 0;
  private squash = 0;
  private shake = 0;
  private cheer = 0;
  private wreck: Wreck | null = null;
  private readonly rung = new Map<number, number>();
  private readonly flipped = new Map<number, number>();
  private readonly snapped = new Map<number, number>();
  private readonly fx: Fx[] = Array.from({ length: 24 }, () => ({
    kind: "dust",
    x: 0,
    y: 0,
    vx: 0,
    vy: 0,
    age: 0,
    live: false,
  }));

  // The goat.
  private crouch = 0;
  private eating = 9;
  private eatPie = false;
  private landed = 9;
  private landedHard = false;
  /** Seconds since the cart stopped at the hay wagon, or -1. */
  private hay = -1;

  // Worked out once a ride.
  private ride: Ride | null = null;
  private theme = 0;
  private layers: Layer[] = [];
  private spots = new Map<Spots, Standing>();
  private wheels = new Map<Wheel, WheelLook>();
  private readonly chains = new Map<number, { first: Piece; last: Piece }>();
  private hinges = new Set<Piece>();
  /** The light of The Last Mile: which picture, and how far into the next. */
  private light = 0;
  private fade = 0;
  private sunY = 14;
  private camX = 0;
  private camY = 0;
  private endless = false;
  /** The ends of the road last seen, to tell when the line has grown or shrunk. */
  private head: Piece | undefined;
  private tail: Piece | undefined;
  /** The height the strips are measured from. */
  private ground = 0;
  /** The scenery going out on the endless line, and the seconds of it left. */
  private old = { theme: 0, ground: 0, left: 0 };
  private blurred = false;
  /** The best score on the endless line, for the top bar. */
  best = 0;

  private readonly words: Word[] = [];
  private readonly pool: Word[] = [];
  private readonly themes: Layer[][];

  constructor(private readonly scene: Phaser.Scene) {
    if (scene.textures.exists(SCREEN_KEY)) scene.textures.remove(SCREEN_KEY);
    this.tex = scene.textures.createCanvas(SCREEN_KEY, W, H)!;
    this.ctx = this.tex.getContext();
    this.ctx.imageSmoothingEnabled = false;
    const back = document.createElement("canvas");
    back.width = W;
    back.height = H;
    this.back = back.getContext("2d")!;
    this.back.imageSmoothingEnabled = false;
    this.pics = pictures(scene);
    for (const name of ["wheel-spoke", "wheel-arm"]) {
      const p = this.pics.get(name)!;
      const c = document.createElement("canvas");
      c.width = p.h;
      c.height = p.w;
      const g = c.getContext("2d")!;
      g.setTransform(0, 1, 1, 0, 0, 0);
      g.drawImage(p.img, p.x, p.y, p.w, p.h, 0, 0, p.w, p.h);
      this.turned.set(name, c);
    }
    this.themes = this.scenery();
  }

  // ---- what happens

  /** A fresh picture for a cart that stands at the start or a post. */
  reset(game: CartGame): void {
    const { cart } = game;
    if (game.ride !== this.ride) this.prepare(game);
    else this.sync(game);
    this.old.left = 0;
    this.blurred = false;
    this.time = 0;
    this.left = cart.x - (W * 0.3) / TILE;
    this.bottom = cart.y - 4.2;
    this.at = 0.3;
    this.angle = this.squash = this.shake = this.cheer = this.crouch = 0;
    this.eating = this.landed = 9;
    this.hay = -1;
    this.wreck = null;
    this.rung.clear();
    this.flipped.clear();
    this.snapped.clear();
    for (const f of this.fx) f.live = false;
    for (const look of this.wheels.values()) look.step = NaN;
  }

  happened(e: CartGameEvent, game: CartGame): void {
    const { cart, ride } = game;
    if (e.type === "hop") this.crouch = 0.07;
    else if (e.type === "land") {
      const hard = e.how === "hard";
      this.squash = hard ? 1 : 0.5;
      this.landed = 0;
      this.landedHard = hard;
      if (hard) {
        this.shake = 0.5;
        this.spawn("dust", cart.x - 0.6, cart.y);
        this.spawn("dust", cart.x + 0.6, cart.y);
      } else {
        this.cheer = 0.7;
        this.spawn("star", cart.x - 0.9, cart.y + 0.4);
        this.spawn("star", cart.x + 1, cart.y + 0.9);
      }
    } else if (e.type === "carrot") {
      // By id: the endless line drops what is behind.
      const o = ride.carrots.find((c) => c.id === e.id);
      if (o) this.spawn("carrot", o.x, o.y);
      if (this.eating > 0.5 || this.eatPie) this.eating = 0;
      this.eatPie = false;
    } else if (e.type === "pie") {
      const o = ride.pies.find((p) => p.id === e.id);
      if (o) this.spawn("pie", o.x, o.y);
      this.cheer = 1;
      this.eating = 0;
      this.eatPie = true;
    } else if (e.type === "bell") this.rung.set(e.id, 0);
    else if (e.type === "post") this.flipped.set(e.id, 0);
    else if (e.type === "snap") this.snapped.set(e.chain, 0);
    else if (e.type === "crash") {
      const y = Math.max(cart.y, this.bottom + 1);
      this.wreck = {
        age: 0,
        x: cart.x,
        y,
        vx: cart.vx * 0.3,
        vy: 5,
        goatX: cart.x,
        goatY: y + 1,
        goatVx: -2,
        goatVy: 11,
        sat: false,
      };
      this.shake = 0.6;
      for (let i = 0; i < 4; i++)
        this.spawn("spark", cart.x, y + 0.4, i * 2 - 3, 2 + (i % 2) * 3);
    } else if (e.type === "restart") this.reset(game);
  }

  /** Passes `dt` seconds of the picture: the prototype's tick and animate. */
  advance(game: CartGame, dt: number): void {
    this.sync(game);
    this.old.left = Math.max(0, this.old.left - dt);
    const w = this.wreck;
    if (w) this.tumble(game, w, dt);
    const { cart, ride } = game;
    // The last ride ends in the hay wagon.
    if (game.lastRide && cart.x >= ride.finish + 2) {
      this.cheer = 1;
      const before = this.hay;
      this.hay = before < 0 ? 0 : before + dt;
      if (before < 0.45 && this.hay >= 0.45)
        this.spawn(
          "straw",
          (this.wagonX(ride) + 26) / TILE,
          lineY(ride.track.at(-1)!, ride.finish) + 40 / TILE,
        );
    }
    if (cart.grounded && !w && cart.vx > 8) {
      const s = Math.tan(cartAngle(ride, cart));
      if (s < -0.1 && Math.random() < dt * 40)
        this.spawn(
          "spark",
          cart.x - 0.5,
          cart.y + 0.1,
          -4 * (0.4 + Math.random()),
          3 * Math.random(),
        );
    }

    this.time += dt;
    this.squash = Math.max(0, this.squash - dt * 6);
    this.shake = Math.max(0, this.shake - dt * 2);
    this.cheer = Math.max(0, this.cheer - dt);
    this.crouch -= dt;
    this.eating += dt;
    this.landed += dt;
    for (const m of [this.rung, this.flipped, this.snapped])
      for (const [k, v] of m) m.set(k, v + dt);
    for (const f of this.fx) {
      if (!f.live) continue;
      f.age += dt;
      f.x += f.vx * dt;
      if (f.vy !== 0) f.vy -= 10 * dt;
      f.y += f.vy * dt;
    }
    if (this.wreck) return;
    const angle = cartAngle(ride, cart);
    this.angle += (angle - this.angle) * (1 - Math.exp(-dt * 20));
    this.follow(game, dt);
  }

  private tumble(game: CartGame, w: Wreck, dt: number): void {
    w.age += dt;
    w.x += w.vx * dt;
    w.vy -= 25 * dt;
    w.y += w.vy * dt;
    if (w.sat) return;
    const before = w.goatY;
    w.goatX += w.goatVx * dt;
    w.goatVy -= 22 * dt;
    w.goatY += w.goatVy * dt;
    // It sits down on a road it falls back to.
    if (w.goatVy >= 0 || w.age < 0.48) return;
    for (const p of game.ride.track) {
      if (w.goatX < p.x0 || w.goatX >= p.x1 || !present(p, game.cart)) continue;
      const y = heightAt(p, w.goatX, game.cart);
      if (before >= y && w.goatY <= y) {
        w.goatY = y;
        w.sat = true;
        return;
      }
    }
  }

  /**
   * The prototype's camera. Looks ahead: the cart sits about a third in, further back when
   * fast, and the height follows so that the road ahead and where it drops to stay in view.
   */
  private follow(game: CartGame, dt: number): void {
    const { ride, cart } = game;
    const t = content.tuning;
    const ease = (rate: number) => 1 - Math.exp(-dt * rate);
    const fast = Math.max(0, (cart.vx - t.cruise) / (t.maxSpeed - t.cruise));
    this.at += (0.3 - 0.07 * Math.min(1, fast) - this.at) * ease(2);
    this.left = cart.x - (W * this.at) / TILE;
    let low = Infinity;
    let high = -Infinity;
    for (const p of ride.track) {
      const a = Math.max(p.x0, cart.x - 1);
      const b = Math.min(p.x1, cart.x + 13);
      if (a > b) continue;
      low = Math.min(low, lineY(p, a), lineY(p, b));
      if (a < cart.x + 9) high = Math.max(high, lineY(p, a), lineY(p, b));
    }
    let want = cart.y - 4.2;
    // In the hay the picture looks up, so the card over the goat has room.
    if (this.hay >= 0) {
      this.bottom += (cart.y - 2.4 - this.bottom) * ease(3.5);
      return;
    }
    if (high > -Infinity) want = Math.max(want, high + 2.5 - VIEW_H);
    // What lies below counts for more than what lies above.
    if (low < Infinity) want = Math.min(want, low - 1.8);
    want = Math.min(cart.y - 1.5, Math.max(cart.y + 3.6 - VIEW_H, want));
    this.bottom += (want - this.bottom) * ease(3.5);
    // The cart itself never leaves the picture.
    this.bottom = Math.min(
      cart.y - 0.8,
      Math.max(cart.y + 2.4 - VIEW_H, this.bottom),
    );
  }

  private spawn(
    kind: keyof typeof FX,
    x: number,
    y: number,
    vx = 0,
    vy = 0,
  ): void {
    let f = this.fx[0]!;
    for (const o of this.fx)
      if (!o.live) {
        f = o;
        break;
      } else if (o.age > f.age) f = o;
    f.kind = kind;
    f.x = x;
    f.y = y;
    f.vx = vx;
    f.vy = vy;
    f.age = 0;
    f.live = true;
  }

  // ---- a new ride

  private prepare(game: CartGame): void {
    const ride = (this.ride = game.ride);
    this.endless = game.isEndless;
    this.theme = this.endless
      ? SCENERY[game.scenery!]!
      : CART_RIDES.findIndex((r) => r.name === game.rideName);
    this.layers = this.themes[this.theme]!;
    this.ground = this.endless ? game.cart.y : 0;
    this.spots.clear();
    this.wheels.clear();
    this.head = this.tail = undefined;
    this.sync(game);
    this.stand(this.theme, ride, 0);
  }

  /**
   * Takes in what the road has gained and lost, and the scenery it has come to. Costs
   * nothing while neither has changed.
   */
  private sync(game: CartGame): void {
    const { ride } = game;
    if (this.endless) {
      const theme = SCENERY[game.scenery!]!;
      if (theme !== this.theme) {
        this.old = { theme: this.theme, ground: this.ground, left: CROSSFADE };
        this.theme = theme;
        this.ground = this.bottom + 4.2;
        this.stand(theme, ride, this.left * TILE);
      }
    }
    const head = ride.track[0];
    const tail = ride.track.at(-1);
    if (head === this.head && tail === this.tail) return;
    this.head = head;
    this.tail = tail;

    const wheels = new Map<Wheel, WheelLook>();
    for (const w of ride.wheels) {
      const span = (w.x1 - w.x0) * TILE;
      const r = rimOf(w);
      const travel = Math.round(Math.min(span / 2 - 20, r - 8));
      const stage = Math.max(0, Math.round(span / 2 - travel - 24));
      wheels.set(w, {
        rim: `wheel-rim-${r}`,
        r,
        travel,
        stage,
        trough: troughParts(ride, w, r),
        step: this.wheels.get(w)?.step ?? NaN,
      });
    }
    this.wheels = wheels;
    this.chains.clear();
    const hinge = new Map<number, Piece>();
    for (const p of ride.track) {
      if (p.chain !== undefined) {
        const c = this.chains.get(p.chain);
        if (!c) this.chains.set(p.chain, { first: p, last: p });
        else {
          if (p.x0 < c.first.x0) c.first = p;
          if (p.x1 > c.last.x1) c.last = p;
        }
      }
      if (p.bell !== undefined) {
        const h = hinge.get(p.bell);
        if (!h || p.x0 < h.x0) hinge.set(p.bell, p);
      }
    }
    this.hinges = new Set(hinge.values());
    // What hangs behind the cart is forgotten with the road it was on.
    const firstBell = ride.bells[0]?.id ?? Infinity;
    for (const id of this.rung.keys()) if (id < firstBell) this.rung.delete(id);
    for (const id of this.snapped.keys())
      if (!this.chains.has(id)) this.snapped.delete(id);
  }

  /** Where the single pieces of a scenery start out. */
  private stand(theme: number, ride: Ride, left: number): void {
    const rnd = seeded(171 + theme);
    for (const layer of this.themes[theme]!) {
      if (!("spots" in layer)) continue;
      const o = layer.spots;
      const from = Math.round(left * o.s);
      const at: Standing = { xs: [], base: 0, from };
      this.spots.set(o, at);
      if (!o.every) at.xs.push(from + o.first);
      // On the endless line they come as the road does.
      else if (this.endless)
        at.from -= o.every * Math.ceil((o.first + o.w) / o.every);
      else {
        const span = ride.finish * TILE * o.s + W;
        for (
          let u = o.first;
          u < span && at.xs.length < (o.max ?? 99);
          u += o.every
        )
          at.xs.push(this.spot(o, ride, u, rnd()));
      }
    }
  }

  /** A piece near `u`, the same every time, clear of what is to be caught. */
  private spot(o: Spots, ride: Ride, u: number, random: number): number {
    const every = o.every!;
    // How many things pass behind the piece while it is in the middle of the picture.
    const busy = (v: number) => {
      const mid = (v + o.w / 2 - W / 2) / o.s + W / 2;
      let n = 0;
      for (const list of [ride.carrots, ride.pies, ride.bells])
        for (const t of list)
          if (Math.abs(t.x * TILE - mid) < o.w / 2 + 12) n++;
      return n;
    };
    const v = u + (random - 0.5) * every * 0.3;
    let best = v;
    for (const d of [0.15, -0.15, 0.3, -0.3]) {
      const other = v + d * every;
      if (busy(other) < busy(best)) best = other;
    }
    return Math.round(best);
  }

  /** On the endless line: pieces come in ahead and go behind. */
  private roll(o: Spots, at: Standing, shift: number): void {
    const every = o.every!;
    const next = () => at.from + o.first + (at.base + at.xs.length) * every;
    // Far behind, after a long stretch away: skip to the picture.
    while (next() - shift < -o.w - 120 - every && at.xs.length === 0) at.base++;
    while (next() - shift < W + 120) {
      const k = at.base + at.xs.length;
      at.xs.push(
        this.spot(o, this.ride!, next(), seeded(this.theme + k * 7)()),
      );
    }
    while (at.xs.length && at.xs[0]! - shift < -o.w - 120) {
      at.xs.shift();
      at.base++;
    }
  }

  // ---- the scenery, ride by ride

  private scenery(): Layer[][] {
    const put = (name: string) => (x: number, y: number) =>
      this.put(name, x, y);
    const spots = (o: Spots): Layer => ({ spots: o });
    const step = (ms: number, n: number) =>
      Math.floor((this.time * 1000) / ms) % n;
    /** A hanging lantern; (x, y) is the middle of its flame. */
    const lamp = (kind: "hall" | "cellar") => (x: number, y: number) => {
      const breath = 0.04 * Math.sin(this.time * Math.PI);
      this.put(`${kind}-glow`, x - 31, y - 31, 0.22 + breath);
      this.put("hall-glow-core", x - 17, y - 17, 0.3 + breath);
      for (let r = y - 30; r > -16; r -= 16) this.put("hall-rod", x - 1, r);
      this.put(kind === "hall" ? "hall-lantern" : "cellar-lamp", x - 8, y - 14);
    };
    /** Most of the time still, then a short glint. */
    const glint = (i: number, at: number) => {
      const t = (this.time + at + i * 0.7) % 2.24;
      return t < 2 ? 0 : t < 2.12 ? 1 : 2;
    };
    const pit: Layer[] = [
      { sky: "pit-sky" },
      { strip: "pit-far", s: 0.1, row: 62, fill: "#25337a" },
      spots({ s: 0.3, y: 46, first: 196, w: 72, draw: put("pit-tower") }),
      { strip: "pit-near", s: 0.3, row: 128, fill: "#14144c" },
      spots({
        s: 0.3,
        y: 128,
        first: 330,
        every: 470,
        w: 58,
        draw: put("pit-shed"),
      }),
      spots({
        s: 0.3,
        y: 152,
        first: 100,
        every: 390,
        w: 64,
        draw: put("pit-heap"),
      }),
    ];
    const drop: Layer[] = [
      { sky: "drop-sky" },
      spots({ s: 0, y: 20, first: 270, w: 64, draw: put("drop-moon") }),
      { strip: "drop-far", s: 0.08, row: 52, fill: "#323e5c" },
      spots({
        s: 0.08,
        y: 48,
        first: 30,
        every: 260,
        w: 96,
        draw: (x, y) => {
          const drift = Math.round(this.time * 2);
          this.put("drop-cloud", x + drift, y);
        },
      }),
      { strip: "drop-mist", s: 0.15, row: 128, fill: "#323e5c" },
      spots({
        s: 0.3,
        y: 96,
        first: 156,
        every: 430,
        w: 48,
        draw: put("drop-spire"),
      }),
      spots({
        s: 0.3,
        y: 108,
        first: 390,
        every: 610,
        w: 56,
        draw: put("drop-hut"),
      }),
      { strip: "drop-near", s: 0.3, row: 138, fill: "#14144c" },
    ];
    const gorge: Layer[] = [
      { wall: "gorge-wall", s: 0.1 },
      spots({
        s: 0.1,
        y: 168,
        first: 92,
        every: 208,
        w: 20,
        draw: (x, y, i) => {
          const name = FALLS[(step(110, 3) + i) % 3]!;
          for (let r = y - 48; r > -48; r -= 48) this.put(name, x, r);
        },
      }),
      { wall: "gorge-far", s: 0.25 },
      spots({
        s: 0.25,
        y: 0,
        first: 208,
        every: 300,
        w: 44,
        draw: (x) => this.put("gorge-fern", x, 0),
      }),
      { strip: "gorge-near", s: 0.4, row: 150, fill: "#16242e" },
    ];
    // The foam sits at the foot of each fall, drawn over the near rock.
    const falls = (gorge[1] as { spots: Spots }).spots;
    gorge.push(
      spots({
        s: 0.4,
        y: 0,
        first: 0,
        w: 0,
        draw: () => {
          const y = 168 + this.off(0.1);
          const { xs, base } = this.spots.get(falls)!;
          for (let i = 0; i < xs.length; i++)
            this.put(
              FOAM[(step(140, 3) + base + i) % 3]!,
              xs[i]! - Math.round(this.camX * 0.1) - 14,
              y - 10,
            );
        },
      }),
    );
    const hall: Layer[] = [
      { wall: "hall-wall", s: 0.12 },
      spots({
        s: 0.12,
        y: 44,
        first: 150,
        every: 192,
        w: 20,
        draw: lamp("hall"),
      }),
      spots({
        s: 0.12,
        y: 30,
        first: 82,
        every: 260,
        w: 24,
        draw: put("hall-banner"),
      }),
      spots({
        s: 0.12,
        y: 122,
        first: 250,
        every: 420,
        w: 64,
        max: 2,
        draw: put("hall-face"),
      }),
      { wall: "hall-pillar", s: 0.35 },
    ];
    const cave: Layer[] = [
      { wall: "cave-wall", s: 0.12 },
      spots({
        s: 0.12,
        y: 0,
        first: 232,
        every: 330,
        w: 40,
        draw: (x) => {
          for (let r = mod(this.off(0.12), 96) - 96; r < H; r += 96)
            this.put("cave-pillar", x, r);
        },
      }),
      spots({
        s: 0.12,
        y: 66,
        first: 18,
        every: 190,
        w: 48,
        draw: (x, y, i) => {
          const dy = (i % 2) * 34;
          this.put("cave-glow", x - 8, y + dy - 14, 0.25);
          this.put(CRYSTAL[glint(i, 0)]!, x, y + dy);
        },
      }),
      { strip: "cave-top", s: 0.25, row: -14, fill: "#2a0c3d", roof: true },
      { strip: "cave-low", s: 0.35, row: 150, fill: "#070b42" },
      spots({
        s: 0.35,
        y: 150,
        first: 150,
        every: 270,
        w: 20,
        draw: (x, y, i) => this.put(SHARD[glint(i, 1.1)]!, x, y),
      }),
    ];
    const miles: Layer[] = [
      { sky: "mile-sky" },
      spots({
        s: 0,
        y: 0,
        first: 270,
        w: 48,
        draw: (x) => this.lit(MILE_SUN, x, this.sunY),
      }),
      { strip: "mile-far", s: 0.06, row: 90, fill: "far" },
      { strip: "mile-mid", s: 0.15, row: 118, fill: "mid" },
      spots({
        s: 0.35,
        y: 112,
        first: 312,
        every: 620,
        w: 64,
        draw: (x, y) => this.lit(MILE_FARM, x, y),
      }),
      { strip: "mile-near", s: 0.35, row: 160, fill: "near" },
      spots({
        s: 0.35,
        y: 130,
        first: 20,
        every: 430,
        w: 52,
        draw: (x, y) => this.lit(MILE_PINES, x, y),
      }),
      spots({
        s: 0.35,
        y: 156,
        first: 200,
        every: 540,
        w: 30,
        draw: (x, y) => this.lit(MILE_CROW, x, y),
      }),
    ];
    const cellar: Layer[] = [
      { wall: "cellar-wall", s: 0.15 },
      spots({
        s: 0.15,
        y: 58,
        first: 152,
        every: 200,
        w: 72,
        draw: put("cellar-shelf"),
      }),
      spots({
        s: 0.15,
        y: 50,
        first: 60,
        every: 200,
        w: 20,
        draw: lamp("cellar"),
      }),
      { strip: "cellar-low", s: 0.35, row: 158, fill: "#3d2623" },
      spots({
        s: 0.35,
        y: 162,
        first: 150,
        every: 330,
        w: 64,
        draw: put("cellar-sacks"),
      }),
      spots({
        s: 0.35,
        y: 158,
        first: 18,
        every: 370,
        w: 34,
        draw: put("cellar-barrel"),
      }),
      { strip: "cellar-top", s: 0.35, row: -6, fill: "#3d2623", roof: true },
    ];
    return [pit, drop, gorge, hall, cave, miles, cellar];
  }

  /** How far a layer has moved up or down with the camera. */
  private off(s: number): number {
    const height = this.bottom + 4.2 - this.ground;
    return clamp(Math.round(height * TILE * s), -30, 30);
  }

  /** A picture of The Last Mile in its light, the next one fading in over it. */
  private lit(names: string[], x: number, y: number): void {
    this.put(names[this.light]!, x, y);
    if (this.fade > 0) this.put(names[this.light + 1]!, x, y, this.fade);
  }

  private background(): void {
    for (const layer of this.layers) {
      if ("sky" in layer) {
        if (layer.sky === "mile-sky") this.lit(MILE_SKY, 0, 0);
        else this.put(layer.sky, 0, 0);
      } else if ("wall" in layer) {
        const p = this.pics.get(layer.wall)!;
        const x0 = -mod(Math.round(this.camX * layer.s), p.w);
        const y0 = mod(Math.round(this.camY * layer.s), p.h) - p.h;
        for (let x = x0; x < W; x += p.w)
          for (let y = y0; y < H; y += p.h) this.draw(p, x, y);
      } else if ("strip" in layer) {
        const y = layer.row + this.off(layer.s);
        const s = layer.s;
        if (layer.strip === "mile-far")
          this.band(MILE_FAR, MILE_FILL.far, s, y);
        else if (layer.strip === "mile-mid")
          this.band(MILE_MID, MILE_FILL.mid, s, y);
        else if (layer.strip === "mile-near")
          this.band(MILE_NEAR, MILE_FILL.near, s, y);
        else this.repeat(layer.strip, layer.fill, s, y, layer.roof);
      } else {
        const o = layer.spots;
        const at = this.spots.get(o)!;
        const shift = Math.round(this.camX * o.s);
        const y = o.y + this.off(o.s);
        if (this.endless && o.every) this.roll(o, at, shift);
        for (let i = 0; i < at.xs.length; i++) {
          const x = at.xs[i]! - shift;
          // Drifting clouds and glows reach a little past their own width.
          if (x > -o.w - 120 && x < W + 70) o.draw(x, y, at.base + i);
        }
      }
    }
  }

  /** The backdrop; on the endless line the next one fades in over the last. */
  private backdrop(): void {
    const { old, theme, ground } = this;
    if (old.left <= 0) return this.background();
    const screen = this.ctx;
    this.layers = this.themes[old.theme]!;
    this.ground = old.ground;
    this.theme = old.theme;
    this.background();
    this.layers = this.themes[theme]!;
    this.ground = ground;
    this.theme = theme;
    this.ctx = this.back;
    this.background();
    this.ctx = screen;
    screen.globalAlpha = 1 - old.left / CROSSFADE;
    screen.drawImage(this.back.canvas, 0, 0);
    screen.globalAlpha = 1;
  }

  private band(names: string[], fills: string[], s: number, y: number): void {
    this.repeat(names[this.light]!, fills[this.light]!, s, y);
    if (this.fade === 0) return;
    this.ctx.globalAlpha = this.fade;
    this.repeat(names[this.light + 1]!, fills[this.light + 1]!, s, y);
    this.ctx.globalAlpha = 1;
  }

  /** A strip along x, filled with its colour to the foot of the picture, or to the roof. */
  private repeat(
    name: string,
    fill: string,
    s: number,
    y: number,
    roof = false,
  ): void {
    const p = this.pics.get(name)!;
    this.ctx.fillStyle = fill;
    if (roof) this.ctx.fillRect(0, 0, W, Math.max(0, y));
    else if (y + p.h < H) this.ctx.fillRect(0, y + p.h, W, H - y - p.h);
    for (let x = -mod(Math.round(this.camX * s), p.w); x < W; x += p.w)
      this.draw(p, x, y);
  }

  // ---- the title and How to play

  /**
   * The title's picture: a slow, quiet stretch of the ride shown by `reset`, with the name
   * sign and no cart. The road drifts by and starts over before the finish.
   */
  drift(game: CartGame, dt: number, sign = true): void {
    const { ride } = game;
    this.time += dt;
    const span = ride.finish - (2 * W) / TILE;
    const x = 2 + ((this.time * DRIFT) % span);
    this.left = x;
    const here = ride.track.find(
      (p) => !p.shelf && p.x0 <= x + 12 && p.x1 > x + 12,
    );
    if (here) {
      const want = lineY(here, x + 12) - 3;
      // The first frame and the start over are cuts, the rest eases.
      if (dt === 0 || x < 2 + dt * DRIFT * 2) this.bottom = want;
      else this.bottom += (want - this.bottom) * (1 - Math.exp(-dt));
    }
    this.camX = Math.round(this.left * TILE);
    this.camY = Math.round(this.bottom * TILE);
    this.light = this.fade = 0;
    this.background();
    this.holders(game);
    this.trestles(ride);
    this.track(game, false);
    if (sign) this.put("sign", (W - 200) / 2, 4);
    this.tex.refresh();
  }

  /** A texture of pictures of the sheets laid on each other, for How to play. */
  icon(layers: [name: string, x: number, y: number][]): string {
    const key = `rc-icon:${layers.map((l) => l.join(",")).join("+")}`;
    if (this.scene.textures.exists(key)) return key;
    const first = this.pics.get(layers[0]![0])!;
    const tex = this.scene.textures.createCanvas(key, first.w, first.h)!;
    for (const [name, x, y] of layers) {
      const p = this.pics.get(name)!;
      tex.getContext().drawImage(p.img, p.x, p.y, p.w, p.h, x, y, p.w, p.h);
    }
    tex.refresh();
    return key;
  }

  // ---- the picture

  /** Draws the picture and says what words go on it; `card` is a card lying over it. */
  render(game: CartGame, card = false): Word[] {
    this.words.length = 0;
    this.sync(game);
    this.layers = this.themes[this.theme]!;
    const { ctx } = this;
    const { cart, ride } = game;
    this.camX = Math.round(this.left * TILE);
    this.camY = Math.round(this.bottom * TILE);
    this.light = this.fade = 0;
    if (game.sunset) {
      const p = clamp(cart.x / ride.finish, 0, 1);
      const gold = clamp((p - 0.25) / 0.25, 0, 1);
      const dusk = clamp((p - 0.65) / 0.25, 0, 1);
      this.light = dusk > 0 ? 1 : 0;
      this.fade = dusk > 0 ? dusk : gold;
      this.sunY = Math.round(14 + 30 * gold + 30 * dusk);
    }
    this.backdrop();

    ctx.save();
    if (this.shake > 0)
      ctx.translate(
        Math.round(Math.sin(this.time * 90) * 4 * this.shake),
        Math.round(Math.cos(this.time * 70) * 3 * this.shake),
      );
    this.holders(game);
    this.trestles(ride);
    for (const w of ride.wheels) this.wheel(game, w);
    this.track(game, false);
    this.track(game, true);
    this.hanging(game);
    this.finish(game);
    this.signals(game);
    this.things(game);
    this.cartAndGoat(game);
    this.gate(game);
    for (const w of ride.wheels) this.wheelFront(game, w);
    this.effects();
    const speed = cart.vx * game.pace;
    if (!this.wreck && speed > 9.5) this.wind(speed);
    ctx.restore();

    this.topBar(game, card);
    this.tex.refresh();
    return this.words;
  }

  private sx(x: number): number {
    return Math.round(x * TILE) - this.camX;
  }

  private sy(y: number): number {
    return H + this.camY - Math.round(y * TILE);
  }

  /** Whether anything from x0 to x1, in world tiles, can be in the picture. */
  private seen(x0: number, x1: number, room = 3): boolean {
    return x1 > this.left - room && x0 < this.left + W / TILE + room;
  }

  private draw(p: Pic, x: number, y: number): void {
    this.ctx.drawImage(p.img, p.x, p.y, p.w, p.h, x, y, p.w, p.h);
  }

  private put(name: string, x: number, y: number, alpha = 1): void {
    const p = this.pics.get(name)!;
    if (x >= W || y >= H || x + p.w <= 0 || y + p.h <= 0) return;
    if (alpha === 1) return this.draw(p, x, y);
    const was = this.ctx.globalAlpha;
    this.ctx.globalAlpha = was * alpha;
    this.draw(p, x, y);
    this.ctx.globalAlpha = was;
  }

  /** The posts, beams, crags and lit windows that hold the bells and pies. */
  private holders(game: CartGame): void {
    const { ride } = game;
    // On the endless line each stands in the scenery of its own place.
    const theme = (x: number) =>
      this.endless ? SCENERY[game.sceneryAt(x)!]! : this.theme;
    for (const b of ride.bells) {
      if (!this.seen(b.x, b.x)) continue;
      const inside = INSIDE.has(theme(b.x));
      const x = this.sx(b.x);
      const y = this.sy(b.y) - 19;
      if (inside) {
        for (let r = y - 42; r > -16; r -= 16)
          this.put("bell-beam-up", x - 23, r);
        this.put("bell-beam", x - 23, y - 26);
      } else {
        for (let r = y + 5; r < H; r += 16)
          this.put("bell-post-down", x + 20, r);
        this.put("bell-post", x - 17, y - 23);
      }
    }
    for (const o of ride.pies) {
      if (!this.seen(o.x, o.x)) continue;
      const x = this.sx(o.x);
      const y = this.sy(o.y);
      const here = theme(o.x);
      if (INSIDE.has(here)) {
        for (let r = y + 18; r < H; r += 16)
          this.put("pie-nook-down", x - 23, r);
        this.put("pie-nook", x - 23, y - 34);
      } else if (here === SCENERY.mile) {
        for (let r = y + 28; r < H; r += 32) this.lit(CRAG_DOWN, x - 23, r);
        this.lit(CRAG, x - 23, y - 12);
      } else {
        for (let r = y + 28; r < H; r += 32)
          this.put("pie-crag-down", x - 23, r);
        this.put("pie-crag", x - 23, y - 12);
      }
    }
  }

  private trestle(x: number, y: number): void {
    this.put("trestle-top", x - 7, y + 6);
    for (let r = y + 15; r < H; r += 16) this.put("trestle-post", x - 3, r);
  }

  private trestles(ride: Ride): void {
    for (const p of ride.track) {
      if (p.bell !== undefined || p.wheel !== undefined) continue;
      if (p.chain !== undefined || !this.seen(p.x0, p.x1)) continue;
      for (let x = Math.ceil(p.x0 / 3) * 3; x < p.x1; x += 3) {
        const y = this.sy(lineY(p, x));
        if (x % 12 === 3 && x + 3 < p.x1)
          this.put(
            "trestle-brace",
            this.sx(x) + 4,
            Math.max(y, this.sy(lineY(p, x + 3))) + 20,
          );
        this.trestle(this.sx(x), y);
      }
    }
  }

  /**
   * A strip laid along a line, one strip column for each pixel column, never rotated. Its row
   * `top` is put on the line. The strip's columns belong to the world, so they do not swim.
   */
  private lay(
    name: string,
    x0: number,
    y0: number,
    x1: number,
    y1: number,
    top = 0,
  ): void {
    const p = this.pics.get(name)!;
    const m = (y1 - y0) / Math.max(1, x1 - x0);
    const end = Math.min(x1, W + 4);
    let x = Math.max(x0, -4);
    while (x < end) {
      const y = Math.round(y0 + m * (x - x0));
      const col = mod(x + this.camX, p.w);
      let n = 1;
      while (
        x + n < end &&
        col + n < p.w &&
        Math.round(y0 + m * (x + n - x0)) === y
      )
        n++;
      this.ctx.drawImage(p.img, p.x + col, p.y, n, p.h, x, y - top, n, p.h);
      x += n;
    }
  }

  /** As `lay`, from a hub outwards at any angle: steep lines go by rows. */
  private spoke(
    name: string,
    x0: number,
    y0: number,
    x1: number,
    y1: number,
    top: number,
  ): void {
    const dx = x1 - x0;
    const dy = y1 - y0;
    const p = this.pics.get(name)!;
    const steep = Math.abs(dy) > Math.abs(dx);
    const turned = this.turned.get(name)!;
    const from = steep ? Math.min(y0, y1) : Math.min(x0, x1);
    const length = Math.abs(steep ? dy : dx);
    const a = steep ? (dy >= 0 ? x0 : x1) : dx >= 0 ? y0 : y1;
    const m = (steep ? dx / (dy || 1) : dy / (dx || 1)) || 0;
    for (let i = 0; i <= length; i++) {
      const across = Math.round(a + m * i) - top;
      if (steep)
        this.ctx.drawImage(
          turned,
          0,
          i % p.w,
          p.h,
          1,
          across,
          from + i,
          p.h,
          1,
        );
      else
        this.ctx.drawImage(
          p.img,
          p.x + (i % p.w),
          p.y,
          1,
          p.h,
          from + i,
          across,
          1,
          p.h,
        );
    }
  }

  /** Sleepers or planks under a line, one every 11 pixels of the world. */
  private sleepers(
    names: string[],
    slope: number,
    x0: number,
    y0: number,
    x1: number,
    y1: number,
    broken?: string[],
  ): void {
    const at = Math.round(clamp(slope, -0.5, 0.5) * 4) + 2;
    const m = (y1 - y0) / Math.max(1, x1 - x0);
    const first = Math.ceil((Math.max(x0, -8) + this.camX + 3) / 11) * 11;
    for (let w = first; w - this.camX < Math.min(x1 - 3, W + 8); w += 11) {
      const x = w - this.camX;
      // Hanging track: a plank, a broken one, a hole, counted by the place in the world.
      const third = broken ? mod(w / 11, 3) : 0;
      if (third === 2) continue;
      const name = (third === 1 ? broken! : names)[at]!;
      this.put(name, x - 5, Math.round(y0 + m * (x - x0)));
    }
  }

  /** Whether the road goes on from an end of a piece. A wheel's landing counts. */
  private joined(game: CartGame, p: Piece, x: number, y: number): boolean {
    for (const q of game.ride.track) {
      if (q === p || q.x0 > x + 0.05 || q.x1 < x - 0.05) continue;
      if (q.wheel !== undefined) return true;
      if (
        present(q, game.cart) &&
        Math.abs(heightAt(q, x, game.cart) - y) < 0.4
      )
        return true;
    }
    return false;
  }

  /** The track, the bell track last, over the road it replaces. */
  private track(game: CartGame, bells: boolean): void {
    const { ride, cart } = game;
    for (const p of ride.track) {
      if (p.wheel !== undefined || (p.bell !== undefined) !== bells) continue;
      if (!this.seen(p.x0, p.x1)) continue;
      const there = present(p, cart);
      const hung = p.chain !== undefined;
      const sunk = sinkOf(p, cart);
      const drop = Math.round(sunk * TILE);
      const x0 = this.sx(p.x0);
      const y0 = this.sy(p.y0) + drop;
      let x1 = this.sx(p.x1);
      let y1 = this.sy(p.y1) + drop;
      if (!there) {
        const alpha = hung ? 0.7 - (sunk - p.snap!) * 0.12 : 0.35;
        if (alpha <= 0) continue;
        this.ctx.globalAlpha = alpha;
      } else if (bells) {
        const age = this.rung.get(p.bell!);
        if (age !== undefined && age < 0.8) {
          // Swings down from its near end into place.
          const a = -0.45 * Math.cos(age * 14) * (1 - age / 0.8);
          const dx = x1 - x0;
          const dy = y1 - y0;
          x1 = x0 + Math.round(dx * Math.cos(a) - dy * Math.sin(a));
          y1 = y0 + Math.round(dx * Math.sin(a) + dy * Math.cos(a));
        }
      }
      this.sleepers(
        hung ? HANG : SLEEPERS,
        slopeOf(p),
        x0,
        y0,
        x1,
        y1,
        hung ? BROKEN : undefined,
      );
      const rail = hung ? "hang-rail" : bells ? "rail-bell" : "rail";
      this.lay(rail, x0, y0, x1, y1);
      if (there || !hung) {
        if (!this.joined(game, p, p.x0, p.y0 - sunk))
          this.put(hung ? "hang-end-left" : "track-end-left", x0 - 1, y0 - 4);
        if (!this.joined(game, p, p.x1, p.y1 - sunk))
          this.put(hung ? "hang-end-right" : "track-end-right", x1 - 5, y1 - 4);
      }
      if (there && this.hinges.has(p)) this.put("bell-hinge", x0 - 4, y0 - 2);
      this.ctx.globalAlpha = 1;
    }
  }

  /** A chain at each end of a hanging piece, where it is now; it strains, then snaps. */
  private hanging(game: CartGame): void {
    const { cart } = game;
    for (const [i, c] of this.chains) {
      if (!this.seen(c.first.x0, c.last.x1)) continue;
      const there = present(c.first, cart);
      const age = this.snapped.get(i);
      if (!there && (age === undefined || age >= 0.2)) continue;
      const since = cart.hung[i];
      // Seconds until it drops away.
      const left =
        since === undefined
          ? Infinity
          : Math.sqrt(c.first.snap! / c.first.rate!) - (cart.time - since);
      const worn = !there
        ? age! < 0.08
          ? "chain-snap-0"
          : "chain-snap-1"
        : left < 0.5
          ? Math.floor(this.time / 0.1) % 2
            ? "chain-strain-1"
            : "chain-strain-0"
          : "";
      for (let end = 0; end < 2; end++) {
        const p = end ? c.last : c.first;
        const x = this.sx(end ? p.x1 : p.x0);
        const y =
          this.sy(end ? p.y1 : p.y0) + Math.round(sinkOf(p, cart) * TILE);
        if (there) this.put("chain-hook", x - 5, y - 10);
        // The picture 58 above the line is the one that wears out; once it
        // snaps, only the chain above it is left.
        for (let r = y - 22; r > -12; r -= 12) {
          if (r === y - 58 && worn) this.put(worn, x - 8, y - 62);
          else if (there || r < y - 58) this.put("chain", x - 3, r);
        }
      }
    }
  }

  private wagonX(ride: Ride): number {
    return Math.round((ride.finish + 2) * TILE) + 66;
  }

  /** The finish gate's near post and flag, in front of the cart. */
  private gate(game: CartGame): void {
    const { ride } = game;
    if (game.lastRide || !this.seen(ride.finish, ride.finish, 10)) return;
    const x = this.sx(ride.finish);
    const y = this.sy(lineY(ride.track.at(-1)!, ride.finish));
    this.put("finish-front", x - 36, y - 76);
    this.put(FLAG[Math.floor(this.time / 0.22) % 2]!, x - 24, y - 92);
  }

  /** The gate's far side, and on the last ride the hay wagon with the goat in it. */
  private finish(game: CartGame): void {
    const { ride } = game;
    if (!this.seen(ride.finish, ride.finish, 10)) return;
    const y = this.sy(lineY(ride.track.at(-1)!, ride.finish));
    if (!game.lastRide) {
      this.put("finish-back", this.sx(ride.finish) - 36, y - 76);
      return;
    }
    const x = this.wagonX(ride) - this.camX;
    this.put("hay-wagon-back", x - 48, y - 62);
    // The goat's anchor goes on the wagon's pixel (44, 43).
    if (this.hay >= 0.45)
      this.put(
        HAY[Math.floor((this.hay - 0.45) / 0.3) % 3]!,
        x - 4 - 32,
        y - 19 - 52,
      );
    this.put("hay-wagon-front", x - 48, y - 62);
  }

  private signals(game: CartGame): void {
    const { ride, cart } = game;
    for (let i = 0; i < ride.posts.length; i++) {
      const post = ride.posts[i]!;
      if (!this.seen(post.x, post.x)) continue;
      let under: Piece | undefined;
      for (const q of ride.track)
        if (q.bell === undefined && post.x >= q.x0 && post.x < q.x1) {
          under = q;
          break;
        }
      if (!under) continue;
      const age = this.flipped.get(i);
      const name =
        cart.post < i
          ? "signal-wait"
          : age === undefined || age >= 0.16
            ? "signal-passed"
            : age < 0.08
              ? "signal-turn-0"
              : "signal-turn-1";
      this.put(name, this.sx(post.x) - 9, this.sy(lineY(under, post.x)) - 51);
    }
  }

  /** Bells, carrots and pies. */
  private things(game: CartGame): void {
    const { ride } = game;
    const ms = this.time * 1000;
    for (const b of ride.bells) {
      if (!this.seen(b.x, b.x)) continue;
      const age = this.rung.get(b.id);
      const name =
        age === undefined || age >= 2.1
          ? "bell-still"
          : age < 0.12
            ? "bell-rung"
            : SWING[Math.floor((age - 0.12) / 0.11) % 4]!;
      this.put(name, this.sx(b.x) - 17, this.sy(b.y) - 19 - 13);
    }
    for (const o of ride.carrots) {
      if (!this.seen(o.x, o.x) || game.gone("carrot", o.id)) continue;
      const frame = Math.floor(ms / 350 + o.id / 2) % 2;
      this.put(CARROT[frame]!, this.sx(o.x) - 5, this.sy(o.y) - 9);
    }
    for (const o of ride.pies) {
      if (!this.seen(o.x, o.x)) continue;
      const x = this.sx(o.x);
      const y = this.sy(o.y);
      this.put("pie-ledge", x - 15, y + 6);
      if (game.gone("pie", o.id)) continue;
      this.put("pie", x - 12, y - 5);
      this.put(STEAM[Math.floor(ms / 250) % 3]!, x - 7, y - 13, 0.6);
    }
  }

  /** The goat's picture while it sits in the cart. */
  private goat(game: CartGame): string {
    const { cart } = game;
    const beat = (ms: number) => Math.floor((this.time * 1000) / ms) % 2;
    if (this.crouch > 0) return "goat-crouch";
    if (this.landed < 0.3 && this.landedHard) return "goat-land-hard";
    if (this.eatPie && this.eating < 0.7) return this.mouthful(EAT_PIE);
    if (!cart.grounded)
      return cart.vy > 2
        ? "goat-rise"
        : cart.vy < -2
          ? "goat-fall"
          : "goat-top";
    if (this.landed < 0.4 && !this.landedHard && this.cheer > 0)
      return "goat-land-smooth";
    if (!this.eatPie && this.eating < 0.5) return this.mouthful(EAT);
    return cart.vx * game.pace > 9.5 ? FAST[beat(160)]! : RIDE[beat(240)]!;
  }

  private mouthful(names: string[]): string {
    if (this.eating < 0.16) return names[0]!;
    return Math.floor(this.eating / 0.12) % 2 ? names[1]! : RIDE[0]!;
  }

  private cartAndGoat(game: CartGame): void {
    const { cart, ride } = game;
    const { ctx } = this;
    const w = this.wreck;
    if (w) {
      ctx.save();
      ctx.translate(this.sx(w.x), this.sy(w.y) - 8);
      ctx.rotate(w.age * 9);
      this.put2("cart-crash", -32, -44);
      ctx.restore();
      let pose = TUMBLE[Math.floor(w.age / 0.16) % 3]!;
      if (w.sat) pose = "goat-tumble-3";
      if (game.phase === "over") pose = LOOK[this.time % 2 < 0.16 ? 1 : 0]!;
      this.put(pose, this.sx(w.goatX) - 32, this.sy(w.goatY) - 52);
      return;
    }
    const x = this.sx(cart.x);
    const y = this.sy(cart.y);
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(-this.angle);
    ctx.scale(1 + this.squash * 0.25, 1 - this.squash * 0.3);
    this.put2("cart-back", -32, -52);
    if (this.hay < 0) this.put2(this.goat(game), -32, -52);
    this.put2("cart-front", -32, -52);
    // One step of the wheels for every two pixels of road; blurred when fast.
    const pixels = cart.vx * game.pace * TILE;
    this.blurred = pixels >= (this.blurred ? BLUR_TO : BLUR_FROM);
    const turn = this.blurred
      ? BLURRED[Math.floor(this.time / 0.05) % 2]!
      : TURNS[mod(Math.floor((cart.x * TILE) / 2), 4)]!;
    this.put2(turn, 19 - 32, 41 - 52);
    this.put2(turn, 35 - 32, 41 - 52);
    ctx.restore();
    // The hop from the cart into the hay.
    if (this.hay >= 0 && this.hay < 0.45) {
      const f = this.hay / 0.45;
      const tx = this.wagonX(ride) - this.camX - 4;
      const ty = this.sy(lineY(ride.track.at(-1)!, ride.finish)) - 19;
      const gx = Math.round(x + (tx - x) * f);
      const gy = Math.round(y + (ty - y) * f - Math.sin(Math.PI * f) * 30);
      const pose = f < 0.4 ? "goat-rise" : f < 0.65 ? "goat-top" : "goat-fall";
      this.put(pose, gx - 32, gy - 52);
    }
  }

  /** A picture under a transform, so no culling by its place. */
  private put2(name: string, x: number, y: number): void {
    this.draw(this.pics.get(name)!, x, y);
  }

  /** The wheel behind the track: spokes, rim, buckets, arm, hub, the big bucket's back. */
  private wheel(game: CartGame, w: Wheel): void {
    if (!this.seen(w.x0, w.x1, 6)) return;
    const look = this.wheels.get(w)!;
    const at = game.cart.x;
    const f = clamp((at - w.x0) / (w.x1 - w.x0), 0, 1);
    const angle = f * (w.over ? 2 : 1) * Math.PI;
    const hx = this.sx((w.x0 + w.x1) / 2);
    const hy = this.sy(w.y0 + w.rise / 2);
    const r = look.r;
    const ex = (k: number) =>
      hx + Math.round(Math.cos(angle + (k * Math.PI) / 4) * r);
    const ey = (k: number) =>
      hy + Math.round(Math.sin(angle + (k * Math.PI) / 4) * r);
    for (let k = 0; k < 8; k++)
      this.spoke("wheel-spoke", hx, hy, ex(k), ey(k), 1);
    this.put(look.rim, hx - r - 4, hy - r - 4);
    for (let k = 0; k < 8; k++) {
      this.put("bucket-small", ex(k) - 7, ey(k) + 2);
      this.put("wheel-clasp", ex(k) - 3, ey(k) - 3);
    }
    const bx = this.bucketX(game, w);
    const by = this.sy(wheelHeight(w, at));
    this.spoke("wheel-arm", hx, hy, bx, by - 55, 2);
    this.put("wheel-hub", hx - 9, hy - 9);
    this.put("bucket-big-back", bx - 26, by - 62);

    // The fixed landings, where the cart gets on and off.
    if (look.stage > 0)
      for (let end = 0; end < 2; end++) {
        const y = this.sy(end && !w.over ? w.y0 + w.rise : w.y0);
        const x0 = end ? this.sx(w.x1) - look.stage : this.sx(w.x0);
        const x1 = x0 + look.stage;
        this.trestle(end ? x0 + 3 : x1 - 3, y);
        this.sleepers(PLANKS, 0, x0, y, x1, y);
        this.lay("rail", x0, y, x1, y);
        if (end) this.put("track-end-left", x0 - 1, y - 4);
        else this.put("track-end-right", x1 - 5, y - 4);
      }

    // Each bucket that meets the water at the bottom makes a splash.
    const step = Math.floor((angle - Math.PI / 2) / (Math.PI / 4));
    const before = look.step;
    look.step = step;
    if (step !== before && !Number.isNaN(before))
      this.spawn(
        "splash",
        (w.x0 + w.x1) / 2,
        w.y0 + w.rise / 2 - (r - 2) / TILE,
      );
  }

  /** The big bucket goes with the cart, but never past the rim. */
  private bucketX(game: CartGame, w: Wheel): number {
    const hx = this.sx((w.x0 + w.x1) / 2);
    const { travel } = this.wheels.get(w)!;
    return clamp(this.sx(game.cart.x), hx - travel, hx + travel);
  }

  /** What is in front of the cart: the big bucket's tub and the water. */
  private wheelFront(game: CartGame, w: Wheel): void {
    if (!this.seen(w.x0, w.x1, 6)) return;
    const { r, trough } = this.wheels.get(w)!;
    const y = this.sy(wheelHeight(w, game.cart.x));
    this.put("bucket-big-front", this.bucketX(game, w) - 26, y);
    const water = this.sy(w.y0 + w.rise / 2) + r - 2;
    const name = WATER[Math.floor(this.time / 0.16) % 3]!;
    const hx = this.sx((w.x0 + w.x1) / 2);
    this.along(name, hx, r, water - 2);
    this.trough(trough, hx, r, water);
  }

  /** Repeats a picture under the water's length, the last one moved back to fit. */
  private along(name: string, hx: number, r: number, y: number): void {
    // The last one is cut off, not moved back: its waves and nails stay in step.
    const { ctx } = this;
    ctx.save();
    ctx.beginPath();
    ctx.rect(hx - r - 10, 0, 2 * r + 20, H);
    ctx.clip();
    for (let x = hx - r - 10; x < hx + r + 10; x += TROUGH_WIDE)
      this.put(name, x, y);
    ctx.restore();
  }

  /** The mill trough that holds the water up, on its legs. */
  private trough(t: Trough, hx: number, r: number, w: number): void {
    if (t.brace) this.put("trestle-brace", hx - 23, w + 24);
    for (const at of t.legs)
      for (let y = w + 23; y < H; y += 16)
        this.put("trough-leg", hx + at - 3, y);
    this.along("trough-mid", hx, r, w + 4);
    for (const at of t.legs) this.put("trough-leg-top", hx + at - 5, w + 3);
    if (t.left) this.put("trough-left", hx - r - 15, w - 5);
    if (t.right) this.put("trough-right", hx + r + 6, w - 5);
  }

  private effects(): void {
    for (const f of this.fx) {
      if (!f.live) continue;
      const { names, ms, ax, ay } = FX[f.kind];
      let t = f.age * 1000;
      let i = 0;
      while (i < ms.length && t >= ms[i]!) t -= ms[i++]!;
      // Sparks fly on, flickering, until they are spent.
      if (f.kind === "spark" && f.age < 0.35)
        i = Math.floor(f.age / 0.06) % names.length;
      else if (i >= ms.length) {
        f.live = false;
        continue;
      }
      const up = f.kind === "dust" ? 1 : 0;
      const alpha = f.kind === "dust" ? DUST_ALPHA[i]! : 1;
      this.put(names[i]!, this.sx(f.x) - ax, this.sy(f.y) - up - ay, alpha);
    }
  }

  private wind(speed: number): void {
    this.ctx.globalAlpha = Math.min(0.6, (speed - 9.5) / 3);
    this.ctx.fillStyle = "#dfe8ff";
    for (let i = 0; i < 9; i++) {
      const n = (i * 0.618) % 1;
      const x = W - ((this.time * (340 + i * 23) + n * 900) % (W + 90));
      this.ctx.fillRect(
        Math.round(x),
        20 + Math.round(((i * 0.381 + 0.2) % 1) * (H - 40)),
        26,
        1,
      );
    }
    this.ctx.globalAlpha = 1;
  }

  // ---- the top bar and the lines on the picture

  private say(
    text: string,
    x: number,
    y: number,
    size = 14,
    colour = "#ffffff",
    align: Word["align"] = "left",
  ): void {
    const word = (this.pool[this.words.length] ??= {
      text,
      x,
      y,
      size,
      colour,
      align,
    });
    word.text = text;
    word.x = x;
    word.y = y;
    word.size = size;
    word.colour = colour;
    word.align = align;
    this.words.push(word);
  }

  /** The bar along the top, and the lines over the picture. */
  private topBar(game: CartGame, card: boolean): void {
    const { lifeChange } = game;
    const { ctx } = this;
    ctx.fillStyle = "rgba(11,15,31,0.72)";
    ctx.fillRect(0, 0, W, 18);
    if (game.isEndless) this.lineBar(game);
    else this.rideBar(game);
    const { delta, age } = lifeChange;
    // Below the ride's line, so neither hides the other.
    // Not over the card that ends a run, which would cut it in half.
    if (age < 1.5 && delta && game.phase !== "over" && !game.isEndless)
      this.say(
        `${delta > 0 ? "+" : ""}${delta} ${Math.abs(delta) === 1 ? "life" : "lives"}`,
        W / 2,
        76 - age * 10,
        24,
        delta > 0 ? "#7dff9a" : "#ff9b8b",
        "center",
      );
    if (game.phase === "ride" || game.phase === "crash")
      if (game.message && !card)
        this.say(game.message, W / 2, 34, 14, "#ffe9a8", "center");
  }

  /** The rides: lives, carrots, the two pies, and how far along the ride is. */
  private rideBar(game: CartGame): void {
    const { ride, cart } = game;
    const { ctx } = this;
    this.put("icon-life", 4, 2);
    this.say(String(game.lives), 21, 13, 14, "#ffb0a0");
    this.put("icon-carrot", 46, 2);
    this.say(`${game.run.carrots}/${content.rules.carrotsForLife}`, 58, 13);
    for (let i = 0; i < ride.pies.length; i++) {
      const got = game.gone("pie", ride.pies[i]!.id);
      this.put(got ? "icon-pie" : "icon-pie-empty", 112 + i * 18, 5);
    }
    const x0 = 220;
    const len = 152;
    const at = (x: number) =>
      x0 + Math.round(len * clamp(x / ride.finish, 0, 1));
    ctx.fillStyle = "#53787a";
    ctx.fillRect(x0, 14, len, 2);
    ctx.fillStyle = "#f6e3ae";
    ctx.fillRect(x0, 14, at(cart.x) - x0, 2);
    // The marks stand on the line, their anchors at row 14.
    for (let i = 0; i < ride.posts.length; i++) {
      // By the cart's own post, as the signals in the picture: the kept one is reset at the finish.
      const lit = cart.post >= i;
      const x = at(ride.posts[i]!.x) - (lit ? 4 : 3);
      this.put(lit ? "mark-post-lit" : "mark-post", x, 2);
    }
    this.put("mark-finish", x0 + len - 1, 2);
    this.put("mark-cart", at(cart.x) - 5, 2);
  }

  /** The endless line: score, distance, carrots, pies and the best score. */
  private lineBar(game: CartGame): void {
    this.say(`Score ${game.score}`, 5, 13, 14, "#ffe9a8");
    this.say(`Distance ${game.distance}`, 88, 13);
    this.put("icon-carrot", 188, 2);
    this.say(String(game.carrotsCaught), 200, 13);
    this.put("icon-pie", 230, 5);
    this.say(String(game.piesCaught), 249, 13);
    this.say(`Best ${Math.max(this.best, game.score)}`, 300, 13);
  }
}
