import { POT_ITEM } from "../core/pots";
import { lureParts } from "../core/tackleid";
import { isKeepsake } from "../core/keepsakes";
import { toolOfId } from "../core/toolitems";
import { isBomb } from "../core/bombs";
import { BOOTS, comboParts, ringById, tailoredParts } from "../core/equipment";
import {
  GRASS_STARTER,
  LIFE_ELIXIR,
  MINERS_TREAT,
  OIL_OF_GARLIC,
} from "../core/items";
import { isFarmDecor } from "../core/farmdecor";
import { isLight } from "../core/lights";
import { LIGHTNING_ROD } from "../core/lightning";
import { chestById } from "../core/chestdefs";
import { MAHOGANY_SEED } from "../core/mahogany";
import { DECOR, decorById } from "../core/decor";
import { furnitureFrameKey } from "../core/furnitureart";
import {
  FURNITURE,
  footprintSize,
  furnitureById,
  TURN_FACING,
  type FurnitureDef,
} from "../core/furniture";
import { fertilizerById } from "../core/fertilizer";
import { sprinklerById } from "../core/sprinklers";
import { GEODE_ITEMS } from "../core/geodes";
import { GEM_ITEMS } from "../core/gems";
import { ARTIFACTS } from "../core/artifacts";
import { categoryOf } from "../core/artisan";
import { machineById } from "../core/processing";
import Phaser from "phaser";
import { paintCanvas } from "./art-sheets";
import type { GrowthPicture } from "../core/cropstage";
import { paintAnimals } from "./art-animals";
import { FISH_IDS, fishKey } from "./art-fish";
import { GOOD_IDS, goodKey } from "./art-goods";
import { isGiftRibbon } from "./art-ribbons";
import {
  MELON_KEY,
  PRIZE_MELON,
  SHELL_IDS,
  roeIconKey,
  shellKey,
} from "./art-shell";
import { paintPeople, PLAYER_LOOK, type PersonLook } from "./art-people";
import type { PlayerLook } from "../core/look";
import { parseBodyId } from "../core/body";
import { paintBody, paintPlayerBody, paintVillagers } from "./art-body";
import { type DressedLook, dressedLook, wornColour } from "../core/look";
import type { BodyDir } from "../core/body";
import { type HatDrawn, wornHat } from "./art-hats";
import { playerLook } from "../core/mirror";
import type { Players } from "../core/players";
import { isWearItem, type Wardrobe } from "../core/hats";
import { PLAYER_KEY } from "./placeholder-textures";
import { ALL_CROPS } from "../core/crops";
import { FORAGE } from "../core/forage";
import { fruitTreeById, treeOfSapling } from "../core/fruittrees";
import { splitQuality } from "../core/quality";

/**
 * The pictures still drawn in code at start up (people, animals, soil, the UI
 * frame, the tile strip) and the icon key lookups. Items, crops, placed things,
 * nature and creatures come from the sheets under `art/` (note 115); see
 * ASSET_LICENCES.md. Sprites are 16 by 16 pixels.
 */
export const SIZE = 16;

type Ctx = CanvasRenderingContext2D;

/** Small deterministic random numbers, so the art is the same on every run. */
function rng(seed: number): () => number {
  let s = seed >>> 0 || 1;
  return () => {
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0;
    return s / 0x100000000;
  };
}

const px = (c: Ctx, colour: string, x: number, y: number, w = 1, h = 1) => {
  c.fillStyle = colour;
  c.fillRect(Math.round(x), Math.round(y), w, h);
};

function disc(c: Ctx, colour: string, cx: number, cy: number, r: number) {
  c.fillStyle = colour;
  for (let y = -r; y <= r; y++)
    for (let x = -r; x <= r; x++)
      if (x * x + y * y <= r * r + r * 0.6) c.fillRect(cx + x, cy + y, 1, 1);
}

type Lobe = readonly [number, number, number];
/** Outline, shade, body, light, shine: the tones of a leafy crown. */
type CrownTones = readonly [string, string, string, string, string];
const TREE_TONES: CrownTones = [
  "#12341a",
  "#1f5a28",
  "#2f7a36",
  "#4a9a46",
  "#86c470",
];

