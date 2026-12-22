/**
 * Portrait crop and scale maths (note 102), free of Phaser. A portrait is the
 * head and shoulders of a 16x36 villager frame scaled up by a whole number.
 */

export interface CropRect {
  x: number;
  y: number;
  w: number;
  h: number;
}

/** The 16x36 layered body frame (note 121). */
const FRAME_H = 36;

/** Head and shoulders of the tallest head: the whole width, sixteen rows from the top of the frame. */
export const PORTRAIT_CROP: CropRect = { x: 0, y: 2, w: 16, h: 16 };
/** A well too small for that at twice size (the Social list) shows the face only. */
const FACE = 12;

/**
 * The first row with a drawn pixel, from a bare body frame's RGBA bytes. The peoples stand
 * at different heights (Brimmers and children start far lower), so the crop is read from
 * the picture itself. An empty frame gives the default crop's row.
 */
export function headTop(rgba: ArrayLike<number>, width: number): number {
  for (let i = 3; i < rgba.length; i += 4)
    if ((rgba[i] ?? 0) > 0) return Math.floor((i - 3) / 4 / width);
  return PORTRAIT_CROP.y + 1;
}

/**
 * The crop for a skull whose top is on row `top`, in a well `inner` units wide: room for
 * hair above and the shoulders below, or the face alone in a small well.
 */
export function headCrop(top: number, inner: number): CropRect {
  const size = inner >= PORTRAIT_CROP.w * 2 ? PORTRAIT_CROP.w : FACE;
  const from = size === FACE ? top + 1 : top - 3;
  return {
    x: (PORTRAIT_CROP.w - size) / 2,
    y: Math.max(0, Math.min(from, FRAME_H - size)),
    w: size,
    h: size,
  };
}

/** Whole-number scale that fits the crop inside a square box (at least 1). */
export function portraitScale(boxPx: number, crop: CropRect = PORTRAIT_CROP) {
  return Math.max(1, Math.floor(boxPx / Math.max(crop.w, crop.h)));
}

/**
 * Where to put the whole sprite (top-left, scaled) so the crop is centred in
 * a box at (bx, by) of side boxPx.
 */
export function portraitOrigin(
  bx: number,
  by: number,
  boxPx: number,
  crop: CropRect = PORTRAIT_CROP,
): { x: number; y: number; scale: number } {
  const scale = portraitScale(boxPx, crop);
  const x = bx + (boxPx - crop.w * scale) / 2 - crop.x * scale;
  const y = by + (boxPx - crop.h * scale) / 2 - crop.y * scale;
  return { x, y, scale };
}
