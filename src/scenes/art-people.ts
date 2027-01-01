import Phaser from "phaser";
import { artSources, paintCanvas } from "./art-sheets";

/**
 * The player's default colours, the villager texture key and the worn-hat shape (drawn in
 * code). The people themselves are the layered bodies in `art-body.ts`.
 */

export interface PersonLook {
  skin: string;
  hair: string;
  /** Main top colour. */
  shirt: string;
  /** Apron, vest, dress or collar colour, by outfit. */
  accent: string;
  pants: string;
  /** The trousers under a skirt worn in `pants`. */
  legs?: string;
  boots: string;
  /** Eye colour (the eye layer of the shared bodies). */
  eyes?: string;
  style: "short" | "long" | "bun" | "spiky" | "ponytail" | "bald";
  outfit: "shirt" | "apron" | "dress" | "vest" | "overalls";
  build?: "normal" | "broad" | "short";
  beard?: boolean;
  /** Boots up to the knee instead of trousers over the boots. */
  tallBoots?: boolean;
}

/** The villager's composited texture (16 frames of 16 by 36, see `paintVillagers`). */
export function villagerKey(id: string): string {
  return `villager-${id}`;
}

/** The frame of a villager texture that stands still facing the viewer. */
export const VILLAGER_IDLE_FRAME = "down-0";

/** The colours of the original player (the default look's art colours). */
export const PLAYER_LOOK: PersonLook = {
  skin: "#f0c8a0",
  hair: "#6a4426",
  shirt: "#3f6fb8",
  accent: "#e8e2d0",
  pants: "#5a4a3a",
  boots: "#4a3a2a",
  eyes: "#3a5a8a",
  style: "short",
  outfit: "shirt",
};

/** A small hat shape, painted in light greys so setTint gives it its colour. */
export const HAT_KEY = "hat-shape";

const HAT_ROWS = [
  "....oooo....",
  "...oWWLMo...",
  "...oWLMDo...",
  "..oWLLLMDo..",
  "..oBbbbbBo..",
  "ooWWLLLLMMDo",
  "oDMMMMMMMDDo",
  ".oooooooooo.",
];
const HAT_COLOURS: Record<string, string> = {
  o: "#2a2a2a",
  W: "#ffffff",
  L: "#e4e4e4",
  M: "#c4c4c4",
  D: "#9a9a9a",
  B: "#4a4a4a",
  b: "#626262",
};

function paintHat(scene: Phaser.Scene): void {
  if (scene.textures.exists(HAT_KEY) && !artSources.fromSheet(HAT_KEY))
    scene.textures.remove(HAT_KEY);
  const t = paintCanvas(scene, HAT_KEY, 12, HAT_ROWS.length);
  const c = t.getContext();
  HAT_ROWS.forEach((row, y) =>
    [...row].forEach((ch, x) => {
      const col = HAT_COLOURS[ch];
      if (!col) return;
      c.fillStyle = col;
      c.fillRect(x, y, 1, 1);
    }),
  );
  t.refresh();
}

export function paintPeople(scene: Phaser.Scene): void {
  paintHat(scene);
}