/**
 * A leafy crown of overlapping lobes: a dark rim, then shade, body and a lit patch, each
 * nudged up and left, so the light falls from the top left and the crown keeps a bumpy edge.
 */
function canopy(c: Ctx, lobes: readonly Lobe[], tones: CrownTones) {
  const [outline, shade, body, light, shine] = tones;
  for (const [x, y, r] of lobes) disc(c, outline, x, y, r);
  for (const [x, y, r] of lobes) disc(c, shade, x, y, r - 1);
  for (const [x, y, r] of lobes) if (r > 2) disc(c, body, x - 1, y - 1, r - 2);
  for (const [x, y, r] of lobes) if (r > 3) disc(c, light, x - 2, y - 2, r - 4);
  for (const [x, y, r] of lobes) if (r > 2) px(c, shine, x - 2, y - 2);
}

// ---- tiles, in the order of the tileset in the map JSON (`src/content/maps/`)

function speckle(
  c: Ctx,
  ox: number,
  seed: number,
  colours: string[],
  count: number,
) {
  const r = rng(seed);
  for (let i = 0; i < count; i++) {
    const colour = colours[Math.floor(r() * colours.length)] as string;
    px(c, colour, ox + Math.floor(r() * SIZE), Math.floor(r() * SIZE));
  }
}

