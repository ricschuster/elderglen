export interface Vec {
  x: number;
  y: number;
}

export type Facing = "up" | "down" | "left" | "right";

/** The player's feet box: `hw` is half the width, `h` the height. */
export interface Body {
  hw: number;
  h: number;
}

const EPS = 0.001;

/** A unit-or-shorter direction from four held keys. */
export function keyVector(
  left: boolean,
  right: boolean,
  up: boolean,
  down: boolean,
): Vec {
  const x = Number(right) - Number(left);
  const y = Number(down) - Number(up);
  const len = Math.hypot(x, y);
  return len === 0 ? { x: 0, y: 0 } : { x: x / len, y: y / len };
}

/**
 * A direction from a touch drag: `dx`, `dy` is how far the finger moved from
 * where it first touched. Short drags do nothing, and the length of the vector
 * grows from 0 to 1 between `deadzone` and `radius`.
 */
export function stickVector(
  dx: number,
  dy: number,
  deadzone = 6,
  radius = 40,
): Vec {
  const len = Math.hypot(dx, dy);
  if (len <= deadzone) return { x: 0, y: 0 };
  const strength = Math.min(1, (len - deadzone) / (radius - deadzone));
  return { x: (dx / len) * strength, y: (dy / len) * strength };
}

/**
 * Which way the player faces: the stronger axis of the move, else unchanged.
 * A tie (an exact diagonal) turns vertically, or sideways with `tie` "side".
 */
export function facingFrom(
  move: Vec,
  current: Facing,
  tie: "vertical" | "side" = "vertical",
): Facing {
  if (move.x === 0 && move.y === 0) return current;
  const ax = Math.abs(move.x);
  const ay = Math.abs(move.y);
  if (ax > ay || (tie === "side" && ax === ay))
    return move.x > 0 ? "right" : "left";
  return move.y > 0 ? "down" : "up";
}

/** The tile step for each way the farmer faces. */
export const FACING_STEP: Record<Facing, Vec> = {
  up: { x: 0, y: -1 },
  down: { x: 0, y: 1 },
  left: { x: -1, y: 0 },
  right: { x: 1, y: 0 },
};

/** The tile the player is standing in, by the middle of the feet box. */
export function tileOf(pos: Vec, body: Body, tileSize: number): Vec {
  return {
    x: Math.floor(pos.x / tileSize),
    y: Math.floor((pos.y - body.h / 2) / tileSize),
  };
}

/** The tile in front of the player, where a tool would land. */
export function facingTile(
  pos: Vec,
  body: Body,
  facing: Facing,
  tileSize: number,
): Vec {
  const here = tileOf(pos, body, tileSize);
  return {
    x: here.x + FACING_STEP[facing].x,
    y: here.y + FACING_STEP[facing].y,
  };
}

/** True if the feet box at `pos` overlaps the tile. */
function overlaps(
  pos: Vec,
  body: Body,
  tileSize: number,
  x: number,
  y: number,
): boolean {
  return (
    x >= Math.floor((pos.x - body.hw) / tileSize) &&
    x <= Math.floor((pos.x + body.hw - EPS) / tileSize) &&
    y >= Math.floor((pos.y - body.h) / tileSize) &&
    y <= Math.floor((pos.y - EPS) / tileSize)
  );
}

/** True if the feet box at `pos` overlaps a blocked tile. */
function hits(
  pos: Vec,
  body: Body,
  tileSize: number,
  blocked: (x: number, y: number) => boolean,
): boolean {
  const x0 = Math.floor((pos.x - body.hw) / tileSize);
  const x1 = Math.floor((pos.x + body.hw - EPS) / tileSize);
  const y0 = Math.floor((pos.y - body.h) / tileSize);
  const y1 = Math.floor((pos.y - EPS) / tileSize);
  for (let y = y0; y <= y1; y++)
    for (let x = x0; x <= x1; x++) if (blocked(x, y)) return true;
  return false;
}

/**
 * Move a feet box by `delta` through a tile grid, one axis at a time so it
 * slides along walls. Long moves are split so nothing passes through a tile.
 * `pos` is the middle of the bottom edge of the box.
 */
