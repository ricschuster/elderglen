import Phaser from "phaser";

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
  handcart: {
    w: 26,
    h: 16,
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
  pegs: { w: 66, h: 16, rects: pegs },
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
};

/** The texture of a prop kind, drawn the first time it is asked for. */
export function propTexture(scene: Phaser.Scene, kind: string): string {
  const key = `story-prop-${kind}`;
  if (scene.textures.exists(key)) return key;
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
