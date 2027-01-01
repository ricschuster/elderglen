// The picture of the prototype: plain shapes in full colour, and the camera.
import {
  cartAngle,
  heightAt,
  lineY,
  present,
  sinkOf,
  slopeOf,
  wheelAt,
  type Cart,
  type Piece,
  type Ride,
  type Tuning,
  type Wheel,
} from "../../../src/core/runawaycart";

export const W = 384;
export const H = 216;
export const TILE = 18;
const VIEW_H = H / TILE;

export interface Bit {
  x: number;
  y: number;
  vx: number;
  vy: number;
  age: number;
  life: number;
  colour: string;
  size: number;
}

/** What moves only in the picture. */
export interface Show {
  time: number;
  /** World position of the left and bottom edge of the view. */
  left: number;
  bottom: number;
  /** Where the cart sits, as a share of the width. */
  at: number;
  angle: number;
  wheel: number;
  squash: number;
  shake: number;
  cheer: number;
  rung: Map<number, number>;
  flipped: Map<number, number>;
  bits: Bit[];
  wreck: null | {
    age: number;
    x: number;
    y: number;
    vx: number;
    vy: number;
    goatX: number;
    goatY: number;
    goatVx: number;
    goatVy: number;
  };
}

export function newShow(cart: Cart): Show {
  return {
    time: 0,
    left: cart.x - (W * 0.3) / TILE,
    bottom: cart.y - 4.2,
    at: 0.3,
    angle: 0,
    wheel: 0,
    squash: 0,
    shake: 0,
    cheer: 0,
    rung: new Map(),
    flipped: new Map(),
    bits: [],
    wreck: null,
  };
}

/**
 * Looks ahead: the cart sits about a third in, further back when fast, and the
 * height follows so that the road ahead and where it drops to stay in view.
 */
export function follow(
  show: Show,
  ride: Ride,
  cart: Cart,
  t: Tuning,
  dt: number,
): void {
  if (show.wreck) return;
  const ease = (rate: number) => 1 - Math.exp(-dt * rate);
  const fast = Math.max(0, (cart.vx - t.cruise) / (t.maxSpeed - t.cruise));
  show.at += (0.3 - 0.07 * Math.min(1, fast) - show.at) * ease(2);
  show.left = cart.x - (W * show.at) / TILE;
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
  if (high > -Infinity) want = Math.max(want, high + 2.5 - VIEW_H);
  // What lies below counts for more than what lies above.
  if (low < Infinity) want = Math.min(want, low - 1.8);
  want = Math.min(cart.y - 1.5, Math.max(cart.y + 3.6 - VIEW_H, want));
  show.bottom += (want - show.bottom) * ease(3.5);
  // The cart itself never leaves the picture.
  show.bottom = Math.min(
    cart.y - 0.8,
    Math.max(cart.y + 2.4 - VIEW_H, show.bottom),
  );
}

type Ctx = CanvasRenderingContext2D;

const poly = (c: Ctx, colour: string, points: number[]) => {
  c.fillStyle = colour;
  c.beginPath();
  c.moveTo(points[0]!, points[1]!);
  for (let i = 2; i < points.length; i += 2)
    c.lineTo(points[i]!, points[i + 1]!);
  c.closePath();
  c.fill();
};
const disc = (c: Ctx, colour: string, x: number, y: number, r: number) => {
  c.fillStyle = colour;
  c.beginPath();
  c.arc(x, y, r, 0, Math.PI * 2);
  c.fill();
};
const line = (
  c: Ctx,
  colour: string,
  width: number,
  x0: number,
  y0: number,
  x1: number,
  y1: number,
) => {
  c.strokeStyle = colour;
  c.lineWidth = width;
  c.beginPath();
  c.moveTo(x0, y0);
  c.lineTo(x1, y1);
  c.stroke();
};
const box = (
  c: Ctx,
  colour: string,
  x: number,
  y: number,
  w: number,
  h: number,
) => {
  c.fillStyle = colour;
  c.fillRect(Math.round(x), Math.round(y), w, h);
};

const noise = (n: number) => {
  const v = Math.sin(n * 91.7) * 43758.5;
  return v - Math.floor(v);
};