const TILE_PAINTERS: ((c: Ctx, ox: number) => void)[] = [
  // grass
  (c, ox) => {
    px(c, "#3f7d3a", ox, 0, SIZE, SIZE);
    speckle(c, ox, 11, ["#4a8c44", "#356f31", "#52964a"], 26);
    // soft darker patches break up the flat green
    for (const [x, y] of [
      [1, 7],
      [12, 2],
      [8, 12],
    ] as const)
      px(c, "#37742f", ox + x, y, 3, 1);
    // blade tufts: a dark base, a bright tip
    for (const [x, y] of [
      [3, 4],
      [10, 9],
      [6, 13],
      [13, 14],
    ] as const) {
      px(c, "#2f6a2c", ox + x, y + 1);
      px(c, "#5aa152", ox + x, y);
      px(c, "#72b866", ox + x, y - 1);
      px(c, "#5aa152", ox + x + 1, y);
    }
  },
  // grass with flowers
  (c, ox) => {
    // Same base as plain grass, so no seam shows between the two tiles.
    px(c, "#3f7d3a", ox, 0, SIZE, SIZE);
    speckle(c, ox, 23, ["#4a8c44", "#356f31", "#52964a"], 26);
    // little blooms with a leaf each
    px(c, "#2f6a2c", ox + 4, 7);
    px(c, "#3d7d38", ox + 3, 7);
    px(c, "#f4f0e0", ox + 3, 5);
    px(c, "#f4f0e0", ox + 5, 5);
    px(c, "#f4f0e0", ox + 4, 4);
    px(c, "#f2d24a", ox + 4, 5);
    px(c, "#f4f0e0", ox + 4, 6);
    px(c, "#2f6a2c", ox + 11, 13);
    px(c, "#f4f0e0", ox + 10, 11);
    px(c, "#f4f0e0", ox + 12, 11);
    px(c, "#f2d24a", ox + 11, 11);
    px(c, "#f4f0e0", ox + 11, 10);
    px(c, "#f4f0e0", ox + 11, 12);
    px(c, "#2f6a2c", ox + 12, 5);
    px(c, "#e98ac0", ox + 12, 3);
    px(c, "#f7b4d8", ox + 12, 2);
    px(c, "#e98ac0", ox + 11, 3);
    px(c, "#e98ac0", ox + 13, 3);
    px(c, "#c0609a", ox + 12, 4);
  },
  // path
  (c, ox) => {
    px(c, "#b59b6a", ox, 0, SIZE, SIZE);
    speckle(c, ox, 37, ["#a68c5c", "#c4aa78", "#9a8253"], 30);
    // pebbles: a light top, a dark underside
    for (const [x, y] of [
      [5, 6],
      [11, 12],
      [2, 13],
    ] as const) {
      px(c, "#8f7a50", ox + x, y + 1, 2, 1);
      px(c, "#d2bb8a", ox + x, y, 2, 1);
      px(c, "#a68c5c", ox + x + 1, y);
    }
  },
  // water
  (c, ox) => {
    px(c, "#2f6fb0", ox, 0, SIZE, SIZE);
    px(c, "#3b80c4", ox, 3, SIZE, 1);
    px(c, "#3b80c4", ox, 10, SIZE, 1);
    px(c, "#8fc4f0", ox + 2, 3, 3, 1);
    px(c, "#8fc4f0", ox + 9, 10, 4, 1);
    px(c, "#27609c", ox + 6, 7, 3, 1);
    px(c, "#27609c", ox + 1, 13, 4, 1);
    px(c, "#27609c", ox + 12, 5, 3, 1);
    px(c, "#e4f4ff", ox + 3, 3);
    px(c, "#e4f4ff", ox + 10, 10, 2, 1);
  },
  // pale untilled earth (the diggable field)
  (c, ox) => {
    // Pale yellow, flat, untilled earth, the look of fertile land. Lighter than the path and the
    // furrowed brown of dug soil, so the field reads as diggable at a glance.
    px(c, "#e0d08c", ox, 0, SIZE, SIZE);
    speckle(c, ox, 41, ["#d3c27c", "#e9dca0", "#c8b672"], 34);
  },
  // tree (seen from above)
  (c, ox) => {
    // The grass base, so a row of trees stands on the grass, not on a square.
    px(c, "#3f7d3a", ox, 0, SIZE, SIZE);
    speckle(c, ox, 11, ["#4a8c44", "#356f31", "#52964a"], 26);
    px(c, "#2f6a2c", ox + 3, 14, 11, 1);
    canopy(
      c,
      [
        [ox + 8, 6, 5],
        [ox + 5, 10, 4],
        [ox + 11, 10, 4],
      ],
      TREE_TONES,
    );
    px(c, "#1f5a28", ox + 9, 9, 2, 1);
    px(c, "#1f5a28", ox + 6, 12, 2, 1);
  },
  // wall
  (c, ox) => {
    // Stone blocks: a mortar line, a lit top edge and a shaded bottom per block.
    px(c, "#8d7b6a", ox, 0, SIZE, SIZE);
    for (let row = 0; row < 4; row++) {
      const y = row * 4;
      px(c, "#5f5044", ox, y + 3, SIZE, 1);
      px(c, "#7c6b5c", ox, y + 2, SIZE, 1);
      px(c, "#a4927f", ox, y, SIZE, 1);
      const off = row % 2 === 0 ? 4 : 0;
      for (const x of [off, off + 8]) {
        px(c, "#5f5044", ox + x, y, 1, 3);
        px(c, "#b3a18d", ox + x + 1, y, 2, 1);
      }
      speckle(c, ox, 50 + row, ["#837162", "#978573"], 3);
    }
  },
  // roof
  (c, ox) => {
    // Overlapping shingles: each row lit on top, shaded at its lower lip.
    px(c, "#a0482e", ox, 0, SIZE, SIZE);
    for (let row = 0; row < 4; row++) {
      const y = row * 4;
      px(c, "#c06548", ox, y, SIZE, 1);
      px(c, "#8a3c26", ox, y + 2, SIZE, 1);
      px(c, "#5e2616", ox, y + 3, SIZE, 1);
      for (let x = (row % 2) * 4; x < SIZE; x += 8) {
        px(c, "#5e2616", ox + x, y, 1, 3);
        px(c, "#d27a5a", ox + x + 1, y, 2, 1);
      }
    }
  },
  // door
  (c, ox) => {
    px(c, "#7a4f24", ox, 0, SIZE, SIZE);
    px(c, "#a8733a", ox + 1, 1, SIZE - 2, SIZE - 1);
    for (const x of [5, 10]) px(c, "#8a5c2a", ox + x, 1, 1, SIZE - 1);
    px(c, "#f0c75e", ox + 12, 9, 2, 2);
  },
  // bed
  (c, ox) => {
    px(c, "#7a4f24", ox, 0, SIZE, SIZE);
    px(c, "#c9a0dc", ox + 1, 4, SIZE - 2, SIZE - 5);
    px(c, "#b088c8", ox + 1, 9, SIZE - 2, 1);
    px(c, "#f4f0f8", ox + 2, 1, SIZE - 4, 4);
    px(c, "#d8d0e0", ox + 2, 4, SIZE - 4, 1);
  },
  // scroll, on a wall: a rolled sheet with ribbon ends
  (c, ox) => {
    px(c, "#8d7b6a", ox, 0, SIZE, SIZE);
    px(c, "#f0e6c8", ox + 3, 3, SIZE - 6, SIZE - 6);
    px(c, "#d8c9a0", ox + 3, 3, SIZE - 6, 1);
    px(c, "#d8c9a0", ox + 3, SIZE - 4, SIZE - 6, 1);
    px(c, "#a0482e", ox + 5, 6, SIZE - 10, 1);
    px(c, "#a0482e", ox + 5, 9, SIZE - 10, 1);
  },
  // shipping bin: a wooden crate with an open lid
  (c, ox) => {
    px(c, "#3f7d3a", ox, 0, SIZE, SIZE);
    px(c, "#6f4a22", ox + 1, 3, SIZE - 2, SIZE - 4);
    px(c, "#a8733a", ox + 2, 5, SIZE - 4, SIZE - 7);
    px(c, "#2a1a0a", ox + 3, 6, SIZE - 6, 3);
    px(c, "#c28a48", ox + 1, 2, SIZE - 2, 2);
    px(c, "#8a5c2a", ox + 2, 11, SIZE - 4, 1);
  },
];

