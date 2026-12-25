// The window sized view (note 64, ADR 0009): zoom and UI size settings, and the
// sums that turn a window size into camera zooms. No Phaser here, so the maths
// is unit tested.

/** World zoom, in percent of the default (as Stardew, SC-42). */
export const ZOOM_MIN = 75;
export const ZOOM_MAX = 200;
/** UI size, in percent (as Stardew, SC-46). */
export const UI_MIN = 75;
export const UI_MAX = 150;
export const PERCENT_STEP = 5;
export const DEFAULT_PERCENT = 100;

/** The least default zoom kept to a whole number (note 125, answer 2). */
export const DEFAULT_ZOOM = 2;
/** The most the default zoom grows to on a big window (note 125: key frame 1 is at 3x). */
export const MAX_DEFAULT_ZOOM = 3;
/** A fit this close under a whole number still takes it (960 by 540 fits 1.985). */
export const ZOOM_SNAP = 0.02;
/** The least a window shows at default zoom, in tiles (ADR 0009). */
export const MIN_TILES_W = 30;
export const MIN_TILES_H = 17;
export const TILE_PX = 16;
/** Menus and full screens are drawn in this box, centred in the window. */
export const MENU_W = 960;
export const MENU_H = 540;
/** On a touch device the HUD never drops below this scale (note 27 targets). */
export const TOUCH_UI_FLOOR = 100;

/** Round to a step and keep inside the range. Bad input gives the default. */
export function clampPercent(v: unknown, min: number, max: number): number {
  if (typeof v !== "number" || !Number.isFinite(v)) return DEFAULT_PERCENT;
  const stepped = Math.round(v / PERCENT_STEP) * PERCENT_STEP;
  return Math.min(max, Math.max(min, stepped));
}

/** One step up (1) or down (-1), kept inside the range. */
export function stepPercent(
  v: number,
  dir: 1 | -1,
  min: number,
  max: number,
): number {
  return clampPercent(v + dir * PERCENT_STEP, min, max);
}

/**
 * The zoom percent for a pinch: the percent when the fingers went down, scaled
 * by how far they have moved apart, rounded to a step and kept in range. A zero
 * start distance changes nothing.
 */
export function pinchPercent(
  startPercent: number,
  startDist: number,
  dist: number,
): number {
  if (!(startDist > 0) || !Number.isFinite(dist)) {
    return clampPercent(startPercent, ZOOM_MIN, ZOOM_MAX);
  }
  return clampPercent((startPercent * dist) / startDist, ZOOM_MIN, ZOOM_MAX);
}

/**
 * The zoom at 100 percent for a window of this size in CSS pixels: the biggest
 * whole number from 2 to 3 that still shows about 30 by 17 tiles, so world pixels
 * come out even (note 125, rule S3). A fit within 2 percent under a whole number
 * takes it (a row or so short). A window too small for 2 keeps its fit as before;
 * one bigger than 3 needs keeps 3 and so shows more world.
 */
export function baseZoom(w: number, h: number): number {
  const fit = Math.min(
    w / (MIN_TILES_W * TILE_PX),
    h / (MIN_TILES_H * TILE_PX),
  );
  const whole = Math.min(MAX_DEFAULT_ZOOM, Math.floor(fit * (1 + ZOOM_SNAP)));
  if (whole >= DEFAULT_ZOOM) return whole;
  return Math.max(0.25, Math.min(DEFAULT_ZOOM, fit));
}

/** The world camera zoom for the player's zoom percent. */
export function worldZoom(percent: number, w: number, h: number): number {
  return (baseZoom(w, h) * clampPercent(percent, ZOOM_MIN, ZOOM_MAX)) / 100;
}

/**
 * The HUD scale: the UI size, lifted to the touch floor on a touch device, and
 * then cut down if the HUD's widest row (`contentW` units) would not fit the
 * window. Fitting wins over the floor, since a clipped toolbar cannot be used.
 */
export function hudScale(
  percent: number,
  touch: boolean,
  windowW = Infinity,
  contentW = 0,
): number {
  const p = clampPercent(percent, UI_MIN, UI_MAX);
  const scale = (touch ? Math.max(p, TOUCH_UI_FLOOR) : p) / 100;
  return contentW > 0 ? Math.min(scale, windowW / contentW) : scale;
}

/** Toolbar slot sizes in HUD units (note 102): big on a wide desktop window. */
export const SLOT_SMALL = 48;
export const SLOT_BIG = 64;
const BAR_SLOTS = 12;
const BAR_GAP = 4;
const BAR_MARGINS = 16;
/** HUD units between the desktop toolbar's slots and the window's bottom edge. */
export const BAR_MARGIN = 8;

/** HUD units the desktop toolbar covers at the bottom of the window, for a slot size. */
export function barInsetH(slot: number): number {
  return slot + BAR_MARGIN;
}

/** The toolbar's width in HUD units for a slot size. */
export function barWidth(slot: number): number {
  return BAR_SLOTS * (slot + BAR_GAP) - BAR_GAP;
}

/** The widest HUD row for a slot size, with a margin: it must fit the window. */
export function hudContentW(slot: number): number {
  return barWidth(slot) + BAR_MARGINS;
}

