import Phaser from "phaser";
import { itemById } from "../core/items";
import { iconKey } from "./art";

/**
 * The things story scenes move about (note 144, "Story scenes"). Stand-ins drawn as
 * small pixel rectangles, for the art pass. A kind is `[colour, x, y, w, h]` rows
 * on a canvas; a prop stands on its bottom centre.
 */
type Rect = [number, number, number, number, number];
interface Kind {
  w: number;
  h: number;
  rects: Rect[];
  /** Lies on the floor or the table: drawn under the people whatever its row. */
  flat?: boolean;
  /** Sorts this many pixels north of its foot, so what it carries is drawn over it. */
  sink?: number;
}

const OUT = 0x2a1d18;
const WOOD = 0x8a5a34;
const WOOD_L = 0xb07c4a;
const STONE = 0x8f8a86;
const STONE_L = 0xb8b2ac;
const CREAM = 0xf1e6c8;
const GLASS = 0x9fc9c4;
const FLAME = 0xffd35a;
const FLAME_D = 0xe8742c;
const CHEESE = 0xf0c040;
const IRON = 0x4a4a52;

/** A box with a dark edge and a light top. */
const box = (
  w: number,
  h: number,
  body: number,
  top: number = body,
): Rect[] => [
  [OUT, 0, 0, w, h],
  [body, 1, 1, w - 2, h - 2],
  [top, 1, 1, w - 2, 1],
];

const hat = (colour: number): Kind => ({
  w: 10,
  h: 6,
  rects: [
    [OUT, 2, 0, 6, 4],
    [colour, 3, 1, 4, 3],
    [OUT, 0, 4, 10, 2],
    [colour, 1, 4, 8, 1],
  ],
});

const jar = (green: number): Kind => ({
  w: 6,
  h: 8,
  rects: [
    ...box(6, 7, GLASS).map(([c, x, y, w, h]): Rect => [c, x, y + 1, w, h]),
    [green, 1, 4, 4, 3],
    [WOOD_L, 1, 0, 4, 2],
  ],
});

/** Twenty-eight places: fourteen each side of the long table. */
const plates: Rect[] = [];
for (let i = 0; i < 14; i++)
  for (const y of [0, 17])
    plates.push(
      [STONE, i * 29 + 1, y, 6, 4],
      [0xffffff, i * 29, y + 1, 8, 2],
      [STONE_L, i * 29 + 2, y + 1, 4, 2],
    );

const lightbar: Rect[] = [];
for (let y = 0; y < 40; y++)
  lightbar.push([0xfff6c0, Math.round((39 - y) * 1.3), y, 40, 1]);

const pegs: Rect[] = [
  [OUT, 0, 2, 66, 4],
  [WOOD, 1, 3, 64, 2],
  [OUT, 2, 6, 3, 10],
  [OUT, 61, 6, 3, 10],
];
for (let i = 0; i < 11; i++) pegs.push([WOOD_L, 4 + i * 5, 0, 2, 4]);
// The bent nail.
pegs.push([IRON, 60, 0, 1, 3], [IRON, 61, 2, 2, 1]);

const hooks: Rect[] = [
  [OUT, 0, 0, 64, 4],
  [WOOD, 1, 1, 62, 2],
];
for (let i = 0; i < 9; i++)
  hooks.push([IRON, 4 + i * 7, 4, 1, 3], [IRON, 5 + i * 7, 6, 2, 1]);

