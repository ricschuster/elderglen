import { hasGlimpseArt } from "../core/artseason";
import type Phaser from "phaser";
import {
  CROP_LOOK_STAGES,
  CROP_SETS,
  cropLookKey,
  cropSetOf,
  cropStageKey,
  cropTintKey,
  ripeCropKey,
  ripeRamp,
  tintStepOf,
} from "../core/croplook";
import { dateOf } from "../core/calendar";
import { isFarmMap } from "../core/farmtypes";
import type { FarmScene } from "./FarmScene";

/**
 * The season whose generic crop pictures draw (note 119 steps 11.4 and 12.2): on a farm map's
 * outdoor beds in spring, when the crops sheet gave every stage and every tint mask.
 * Otherwise undefined and the painted placeholders draw (the greenhouse, other maps
 * and seasons, or "Glimpse art off").
 */
export function cropLooks(farm: FarmScene): string | undefined {
  if (!isFarmMap(farm.mapId) || farm.map.indoors) return undefined;
  const season = dateOf(farm.state.day.clock.day).season;
  if (!hasGlimpseArt(season)) return undefined;
  const t = farm.textures;
  for (const set of CROP_SETS) {
    if (!t.exists(cropTintKey(set, season))) return undefined;
    for (let s = 0; s < CROP_LOOK_STAGES; s++)
      if (!t.exists(cropStageKey(set, s, false, season))) return undefined;
  }
  return season;
}

/**
 * The key to draw for a crop at a stage, making its tinted ripe picture the first time
 * it is asked for: the set's ripe picture with every pixel under the mask swapped for
 * the same step of the crop's ramp. Only those pixels change, so the leaves and the
 * outline stay as drawn.
 */
export function cropLook(
  scene: Phaser.Scene,
  id: string,
  stage: number,
  wet: boolean,
  season: string,
): string {
  const key = cropLookKey(id, stage, wet, season);
  if (stage < CROP_LOOK_STAGES - 1 || scene.textures.exists(key)) return key;
  const set = cropSetOf(id);
  const base = scene.textures
    .get(cropStageKey(set, CROP_LOOK_STAGES - 1, false, season))
    .getSourceImage() as HTMLCanvasElement | HTMLImageElement;
  const mask = scene.textures.get(cropTintKey(set, season)).getSourceImage() as
    HTMLCanvasElement | HTMLImageElement;
  const { width: w, height: h } = base;
  const out = scene.textures.createCanvas(ripeCropKey(id, season), w, h);
  if (!out) return cropStageKey(set, CROP_LOOK_STAGES - 1, false, season);
  const ctx = out.getContext();
  ctx.drawImage(base, 0, 0);
  const pic = ctx.getImageData(0, 0, w, h);
  const m = document.createElement("canvas");
  m.width = w;
  m.height = h;
  const mctx = m.getContext("2d");
  if (mctx) {
    mctx.drawImage(mask, 0, 0);
    const bits = mctx.getImageData(0, 0, w, h).data;
    const ramp = ripeRamp(id);
    for (let i = 0; i < bits.length; i += 4) {
      if (bits[i + 3]! < 128) continue;
      const [r, g, b] = ramp[tintStepOf(bits[i]!)]!;
      pic.data[i] = r;
      pic.data[i + 1] = g;
      pic.data[i + 2] = b;
    }
    ctx.putImageData(pic, 0, 0);
  }
  out.refresh();
  return key;
}
