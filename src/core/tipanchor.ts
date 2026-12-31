/** Where a world tile sits on screen, for anchoring a tooltip at it. */
export interface ScreenRect {
  x: number;
  y: number;
  w: number;
  h: number;
}

/** The screen box of a tile, from the camera's world view corner and zoom. */
export function tileScreenRect(
  tx: number,
  ty: number,
  tileSize: number,
  view: { x: number; y: number },
  zoom: number,
): ScreenRect {
  return {
    x: (tx * tileSize - view.x) * zoom,
    y: (ty * tileSize - view.y) * zoom,
    w: tileSize * zoom,
    h: tileSize * zoom,
  };
}

type Box = { x: number; y: number; w: number; h: number };

/**
 * Where a tip of size `tip` goes by the thing at `at`, inside `bounds`: above it, or under it when there is no
 * room. Under a finger (`finger`) is under the hand, so it stands a tile clear above, or else beside. `below`
 * is for a thing with others right above it that must stay in sight: under it (beside it for a finger) when
 * there is room.
 */
export function placeTip(
  at: Box,
  tip: { w: number; h: number },
  bounds: Box,
  finger = false,
  below = false,
): { x: number; y: number } {
  const clamp = (v: number, from: number, size: number, own: number) =>
    Math.round(Math.max(from + 4, Math.min(from + size - own - 4, v)));
  let x = at.x + at.w / 2 - tip.w / 2;
  let y = at.y - tip.h - (finger ? at.h : 6);
  const under = at.y + at.h + 6;
  if (below && under + tip.h <= bounds.y + bounds.h - 4) {
    if (finger) {
      const right = at.x + 2 * at.w;
      x =
        right + tip.w <= bounds.x + bounds.w - 4 ? right : at.x - at.w - tip.w;
      y = at.y;
    } else y = under;
  } else if (y < bounds.y + 4) {
    if (finger) {
      const right = at.x + 2 * at.w;
      x =
        right + tip.w <= bounds.x + bounds.w - 4 ? right : at.x - at.w - tip.w;
      y = at.y;
    } else y = at.y + at.h + 6;
  }
  return {
    x: clamp(x, bounds.x, bounds.w, tip.w),
    y: clamp(y, bounds.y, bounds.h, tip.h),
  };
}

/** True when a touch has been held long enough to be a long press (not a tap). */
export function isLongPress(heldMs: number, limitMs = 450): boolean {
  return heldMs >= limitMs;
}
