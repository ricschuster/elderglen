// The beach ring on the farm (note 113): toadstools edged with shells. A stand-in drawn in code until the art
// pass.
import type Phaser from "phaser";

/** Draw the ring around a tile's middle; it lies flat, under everyone. */
export function drawRing(
  scene: Phaser.Scene,
  tile: { x: number; y: number },
  ts: number,
): Phaser.GameObjects.Graphics {
  const cx = (tile.x + 0.5) * ts;
  const cy = (tile.y + 0.5) * ts;
  const g = scene.add.graphics().setDepth(0.5);
  g.fillStyle(0x2e4a26, 0.35).fillEllipse(cx, cy, ts * 2.6, ts * 2.2);
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2;
    const x = Math.round(cx + Math.cos(a) * ts * 1.3);
    const y = Math.round(cy + Math.sin(a) * ts * 1.1);
    if (i % 2) {
      // A shell between each two toadstools.
      g.fillStyle(0x2a1d18).fillRect(x - 3, y - 2, 6, 4);
      g.fillStyle(0xf1e6c8).fillRect(x - 2, y - 1, 4, 2);
      continue;
    }
    g.fillStyle(0x2a1d18).fillRect(x - 4, y - 5, 8, 5);
    g.fillRect(x - 2, y - 1, 4, 4);
    g.fillStyle(0xc0392f).fillRect(x - 3, y - 4, 6, 3);
    g.fillStyle(0xf1e6c8)
      .fillRect(x - 1, y - 1, 2, 3)
      .fillRect(x - 2, y - 3, 1, 1)
      .fillRect(x + 1, y - 4, 1, 1);
  }
  return g;
}
