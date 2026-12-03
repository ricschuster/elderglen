/**
 * The generic crop pictures (note 119 steps 11.4 and 12.2): every crop draws the leaf,
 * root, corn or grain set, four stages each, and its ripe stage takes the crop's own
 * colour. Own art per crop comes later (note 115 order). Pure: the scene turns these
 * into textures.
 */

/**
 * The drawn sets: a fan of blades with fruit when ripe, a root under leaves, and the two
 * stalk sets, a tall corn stalk with cobs and thin stems with seed heads.
 */
export type CropSet = "leaf" | "root" | "corn" | "grain";

/** Every set, in the order the crops sheet lists them. */
export const CROP_SETS: readonly CropSet[] = ["leaf", "root", "corn", "grain"];

/** Pictures per set: sown, sprout, growing, ripe (the game's `stageOf` stages). */
export const CROP_LOOK_STAGES = 4;

/** Steps of the tint ramp: the `root` ramp the ripe pictures are drawn on, 0 darkest. */
export const TINT_STEPS = 6;

/**
 * Crops grown for what is under the ground; the rest draw the leaf set. A small list,
 * as the crop data has no root flag.
 */
export const ROOT_CROPS: readonly string[] = [
  "parsnip",
  "potato",
  "radish",
  "garlic",
  "sweet-potato",
  "beet",
];

/** Tall crops with a stalk of their own: the corn set (broad blades, cobs). */
export const CORN_CROPS: readonly string[] = ["corn"];

/** Tall grains: the grain set (thin stems, seed heads). */
export const GRAIN_CROPS: readonly string[] = ["wheat"];

/**
 * Each crop's ripe colour: the fruit colour of its placeholder picture (the scene's
 * `CROP_COLOURS`, and the painters in `art-crops.ts` for the crops it lacks).
 */
export const RIPE_COLOURS: Readonly<Record<string, string>> = {
  parsnip: "#f1e4b8",
  potato: "#c49a5a",
  cauliflower: "#f4f4ec",
  melon: "#9bd45c",
  tomato: "#d9432f",
  radish: "#d94a7a",
  "green-bean": "#7ac84a",
  kale: "#2f7f3f",
  garlic: "#efe9dc",
  "hot-pepper": "#d92f1f",
  corn: "#f0d040",
  "red-cabbage": "#8a3a8a",
  pumpkin: "#e8862a",
  eggplant: "#5a2a7a",
  "sweet-potato": "#cc6a52",
  beet: "#8e1c40",
  cranberry: "#d42c40",
  artichoke: "#7aa48a",
  wheat: "#e8c058",
  "ember-berry": "#f06018",
  hops: "#a8dc5a",
  tulip: "#f08aaa",
  cornflower: "#4a78d8",
  poppy: "#d9322a",
  zinnia: "#f08a2a",
  sunflower: "#f4cf2a",
  dahlia: "#8a4ac8",
};

/** The colour a crop without an entry ripens to. */
export const RIPE_FALLBACK = "#e0c040";

export const cropSetOf = (id: string): CropSet =>
  ROOT_CROPS.includes(id)
    ? "root"
    : CORN_CROPS.includes(id)
      ? "corn"
      : GRAIN_CROPS.includes(id)
        ? "grain"
        : "leaf";

/** The sheet key of a set's stage; stage 0 has a watered picture. */
export function cropStageKey(
  set: CropSet,
  stage: number,
  wet: boolean,
  season: string,
): string {
  const s = Math.max(0, Math.min(CROP_LOOK_STAGES - 1, Math.floor(stage)));
  return `crop-${season}-${set}-${s}${s === 0 && wet ? "-wet" : ""}`;
}

/** The sheet key of a set's ripe tint mask. */
export const cropTintKey = (set: CropSet, season: string): string =>
  `crop-${season}-${set}-3-tint`;

/** The key of a crop's own tinted ripe picture, made from the set's and the mask. */
export const ripeCropKey = (id: string, season: string): string =>
  `crop-${season}-ripe-${id}`;

/** The key to draw for a crop at a stage: its own ripe picture, else the set's. */
export function cropLookKey(
  id: string,
  stage: number,
  wet: boolean,
  season: string,
): string {
  return stage >= CROP_LOOK_STAGES - 1
    ? ripeCropKey(id, season)
    : cropStageKey(cropSetOf(id), stage, wet, season);
}

function rgb(hex: string): [number, number, number] {
  const n = parseInt(hex.slice(1, 7), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

const mix = (
  a: [number, number, number],
  b: [number, number, number],
  t: number,
): [number, number, number] =>
  a.map((v, i) => Math.round(v + (b[i]! - v) * t)) as [number, number, number];

/** How far each tint step goes from the crop's colour: to the dark rim, or to light. */
const STEP_MIX: readonly [number, number][] = [
  [-1, 0.72], // 0: the rim, near the outline's darkness, in the crop's hue
  [-1, 0.42],
  [-1, 0.18],
  [0, 0], // 3: the crop's colour itself
  [1, 0.3],
  [1, 0.6], // 5: the glint
];
const DARK: [number, number, number] = [20, 10, 24];
const LIGHT: [number, number, number] = [255, 250, 230];

/** The lightness (0 to 1, Rec. 601 weights) of an RGB colour. */
export const lightnessOf = (c: readonly number[]): number =>
  (0.299 * c[0]! + 0.587 * c[1]! + 0.114 * c[2]!) / 255;

/** From this lightness a colour counts as pale, and its rim is darkened further. */
const PALE_FROM = 0.55;
/** Lightness at which the pale rim is as dark as it goes. */
const PALE_FULL = 0.85;

/**
 * How pale a colour is, 0 (mid or dark) to 1 (white): the share of the way from
 * `PALE_FROM` to `PALE_FULL`. It deepens the rim step only, so any pale crop colour
 * keeps a dark outline against the leaves, not only a hand list of crops.
 */
export function paleness(c: readonly number[]): number {
  const t = (lightnessOf(c) - PALE_FROM) / (PALE_FULL - PALE_FROM);
  return Math.max(0, Math.min(1, t));
}

/**
 * The tint ramp for a crop, darkest first, as RGB triples: the ripe pictures' root
 * ramp is swapped for it step by step, so the shape's shading and its dark rim stay.
 * A pale colour (cauliflower, garlic, parsnip) gets a darker rim, capped at a mid dark
 * (the body stays pale), so its outline reads against the plant.
 */
export function ripeRamp(id: string): [number, number, number][] {
  const base = rgb(RIPE_COLOURS[id] ?? RIPE_FALLBACK);
  const pale = paleness(base);
  return STEP_MIX.map(([dir, t], step) => {
    if (dir > 0) return mix(base, LIGHT, t);
    if (dir === 0) return base;
    // Only the rim (step 0) deepens, to a mid dark, never near black: the body stays pale.
    const deeper = step === 0 ? 0.1 : 0;
    return mix(base, DARK, t + deeper * pale);
  });
}

/** The ramp step a mask pixel's red channel stands for (the export writes step * 51). */
export const tintStepOf = (red: number): number =>
  Math.max(0, Math.min(TINT_STEPS - 1, Math.round(red / 51)));
