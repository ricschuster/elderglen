/**
 * The heart ribbons (note 143): each is worn as the straw hat with its band in the
 * ribbon's own colour, and has its own icon in `art/items/items-ribbons`.
 */
import type Phaser from "phaser";
import { lookTones, recolourPixels } from "../core/body";
import hats from "../content/hats.json";

/** The band colours of the drawn hat (`art-source/people/hat.png`), darker first. */
const BAND = ["#6b0f2b", "#941b2f"];

/** Only hats: the kelp ribbon is a fish and the faded ribbon an artifact. */
const HAT_IDS: ReadonlySet<string> = new Set(hats.map((h) => h.id));

/** A ribbon given at 10 hearts, not the other hats (the Parade Ribbon is a hat of its own). */
export const isGiftRibbon = (hatId: string) =>
  hatId.endsWith("-ribbon") && hatId !== "parade-ribbon" && HAT_IDS.has(hatId);

/**
 * The texture of a hat cell with the band in `color`, made once per ribbon and cell. The
 * straw keeps its own colours, so the sprite must not be tinted.
 */
export function ribbonHatKey(
  scene: Phaser.Scene,
  hatId: string,
  color: string,
  cellKey: string,
): string {
  const key = `${hatId}-${cellKey}`;
  if (scene.textures.exists(key)) return key;
  if (!scene.textures.exists(cellKey)) return cellKey;
  const src = scene.textures.get(cellKey).getSourceImage() as HTMLCanvasElement;
  const tex = scene.textures.createCanvas(key, src.width, src.height);
  if (!tex) return cellKey;
  const ctx = tex.getContext();
  ctx.drawImage(src, 0, 0);
  const data = ctx.getImageData(0, 0, src.width, src.height);
  const tones = lookTones(color, undefined);
  recolourPixels(data.data, BAND, [tones[2]!, tones[3]!]);
  ctx.putImageData(data, 0, 0);
  tex.refresh();
  return key;
}
