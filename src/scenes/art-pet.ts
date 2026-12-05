import type Phaser from "phaser";
import { lookTones, recolourPixels } from "../core/body";
import { PET_COATS, type PetCoat, type PetKind } from "../core/look";

/** The composited pet sheet: one kind in one coat, frames named like `down-0`, `sit-right`, `sleep-0`. */
export const PET_SHEET_KEY = "pet-sheet";
export const BOWL_KEY = "pet-bowl";
const CELL = 16;
const COLS = 4;
const ROWS = 5;

interface PetSheetMeta {
  names: string[];
  ramp?: string;
  tones?: string[];
}

const metas = import.meta.glob<PetSheetMeta>("/art/pets/*/pet-*.json", {
  import: "default",
  eager: true,
});

const drawn = new WeakMap<Phaser.Textures.TextureManager, string>();

/** Composite the chosen kind and coat into `pet-sheet` (cached; redrawn in place when the choice changes). */
export function paintPet(
  scene: Phaser.Scene,
  pet: { kind: PetKind; coat: PetCoat },
): void {
  const textures = scene.textures;
  const sig = `${pet.kind}:${pet.coat}`;
  if (drawn.get(textures) === sig && textures.exists(PET_SHEET_KEY)) return;
  const meta = metas[`/art/pets/${pet.kind}/pet-${pet.kind}.json`];
  if (!meta) return;
  const exists = textures.exists(PET_SHEET_KEY);
  const sheet = exists
    ? (textures.get(PET_SHEET_KEY) as Phaser.Textures.CanvasTexture)
    : textures.createCanvas(PET_SHEET_KEY, CELL * COLS, CELL * ROWS);
  if (!sheet) return;
  drawn.set(textures, sig);
  const ctx = sheet.getContext();
  ctx.clearRect(0, 0, sheet.width, sheet.height);
  const scratch = document.createElement("canvas");
  scratch.width = CELL;
  scratch.height = CELL;
  const sc = scratch.getContext("2d", { willReadFrequently: true })!;
  const coat = PET_COATS[pet.kind][pet.coat];
  meta.names.forEach((name, i) => {
    const key = name;
    const x = (i % COLS) * CELL;
    const y = Math.floor(i / COLS) * CELL;
    if (!exists)
      sheet.add(name.replace(`pet-${pet.kind}-`, ""), 0, x, y, CELL, CELL);
    if (!textures.exists(key)) return;
    sc.clearRect(0, 0, CELL, CELL);
    sc.drawImage(textures.get(key).getSourceImage() as CanvasImageSource, 0, 0);
    if (meta.ramp && meta.tones?.length === 6) {
      const data = sc.getImageData(0, 0, CELL, CELL);
      recolourPixels(data.data, meta.tones, lookTones(coat, meta.ramp));
      sc.putImageData(data, 0, 0);
    }
    ctx.drawImage(scratch, x, y);
  });
  sheet.refresh();
}

/** The water bowl: two 16 by 16 frames, `empty` and `full`, painted in code (placeholder). */
export function paintBowl(scene: Phaser.Scene): void {
  if (scene.textures.exists(BOWL_KEY)) return;
  const tex = scene.textures.createCanvas(BOWL_KEY, CELL * 2, CELL);
  if (!tex) return;
  const c = tex.getContext();
  for (const [i, full] of [false, true].entries()) {
    const x = i * CELL;
    c.fillStyle = "#6a4a30";
    c.fillRect(x + 3, 10, 10, 4);
    c.fillRect(x + 4, 14, 8, 1);
    c.fillStyle = "#8a6a45";
    c.fillRect(x + 3, 9, 10, 1);
    c.fillStyle = full ? "#6fb4e0" : "#3e2c1c";
    c.fillRect(x + 4, 10, 8, 2);
    if (full) {
      c.fillStyle = "#bfe4f6";
      c.fillRect(x + 5, 10, 3, 1);
    }
  }
  tex.add("empty", 0, 0, 0, CELL, CELL);
  tex.add("full", 0, CELL, 0, CELL, CELL);
  tex.refresh();
}