export const PROP_KINDS: Record<string, Kind> = {
  // The stone set in the bridge's crown: it fills the gap (16 by 13).
  keystone: {
    w: 16,
    h: 13,
    rects: [
      [OUT, 0, 0, 16, 13],
      [STONE, 1, 1, 14, 11],
      [STONE_L, 1, 1, 14, 2],
      [OUT, 1, 5, 14, 1],
    ],
  },
  handcart: {
    w: 32,
    h: 18,
    sink: 8,
    rects: [
      [OUT, 0, 5, 3, 2],
      [WOOD, 2, 4, 20, 7],
      [OUT, 2, 3, 20, 1],
      [WOOD_L, 3, 4, 18, 2],
      [OUT, 2, 11, 20, 1],
      [OUT, 7, 9, 7, 7],
      [IRON, 8, 10, 5, 5],
      [WOOD_L, 10, 12, 1, 1],
      [OUT, 21, 6, 5, 2],
    ],
  },
  // The key to the farm house (note 148).
  housekey: {
    w: 11,
    h: 7,
    rects: [
      [OUT, 0, 0, 7, 7],
      [OUT, 6, 2, 5, 5],
      [IRON, 1, 1, 5, 5],
      [OUT, 2, 2, 3, 3],
      [IRON, 6, 3, 4, 1],
      [IRON, 8, 4, 1, 2],
    ],
  },
  acorncap: {
    w: 8,
    h: 6,
    rects: [
      [OUT, 3, 0, 2, 2],
      [OUT, 1, 1, 6, 4],
      [OUT, 0, 3, 8, 3],
      [WOOD, 1, 2, 6, 3],
      [WOOD_L, 2, 2, 3, 1],
    ],
  },
  lamppost: {
    w: 8,
    h: 26,
    rects: [
      [OUT, 2, 0, 4, 26],
      [WOOD, 3, 1, 2, 24],
      [OUT, 0, 2, 8, 2],
    ],
  },
  fence: {
    w: 36,
    h: 12,
    rects: [
      ...[1, 16, 31].map((x): Rect => [OUT, x, 0, 4, 12] as Rect),
      ...[2, 17, 32].map((x): Rect => [WOOD_L, x, 1, 2, 10] as Rect),
      [OUT, 0, 3, 36, 4],
      [WOOD, 1, 4, 34, 2],
    ],
  },
  patch: { w: 3, h: 3, rects: [[0x58b85c, 0, 0, 3, 3]] },
  earth: {
    w: 5,
    h: 3,
    rects: [
      [0x6a4a2c, 0, 1, 5, 2],
      [0x8a6438, 1, 0, 3, 1],
    ],
  },
  mark: {
    w: 5,
    h: 5,
    rects: [
      [OUT, 1, 0, 3, 5],
      [OUT, 0, 1, 5, 3],
      [0xc8a860, 1, 1, 3, 3],
    ],
  },
  notestone: {
    w: 14,
    h: 10,
    rects: [
      [0xf4ecd0, 8, 1, 6, 5],
      [OUT, 2, 3, 9, 7],
      [OUT, 0, 5, 13, 5],
      [STONE, 1, 6, 11, 3],
      [STONE, 3, 4, 7, 2],
      [STONE_L, 3, 4, 5, 1],
    ],
  },
  chalk: {
    w: 5,
    h: 8,
    rects: [
      [0xf4f4f0, 2, 0, 1, 2],
      [0xf4f4f0, 1, 3, 3, 1],
      [0xf4f4f0, 1, 4, 1, 4],
      [0xf4f4f0, 3, 4, 1, 4],
    ],
  },
  doorstop: {
    w: 11,
    h: 7,
    rects: [
      [OUT, 6, 0, 5, 7],
      [OUT, 3, 2, 8, 5],
      [OUT, 0, 4, 11, 3],
      [STONE, 7, 1, 3, 5],
      [STONE, 4, 3, 6, 3],
      [STONE, 1, 5, 9, 1],
      [STONE_L, 7, 1, 3, 1],
      [STONE_L, 4, 3, 3, 1],
    ],
  },
  cheese: {
    w: 11,
    h: 11,
    rects: [
      [OUT, 3, 0, 5, 11],
      [OUT, 1, 1, 9, 9],
      [OUT, 0, 3, 11, 5],
      [CHEESE, 3, 1, 5, 9],
      [CHEESE, 1, 3, 9, 5],
      [CHEESE, 2, 2, 7, 7],
      [0xb8861c, 3, 3, 2, 2],
      [0xb8861c, 7, 6, 2, 2],
      [0xb8861c, 4, 8, 1, 1],
    ],
  },
  crate: {
    w: 14,
    h: 12,
    rects: [
      ...box(14, 12, WOOD, WOOD_L),
      [OUT, 1, 5, 12, 1],
      [0x4f8a4a, 3, 2, 3, 3],
      [0x4f8a4a, 8, 2, 3, 3],
    ],
  },
  broom: {
    w: 6,
    h: 20,
    rects: [
      [WOOD_L, 2, 0, 2, 14],
      [OUT, 0, 13, 6, 7],
      [0xd8b45a, 1, 14, 4, 6],
    ],
  },
  "jar-garlic": jar(0xf2f0e0),
  "jar-mint": jar(0x4f9a50),
  shelf: { w: 72, h: 4, rects: box(72, 4, WOOD, WOOD_L) },
  hooks: { w: 64, h: 7, rects: hooks },
  apron: {
    w: 8,
    h: 10,
    rects: [...box(8, 10, CREAM), [0xc0504a, 1, 4, 6, 1]],
  },
  lightbar: { w: 92, h: 40, rects: lightbar, flat: true },
  water: {
    w: 24,
    h: 20,
    rects: [
      [0x3f86b0, 0, 0, 24, 20],
      [0x8fd0e8, 0, 0, 24, 2],
    ],
  },
  fish: {
    w: 20,
    h: 12,
    rects: [
      [0xf08a30, 1, 1, 4, 2],
      [0xf08a30, 0, 0, 1, 4],
      [0xf8d060, 11, 5, 4, 2],
      [0xf8d060, 15, 4, 1, 4],
      [0xd8d8e0, 4, 9, 4, 2],
      [0xd8d8e0, 3, 8, 1, 4],
    ],
  },
  chain: {
    w: 3,
    h: 18,
    rects: [0, 3, 6, 9, 12].map((y): Rect => [IRON, 0, y, 3, 2] as Rect),
  },
  rivermarks: {
    w: 8,
    h: 24,
    rects: [
      ...box(8, 24, STONE, STONE_L),
      [OUT, 1, 5, 6, 1],
      [OUT, 1, 8, 4, 1],
      [OUT, 1, 15, 5, 1],
    ],
  },
  bellows: {
    w: 12,
    h: 9,
    rects: [...box(9, 9, WOOD, WOOD_L), [IRON, 9, 4, 3, 2], [OUT, 3, 2, 1, 5]],
  },
  soot: {
    w: 14,
    h: 10,
    rects: [
      [0x1c1a1c, 3, 1, 8, 8],
      [0x2c282c, 0, 3, 6, 6],
      [0x2c282c, 8, 0, 6, 7],
    ],
  },
  lamp: {
    w: 8,
    h: 12,
    rects: [
      [IRON, 2, 0, 4, 2],
      [IRON, 1, 2, 6, 2],
      [FLAME, 2, 4, 4, 5],
      [FLAME_D, 3, 6, 2, 3],
      [IRON, 1, 9, 6, 3],
    ],
  },
  fire: {
    w: 22,
    h: 14,
    rects: [
      [FLAME_D, 1, 8, 20, 6],
      [FLAME_D, 4, 3, 4, 6],
      [FLAME_D, 10, 0, 4, 9],
      [FLAME_D, 16, 4, 3, 5],
      [FLAME, 4, 9, 14, 4],
      [FLAME, 11, 4, 2, 6],
      [FLAME, 5, 6, 2, 4],
    ],
  },
  ladder: {
    w: 12,
    h: 30,
    rects: [
      [WOOD, 1, 0, 2, 30],
      [WOOD, 9, 0, 2, 30],
      ...[4, 10, 16, 22].map((y): Rect => [WOOD_L, 3, y, 6, 2] as Rect),
    ],
  },
  leaf: {
    w: 7,
    h: 8,
    rects: [
      ...box(7, 8, CREAM),
      [0x6a5a48, 2, 2, 3, 1],
      [0x6a5a48, 2, 4, 3, 1],
    ],
  },
  paper: { w: 7, h: 6, rects: [...box(7, 6, CREAM), [IRON, 2, 2, 3, 2]] },
  pencil: {
    w: 7,
    h: 2,
    rects: [
      [0xe0a030, 0, 0, 6, 2],
      [OUT, 6, 0, 1, 2],
    ],
  },
  pegs: { w: 67, h: 20, rects: pegs },
  "hat-red": hat(0xb8443c),
  "hat-blue": hat(0x3c64a8),
  "hat-green": hat(0x4c7c48),
  plates: { w: 386, h: 21, rects: plates, flat: true },
  plate: {
    w: 8,
    h: 4,
    rects: [
      [STONE, 1, 0, 6, 4],
      [0xffffff, 0, 1, 8, 2],
      [STONE_L, 2, 1, 4, 2],
    ],
  },
  spoon: {
    w: 7,
    h: 3,
    rects: [
      [OUT, 0, 0, 3, 3],
      [STONE_L, 1, 1, 1, 1],
      [STONE_L, 3, 1, 4, 1],
    ],
  },
  chair: {
    w: 12,
    h: 14,
    rects: [
      [OUT, 0, 0, 3, 14],
      [WOOD, 1, 1, 1, 12],
      [OUT, 0, 7, 12, 4],
      [WOOD_L, 1, 8, 10, 2],
      [OUT, 9, 11, 2, 3],
    ],
  },
  stool: {
    w: 10,
    h: 8,
    rects: [...box(10, 4, 0xa04038), [OUT, 1, 4, 2, 4], [OUT, 7, 4, 2, 4]],
  },
  bulge: {
    w: 22,
    h: 8,
    rects: [
      [OUT, 4, 0, 14, 1],
      [0xd0584c, 4, 1, 14, 3],
      [0xb8443c, 1, 4, 20, 3],
      [FLAME, 0, 7, 22, 1],
    ],
  },
  walllamp: {
    w: 22,
    h: 24,
    rects: [
      // The glow, then the lamp over it.
      [0x40ffc860, 3, 4, 16, 16],
      [0x40ffc860, 0, 7, 22, 10],
      [0x60ffd870, 6, 7, 10, 10],
      [IRON, 9, 8, 4, 1],
      [FLAME, 8, 9, 6, 6],
      [FLAME_D, 10, 11, 2, 3],
      [IRON, 9, 15, 4, 2],
    ],
  },
  // Heart events, batch two (note 145).
  snail: {
    w: 9,
    h: 7,
    rects: [
      [OUT, 3, 0, 5, 6],
      [0xc08a58, 4, 1, 3, 4],
      [0x7a4a30, 5, 2, 1, 2],
      [0xd8c49a, 0, 4, 3, 2],
      [0xd8c49a, 2, 5, 7, 2],
      [OUT, 0, 2, 1, 2],
    ],
  },
  tinyarch: {
    w: 18,
    h: 7,
    rects: [
      [OUT, 0, 2, 18, 5],
      [OUT, 4, 0, 10, 3],
      [STONE, 1, 3, 16, 3],
      [STONE_L, 5, 1, 8, 2],
      [OUT, 8, 1, 1, 2],
      [0x2a1d18, 5, 4, 8, 3],
    ],
  },
  ledger: {
    w: 12,
    h: 9,
    rects: [
      ...box(12, 9, 0x7a3b32, 0x9c5145),
      [CREAM, 2, 6, 9, 2],
      [0xd8b45a, 3, 2, 5, 1],
    ],
  },
  coins: {
    w: 10,
    h: 6,
    rects: [
      [OUT, 0, 2, 10, 4],
      [OUT, 3, 0, 5, 3],
      [CHEESE, 1, 3, 3, 2],
      [CHEESE, 4, 1, 3, 2],
      [0xb8861c, 5, 4, 4, 1],
    ],
  },
  sprout: {
    w: 9,
    h: 10,
    rects: [
      [0x5f9a48, 4, 2, 1, 4],
      [0x8cc060, 1, 1, 3, 2],
      [0x8cc060, 5, 0, 3, 2],
      [OUT, 1, 5, 7, 5],
      [0xb8683c, 2, 6, 5, 3],
      [0xd08050, 2, 6, 5, 1],
    ],
  },
  pot: {
    w: 14,
    h: 11,
    rects: [
      [OUT, 0, 2, 14, 2],
      [OUT, 1, 3, 12, 8],
      [IRON, 2, 4, 10, 6],
      [0x7a7a84, 3, 4, 2, 5],
      [0xc8804a, 2, 2, 10, 1],
      [OUT, 5, 0, 4, 2],
    ],
  },
  tray: {
    w: 16,
    h: 9,
    rects: [
      [OUT, 0, 6, 16, 3],
      [WOOD_L, 1, 7, 14, 1],
      [CREAM, 2, 3, 5, 3],
      [0xc8804a, 3, 3, 3, 1],
      [CREAM, 9, 3, 5, 3],
      [0xc8804a, 10, 3, 3, 1],
    ],
  },
  hotbar: {
    w: 13,
    h: 4,
    rects: [
      [OUT, 0, 0, 13, 4],
      [IRON, 1, 1, 5, 2],
      [FLAME_D, 6, 1, 3, 2],
      [FLAME, 9, 1, 3, 2],
    ],
  },
  specs: {
    w: 11,
    h: 5,
    rects: [
      [IRON, 0, 0, 5, 5],
      [GLASS, 1, 1, 3, 3],
      [IRON, 6, 0, 5, 5],
      [GLASS, 7, 1, 3, 3],
      [IRON, 5, 1, 1, 1],
    ],
  },
  jamjar: jar(0xa82c4c),
  egg: {
    w: 6,
    h: 7,
    rects: [
      [OUT, 1, 0, 4, 7],
      [OUT, 0, 2, 6, 4],
      [CREAM, 1, 2, 4, 4],
      [0xffffff, 2, 1, 2, 2],
    ],
  },
  melon: {
    w: 13,
    h: 11,
    rects: [
      [OUT, 2, 0, 9, 11],
      [OUT, 0, 2, 13, 7],
      [0x4f8a4a, 1, 3, 11, 5],
      [0x4f8a4a, 3, 1, 7, 9],
      [0x9cc870, 4, 1, 1, 9],
      [0x9cc870, 8, 1, 1, 9],
    ],
  },
  shiny: {
    w: 5,
    h: 5,
    rects: [
      [OUT, 0, 0, 5, 5],
      [FLAME, 1, 1, 3, 3],
      [0xffffff, 1, 1, 1, 1],
    ],
  },
  sword: {
    w: 5,
    h: 18,
    rects: [
      [OUT, 1, 0, 3, 13],
      [STONE_L, 2, 1, 1, 11],
      [OUT, 0, 12, 5, 2],
      [WOOD_L, 2, 13, 1, 5],
    ],
  },
  ribbon: {
    w: 9,
    h: 9,
    rects: [
      [0xc0504a, 0, 0, 4, 3],
      [0xc0504a, 5, 0, 4, 3],
      [0xe07868, 1, 1, 2, 1],
      [0xe07868, 6, 1, 2, 1],
      [0x8c3430, 3, 1, 3, 3],
      [0xc0504a, 2, 4, 2, 5],
      [0xc0504a, 5, 4, 2, 5],
    ],
  },
  bowl: {
    w: 11,
    h: 7,
    rects: [
      [OUT, 0, 2, 11, 3],
      [OUT, 2, 4, 7, 3],
      [CREAM, 1, 3, 9, 1],
      [CREAM, 3, 4, 5, 2],
      [0xf0a050, 2, 0, 3, 3],
      [0xf0b868, 5, 1, 4, 2],
    ],
  },
  // A wild fern, curled and then open (note 145).
  fernbud: {
    w: 9,
    h: 11,
    rects: [
      [OUT, 3, 0, 5, 5],
      [OUT, 3, 4, 3, 7],
      [0x8cc060, 4, 1, 3, 3],
      [OUT, 5, 2, 1, 1],
      [0x8cc060, 4, 4, 1, 6],
      [OUT, 0, 5, 3, 6],
      [0x5f9a48, 1, 6, 1, 4],
    ],
  },
  fern: {
    w: 17,
    h: 14,
    rects: [
      [OUT, 7, 0, 3, 14],
      [OUT, 4, 2, 9, 3],
      [OUT, 2, 5, 13, 3],
      [OUT, 0, 8, 17, 3],
      [0xa8d878, 5, 3, 7, 1],
      [0x8cc060, 3, 6, 11, 1],
      [0xa8d878, 1, 9, 15, 1],
      [0x5f9a48, 8, 1, 1, 12],
    ],
  },
  // Heart events, batch three (note 145). Nobody can say which bird this is.
  bird: {
    w: 11,
    h: 10,
    rects: [
      [OUT, 1, 2, 9, 6],
      [OUT, 0, 0, 6, 5],
      [WOOD_L, 1, 1, 4, 3],
      [WOOD, 2, 3, 7, 4],
      [WOOD_L, 3, 4, 4, 1],
      [OUT, 2, 1, 1, 1],
      [OUT, 3, 8, 1, 2],
      [OUT, 7, 8, 1, 2],
    ],
  },
  // A wren: small, round, and its tail straight up.
  wrenbird: {
    w: 11,
    h: 10,
    rects: [
      [OUT, 8, 0, 3, 6],
      [WOOD, 9, 1, 1, 5],
      [OUT, 2, 2, 7, 6],
      [WOOD_L, 3, 3, 5, 4],
      [WOOD, 5, 3, 4, 2],
      [CREAM, 3, 6, 4, 1],
      [CREAM, 3, 3, 2, 1],
      [OUT, 0, 4, 2, 1],
      [OUT, 3, 4, 1, 1],
      [OUT, 4, 8, 1, 2],
      [OUT, 6, 8, 1, 2],
    ],
  },
  bucket: {
    w: 11,
    h: 11,
    rects: [
      [OUT, 0, 2, 11, 3],
      [OUT, 1, 4, 9, 7],
      [GLASS, 1, 3, 9, 1],
      [WOOD, 2, 5, 7, 5],
      [WOOD_L, 3, 5, 2, 5],
      [IRON, 2, 7, 7, 1],
      [OUT, 3, 0, 5, 1],
      [OUT, 2, 1, 1, 1],
      [OUT, 8, 1, 1, 1],
    ],
  },
  beam: { w: 44, h: 8, rects: box(44, 8, WOOD, WOOD_L) },
  draft: {
    w: 14,
    h: 10,
    rects: [
      ...box(14, 10, CREAM, 0xffffff),
      [0x6a7a9a, 3, 3, 8, 1],
      [0x6a7a9a, 3, 3, 1, 5],
      [0x6a7a9a, 10, 3, 1, 5],
      [0x6a7a9a, 3, 7, 8, 1],
      [FLAME, 6, 4, 2, 2],
    ],
  },
  tin: {
    w: 11,
    h: 9,
    rects: [...box(11, 9, 0x7f9aa8, STONE_L), [OUT, 3, 2, 5, 1]],
  },
  rod: {
    w: 20,
    h: 16,
    rects: Array.from({ length: 10 }, (_, k): Rect => [
      WOOD,
      k * 2,
      14 - Math.round(k * 1.5),
      2,
      2,
    ]),
  },
  bottle: {
    w: 6,
    h: 11,
    rects: [
      [WOOD_L, 2, 0, 2, 2],
      [OUT, 1, 2, 4, 2],
      [OUT, 0, 4, 6, 7],
      [0x5f9a8a, 1, 5, 4, 5],
      [CREAM, 1, 7, 4, 2],
    ],
  },
  rope: {
    w: 12,
    h: 7,
    rects: [
      [OUT, 0, 0, 12, 7],
      [WOOD_L, 1, 1, 10, 5],
      [WOOD, 1, 3, 10, 1],
      [OUT, 4, 2, 4, 2],
    ],
  },
  // A pie that has been forgotten.
  burnt: {
    w: 14,
    h: 11,
    rects: [
      [OUT, 0, 6, 14, 5],
      [0x15100e, 2, 4, 10, 3],
      [IRON, 1, 8, 12, 2],
      [0xb8b2ac, 4, 1, 1, 2],
      [0xb8b2ac, 5, 0, 1, 1],
      [0xb8b2ac, 8, 2, 1, 2],
      [0xb8b2ac, 9, 0, 1, 2],
    ],
  },
  "hat-gold": hat(0xe3c76a),
  "hat-plum": hat(0x8a5fa8),
  "hat-grey": hat(0x8a857c),
  "hat-jester": hat(0x7a4fb5),
  // A tree with room in it for two (Wren's).
  climbtree: {
    w: 60,
    h: 84,
    rects: [
      [OUT, 24, 40, 12, 44],
      [WOOD, 25, 40, 10, 43],
      [WOOD_L, 27, 44, 2, 38],
      [OUT, 20, 80, 20, 4],
      [WOOD, 21, 80, 18, 3],
      [OUT, 8, 6, 44, 46],
      [OUT, 0, 16, 60, 28],
      [OUT, 16, 0, 28, 56],
      [0x3f6a3a, 9, 7, 42, 44],
      [0x3f6a3a, 1, 17, 58, 26],
      [0x3f6a3a, 17, 1, 26, 54],
      [0x558a48, 12, 9, 26, 12],
      [0x558a48, 4, 19, 16, 10],
      [0x558a48, 34, 22, 18, 9],
      [0x74a85c, 20, 4, 12, 5],
      [0x74a85c, 7, 21, 8, 3],
      [0x74a85c, 38, 24, 9, 3],
      [WOOD, 12, 44, 38, 3],
      [WOOD_L, 12, 44, 38, 1],
    ],
  },
  rungs: {
    w: 14,
    h: 40,
    rects: [2, 11, 20, 29, 37].flatMap((y): Rect[] => [
      [OUT, 0, y, 14, 3],
      [WOOD_L, 1, y, 12, 1],
    ]),
  },
  nest: {
    w: 13,
    h: 7,
    rects: [
      [OUT, 0, 1, 13, 4],
      [OUT, 2, 4, 9, 3],
      [WOOD_L, 1, 2, 11, 3],
      [WOOD, 3, 5, 7, 1],
      [OUT, 3, 2, 7, 1],
    ],
  },
  nesteggs: {
    w: 13,
    h: 9,
    rects: [
      [OUT, 0, 3, 13, 4],
      [OUT, 2, 6, 9, 3],
      [WOOD_L, 1, 4, 11, 3],
      [WOOD, 3, 7, 7, 1],
      [CREAM, 2, 1, 3, 3],
      [CREAM, 5, 0, 3, 4],
      [CREAM, 8, 1, 3, 3],
    ],
  },
  chick: {
    w: 8,
    h: 8,
    rects: [
      [OUT, 1, 0, 6, 7],
      [OUT, 0, 2, 8, 4],
      [0xc8a070, 2, 1, 4, 5],
      [CREAM, 2, 4, 4, 2],
      [OUT, 2, 2, 1, 1],
      [FLAME_D, 0, 3, 2, 1],
      [OUT, 3, 7, 1, 1],
      [OUT, 5, 7, 1, 1],
    ],
  },
  boot: {
    w: 11,
    h: 11,
    rects: [
      [OUT, 0, 0, 7, 11],
      [OUT, 5, 5, 6, 6],
      [WOOD, 1, 1, 5, 8],
      [WOOD, 5, 6, 5, 3],
      [WOOD_L, 1, 1, 5, 1],
    ],
  },
  cloth: { w: 12, h: 6, rects: box(12, 6, 0xb04a5a, 0xd88a90) },
  bag: {
    w: 14,
    h: 13,
    rects: [
      [OUT, 4, 0, 6, 2],
      [OUT, 0, 3, 14, 10],
      [0x7a8a5a, 1, 4, 12, 8],
      [0x96a672, 1, 4, 12, 2],
      [WOOD_L, 6, 6, 2, 3],
      [OUT, 3, 1, 1, 3],
      [OUT, 10, 1, 1, 3],
    ],
  },
  apple: {
    w: 7,
    h: 8,
    rects: [
      [OUT, 3, 0, 1, 2],
      [OUT, 0, 2, 7, 5],
      [OUT, 1, 7, 5, 1],
      [0xc0382a, 1, 3, 5, 4],
      [0xe88a70, 2, 3, 1, 1],
    ],
  },
  // One that has been in a bag for a week.
  "apple-old": {
    w: 7,
    h: 8,
    rects: [
      [OUT, 3, 0, 1, 2],
      [OUT, 0, 2, 7, 5],
      [OUT, 1, 7, 5, 1],
      [0x8a5a3c, 1, 3, 5, 4],
      [0x5a3a2a, 3, 4, 2, 2],
    ],
  },
  string: { w: 1, h: 40, rects: [[CREAM, 0, 0, 1, 40]] },
  peach: {
    w: 7,
    h: 8,
    rects: [
      [0x4f9a50, 3, 0, 3, 2],
      [OUT, 0, 2, 7, 5],
      [OUT, 1, 7, 5, 1],
      [0xf0a060, 1, 3, 5, 4],
      [0xf8c890, 2, 3, 2, 1],
    ],
  },
  cake: {
    w: 14,
    h: 10,
    rects: [
      [OUT, 1, 1, 12, 7],
      [0xf4dcc0, 2, 2, 10, 2],
      [0xc88a50, 2, 4, 10, 3],
      [0xc0382a, 6, 0, 2, 2],
      [OUT, 0, 7, 14, 3],
      [CREAM, 1, 8, 12, 1],
    ],
  },
  // A cake inside four sheets of a letter.
  parcelcake: {
    w: 14,
    h: 10,
    rects: [
      ...box(14, 10, CREAM, 0xffffff),
      [0x8a8a96, 2, 3, 6, 1],
      [0x8a8a96, 2, 5, 4, 1],
      [OUT, 9, 1, 1, 8],
      [0xc0504a, 4, 7, 2, 1],
    ],
  },
  cup: {
    w: 8,
    h: 7,
    rects: [
      ...box(6, 7, CREAM, 0x8a5a34),
      [OUT, 6, 2, 2, 1],
      [OUT, 7, 2, 1, 3],
      [OUT, 6, 4, 2, 1],
    ],
  },
  // A drawing of a face, and one of a hat with nobody under it yet.
  sketch: {
    w: 12,
    h: 14,
    rects: [
      ...box(12, 14, CREAM, 0xffffff),
      [0x5a5a66, 4, 3, 4, 1],
      [0x5a5a66, 3, 4, 1, 5],
      [0x5a5a66, 8, 4, 1, 5],
      [0x5a5a66, 4, 9, 4, 1],
      [0x5a5a66, 5, 6, 1, 1],
      [0x5a5a66, 7, 6, 1, 1],
      [0x5a5a66, 5, 8, 2, 1],
    ],
  },
  sketchhat: {
    w: 12,
    h: 14,
    rects: [
      ...box(12, 14, CREAM, 0xffffff),
      [0x5a5a66, 4, 3, 4, 2],
      [0x5a5a66, 2, 5, 8, 1],
    ],
  },
  crumple: {
    w: 7,
    h: 6,
    rects: [
      [OUT, 0, 1, 7, 4],
      [OUT, 1, 0, 5, 6],
      [CREAM, 1, 1, 5, 4],
      [STONE_L, 3, 2, 2, 1],
      [STONE_L, 2, 4, 2, 1],
    ],
  },
  bookstand: {
    w: 14,
    h: 18,
    rects: [
      [OUT, 6, 7, 2, 10],
      [OUT, 3, 16, 8, 2],
      [OUT, 0, 2, 14, 7],
      [CREAM, 1, 3, 6, 5],
      [CREAM, 8, 3, 5, 5],
      [STONE, 2, 5, 4, 1],
      [STONE, 9, 5, 3, 1],
    ],
  },
  openbook: {
    w: 13,
    h: 8,
    rects: [
      [OUT, 0, 1, 13, 7],
      [CREAM, 1, 2, 5, 5],
      [CREAM, 7, 2, 5, 5],
      [STONE, 2, 3, 3, 1],
    ],
  },
  // The wooden head a hat is made on.
  hatblock: {
    w: 9,
    h: 13,
    rects: [
      [OUT, 1, 0, 7, 9],
      [OUT, 0, 2, 9, 5],
      [WOOD_L, 2, 1, 5, 7],
      [WOOD, 6, 2, 1, 5],
      [OUT, 3, 9, 3, 2],
      [OUT, 1, 11, 7, 2],
    ],
  },
  mirror: {
    w: 12,
    h: 24,
    rects: [
      ...box(12, 20, WOOD_L),
      [GLASS, 2, 2, 8, 16],
      [0xe8f4f2, 3, 3, 2, 8],
      [OUT, 1, 20, 2, 4],
      [OUT, 9, 20, 2, 4],
    ],
  },
  // The reeve's chain, off the reeve.
  reevechain: {
    w: 10,
    h: 9,
    rects: [
      [FLAME, 0, 0, 2, 4],
      [FLAME, 8, 0, 2, 4],
      [FLAME, 1, 3, 2, 3],
      [FLAME, 7, 3, 2, 3],
      [OUT, 3, 5, 4, 4],
      [CHEESE, 4, 6, 2, 2],
    ],
  },
  feather: {
    w: 5,
    h: 10,
    rects: [
      [WOOD, 1, 0, 3, 7],
      [CREAM, 2, 1, 1, 9],
    ],
  },
  // Batch five: Hester, Walter, Toby, Rushie, Thalwen and Aldreth.
  bench: {
    w: 26,
    h: 10,
    rects: [
      [OUT, 0, 3, 26, 4],
      [WOOD_L, 1, 4, 24, 2],
      [OUT, 3, 7, 2, 3],
      [OUT, 21, 7, 2, 3],
    ],
  },
  yarn: {
    w: 8,
    h: 7,
    rects: [
      [OUT, 1, 0, 6, 7],
      [OUT, 0, 1, 8, 5],
      [0xb04a5a, 1, 1, 6, 5],
      [0xd88a90, 2, 2, 3, 1],
      [0xd88a90, 3, 4, 3, 1],
    ],
  },
  skein: {
    w: 14,
    h: 6,
    rects: [
      [OUT, 0, 0, 14, 6],
      [0xb04a5a, 1, 1, 12, 4],
      [0xd88a90, 1, 2, 12, 1],
      [OUT, 4, 2, 6, 2],
    ],
  },
  mitten: {
    w: 6,
    h: 7,
    rects: [
      [OUT, 0, 0, 5, 7],
      [OUT, 4, 2, 2, 3],
      [0x5b8fb0, 1, 1, 3, 4],
      [0x5b8fb0, 4, 3, 1, 1],
      [CREAM, 1, 5, 3, 1],
    ],
  },
  knit: {
    w: 16,
    h: 11,
    rects: [
      [OUT, 0, 0, 16, 11],
      [0x5f8a5a, 1, 1, 14, 9],
      [CREAM, 1, 3, 14, 1],
      [CREAM, 1, 7, 14, 1],
      [OUT, 11, 5, 2, 1],
    ],
  },
  groove: {
    w: 14,
    h: 6,
    flat: true,
    rects: [
      [0x6b4a30, 0, 0, 14, 2],
      [0x6b4a30, 0, 4, 14, 2],
    ],
  },
  lure: {
    w: 7,
    h: 6,
    rects: [
      [OUT, 1, 0, 5, 4],
      [FLAME, 2, 1, 3, 2],
      [0xffffff, 2, 1, 1, 1],
      [IRON, 3, 4, 1, 2],
      [IRON, 1, 5, 2, 1],
    ],
  },
  button: {
    w: 5,
    h: 5,
    rects: [
      [OUT, 0, 0, 5, 5],
      [WOOD_L, 1, 1, 3, 3],
      [OUT, 2, 2, 1, 1],
    ],
  },
  beetle: {
    w: 6,
    h: 5,
    rects: [
      [OUT, 1, 0, 4, 5],
      [OUT, 0, 1, 6, 3],
      [0x3fa05a, 1, 1, 2, 3],
      [0x3c6fc0, 3, 1, 2, 3],
    ],
  },
  pie: {
    w: 14,
    h: 8,
    rects: [
      [OUT, 1, 0, 12, 8],
      [OUT, 0, 2, 14, 4],
      [0xd49a4a, 1, 2, 12, 3],
      [0xe8bc70, 3, 1, 8, 2],
      [OUT, 6, 2, 3, 2],
      [IRON, 2, 5, 10, 2],
    ],
  },
  // A shell in shut hands: nobody has seen it.
  shut: {
    w: 7,
    h: 5,
    rects: [
      [OUT, 0, 0, 7, 5],
      [0xe0a888, 1, 1, 5, 3],
      [OUT, 3, 1, 1, 2],
    ],
  },
  letter: {
    w: 9,
    h: 7,
    rects: [
      ...box(9, 7, CREAM),
      [STONE_L, 1, 1, 1, 1],
      [STONE_L, 2, 2, 1, 1],
      [0xc0382a, 6, 1, 2, 2],
      [IRON, 3, 4, 4, 1],
    ],
  },
  barge: {
    w: 34,
    h: 52,
    flat: true,
    rects: [
      [OUT, 6, 0, 22, 52],
      [OUT, 2, 5, 30, 42],
      [WOOD, 7, 2, 20, 48],
      [WOOD, 3, 7, 28, 38],
      [WOOD_L, 5, 9, 24, 34],
      [OUT, 9, 12, 16, 12],
      [0xb8443c, 10, 13, 14, 10],
      [OUT, 9, 27, 16, 13],
      [0x3c64a8, 10, 28, 14, 11],
      [FLAME, 15, 45, 4, 3],
    ],
  },
  tangle: {
    w: 18,
    h: 18,
    rects: [
      [CREAM, 0, 3, 18, 1],
      [CREAM, 1, 7, 16, 1],
      [CREAM, 0, 11, 17, 1],
      [CREAM, 2, 15, 15, 1],
      [CREAM, 4, 1, 1, 14],
      [CREAM, 9, 0, 1, 17],
      [CREAM, 14, 2, 1, 14],
      [CREAM, 16, 12, 2, 6],
    ],
  },
  gull: {
    w: 11,
    h: 9,
    rects: [
      [OUT, 2, 0, 5, 4],
      [OUT, 3, 2, 8, 5],
      [0xffffff, 3, 1, 3, 3],
      [0xffffff, 4, 3, 5, 3],
      [STONE_L, 6, 3, 4, 2],
      [FLAME, 0, 2, 3, 1],
      [OUT, 4, 2, 1, 1],
      [FLAME_D, 5, 7, 1, 2],
      [FLAME_D, 8, 7, 1, 2],
    ],
  },
  boat: {
    w: 44,
    h: 18,
    flat: true,
    rects: [
      [OUT, 4, 0, 36, 18],
      [OUT, 0, 3, 44, 10],
      [WOOD, 1, 4, 42, 8],
      [WOOD, 5, 1, 34, 16],
      [WOOD_L, 7, 3, 30, 8],
      [WOOD, 14, 3, 3, 8],
      [WOOD, 28, 3, 3, 8],
    ],
  },
  seachair: {
    w: 14,
    h: 14,
    rects: [
      [OUT, 11, 0, 3, 14],
      [0x4a7f9a, 12, 1, 1, 12],
      [OUT, 0, 7, 13, 4],
      [0x6aa3bd, 1, 8, 11, 2],
      [OUT, 1, 11, 2, 3],
    ],
  },
  oldchair: {
    w: 14,
    h: 14,
    rects: [
      [OUT, 11, 0, 3, 14],
      [WOOD, 12, 1, 1, 12],
      [OUT, 0, 7, 13, 4],
      [WOOD_L, 1, 8, 11, 2],
      [OUT, 1, 11, 2, 3],
    ],
  },
  teamug: {
    w: 6,
    h: 6,
    rects: [
      [OUT, 0, 0, 5, 6],
      [OUT, 5, 1, 1, 3],
      [GLASS, 1, 1, 3, 4],
      [WOOD, 1, 1, 3, 1],
    ],
  },
  oar: {
    w: 7,
    h: 34,
    rects: [
      [OUT, 0, 0, 7, 12],
      [WOOD_L, 1, 1, 5, 10],
      [OUT, 2, 12, 3, 22],
      [WOOD, 3, 12, 1, 22],
    ],
  },
  rug: {
    w: 56,
    h: 24,
    flat: true,
    rects: [
      [0x5b8fb0, 0, 0, 56, 24],
      [CREAM, 2, 2, 52, 1],
      [CREAM, 2, 21, 52, 1],
    ],
  },
  // A clam standing in a boot: dinner, as Thalwen has understood it.
  clamboot: {
    w: 11,
    h: 15,
    rects: [
      [OUT, 2, 0, 4, 6],
      [0xe8d8b8, 3, 1, 2, 5],
      [OUT, 0, 4, 7, 11],
      [OUT, 5, 9, 6, 6],
      [0x6b4028, 1, 6, 5, 8],
      [0x6b4028, 6, 10, 4, 4],
      [0x8f5a3c, 1, 5, 5, 1],
    ],
  },
  // The beach, slid out over the water: the tide draws back.
  tidesand: {
    w: 48,
    h: 80,
    flat: true,
    rects: [
      [0xb59b6a, 0, 0, 48, 80],
      [0xffffff, 46, 0, 2, 80],
      [0xffffff, 44, 14, 2, 12],
      [0xffffff, 44, 48, 2, 16],
    ],
  },
  tidebowl: {
    w: 12,
    h: 7,
    rects: [
      [OUT, 0, 0, 12, 4],
      [OUT, 2, 4, 8, 3],
      [0x5b9fb0, 1, 1, 10, 2],
      [0x8fd0d8, 2, 1, 5, 1],
      [0x5b9fb0, 3, 3, 6, 3],
    ],
  },
  trunk: {
    w: 22,
    h: 15,
    rects: [
      [OUT, 0, 1, 22, 14],
      [OUT, 1, 0, 20, 2],
      [0x3f7480, 1, 2, 20, 12],
      [0x5b9fb0, 1, 2, 20, 3],
      [OUT, 0, 6, 22, 1],
      [FLAME, 10, 5, 3, 4],
    ],
  },
  curtainbundle: {
    w: 14,
    h: 7,
    rects: [
      [OUT, 0, 0, 14, 7],
      [0x6fb8c4, 1, 1, 12, 5],
      [0xa8dce0, 2, 2, 8, 1],
      [0x4a8c9c, 3, 4, 9, 1],
    ],
  },
  curtain: {
    w: 36,
    h: 28,
    rects: [
      [WOOD, 0, 0, 36, 2],
      [0x6fb8c4, 1, 2, 34, 25],
      ...[4, 11, 18, 25, 31].flatMap((x): Rect[] => [
        [0xa8dce0, x, 2, 2, 25],
        [0x4a8c9c, x + 3, 2, 1, 25],
      ]),
    ],
  },
  post: {
    w: 4,
    h: 32,
    rects: [
      [OUT, 0, 0, 4, 32],
      [WOOD, 1, 1, 2, 30],
    ],
  },
  seacup: {
    w: 7,
    h: 7,
    rects: [
      [OUT, 0, 0, 7, 4],
      [OUT, 1, 4, 5, 3],
      [0xf0d8dc, 1, 1, 5, 3],
      [0xd8a8b4, 2, 4, 3, 2],
    ],
  },
  postbag: {
    w: 16,
    h: 14,
    rects: [
      [OUT, 5, 0, 6, 2],
      [OUT, 0, 2, 16, 12],
      [0x8a6a3e, 1, 3, 14, 10],
      [0xb08a55, 1, 3, 14, 4],
      [FLAME, 7, 6, 2, 3],
      [CREAM, 3, 1, 4, 2],
    ],
  },
  potato: {
    w: 7,
    h: 6,
    rects: [
      [OUT, 1, 0, 5, 6],
      [OUT, 0, 1, 7, 4],
      [0xc09a5c, 1, 1, 5, 4],
      [0xe0c088, 2, 1, 2, 1],
    ],
  },
  omelette: {
    w: 14,
    h: 6,
    rects: [
      [OUT, 0, 1, 14, 5],
      [0xffffff, 1, 2, 12, 3],
      [CHEESE, 3, 1, 8, 3],
      [CREAM, 7, 0, 1, 1],
    ],
  },
  omelettelit: {
    w: 14,
    h: 13,
    rects: [
      [OUT, 0, 8, 14, 5],
      [0xffffff, 1, 9, 12, 3],
      [CHEESE, 3, 8, 8, 3],
      [CREAM, 6, 4, 2, 4],
      [FLAME_D, 5, 1, 4, 3],
      [FLAME, 6, 0, 2, 3],
    ],
  },
  hook: {
    w: 20,
    h: 18,
    rects: [
      [OUT, 0, 0, 20, 8],
      [CREAM, 1, 1, 18, 6],
      ...[3, 7, 11, 15].map((x): Rect => [IRON, x, 3, 2, 2]),
      [IRON, 9, 9, 2, 7],
      [IRON, 9, 15, 5, 2],
      [IRON, 13, 13, 1, 3],
    ],
  },
};