/** Between two "#rrggbb" colours. */
const blend = (a: string, b: string, f: number) =>
  `#${[1, 3, 5]
    .map((i) => {
      const from = parseInt(a.slice(i, i + 2), 16);
      const to = parseInt(b.slice(i, i + 2), 16);
      return Math.round(from + (to - from) * f)
        .toString(16)
        .padStart(2, "0");
    })
    .join("")}`;

/** Deep blue mountain in three slow layers, or the evening outside it. */
function background(c: Ctx, show: Show, sunset?: number): void {
  // Out of the mountain: blue gives way to evening, and the sun goes down.
  const dusk = sunset === undefined ? 0 : Math.min(1, sunset * 1.6);
  const late = sunset === undefined ? 0 : Math.max(0, sunset * 2 - 1);
  const sky = c.createLinearGradient(0, 0, 0, H);
  sky.addColorStop(
    0,
    blend(blend("#101845", "#5a4a9a", dusk), "#2c2466", late),
  );
  sky.addColorStop(
    1,
    blend(blend("#2a4484", "#ffb35a", dusk), "#e0604f", late),
  );
  c.fillStyle = sky;
  c.fillRect(0, 0, W, H);
  if (sunset === undefined)
    for (let i = 0; i < 40; i++)
      box(c, "#9fb4ff", noise(i) * W, noise(i + 50) * 90, 1, 1);
  else disc(c, "#ffe08a", W * 0.72, 55 + sunset * 95, 22);
  const layers: [string, number, number, number, number][] = [
    ["#25346f", 0.08, 90, 70, 60],
    ["#1d2a5c", 0.2, 140, 100, 45],
    ["#172248", 0.4, 178, 64, 34],
  ];
  for (const [colour, depth, base, step, height] of layers) {
    const tint = blend(colour, "#a8506a", dusk * (1 - depth * 1.6));
    const shift = show.left * TILE * depth;
    const rise = Math.max(-40, Math.min(40, show.bottom * depth * 5));
    const first = Math.floor(shift / step) - 1;
    for (let i = first; i < first + W / step + 3; i++) {
      const x = i * step - shift;
      const y = base + rise - height * (0.5 + noise(i * depth + depth));
      poly(c, tint, [
        x - step,
        H,
        x - step,
        base + rise + 20,
        x,
        y,
        x + step,
        base + rise + 20,
        x + step,
        H,
      ]);
    }
  }
}

export interface Scene {
  ride: Ride;
  cart: Cart;
  /** Items already counted are gone. */
  gone: (kind: "carrot" | "pie", id: number) => boolean;
  last: boolean;
  /** On the ride at sunset, how far along it is, from 0 to 1. */
  sunset?: number;
}

/** Whether the road goes on from an end of a piece. */
const joined = (ride: Ride, cart: Cart, p: Piece, x: number, y: number) =>
  ride.track.some(
    (q) =>
      q !== p &&
      present(q, cart) &&
      q.x0 <= x + 0.05 &&
      q.x1 >= x - 0.05 &&
      Math.abs(heightAt(q, x, cart) - y) < 0.4,
  );