export function paintTiles(scene: Phaser.Scene, key: string): void {
  const tiles = paintCanvas(scene, key, SIZE * TILE_PAINTERS.length, SIZE);
  const c = tiles.getContext();
  TILE_PAINTERS.forEach((paint, i) => paint(c, i * SIZE));
  tiles.refresh();
}

// ---- tilled soil, drawn over the soil tile

export const soilKey = (wet: boolean) => (wet ? "soil-wet" : "soil-dry");

function paintSoil(scene: Phaser.Scene, wet: boolean): void {
  const t = paintCanvas(scene, soilKey(wet), SIZE, SIZE);
  const c = t.getContext();
  const [base, furrow, ridge, dot] = wet
    ? ["#5f4630", "#4a3522", "#6d5238", "#7b5e40"]
    : ["#9a7a4c", "#7f6339", "#ad8d5c", "#b89868"];
  px(c, base, 0, 0, SIZE, SIZE);
  for (const y of [3, 8, 13]) {
    px(c, furrow, 1, y, SIZE - 2, 1);
    px(c, ridge, 1, y - 1, SIZE - 2, 1);
  }
  speckle(c, 0, wet ? 53 : 47, [dot, furrow], 10);
  // a lit ridge top and a few clods give the bed depth
  for (const x of [3, 7, 11]) {
    px(c, dot, x, 2, 2, 1);
    px(c, dot, x + 2, 7, 2, 1);
    px(c, dot, x - 1, 12, 2, 1);
  }
  // a darker edge so neighbouring plots read as separate beds
  px(c, furrow, 0, 0, SIZE, 1);
  px(c, furrow, 0, SIZE - 1, SIZE, 1);
  px(c, furrow, 0, 0, 1, SIZE);
  px(c, furrow, SIZE - 1, 0, 1, SIZE);
  t.refresh();
}

// ---- crops

/** The sheet key of a growth picture (note 123): sown (wet or dry), a stage, or the ripe plant. */
export function cropArtKey(
  id: string,
  pic: GrowthPicture,
  wet: boolean,
): string {
  if (pic.kind === "sown") return wet ? "crop-sown-wet" : "crop-sown";
  return pic.kind === "ripe" ? `crop-${id}-ripe` : `crop-${id}-g${pic.k}`;
}

export const forageKey = (id: string) => `forage-${id}`;

// ---- item and tool icons for the toolbar

import { toolTierKey } from "./art-tools";
export { toolTierKey };
export const TOOL_ICONS = {
  hoe: "icon-hoe",
  can: "icon-can",
  axe: "icon-axe",
  pickaxe: "icon-pickaxe",
  scythe: "icon-scythe",
};

