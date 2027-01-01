// How large the picture of a game box (The Lamplighter, The Runaway Cart) and its cards are
// drawn. No Phaser here, so the sums are unit tested. Sizes are in game pixels, which are CSS
// pixels: the canvas has the window's size and the browser enlarges it to the device's pixels.

/** A whole number of pixels to a picture pixel is taken if it keeps this much of the room. */
export const WHOLE_KEEPS = 0.9;
/** Room left round the picture, both sides together. */
const PICTURE_MARGIN = 16;
/** Room left round a card, both sides together. */
const CARD_MARGIN = 8;
/** A card's buttons are this high in menu units, and should be this high on the screen. */
const BUTTON_UNITS = 48;
const BUTTON_PX = 40;

export interface PictureScale {
  /** Game pixels to a picture pixel. */
  k: number;
  /** A fraction: the picture needs its pixel edges blended, or they come out uneven. */
  smooth: boolean;
}

export function pictureScale(
  width: number,
  height: number,
  pictureW: number,
  pictureH: number,
): PictureScale {
  const room = Math.min(
    (width - PICTURE_MARGIN) / pictureW,
    (height - PICTURE_MARGIN) / pictureH,
  );
  const whole = Math.floor(room);
  const k = whole >= 1 && whole >= room * WHOLE_KEEPS ? whole : room;
  return { k, smooth: !Number.isInteger(k) };
}

export interface BoxCard {
  /** The card's size in menu units. */
  w: number;
  h: number;
  /** The part of the picture's height it should stay within, if the screen allows. */
  share?: number;
}

/**
 * The camera zoom while a card is up. It stays within the picture while its buttons are large
 * enough there; if not, it grows over the picture and the free window round it. `base` is the
 * menu's own zoom. By mouse a smaller UI size that was asked for is kept.
 */
export function cardZoom(
  card: BoxCard,
  base: number,
  touch: boolean,
  window: { w: number; h: number },
  picture: { w: number; h: number },
): number {
  const inside = Math.min(
    base,
    (picture.w - CARD_MARGIN) / card.w,
    ((picture.h - CARD_MARGIN) * (card.share ?? 1)) / card.h,
  );
  const least = BUTTON_PX / BUTTON_UNITS;
  const floor = touch ? least : Math.min(base, least);
  if (inside >= floor) return inside;
  return Math.max(
    inside,
    Math.min(
      Math.max(base, floor),
      (window.w - CARD_MARGIN) / card.w,
      (window.h - CARD_MARGIN) / card.h,
    ),
  );
}
