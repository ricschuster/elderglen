/**
 * The game boxes' cabinets in the world (notes 157 and 171): the inn and the farm draw every
 * box from this one list. A cabinet's frames are its furniture piece's own (`<id>-0` first),
 * from `scripts/art/export_lantern.py`.
 */
import { CART_BOX } from "../core/cartbox";
import { LANTERN_BOX } from "../core/lanternbox";
import type { MachineLoop } from "../core/machineloop";

/** A box's frame, the key of its furniture piece's own picture. */
export const boxFrameKey = (id: string, frame: number) => `${id}-${frame}`;

export interface BoxCabinet {
  /** The furniture piece and the inn's service kind. */
  id: string;
  loop: MachineLoop;
  key: (frame: number) => string;
  /** The light round the screen: one ring's fill, added over the picture. */
  glow: string;
}

const cabinet = (id: string, glow: string): BoxCabinet => ({
  id,
  loop: {
    order: [0, 1, 2, 3, 4, 5],
    durs: [180, 180, 180, 180, 180, 180],
    frames: 6,
    cellWidth: 32,
    particles: null,
  },
  key: (frame) => boxFrameKey(id, frame),
  glow,
});

export const BOX_CABINETS: readonly BoxCabinet[] = [
  // Warm candle amber.
  cabinet(LANTERN_BOX, "rgba(255,176,56,0.11)"),
  // Pale daylight blue, weaker.
  cabinet(CART_BOX, "rgba(150,200,255,0.07)"),
];

export const boxCabinet = (id: string): BoxCabinet | undefined =>
  BOX_CABINETS.find((b) => b.id === id);