// ---- trees and tree goods

export const WEED_KEY = "weed";
export const TWIG_KEY = "twig";
export const GRASS_KEY = "grass";

/** The picture of a sprinkler, on the ground and in the backpack. */
/** Fruit tree pictures: growth stages 0 to 4 and, over a mature crown, the fruit it holds. */
export const fruitTreeKey = (stage: number) => `fruit-tree-${stage}`;
export const fruitOnTreeKey = (id: string) => `fruit-on-${id}`;
export const saplingIconKey = (id: string) => `icon-sapling-${id}`;

export const machineKey = (id: string) => `machine-${id}`;
export const MACHINE_READY_KEY = "machine-ready";

export const sprinklerKey = (id: string) => `sprinkler-${id}`;

/** Small marks over fertilized soil, one per line, so the bed shows what it holds. */
export const fertKey = (line: string) => `fert-${line}`;

/** One tile of a farm's massive log (placeholder, `drawWorld`). */
export const LOG_KEY = "log-farm";

export const treeKey = (
  stage: number,
  stump: boolean,
  large = false,
  cut = false,
) =>
  large
    ? cut
      ? "stump-cut"
      : "stump-large"
    : stump
      ? "tree-stump"
      : `tree-${stage}`;

// ---- mining goods and rocks

export const ROCK_KEYS = {
  stone: "rock-stone",
  hard: "rock-hard",
  copper: "rock-copper",
  coal: "rock-coal",
  quartz: "rock-quartz",
  geode: "rock-geode",
  gem: "rock-gem",
  diamond: "rock-diamond",
  iron: "rock-iron",
  gold: "rock-gold",
  hearthsilver: "rock-hearthsilver",
} as const;
export const LADDER_KEY = "mine-ladder";
export const SPOT_KEY = "artifact-spot";

const MINE_ICON_IDS = [
  "stone",
  "coal",
  "quartz-crystal",
  "refined-crystal",
  ...GEODE_ITEMS.map((i) => i.id),
  ...GEM_ITEMS.map((i) => i.id),
  "copper-ore",
  "iron-ore",
  "gold-ore",
  "copper-bar",
  "iron-bar",
  "gold-bar",
  "hearthsilver-bar",
];

export const furnitureKey = (id: string) => `furniture-${id}`;

/** Furniture ids whose pack and shop icon was made from their turn 0 picture (note 130 FW1). */
const pictureIcons = new Set<string>();

/**
 * Once at boot, after the sheets: for each furniture piece with a turn 0 picture (`<id>-0`), make a
 * 16 by 16 icon `furniture-icon-<id>` by scaling the picture to fit (nearest, centred). `iconKey` uses it.
 */
export function makeFurnitureIcons(scene: Phaser.Scene): void {
  for (const def of FURNITURE) {
    const src = furnitureFrameKey(def.id, 0);
    const key = `furniture-icon-${def.id}`;
    // A piece with an icon drawn for it keeps that one (the lantern box, note 157).
    if (scene.textures.exists(key)) {
      pictureIcons.add(def.id);
      continue;
    }
    if (!scene.textures.exists(src)) continue;
    const img = scene.textures
      .get(src)
      .getSourceImage() as CanvasImageSource & {
      width: number;
      height: number;
    };
    const tex = scene.textures.createCanvas(key, 16, 16);
    if (!tex) continue;
    const k = Math.min(16 / img.width, 16 / img.height);
    const w = Math.max(1, Math.round(img.width * k));
    const h = Math.max(1, Math.round(img.height * k));
    const ctx = tex.getContext();
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(
      img,
      0,
      0,
      img.width,
      img.height,
      (16 - w) >> 1,
      (16 - h) >> 1,
      w,
      h,
    );
    tex.refresh();
    pictureIcons.add(def.id);
  }
}

/**
 * Once at boot, after the sheets: a wallpaper or flooring without an icon drawn for it gets a 16 by 16
 * swatch of its own pattern, edged in dark, as `decor-<id>`, the key `iconKey` gives.
 */