/** The climbing tree is the valley's own oak of the season, with a stout limb out to each side
 *  at the height a climber sits. */
function climbTree(scene: Phaser.Scene, season: string): string | undefined {
  const key = `story-prop-climbtree-${season}`;
  if (scene.textures.exists(key)) return key;
  const oak = `tree-oak-grown-${season}`;
  const bare = "story-prop-climbbranch-winter";
  const limb =
    season === "winter" && scene.textures.exists(bare)
      ? bare
      : "story-prop-climbbranch";
  if (!scene.textures.exists(oak) || !scene.textures.exists(limb)) return;
  const canvas = scene.textures.createCanvas(key, 80, 84);
  if (!canvas) return;
  canvas.drawFrame(oak, undefined, 16, 4);
  canvas.context.save();
  canvas.context.scale(-1, 1); // the same limb, turned to the left
  canvas.drawFrame(limb, undefined, -42, 41);
  canvas.context.restore();
  canvas.drawFrame(limb, undefined, 38, 41);
  canvas.refresh();
  return key;
}

/** A kind named `item:<id>` is that item's own picture, as the pack shows it. */
const ITEM = "item:";
const ITEM_KIND: Kind = { w: 16, h: 16, rects: [] };

export const propKind = (kind: string): Kind | undefined =>
  kind.startsWith(ITEM)
    ? itemById(kind.slice(ITEM.length)) && ITEM_KIND
    : PROP_KINDS[kind];

