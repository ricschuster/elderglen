import type Phaser from "phaser";

/**
 * A small glint now and then on each wild thing that can be picked (note 148): the ground is full of flowers that are
 * only there to look at, and a new player spent half a day among them looking for a daffodil.
 */

/** Each thing glints once in this time, at a moment of its own. */
const EVERY_MS = 2400;
const LASTS_MS = 900;
const LIGHT = 0xfffbe0;
/** Round the light, so it shows on a pale flower as well as on grass. */
const INK = 0x3a2430;

/** How long the arms are, in pixels, over the glint's life. */
const ARMS = [1, 2, 3, 3, 2, 1];

export function drawGlints(
  g: Phaser.GameObjects.Graphics,
  things: Iterable<{ x: number; y: number }>,
  view: Phaser.Geom.Rectangle,
  ts: number,
  now: number,
): void {
  g.clear();
  for (const { x, y } of things) {
    const at = (now + ((x * 73 + y * 151) % 24) * 100) % EVERY_MS;
    if (at >= LASTS_MS) continue;
    // Over the thing's top right corner, clear of its own colours.
    const px = x * ts + 14;
    const py = y * ts + 1;
    if (!view.contains(px, py)) continue;
    const arm = ARMS[Math.floor((at / LASTS_MS) * ARMS.length)]!;
    const plus = (long: number, wide: number) => {
      g.fillRect(px - long, py - wide, long * 2 + 1, wide * 2 + 1);
      g.fillRect(px - wide, py - long, wide * 2 + 1, long * 2 + 1);
    };
    g.fillStyle(INK, 0.55);
    plus(arm + 1, 1);
    g.fillStyle(LIGHT, 1);
    plus(arm, 0);
    if (arm > 2) g.fillRect(px - 1, py - 1, 3, 3);
  }
}