export function draw(c: Ctx, show: Show, scene: Scene): void {
  const { ride, cart } = scene;
  const sx = (x: number) => (x - show.left) * TILE;
  const sy = (y: number) => H - (y - show.bottom) * TILE;
  const seen = (x: number, room = 3) =>
    x > show.left - room && x < show.left + W / TILE + room;
  c.save();
  background(c, show, scene.sunset);
  if (show.shake > 0)
    c.translate(
      Math.round(Math.sin(show.time * 90) * 4 * show.shake),
      Math.round(Math.cos(show.time * 70) * 3 * show.shake),
    );

  // Trestles first, faint, so heights can be read.
  for (const p of ride.track) {
    if (p.bell !== undefined || p.wheel !== undefined) continue;
    if (p.chain !== undefined) continue;
    for (let x = Math.ceil(p.x0 / 3) * 3; x < p.x1; x += 3)
      if (seen(x)) box(c, "#2f3562", sx(x) - 1, sy(lineY(p, x)) + 5, 3, H);
  }

  // Finish: a marker, and on the last ride the hay wagon.
  if (seen(ride.finish, 8)) {
    const p = ride.track.at(-1)!;
    const x = sx(ride.finish);
    const y = sy(lineY(p, ride.finish));
    if (scene.last) {
      disc(c, "#e8c24a", x + 58, y - 14, 16);
      disc(c, "#f4d668", x + 40, y - 12, 13);
      box(c, "#8a5a2c", x + 16, y - 8, 64, 8);
      disc(c, "#20222e", x + 70, y, 5);
    } else {
      box(c, "#d9def5", x, y - 60, 3, 60);
      for (let i = 0; i < 12; i++)
        box(
          c,
          (i + (i >> 2)) % 2 ? "#1d2340" : "#fff",
          x + 3 + (i % 4) * 5,
          y - 60 + (i >> 2) * 5,
          5,
          5,
        );
    }
  }

  // Signal posts: red and down before, green and up once passed.
  ride.posts.forEach((post, i) => {
    if (!seen(post.x)) return;
    const p = ride.track.find(
      (q) => q.bell === undefined && post.x >= q.x0 && post.x < q.x1,
    );
    if (!p) return;
    const x = sx(post.x);
    const y = sy(lineY(p, post.x));
    box(c, "#c9cfe8", x - 1, y - 34, 3, 34);
    const passed = cart.post >= i;
    const age = show.flipped.get(i);
    const turn = passed ? Math.min(1, age === undefined ? 1 : age * 4) : 0;
    const a = 0.5 - turn * 1.4;
    const colour = passed ? "#5be37a" : "#ff5b5b";
    line(
      c,
      colour,
      5,
      x,
      y - 32,
      x + Math.cos(a) * 16,
      y - 32 + Math.sin(a) * 16,
    );
    disc(c, colour, x, y - 36, 3);
  });

  for (const w of ride.wheels)
    if (w.x1 > show.left - 6 && w.x0 < show.left + W / TILE + 6)
      drawWheel(c, w, cart.x, sx, sy);

  // Track, with bell track over the road it replaces.
  for (const p of [...ride.track].sort(
    (a, b) => Number(a.bell !== undefined) - Number(b.bell !== undefined),
  )) {
    if (!seen(p.x0, 40) || !seen(p.x1, 40)) {
      if (p.x1 < show.left || p.x0 > show.left + W / TILE) continue;
    }
    if (p.wheel !== undefined) continue;
    const there = present(p, cart);
    const sink = sinkOf(p, cart);
    const hung = p.chain !== undefined;
    c.save();
    if (hung) {
      // A chain at each end of the whole piece, then the piece where it is now.
      for (const [x, y, dx] of [
        [p.x0, p.y0, -0.01],
        [p.x1, p.y1, 0.01],
      ] as const) {
        const more = ride.track.some(
          (q) => q.chain === p.chain && q.x0 <= x + dx && q.x1 >= x + dx,
        );
        if (more || !there) continue;
        c.setLineDash([3, 2]);
        line(c, "#8d93b5", 2, sx(x), 0, sx(x), sy(y - sink));
        c.setLineDash([]);
      }
      if (!there) c.globalAlpha = Math.max(0, 0.7 - (sink - p.snap!) * 0.12);
      c.translate(0, sink * TILE);
    }
    if (p.bell !== undefined) {
      const age = show.rung.get(p.bell);
      if (!there) c.globalAlpha = 0.4;
      else if (age !== undefined && age < 0.8) {
        // Swings down from its near end into place.
        const a = -0.45 * Math.cos(age * 14) * (1 - age / 0.8);
        c.translate(sx(p.x0), sy(p.y0));
        c.rotate(a);
        c.translate(-sx(p.x0), -sy(p.y0));
      }
    }
    const s = slopeOf(p);
    for (let x = p.x0 + 0.2; x < p.x1 - 0.1; x += 0.6) {
      if (!seen(x)) continue;
      line(
        c,
        hung ? (sink > 1 ? "#d2452f" : "#b9793a") : "#4b2f22",
        5,
        sx(x),
        sy(lineY(p, x)) + 3,
        sx(x + 0.25),
        sy(lineY(p, x + 0.25)) + 3,
      );
    }
    if (!there && !hung) c.setLineDash([5, 4]);
    line(
      c,
      "#e9eeff",
      2,
      sx(p.x0),
      sy(p.y0),
      sx(p.x1),
      sy(p.y0 + s * (p.x1 - p.x0)),
    );
    c.setLineDash([]);
    if (p.bell !== undefined && there)
      line(c, "#ffd25a", 1, sx(p.x0), sy(p.y0) + 6, sx(p.x1), sy(p.y1) + 6);
    // Ends that break off show clearly.
    for (const [x, y, side] of [
      [p.x0, p.y0, 1],
      [p.x1, p.y1, -1],
    ] as const) {
      if (!there && hung) continue;
      if (joined(ride, cart, p, x, y - sink) || !seen(x)) continue;
      box(c, "#ffb02e", sx(x) + (side > 0 ? 0 : -4), sy(y) - 3, 4, 10);
    }
    c.restore();
  }

  // Bells.
  for (const b of ride.bells) {
    if (!seen(b.x)) continue;
    const age = show.rung.get(b.id);
    const a = age === undefined ? 0 : Math.sin(age * 11) * 0.8 * Math.exp(-age);
    const x = sx(b.x);
    const y = sy(b.y);
    box(c, "#6b4a32", x - 12, y - 22, 24, 3);
    c.save();
    c.translate(x, y - 19);
    c.rotate(a);
    line(c, "#c9cfe8", 1, 0, 0, 0, 7);
    poly(
      c,
      "#ffd23c",
      [-9, 21, -6, 18, -5, 10, -2, 7, 2, 7, 5, 10, 6, 18, 9, 21],
    );
    disc(c, "#a8741a", 0, 23, 2);
    c.restore();
  }

  // Carrots and pies.
  for (const o of ride.carrots) {
    if (!seen(o.x) || scene.gone("carrot", o.id)) continue;
    const x = sx(o.x);
    const y = sy(o.y) + Math.sin(show.time * 4 + o.x) * 1.5;
    poly(c, "#ff8a1f", [x - 4, y - 4, x + 4, y - 4, x - 1, y + 7]);
    poly(c, "#57d05a", [
      x - 4,
      y - 8,
      x,
      y - 4,
      x + 4,
      y - 9,
      x + 1,
      y - 3,
      x - 1,
      y - 3,
    ]);
  }
  for (const o of ride.pies) {
    if (!seen(o.x) || scene.gone("pie", o.id)) continue;
    const x = sx(o.x);
    const y = sy(o.y);
    box(c, "#8a6a4a", x - 13, y + 6, 26, 3);
    poly(c, "#b8763a", [x - 10, y, x + 10, y, x + 7, y + 6, x - 7, y + 6]);
    c.fillStyle = "#f2b95c";
    c.beginPath();
    c.ellipse(x, y, 10, 5, 0, Math.PI, 0);
    c.fill();
    box(c, "#c0392b", x - 3, y - 3, 2, 2);
    box(c, "#c0392b", x + 2, y - 3, 2, 2);
    for (let i = -1; i <= 1; i += 2) {
      const drift = (show.time * 0.8 + i * 0.25 + 1) % 1;
      c.globalAlpha = 1 - drift;
      line(
        c,
        "#fff",
        1,
        x + i * 3,
        y - 7 - drift * 9,
        x + i * 3 + 2,
        y - 11 - drift * 9,
      );
      c.globalAlpha = 1;
    }
  }

  // The cart and the goat.
  const wreck = show.wreck;
  if (wreck) {
    c.save();
    c.translate(sx(wreck.x), sy(wreck.y) - 8);
    c.rotate(wreck.age * 9);
    drawCart(c, show, 8);
    c.restore();
    c.save();
    c.translate(sx(wreck.goatX), sy(wreck.goatY));
    drawGoat(c, 1, true);
    c.restore();
  } else {
    c.save();
    c.translate(sx(cart.x), sy(cart.y));
    c.rotate(-show.angle);
    c.scale(1 + show.squash * 0.25, 1 - show.squash * 0.3);
    c.save();
    c.translate(0, -8);
    drawGoat(c, show.cheer, !cart.grounded);
    c.restore();
    drawCart(c, show, 0);
    c.restore();
  }

  for (const b of show.bits) box(c, b.colour, sx(b.x), sy(b.y), b.size, b.size);

  // Wind at high speed.
  if (!wreck && cart.vx > 9.5) {
    c.globalAlpha = Math.min(0.7, (cart.vx - 9.5) / 3);
    for (let i = 0; i < 9; i++) {
      const x = W - ((show.time * (340 + i * 23) + noise(i) * 900) % (W + 90));
      box(c, "#dfe8ff", x, 20 + noise(i + 7) * (H - 40), 26, 1);
    }
    c.globalAlpha = 1;
  }
  c.restore();
}

