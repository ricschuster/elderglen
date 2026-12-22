import Phaser from "phaser";
import type { BridgeState } from "../core/bridge";
import { DEPTH } from "./depth";
import type { MapArtEnv } from "./mapart";

/**
 * Hearthwell's east bridge (note 144), a stand-in drawn as rectangles for the art pass:
 * stumps at each bank while broken, the whole arch with one stone out of the north
 * parapet once mended, and whole after that. It lies flat under the figures, over
 * rows 61 to 63 of the river.
 */

/** The picture's top left in map pixels: half a tile onto the near bank. */
const LEFT = 108 * 16 + 8;
const TOP = 60 * 16 + 2;
const W = 11 * 16;
const H = 100;
/** The deck's rows inside the picture: tiles 61 to 63. */
const DECK_TOP = 14;
const DECK_H = 48;
/** The stone Marl sets: its place in the north parapet, at the crown (map pixels). */
export const GAP = { x: 113 * 16 + 8, y: 61 * 16 } as const;

const OUT = 0x2a1d18;
const STONE = 0x9a948e;
const STONE_L = 0xc2bcb4;
const STONE_D = 0x6e6862;
const EARTH = 0xc89a66;
const EARTH_D = 0xab7d4e;
const HOLE = 0x16242c;

/** A run of stone blocks `h` high from `from` to `to`, joints `shift` along. */
function course(
  g: Phaser.GameObjects.Graphics,
  from: number,
  to: number,
  y: number,
  h: number,
  shift: number,
): void {
  g.fillStyle(OUT).fillRect(from, y, to - from, h);
  for (let x = from - shift; x < to; x += 14) {
    const a = Math.max(from + 1, x + 1);
    const b = Math.min(to - 1, x + 14);
    if (b <= a) continue;
    g.fillStyle(STONE).fillRect(a, y + 1, b - a, h - 2);
    g.fillStyle(STONE_L).fillRect(a, y + 1, b - a, 2);
    g.fillStyle(STONE_D).fillRect(a, y + h - 3, b - a, 2);
  }
}

/** The deck, parapets and wall from column `from` to `to`. */
function span(g: Phaser.GameObjects.Graphics, from: number, to: number): void {
  g.fillStyle(EARTH).fillRect(from, DECK_TOP, to - from, DECK_H);
  g.fillStyle(EARTH_D);
  for (let x = from + 3; x < to - 3; x += 11)
    g.fillRect(x, DECK_TOP + 6 + ((x * 7) % 34), 4, 2);
  course(g, from, to, 2, 13, 0);
  course(g, from, to, DECK_TOP + DECK_H, 11, 7);
  for (let row = 0; row < 3; row++)
    course(g, from, to, DECK_TOP + DECK_H + 11 + row * 8, 9, row % 2 ? 0 : 7);
}

/** The arch under the span, dark water showing through. */
function arch(g: Phaser.GameObjects.Graphics): void {
  const foot = H;
  for (let i = 0; i < 2; i++) {
    g.fillStyle(i ? HOLE : STONE_L).fillEllipse(
      W / 2,
      foot,
      i ? 84 : 96,
      i ? 44 : 56,
    );
  }
}

function paint(g: Phaser.GameObjects.Graphics, state: BridgeState): void {
  if (state === "broken") {
    span(g, 0, 40);
    span(g, W - 34, W);
    // Ragged ends, and what fell lying in the river.
    g.fillStyle(STONE_D);
    for (let y = 6; y < H - 12; y += 9) {
      g.fillRect(40, y, 3 + ((y * 5) % 9), 6);
      g.fillRect(W - 34 - 3 - ((y * 3) % 8), y + 3, 10, 6);
    }
    for (const [x, y, w] of [
      [62, 70, 14],
      [88, 82, 10],
      [106, 62, 12],
    ] as const) {
      g.fillStyle(OUT).fillRect(x, y, w, 9);
      g.fillStyle(STONE).fillRect(x + 1, y + 1, w - 2, 6);
    }
    return;
  }
  span(g, 0, W);
  arch(g);
  if (state === "mended")
    g.fillStyle(HOLE).fillRect(GAP.x - 7 - LEFT, 2, 14, 13);
}

export function paintEastBridge(env: MapArtEnv, state: BridgeState): void {
  const key = `east-bridge-${state}`;
  const { scene } = env;
  if (!scene.textures.exists(key)) {
    const g = scene.make.graphics({ x: 0, y: 0 }, false);
    paint(g, state);
    g.generateTexture(key, W, H);
    g.destroy();
  }
  env.add(
    scene.add
      .image(LEFT, TOP, key)
      .setOrigin(0, 0)
      .setDepth(DEPTH.decal + 1),
  );
}