export function makeDecorIcons(scene: Phaser.Scene): void {
  for (const def of DECOR) {
    const key = `decor-${def.id}`;
    const src = `int-${def.id}`;
    if (scene.textures.exists(key) || !scene.textures.exists(src)) continue;
    const tex = scene.textures.createCanvas(key, 16, 16);
    if (!tex) continue;
    const ctx = tex.getContext();
    ctx.fillStyle = "#38090c";
    ctx.fillRect(0, 0, 16, 16);
    const img = scene.textures.get(src).getSourceImage() as CanvasImageSource;
    ctx.drawImage(img, 1, 17, 14, 14, 1, 1, 14, 14);
    tex.refresh();
  }
}

/** The placeholder block of a furniture piece at a turn (note 130 F2): `furniture-box-<id>-<rot>`. */
export const furnitureBoxKey = (id: string, rot: number) =>
  `furniture-box-${id}-${rot}`;

/** True when a piece draws as a block over its footprint (bigger than a tile or turning) rather than its tile picture. */
export function furnitureIsBlock(def: FurnitureDef): boolean {
  const [w, d] = def.size ?? [1, 1];
  return w * d > 1 || (def.turns ?? 0) > 0;
}

function shade(hex: string, k: number): string {
  const n = parseInt(hex.slice(1), 16);
  const c = (v: number) => Math.max(0, Math.min(255, Math.round(v * k)));
  return `rgb(${c(n >> 16)},${c((n >> 8) & 255)},${c(n & 255)})`;
}

/**
 * Make (once) the block texture of a piece at a turn: its whole turned footprint in the def's colour, a 1 px
 * darker outline and a darker 3 px strip on the side it faces. Turn 0 faces down, 1 left, 2 up, 3 right
 * (`TURN_FACING` in core/furniture.ts). Rugs lie flat and carry no strip.
 */
export function ensureFurnitureBox(
  scene: Phaser.Scene,
  def: FurnitureDef,
  rot: number,
): string {
  const key = furnitureBoxKey(def.id, rot);
  if (scene.textures.exists(key)) return key;
  const [w, d] = footprintSize(def, rot);
  const W = w * 16;
  const H = d * 16;
  const tex = scene.textures.createCanvas(key, W, H);
  if (!tex) return key;
  const ctx = tex.getContext();
  ctx.fillStyle = def.color;
  ctx.fillRect(0, 0, W, H);
  if ((def.turns ?? 0) > 0) {
    ctx.fillStyle = shade(def.color, 0.55);
    const face = TURN_FACING[rot % 4];
    if (face === "down") ctx.fillRect(0, H - 3, W, 3);
    else if (face === "up") ctx.fillRect(0, 0, W, 3);
    else if (face === "left") ctx.fillRect(0, 0, 3, H);
    else ctx.fillRect(W - 3, 0, 3, H);
  }
  if (def.wall) {
    // A lighter inner frame so it reads as hung.
    ctx.strokeStyle = shade(def.color, 1.5);
    ctx.lineWidth = 2;
    ctx.strokeRect(3, 3, W - 6, H - 6);
  }
  ctx.strokeStyle = shade(def.color, 0.45);
  ctx.lineWidth = 1;
  ctx.strokeRect(0.5, 0.5, W - 1, H - 1);
  tex.refresh();
  return key;
}
export const chestKey = (id: string) => `chest-${id}`;
/** A chest with its lid up (the mine camp chest while open or emptied). Placeholder. */
export const chestOpenKey = (id: string) => `chest-open-${id}`;
export const lightKey = (id: string) => `light-${id}`;
/** A farm decoration, drawn per covered tile (note 89). */
export const farmDecorKey = (id: string) => `farmdecor-${id}`;
/** The two keepsake lanterns are lights now (ID8d) but their still art is still drawn under the decor keys. */
const DECOR_ART_LIGHTS: readonly string[] = [
  "keepsake-lantern",
  "hollow-lantern",
];
/** The still picture of a light: the lantern keepsakes keep their decor art, the rest are `light-<id>`. */
export const lightStillKey = (id: string) =>
  DECOR_ART_LIGHTS.includes(id) ? farmDecorKey(id) : lightKey(id);
