import type Phaser from "phaser";
import { animalSheet, type Animal } from "../core/animals";
import { lookTones, recolourPixels } from "../core/body";
import coats from "../content/animal-coats.json";

/**
 * The farm animals (note 140 A4a): one cached canvas texture per (sheet, coat), `animal-<sheet>-<coat>`,
 * painted on demand from the exported `art/animals/<sheet>/animal-<sheet>` sheet with the coat on the
 * `wool` ramp. Frames: `down-0..3`, `right-0..3`, `up-0..3` (left is `setFlipX`), `graze-down-0/1`,
 * `graze-right-0/1`, `sleep-0/1`. Sheets: `<species>`, `<species>-young`, `sheep-shorn`.
 */
const COLS = 4;
const ROWS = 5;

interface AnimalSheetMeta {
  cell: [number, number];
  names: string[];
  ramp?: string;
  tones?: string[];
}

const metas = import.meta.glob<AnimalSheetMeta>(
  "/art/animals/*/animal-*.json",
  { import: "default", eager: true },
);

const COATS = coats as Record<string, string[]>;

/** The cell edge of an animal sheet: 16 for the coop animals, 32 for the barn animals. */
export function animalCell(sheet: string): number {
  return metas[`/art/animals/${sheet}/animal-${sheet}.json`]?.cell[0] ?? 16;
}

/** The texture key for a sheet in a coat (a bad coat wraps). Painted if not yet. */
export function animalSheetTexture(
  scene: Phaser.Scene,
  sheet: string,
  coat: number,
): string {
  const list = COATS[sheet] ?? [];
  const n = Math.max(list.length, 1);
  const c = ((Math.floor(coat) % n) + n) % n;
  const key = `animal-${sheet}-${c}`;
  const textures = scene.textures;
  if (textures.exists(key)) return key;
  const meta = metas[`/art/animals/${sheet}/animal-${sheet}.json`];
  if (!meta) return key;
  const cell = meta.cell[0];
  const tex = textures.createCanvas(key, cell * COLS, cell * ROWS);
  if (!tex) return key;
  const ctx = tex.getContext();
  const scratch = document.createElement("canvas");
  scratch.width = cell;
  scratch.height = cell;
  const sc = scratch.getContext("2d", { willReadFrequently: true })!;
  const base = list[c];
  meta.names.forEach((name, i) => {
    const x = (i % COLS) * cell;
    const y = Math.floor(i / COLS) * cell;
    tex.add(name.replace(`animal-${sheet}-`, ""), 0, x, y, cell, cell);
    if (!textures.exists(name)) return;
    sc.clearRect(0, 0, cell, cell);
    sc.drawImage(
      textures.get(name).getSourceImage() as CanvasImageSource,
      0,
      0,
    );
    if (base && meta.ramp && meta.tones?.length === 6) {
      const data = sc.getImageData(0, 0, cell, cell);
      recolourPixels(data.data, meta.tones, lookTones(base, meta.ramp));
      sc.putImageData(data, 0, 0);
    }
    ctx.drawImage(scratch, x, y);
  });
  tex.refresh();
  return key;
}

/** The texture key for an animal as it looks now (young, shorn, its coat). Frames as above. */
export function animalTexture(scene: Phaser.Scene, a: Animal): string {
  return animalSheetTexture(scene, animalSheet(a), a.coat);
}
