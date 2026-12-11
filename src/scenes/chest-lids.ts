import type Phaser from "phaser";
import { lidFrame, lidKeys, LID_TOTAL } from "../core/chestlid";
import { glimpseArtOff } from "./art-sheets";
import type { FarmScene } from "./FarmScene";

// The lid swing of placed chests (note 115, ID7g): the chest in the world swings open while its
// screen is up, and back shut when it closes. A painted chest is two pictures in step: the paint
// layer tinted with the colour, and the trim layer on top untinted.

/** The camp chest has no tile of its own in the lid state: one is up at a time. */
export const CAMP_CHEST = "camp";

/** Which chest's lid last moved: open while its screen is up, closing after. */
export interface ChestLidState {
  key: string;
  open: boolean;
  since: number;
}

/** A chest drawn on the scene: its body picture, and the trim picture when it is painted. */
export interface ChestDraw {
  key: string;
  id: string;
  base: Phaser.GameObjects.Image;
  trim?: Phaser.GameObjects.Image;
  frame: number;
}

export const chestLidKey = (map: string, x: number, y: number): string =>
  `${map}:${x},${y}`;

/** The frame this chest should show now: its lid state, or closed. */
function targetFrame(farm: FarmScene, key: string, now: number): number {
  const lid = farm.chestLid;
  if (!lid || lid.key !== key) return 0;
  return lidFrame(lid.open, now - lid.since);
}

/** Show a frame: the painted pair of layers, or the whole still, as the sheet allows. */
function show(farm: FarmScene, d: ChestDraw, frame: number): void {
  const k = lidKeys(d.id, frame);
  const painted = d.trim !== undefined;
  const body = painted ? k.paint : k.still;
  if (!farm.textures.exists(body) || (painted && !farm.textures.exists(k.trim)))
    return;
  d.base.setTexture(body);
  d.trim?.setTexture(k.trim);
  d.frame = frame;
}

/**
 * Draws a chest at its tile: painted with its two layers where the sheet has them (else the
 * whole still tinted, as before), at the frame its lid is in now.
 */
export function drawChest(
  farm: FarmScene,
  key: string,
  id: string,
  colour: number | undefined,
  put: (texture: string) => Phaser.GameObjects.Image,
  still: string,
): ChestDraw {
  const layers =
    colour !== undefined &&
    !glimpseArtOff() &&
    farm.textures.exists(lidKeys(id, 0).paint) &&
    farm.textures.exists(lidKeys(id, 0).trim);
  const base = put(layers ? lidKeys(id, 0).paint : still);
  const d: ChestDraw = { key, id, base, frame: 0 };
  if (layers) {
    base.setTint(colour);
    d.trim = put(lidKeys(id, 0).trim);
    d.trim.setDepth(base.depth + 0.01);
  } else if (colour !== undefined) base.setTint(colour);
  if (!glimpseArtOff()) {
    farm.chestDraws.push(d);
    const f = targetFrame(farm, key, performance.now());
    if (f !== 0 && (layers || farm.textures.exists(lidKeys(id, f).still))) {
      if (layers) show(farm, d, f);
      else base.setTexture(lidKeys(id, f).still);
      d.frame = f;
    }
  }
  return d;
}

/** Per frame: move every drawn chest's lid to the frame its state asks for. */
export function updateChestLids(farm: FarmScene, now: number): void {
  const lid = farm.chestLid;
  if (!lid) return;
  for (const d of farm.chestDraws) {
    const f = targetFrame(farm, d.key, now);
    if (f === d.frame) continue;
    if (d.trim) show(farm, d, f);
    else if (farm.textures.exists(lidKeys(d.id, f).still)) {
      d.base.setTexture(lidKeys(d.id, f).still);
      d.frame = f;
    }
  }
  // Closed again: the state is spent.
  if (!lid.open && now - lid.since >= LID_TOTAL) farm.chestLid = undefined;
}

/** A chest's screen opened (or closed): start its lid moving. */
export function setChestLid(farm: FarmScene, key: string, open: boolean): void {
  farm.chestLid = { key, open, since: performance.now() };
  updateChestLids(farm, farm.chestLid.since);
}