export function move(
  pos: Vec,
  delta: Vec,
  body: Body,
  tileSize: number,
  blocked: (x: number, y: number) => boolean,
): Vec {
  const steps = Math.max(
    1,
    Math.ceil(Math.max(Math.abs(delta.x), Math.abs(delta.y)) / (tileSize / 2)),
  );
  let { x, y } = pos;
  // A tile the box already stands in does not stop it, so a farmer who finds litter or
  // anything else underfoot (an old save) can step off (note 146 G20).
  const open = (bx: number, by: number) =>
    !overlaps({ x, y }, body, tileSize, bx, by) && blocked(bx, by);
  for (let i = 0; i < steps; i++) {
    const dx = delta.x / steps;
    let nx = x + dx;
    if (hits({ x: nx, y }, body, tileSize, open)) {
      // Stop flush against the wall instead of short of it.
      const edge =
        dx > 0
          ? (Math.floor((x + body.hw) / tileSize) + 1) * tileSize -
            body.hw -
            EPS
          : Math.floor((x - body.hw) / tileSize) * tileSize + body.hw + EPS;
      nx = dx > 0 ? Math.max(x, edge) : Math.min(x, edge);
      if (hits({ x: nx, y }, body, tileSize, blocked)) nx = x;
    }
    x = nx;

    const dy = delta.y / steps;
    let ny = y + dy;
    if (hits({ x, y: ny }, body, tileSize, open)) {
      const edge =
        dy > 0
          ? (Math.floor(y / tileSize) + 1) * tileSize - EPS
          : Math.floor((y - body.h) / tileSize) * tileSize + body.h + EPS;
      ny = dy > 0 ? Math.max(y, edge) : Math.min(y, edge);
      if (hits({ x, y: ny }, body, tileSize, blocked)) ny = y;
    }
    y = ny;
  }
  return { x, y };
}

/**
 * Where a straight push into the corner of a doorway or a gap leads (note 148). The feet box is nearly as
 * wide as a tile, so somebody whose middle is already in front of the opening still catches on its side.
 * When a push along one axis got nowhere and the tile ahead of the middle is open, slide sideways into
 * line, no faster than the push. Facing something solid never slides: the player means to use it.
 */
export function roundCorner(
  from: Vec,
  to: Vec,
  delta: Vec,
  body: Body,
  tileSize: number,
  blocked: (x: number, y: number) => boolean,
): Vec {
  const alongY = delta.x === 0 && delta.y !== 0;
  if (!alongY && !(delta.y === 0 && delta.x !== 0)) return to;
  const push = alongY ? delta.y : delta.x;
  const gone = alongY ? to.y - from.y : to.x - from.x;
  if (Math.abs(gone) > Math.abs(push) / 2) return to;
  const here = tileOf(to, body, tileSize);
  const step = Math.sign(push);
  const ahead = alongY
    ? { x: here.x, y: here.y + step }
    : { x: here.x + step, y: here.y };
  if (blocked(ahead.x, ahead.y)) return to;
  // The span the middle may take so that the whole box fits the open tile's row or column.
  const lo = alongY
    ? here.x * tileSize + body.hw + EPS
    : here.y * tileSize + body.h + EPS;
  const hi = alongY
    ? (here.x + 1) * tileSize - body.hw - EPS
    : (here.y + 1) * tileSize - EPS;
  const at = alongY ? to.x : to.y;
  const want = Math.min(hi, Math.max(lo, at));
  const slide =
    Math.sign(want - at) * Math.min(Math.abs(want - at), Math.abs(push));
  if (slide === 0) return to;
  return move(
    to,
    alongY ? { x: slide, y: 0 } : { x: 0, y: slide },
    body,
    tileSize,
    blocked,
  );
}

/** How many lanes to the side the farmer looks for a way round. */
const LANES = 2;

/**
 * Which way round a small thing in the way (note 148): a stone, a post, the side wall of a bridge. The farmer pushes
 * straight at a blocked tile; -1 is the way to the left or above, 1 the one to the right or below, 0 when no lane within
 * `LANES` can be reached and is open ahead. The nearer lane wins.
 */
export function laneRound(
  pos: Vec,
  delta: Vec,
  body: Body,
  tileSize: number,
  blocked: (x: number, y: number) => boolean,
): -1 | 0 | 1 {
  const alongY = delta.x === 0 && delta.y !== 0;
  if (!alongY && !(delta.y === 0 && delta.x !== 0)) return 0;
  const step = Math.sign(alongY ? delta.y : delta.x);
  const here = tileOf(pos, body, tileSize);
  // `side` lanes over and `on` tiles ahead of the farmer.
  const shut = (side: number, on: number) =>
    alongY
      ? blocked(here.x + side, here.y + on)
      : blocked(here.x + on, here.y + side);
  if (!shut(0, step)) return 0;
  /** Lanes to the first open one on this side, or Infinity. */
  const reach = (way: -1 | 1): number => {
    for (let n = 1; n <= LANES; n++) {
      if (shut(way * n, 0)) return Infinity;
      if (!shut(way * n, step)) return n;
    }
    return Infinity;
  };
  const middle = alongY
    ? pos.x - here.x * tileSize
    : pos.y - body.h / 2 - here.y * tileSize;
  const near = middle < tileSize / 2 ? -1 : 1;
  const far = near === -1 ? 1 : -1;
  const [a, b] = [reach(near), reach(far)];
  if (a === Infinity && b === Infinity) return 0;
  return a <= b ? near : far;
}