/** The unlit picture of a light (note 129, rulings 5 and 6): the lit still's key plus `-unlit`. */
export const lightUnlitKey = (id: string) => `${lightStillKey(id)}-unlit`;
/** The shellfish pot standing in the water, and the mark on one that holds a catch. */
export const POT_KEY = "shellfish-pot";
export const POT_READY_KEY = "shellfish-pot-ready";

/** The garden pot standing on the ground (note 97). Placeholder art. */
export const GARDEN_POT_KEY = "garden-pot-placed";

/** The texture key of a ring, a pair of boots or a Forge good. */
export const forgeKey = (id: string) => `icon-forge-${id}`;
const FORGE_GOODS = [LIFE_ELIXIR, MINERS_TREAT, OIL_OF_GARLIC];

/** `iconKey`, with a tool shown at its grade: the one way to picture what a player holds. */
export function gradedIconKey(
  itemId: string,
  toolTiers: Readonly<Record<string, number>>,
): string | undefined {
  const key = iconKey(itemId);
  const tool = toolOfId(splitQuality(itemId).base);
  return key && tool ? toolTierKey(key, toolTiers[tool] ?? 0) : key;
}

/** Makes the picture of a hat, shirt or trousers, dye included (note 169); `wear-art.ts` gives it at boot. */
let wearIcon: ((item: string) => string | undefined) | undefined;
export function setWearIcons(make: typeof wearIcon): void {
  wearIcon = make;
}

/** The texture key for a backpack item, or undefined if it has no picture. */
export function iconKey(itemId: string): string | undefined {
  const { base: held } = splitQuality(itemId);
  // A used lure looks like its kind.
  const base = lureParts(held)?.id ?? held;
  const tool = toolOfId(base);
  if (tool) return TOOL_ICONS[tool];
  // The deluxe kind has no picture of its own yet.
  if (base === "deluxe-speed-fertilizer") return "icon-speed-fertilizer";
  if (fertilizerById(base)) return `icon-${base}`;
  if (base === MAHOGANY_SEED) return "icon-mahogany-seed";
  if (sprinklerById(base)) return sprinklerKey(base);
  if (machineById(base)) return machineKey(base);
  // A keepsake has its own drawn 16 by 16 icon (`art/placed/keepsakes-16x16`).
  if (isKeepsake(base)) return `keepsake-icon-${base}`;
  if (furnitureById(base))
    return pictureIcons.has(base)
      ? `furniture-icon-${base}`
      : furnitureKey(base);
  if (decorById(base)) return `decor-${base}`;
  if (chestById(base)) return chestKey(base);
  if (isGiftRibbon(base)) return `icon-${base}`;
  if (isFarmDecor(base)) return farmDecorKey(base);
  if (isLight(base)) return lightStillKey(base);
  if (isBomb(base) || base === LIGHTNING_ROD) return lightKey(base);
  if (base === "tapper" || base === "heavy-tapper") return `icon-${base}`;
  if (isWearItem(base)) return wearIcon?.(base);
  const tailored = tailoredParts(base);
  if (tailored) return forgeKey(tailored[0]);
  if (
    ringById(base) ||
    comboParts(base) ||
    BOOTS.some((b) => b.id === base) ||
    FORGE_GOODS.includes(base)
  )
    return forgeKey(base);
  if (base === POT_ITEM) return POT_KEY;
  const sapling = treeOfSapling(base);
  if (sapling) return saplingIconKey(sapling.id);
  if (fruitTreeById(base)) return `icon-${base}`;
  if (GOOD_IDS.has(base)) return goodKey(base);
  const category = categoryOf(base);
  if (category) return `icon-artisan-${category}`;
  if (MINE_ICON_IDS.includes(base)) return `icon-${base}`;
  if (ARTIFACTS.some((a) => a.id === base)) return `icon-${base}`;
  if (
    base === "wood" ||
    base === "hardwood" ||
    base === "sap" ||
    base === "fiber"
  )
    return `icon-${base}`;
  if (base.endsWith("-seed") || base === "pine-cone" || base === GRASS_STARTER)
    return `icon-${base}`;
  if (ALL_CROPS.some((c) => c.id === base)) return `icon-${base}`;
  if (FORAGE.some((f) => f.id === base)) return forageKey(base);
  if (FISH_IDS.has(base)) return fishKey(base);
  if (SHELL_IDS.has(base)) return shellKey(base);
  if (base === PRIZE_MELON) return MELON_KEY;
  return roeIconKey(base);
}

