import Phaser from "phaser";

/**
 * Cracks on a rock that has been struck and still stands (note 148, player 25): one swing at a geode showed nothing,
 * and the player took it for a thing the pickaxe does not work. Dots of one dark colour, on the 16 by 16 of a tile.
 */
const INK = "#1c1016";
const LIGHT = "#f0e4cc";
/** From the top down, a jagged line; the second stage adds two branches. */
const FIRST = [
  [8, 4],
  [7, 5],
  [7, 6],
  [8, 7],
  [9, 8],
  [8, 9],
  [8, 10],
] as const;
const SECOND = [
  [6, 7],
  [5, 8],
  [4, 8],
  [10, 8],
  [11, 9],
  [11, 10],
  [7, 11],
  [7, 12],
] as const;

/** The crack picture for a rock struck `hits` times, or undefined for a whole one. */
export function rockCrackKey(
  scene: Phaser.Scene,
  hits: number,
): string | undefined {
  if (hits < 1) return undefined;
  const stage = Math.min(hits, 2);
  const key = `rock-crack-${stage}`;
  if (scene.textures.exists(key)) return key;
  const t = scene.textures.createCanvas(key, 16, 16)!;
  const c = t.getContext();
  const dots = stage === 1 ? FIRST : [...FIRST, ...SECOND];
  c.fillStyle = LIGHT;
  for (const [x, y] of dots) c.fillRect(x + 1, y, 1, 1);
  c.fillStyle = INK;
  for (const [x, y] of dots) c.fillRect(x, y, 1, 1);
  t.refresh();
  return key;
}
