/**
 * Hats and clothes with a picture of their own (note 170): which picture a worn piece is drawn
 * with, where a hat's cell goes on a body, and the recolour of the one shared hat. Pure rules; the
 * canvas work is in `src/scenes/art-hats.ts` and `src/scenes/art-body.ts`.
 */
import {
  type DrawnBodyId,
  type HairTrim,
  lookTones,
  recolourPixels,
} from "./body";

/** What a figure has on, by piece id. */
export interface Worn {
  /** `true` is some hat that is not named: the hair is trimmed for the shared shape. */
  hat?: string | boolean;
  shirt?: string;
  pants?: string;
  /** A player's farmer: shirts end at the waist, a skirt is a piece. Other people keep the shared cut. */
  farmer?: boolean;
}

/** The layer name of a piece's own sheet, `people-<body>-<layer>`. */
export const pieceLayer = (id: string): string => `wear-${id}`;

/**
 * The sheets to draw the shirt and trousers from. A piece with no picture for this body keeps the
 * shared cut. The shared shirt of some bodies runs on into a skirt and their shared trousers stop
 * behind it, so on a farmer, and beside a piece with a picture, the whole `base-` cut is drawn, where there is one.
 */
export function clothLayers(
  worn: Worn,
  has: (layer: string) => boolean,
): { shirt: string; trousers: string } {
  const own = (id: string | undefined) =>
    id !== undefined && has(pieceLayer(id)) ? pieceLayer(id) : undefined;
  const shirt = own(worn.shirt);
  const trousers = own(worn.pants);
  if (!shirt && !trousers && !worn.farmer)
    return { shirt: "shirt", trousers: "trousers" };
  return {
    shirt: shirt ?? own("base-shirt") ?? "shirt",
    trousers: trousers ?? own("base-trousers") ?? "trousers",
  };
}

/** How the hat cells sit on the bodies (`art-source/people/hats/hats.json`). */
export interface HatFit {
  /** The cell's column over body column 0, and its row over the head's top row. */
  anchor: [number, number];
  /** The cell row a hat covers the hair down to, where it is not its widest row. */
  brim: Record<string, number>;
  /** The cell columns hair may show in, for a hat that wraps the head. */
  tuck: Record<string, [number, number]>;
  head_top: Record<string, number>;
}

/** Where a hat cell's top left goes in the body cell. The head is a row lower on the odd walk frames. */
export function hatPlace(
  fit: HatFit,
  body: DrawnBodyId,
  frame: number,
): { x: number; y: number } {
  return {
    x: -fit.anchor[0],
    y: (fit.head_top[body] ?? 0) + (frame % 2) - fit.anchor[1],
  };
}

/** How the hair goes under a hat, in the body cell's rows and columns. */
export function hatTrim(
  fit: HatFit,
  id: string,
  body: DrawnBodyId,
  frame: number,
): HairTrim {
  const at = hatPlace(fit, body, frame);
  const brim = fit.brim[id];
  const tuck = fit.tuck[id];
  return {
    ...(brim === undefined ? {} : { brim: at.y + brim }),
    ...(tuck ? { tuck: [tuck[0] + at.x, tuck[1] + at.x] } : {}),
  };
}

/** The six straw tones of the shared hat (`art-source/people/hat.png`) and its band, darker first. */
const STRAW = [
  "#3d140d",
  "#7a461d",
  "#99662b",
  "#b8893e",
  "#d4ad59",
  "#ebd17f",
];
export const HAT_BAND = ["#6b0f2b", "#941b2f"];

/** The shared hat in a dye: the straw takes the dye's own ramp and the band its two darker tones. */
export function dyeSharedHat(data: Uint8ClampedArray, colour: string): void {
  const t = lookTones(colour, undefined);
  recolourPixels(data, [...STRAW, ...HAT_BAND], [...t, t[1]!, t[2]!]);
}

/** The four tones a skirt sheet draws the legs in (`art/people/<body>/people-<body>-wear-*-skirt.png`). */
const LEGS = ["#170f0b", "#382922", "#5c4e40", "#80715c"].map((t) =>
  [1, 3, 5].map((i) => parseInt(t.slice(i, i + 2), 16)),
);

/** Put the farmer's own trousers on the legs under a skirt. Both are RGBA pixel data of one cell. */
export function legsUnderSkirt(
  skirt: Uint8ClampedArray,
  trousers: Uint8ClampedArray,
): void {
  for (let i = 0; i < skirt.length; i += 4)
    if (
      skirt[i + 3] &&
      trousers[i + 3] &&
      LEGS.some((t) => t.every((v, c) => v === skirt[i + c]))
    )
      skirt.set(trousers.subarray(i, i + 4), i);
}