/**
 * Desktop HUD units beside the bar on the top row: 300 kept for the clock panel (228 wide since
 * note 146 G8; the room is unchanged so the toolbar keeps its size and place), its margin from
 * the window's right edge (16), and a 12 unit gap each side of the bar (note 102).
 */
export const TOP_ROW_EXTRA = 300 + 16 + 2 * 12;

/** Desktop: the top row's width for a slot size, the bar left of the clock panel. It must fit the window. */
export function topRowW(slot: number): number {
  return barWidth(slot) + TOP_ROW_EXTRA;
}

/** Touch column: padding beside the slots and above the first (HUD units). */
export const COL_PAD = 8;

/** Fewest big slots the touch column must show to be worth using. */
const MIN_BIG_COLUMN = 6;

/**
 * The base slot size. Desktop: 64 on a window wide enough for the whole top row (the
 * bar left of the clock panel, `topRowW`) at the UI size set, otherwise 48 (note 102,
 * 2026-12-14). Touch: 64 (settled 2026-11-20,
 * the 44 slots were too small on tablets), unless the window is so short that
 * fewer than six big slots fit in the column, then 48.
 */
export function hudSlot(
  percent: number,
  touch: boolean,
  windowW: number,
  windowH = Infinity,
): number {
  if (touch) {
    const uh = windowH / hudScale(percent, true);
    const need = 2 * COL_PAD + MIN_BIG_COLUMN * (SLOT_BIG + BAR_GAP) - BAR_GAP;
    return uh >= need ? SLOT_BIG : SLOT_SMALL;
  }
  const scale = hudScale(percent, false);
  return windowW >= topRowW(SLOT_BIG) * scale ? SLOT_BIG : SLOT_SMALL;
}

/**
 * The zoom for a menu's 960 by 540 box: the UI size, but never so big that the
 * box leaves the window.
 */
export function menuZoom(percent: number, w: number, h: number): number {
  const fit = Math.min(w / MENU_W, h / MENU_H);
  return Math.min(clampPercent(percent, UI_MIN, UI_MAX) / 100, fit);
}

export interface Rect {
  x: number;
  y: number;
  w: number;
  h: number;
}

/**
 * Camera bounds in world pixels, for the built part of a map (`built`, which
 * starts at the map's corner unless a growing map has void around it). A built
 * part bigger than the view scrolls inside itself. One smaller than the view is
 * centred, and the rest is black, including any void next to it.
 */
export function cameraBounds(
  builtW: number,
  builtH: number,
  viewW: number,
  viewH: number,
  builtX = 0,
  builtY = 0,
): Rect {
  return {
    x: builtX + Math.min(0, (builtW - viewW) / 2),
    y: builtY + Math.min(0, (builtH - viewH) / 2),
    w: Math.max(builtW, viewW),
    h: Math.max(builtH, viewH),
  };
}

/** Room past each edge of a rect, in the rect's units. */
export interface Pad {
  left: number;
  right: number;
  top: number;
  bottom: number;
}

/**
 * A rect grown by a pad on each side (note 119 step 11.8b): the farm's built part plus
 * the drawn woods past its edge and room under the toolbar, so `cameraBounds` lets the
 * camera show the margin and lift the south row clear of the bar.
 */
export function padRect(r: Rect, pad: Pad): Rect {
  return {
    x: r.x - pad.left,
    y: r.y - pad.top,
    w: r.w + pad.left + pad.right,
    h: r.h + pad.top + pad.bottom,
  };
}

/**
 * How far the camera may go past the map (note 119 step 11.8b), in world pixels, for
 * woods drawn `drawn` cells deep past each edge (tile size `ts`): all of the drawn sides
 * and top, and at the bottom `southRows` rows of woods plus `bar` pixels for the toolbar
 * over the window's foot, so the south row can scroll clear of it. Never past the drawn
 * woods, so no black shows under a tall toolbar at a low zoom.
 */
export function marginPad(
  drawn: Pad,
  ts: number,
  bar: number,
  southRows: number,
): Pad {
  return {
    left: drawn.left * ts,
    right: drawn.right * ts,
    top: drawn.top * ts,
    bottom: Math.min(drawn.bottom * ts, southRows * ts + Math.max(0, bar)),
  };
}

/**
 * Room for the desktop toolbar under an outdoor map with no woods drawn past its edge
 * (note 119 step 12.22): `bar` world pixels at the bottom, so the last row scrolls clear
 * of it. None on touch, where the bar is a column beside the map (`bar` 0).
 */
export function barRoom(bar: number): Pad {
  return { left: 0, right: 0, top: 0, bottom: Math.max(0, bar) };
}

/**
 * The scroll that puts a zoomed camera's top left corner at world (0, 0), so a
 * HUD can lay out in a window of (w / zoom) by (h / zoom) units from the edges.
 */
export function cornerScroll(
  w: number,
  h: number,
  zoom: number,
): { x: number; y: number } {
  return { x: w / (2 * zoom) - w / 2, y: h / (2 * zoom) - h / 2 };
}