/** The texture of a prop kind, drawn the first time it is asked for. */
export function propTexture(
  scene: Phaser.Scene,
  kind: string,
  season?: string,
): string {
  if (kind.startsWith(ITEM))
    return iconKey(kind.slice(ITEM.length)) ?? "__MISSING";
  if (kind === "climbtree") {
    const tree = climbTree(scene, season ?? "spring");
    if (tree) return tree;
  }
  if (season === "winter" && scene.textures.exists(`story-prop-${kind}-winter`))
    return `story-prop-${kind}-winter`;
  const key = `story-prop-${kind}`;
  if (scene.textures.exists(key)) return key;
  // A lamp lit again on the hall's wall is the hall's own lamp.
  if (kind === "walllamp" && scene.textures.exists("int-kingdom-lamp-lit"))
    return "int-kingdom-lamp-lit";
  const def = PROP_KINDS[kind]!;
  const g = scene.make.graphics({ x: 0, y: 0 }, false);
  const alpha = kind === "lightbar" ? 0.38 : kind === "water" ? 0.75 : 1;
  for (const [colour, x, y, w, h] of def.rects) {
    // A colour above 0xffffff carries its own alpha in the top byte.
    g.fillStyle(
      colour % 0x1000000,
      colour >= 0x1000000 ? (colour >>> 24) / 255 : alpha,
    );
    g.fillRect(x, y, w, h);
  }
  g.generateTexture(key, def.w, def.h);
  g.destroy();
  return key;
}
