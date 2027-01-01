import type Phaser from "phaser";

/**
 * The hall mark (note 148, ruling 6): a tiny village hall, gold roof and
 * pale pillars on a dark badge, so it reads over any picture, in the top left
 * corner of a slot. Counts sit bottom right, so the two never meet.
 */

const KEY = "hall-mark";
/** `o` the dark badge, `r` the roof, `w` the pillars. */
const ROWS = [
  ".ooooooooo.",
  "ooooorooooo",
  "ooorrrrrooo",
  "orrrrrrrrro",
  "ooooooooooo",
  "oowowowowoo",
  "oowowowowoo",
  "owwwwwwwwwo",
  ".ooooooooo.",
];
const INKS: Record<string, string> = {
  o: "#2b1a12",
  r: "#f2b32e",
  w: "#fff0c4",
};

export function hallMarkKey(scene: Phaser.Scene): string {
  if (!scene.textures.exists(KEY)) {
    const tex = scene.textures.createCanvas(KEY, ROWS[0]!.length, ROWS.length)!;
    const ctx = tex.getContext();
    ROWS.forEach((row, y) =>
      [...row].forEach((c, x) => {
        const ink = INKS[c];
        if (!ink) return;
        ctx.fillStyle = ink;
        ctx.fillRect(x, y, 1, 1);
      }),
    );
    tex.refresh();
  }
  return KEY;
}

/** The mark's scale for a slot this many units wide. */
export const markScale = (slot: number): number => (slot >= 56 ? 2 : 1.5);

/** The mark, hidden, for a slot that may need it. Place it at the slot's top left. */
export function hallMark(
  scene: Phaser.Scene,
  x: number,
  y: number,
  slot: number,
): Phaser.GameObjects.Image {
  return scene.add
    .image(x + 2, y + 2, hallMarkKey(scene))
    .setOrigin(0)
    .setScale(markScale(slot))
    .setVisible(false);
}
