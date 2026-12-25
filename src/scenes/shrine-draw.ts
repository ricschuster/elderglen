import type Phaser from "phaser";
import { stoneLook } from "../core/shrine";
import type { Shrine } from "../core/shrine";
import type { MachineLoop } from "../core/machineloop";
import type { Season } from "../core/calendar";

/**
 * The ancestors' shrine as pictures (note 83, comment G27 of note 146): the sunk ring, the
 * family stone and the four candle stands, from art/story/shrine-*.png. The farm and the
 * evaluation's panel lay out the same pictures.
 */
export const RING_KEY = (season: Season): string => `shrine-ring-${season}`;
export const stoneKey = (shrine: Shrine, day: number, season: Season): string =>
  `shrine-${stoneLook(shrine, day)}-${season}`;
export const standKey = (i: number, lit: boolean, season: Season): string =>
  `shrine-stand-${i + 1}${lit ? "-lit" : ""}-${season}`;
export const flameKey = (n: number): string => `shrine-flame-${n}`;

/** The flame's foot on each stand, in art pixels from the stand's bottom centre: its wick. */
export const WICKS = [
  { x: -0.5, y: -22 },
  { x: 0.5, y: -20 },
  { x: -0.5, y: -21 },
  { x: 0.5, y: -18 },
] as const;

/** The flame's play, uneven on purpose; each stand starts at its own point of it. */
export const FLAME_LOOP: MachineLoop = {
  frames: 4,
  order: [0, 2, 1, 3, 0, 3],
  durs: [210, 135, 165, 120, 180, 145],
  cellWidth: 9,
  particles: null,
};

/** Whether the shrine's sheets are loaded. */
export const hasShrineArt = (scene: Phaser.Scene, season: Season): boolean =>
  scene.textures.exists(RING_KEY(season));