/** A big wheel turning behind, and the level bucket the cart rolls on. */
function drawWheel(
  c: Ctx,
  w: Wheel,
  at: number,
  sx: (x: number) => number,
  sy: (y: number) => number,
): void {
  const now = wheelAt(w, at);
  const x = sx(now.hubX);
  const y = sy(now.hubY);
  const r = now.radius * TILE;
  c.strokeStyle = "#7a5234";
  c.lineWidth = 5;
  c.beginPath();
  c.arc(x, y, r, 0, Math.PI * 2);
  c.stroke();
  for (let i = 0; i < 8; i++) {
    const a = now.angle + (i * Math.PI) / 4;
    const ex = x + Math.cos(a) * r;
    const ey = y + Math.sin(a) * r;
    line(c, "#5d3f2c", 3, x, y, ex, ey);
    poly(c, "#3f76a8", [
      ex - 6,
      ey,
      ex + 6,
      ey,
      ex + 4,
      ey + 8,
      ex - 4,
      ey + 8,
    ]);
  }
  disc(c, "#c9a25e", x, y, 5);
  // How far the bucket travels, marked at both ends.
  const low = Math.min(w.y0, w.y0 + w.rise);
  const high = Math.max(w.y0, w.y0 + w.rise);
  const left = sx(w.x0);
  const right = sx(w.x1);
  for (const side of [left, right]) {
    line(c, "#6f7bb5", 1, side, sy(low), side, sy(high));
    line(c, "#6f7bb5", 1, side - 4, sy(high), side + 4, sy(high));
    line(c, "#6f7bb5", 1, side - 4, sy(low), side + 4, sy(low));
  }
  const top = sy(now.y);
  box(c, "#b9793a", left, top + 1, Math.round(right - left), 5);
  for (let px = left + 6; px < right - 2; px += 11)
    box(c, "#6b3b1a", px, top + 1, 2, 5);
  line(c, "#e9eeff", 2, left, top, right, top);
}

