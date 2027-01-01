import type { Facing } from "./movement";

/**
 * Where a small piece of fishing (the catch bar, the caught card) stands beside the farmer (note 168): inside the
 * view, off the farmer, and never over the float. Plain boxes in any one unit, so it is unit tested.
 */
export interface Box {
  x: number;
  y: number;
  w: number;
  h: number;
}

const GAP = 16;

function overlap(a: Box, b: Box): number {
  const w = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x);
  const h = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y);
  return w > 0 && h > 0 ? w * h : 0;
}

/**
 * The first place that is free, from the one the piece likes best: `side` stands behind the farmer's back, `over`
 * above their head. With none free, the one that hides the least of the float, then of the farmer.
 */
export function besideFarmer(
  size: { w: number; h: number },
  view: Box,
  farmer: Box,
  float: Box | undefined,
  facing: Facing,
  likes: "side" | "over",
): { x: number; y: number } {
  const { w, h } = size;
  const midX = farmer.x + (farmer.w - w) / 2;
  const midY = farmer.y + (farmer.h - h) / 2;
  const right = { x: farmer.x + farmer.w + GAP, y: midY };
  const left = { x: farmer.x - GAP - w, y: midY };
  const over = { x: midX, y: farmer.y - GAP - h };
  const under = { x: midX, y: farmer.y + farmer.h + GAP };
  const sides = facing === "right" ? [left, right] : [right, left];
  const near =
    likes === "side" ? [...sides, over, under] : [over, ...sides, under];
  // Past the float, or in a corner of the view, where the map's edge leaves no room beside the farmer.
  const far = float
    ? [
        { x: float.x + float.w + GAP, y: midY },
        { x: float.x - GAP - w, y: midY },
      ]
    : [];
  const ends = [view.x, view.x + view.w - w].flatMap((x) => [
    { x, y: view.y },
    { x, y: view.y + view.h - h },
  ]);
  let best: { x: number; y: number } | undefined;
  let least = Infinity;
  for (const at of [...near, ...far, ...ends]) {
    const box = {
      x: Math.round(Math.max(view.x, Math.min(view.x + view.w - w, at.x))),
      y: Math.round(Math.max(view.y, Math.min(view.y + view.h - h, at.y))),
      w,
      h,
    };
    const hides =
      (float ? overlap(box, float) * 1000 : 0) + overlap(box, farmer);
    if (hides >= least) continue;
    best = { x: box.x, y: box.y };
    least = hides;
    if (hides === 0) break;
  }
  return best!;
}