/**
 * `?body=elf-f` picks the player's body for testing (the creator screen will own it later).
 * Read once at load: the title scene strips the query before the textures are painted.
 */
const TEST_BODY_PARAM =
  typeof location === "undefined"
    ? null
    : new URLSearchParams(location.search).get("body");
const TEST_BODY = parseBodyId(TEST_BODY_PARAM);

/** The player's colours from a saved look (the default colours are `PLAYER_LOOK`). */
export function personLookOf(look: DressedLook): PersonLook {
  return {
    ...PLAYER_LOOK,
    skin: look.skin,
    hair: look.hair,
    shirt: look.shirt,
    pants: look.pants,
    ...(look.legs ? { legs: look.legs } : {}),
    boots: look.boots,
    eyes: look.eyes,
  };
}

/**
 * Paint the player from a saved or chosen look (cached by the body painter). `?body=` still
 * overrides the body when present, for tests.
 */
export function paintLook(
  scene: Phaser.Scene,
  playerKey: string,
  look: DressedLook,
  hat: string | boolean = false,
): void {
  const body = TEST_BODY_PARAM ? TEST_BODY : look.body;
  paintPlayerBody(scene, playerKey, body, personLookOf(look), look.hairStyle, {
    farmer: true,
    hat,
    ...look.cut,
  });
}

/**
 * A farmer's figure into a texture of its own: the mirror's preview and the other players. `hat` is the
 * id of the hat that goes on it, so the hair is trimmed to that hat.
 */
export function paintFigure(
  scene: Phaser.Scene,
  key: string,
  look: DressedLook,
  hat: string | boolean = false,
): void {
  const body = TEST_BODY_PARAM ? TEST_BODY : look.body;
  paintBody(scene, key, body, personLookOf(look), look.hairStyle, undefined, {
    farmer: true,
    hat,
    ...look.cut,
  });
}

/** Another player's figure, with their own face and clothes (note 158). Returns its texture key. */
export function paintOther(
  scene: Phaser.Scene,
  state: { look: PlayerLook; players: Players },
  id: string,
): string {
  const key = `player-other-${id}`;
  const look = playerLook(state, id);
  const wardrobe = state.players.has(id)
    ? state.players.get(id).wardrobe
    : undefined;
  paintFigure(
    scene,
    key,
    wardrobe ? dressedLook(look, wardrobe) : look,
    wardrobe?.worn,
  );
  return key;
}

/** The hat to draw over `paintOther`'s figure, undefined when that player wears none. */
export function otherHat(
  scene: Phaser.Scene,
  state: { look: PlayerLook; players: Players },
  id: string,
  dir: BodyDir = "down",
  frame = 0,
): HatDrawn | undefined {
  if (!state.players.has(id)) return undefined;
  const { wardrobe } = state.players.get(id);
  const colour = wornColour(wardrobe, "hat");
  if (!colour) return undefined;
  const { body } = playerLook(state, id);
  return wornHat(scene, wardrobe.worn, colour, body, dir, frame);
}

/** Paint the player of a running game, worn clothes included. Cheap when nothing changed. */
export function paintPlayer(
  scene: Phaser.Scene,
  state: { look: PlayerLook; wardrobe: Wardrobe; players: Players },
): void {
  paintLook(
    scene,
    PLAYER_KEY,
    dressedLook(playerLook(state, state.players.localId), state.wardrobe),
    state.wardrobe.worn,
  );
}

/**
 * Make the textures the sheets do not give (note 115 step 2): the tile strip, the player,
 * the people, the animals, the soil. Every other picture is read from `art/`.
 */
export function makeArt(
  scene: Phaser.Scene,
  tilesKey: string,
  playerKey: string,
) {
  paintTiles(scene, tilesKey);
  paintPlayerBody(scene, playerKey, TEST_BODY);
  paintPeople(scene);
  paintVillagers(scene);
  paintSoil(scene, false);
  paintSoil(scene, true);
  paintAnimals(scene);
}