/** Drawn about the point where the wheels meet the rail. */
function drawCart(c: Ctx, show: Show, lift: number): void {
  c.translate(0, lift);
  poly(c, "#a5632e", [-15, -17, 15, -17, 11, -6, -11, -6]);
  box(c, "#d08a47", -16, -19, 32, 3);
  box(c, "#6b3b1a", -12, -11, 24, 2);
  for (const x of [-8, 8]) {
    disc(c, "#20222e", x, -5, 5);
    disc(c, "#b9bfd6", x, -5, 2);
    const a = show.wheel;
    line(
      c,
      "#b9bfd6",
      1,
      x - Math.cos(a) * 4,
      -5 - Math.sin(a) * 4,
      x + Math.cos(a) * 4,
      -5 + Math.sin(a) * 4,
    );
    line(
      c,
      "#b9bfd6",
      1,
      x + Math.sin(a) * 4,
      -5 - Math.cos(a) * 4,
      x - Math.sin(a) * 4,
      -5 + Math.cos(a) * 4,
    );
  }
}

function drawGoat(c: Ctx, cheer: number, air: boolean): void {
  const up = cheer > 0;
  // Body and neck.
  box(c, "#f7f7fb", -9, -17, 17, 10);
  box(c, "#f7f7fb", -12, -18, 4, 5);
  box(c, "#f7f7fb", 3, -23, 7, 10);
  // Head, muzzle and beard.
  box(c, "#ffffff", 4, -28, 11, 8);
  box(c, "#f0d8d0", 13, -25, 4, 5);
  poly(c, "#d5d9e6", [10, -20, 15, -20, 13, -13]);
  // Horns and ears.
  line(c, "#c9a25e", 2, 7, -28, 3, -34);
  line(c, "#c9a25e", 2, 10, -28, 8, -35);
  if (up) line(c, "#f7f7fb", 3, 5, -26, -1, -33);
  else line(c, "#f7f7fb", 3, 5, -25, -2, air ? -29 : -22);
  box(c, "#1d2340", 10, -26, 2, 2);
}
