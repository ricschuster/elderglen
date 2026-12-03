import type Phaser from "phaser";
import {
  addPrint,
  clodAt,
  clodsFor,
  PRINT_STRIDE,
  printAlpha,
  printAt,
  type Clod,
  type Print,
} from "../core/soilwear";
import { DEPTH } from "./depth";
import { SOIL_SHEETS, soilLayerOf } from "./soil-layer";

/** The ramp colours of one soil sheet: its darkest, then lit, of the colours that fill it. */
interface Ramp {
  dark: number;
  lit: number;
}

const FALLBACK: Ramp = { dark: 0x4a3426, lit: 0x7a5a3c };

/** Read a soil sheet's own colours: the darkest and lightest of its most common ones. */
function rampOf(scene: Phaser.Scene, prefix: string): Ramp {
  try {
    const src = scene.textures
      .get(prefix + "full")
      .getSourceImage() as CanvasImageSource & {
      width: number;
      height: number;
    };
    const c = document.createElement("canvas");
    c.width = src.width;
    c.height = src.height;
    const ctx = c.getContext("2d")!;
    ctx.drawImage(src, 0, 0);
    const d = ctx.getImageData(0, 0, c.width, c.height).data;
    const count = new Map<number, number>();
    for (let i = 0; i < d.length; i += 4) {
      if (d[i + 3]! < 255) continue;
      const k = (d[i]! << 16) | (d[i + 1]! << 8) | d[i + 2]!;
      count.set(k, (count.get(k) ?? 0) + 1);
    }
    const lum = (k: number) =>
      0.3 * (k >> 16) + 0.59 * ((k >> 8) & 255) + 0.11 * (k & 255);
    const top = [...count]
      .sort((a, b) => b[1] - a[1])
      .slice(0, 6)
      .map((e) => e[0]);
    if (top.length < 2) return FALLBACK;
    top.sort((a, b) => lum(a) - lum(b));
    return { dark: top[0]!, lit: top[top.length - 1]! };
  } catch {
    return FALLBACK;
  }
}

/** The colour with each channel scaled by `f` (under 1 darker, over 1 lighter). */
const darker = (k: number, f: number): number => {
  const ch = (v: number) => Math.min(255, Math.round(v * f));
  return (ch(k >> 16) << 16) | (ch((k >> 8) & 255) << 8) | ch(k & 255);
};

interface Thrown {
  tx: number;
  ty: number;
  at: number;
  clods: Clod[];
}

/**
 * Tilled soil wear (note 119 step 12.16): clods hop out of a tile the hoe breaks, and
 * the player's steps over dug beds leave paired prints. Drawn on one Graphics, just over
 * the soil layer and under crops and the player, only while the glimpse soil layer is up.
 * Passing effects: nothing is saved.
 */
export class SoilWear {
  private readonly gfx: Phaser.GameObjects.Graphics;
  private thrown: Thrown[] = [];
  private prints: Print[] = [];
  private ramp?: { prefix: string; dry: Ramp; wet: Ramp };
  private walked = 0;
  private steps = 0;
  private drawn = false;

  constructor(
    private readonly scene: Phaser.Scene,
    private readonly ts: number,
    ignore: (g: Phaser.GameObjects.Graphics) => void,
  ) {
    this.gfx = scene.add.graphics().setDepth(DEPTH.decal - 0.25);
    ignore(this.gfx);
  }

  get alive(): boolean {
    return this.gfx.active;
  }

  private colours() {
    // The live soil layer's sheets: the season's (step 12.11), so the colours follow it.
    const sheets = soilLayerOf(this.scene)?.sheets ?? SOIL_SHEETS;
    if (this.ramp?.prefix !== sheets.tilled)
      this.ramp = {
        prefix: sheets.tilled,
        dry: rampOf(this.scene, sheets.tilled),
        wet: rampOf(this.scene, sheets.wet),
      };
    return this.ramp;
  }

  /** The hoe broke tile (tx, ty) at `now`. */
  hoe(tx: number, ty: number, now: number): void {
    this.thrown.push({
      tx,
      ty,
      at: now,
      clods: clodsFor(tx, ty, now, this.ts),
    });
  }

  /**
   * The player moved `moved` px to (x, y), feet position, facing the unit step (fx, fy),
   * on a tilled tile (`wet`: watered) or not (`on` false).
   */
  walk(
    moved: number,
    x: number,
    y: number,
    fx: number,
    fy: number,
    on: boolean,
    now: number,
  ): void {
    if (!on) {
      this.walked = 0;
      return;
    }
    this.walked += moved;
    if (this.walked < PRINT_STRIDE) return;
    this.walked = 0;
    this.prints = addPrint(
      this.prints,
      printAt(x, y, fx, fy, this.steps++, now),
      now,
    );
  }

  /** Is the tile at world pixel (x, y) wet: the prints take their colour from it. */
  private tint: (x: number, y: number) => boolean = () => false;
  setWetness(f: (x: number, y: number) => boolean): void {
    this.tint = f;
  }

  update(now: number): void {
    this.thrown = this.thrown.filter((t) => now - t.at < 3000);
    this.prints = this.prints.filter((p) => now - p.born < p.life);
    if (!this.thrown.length && !this.prints.length) {
      if (this.drawn) this.gfx.clear();
      this.drawn = false;
      return;
    }
    const { dry, wet } = this.colours();
    const g = this.gfx;
    g.clear();
    this.drawn = true;
    for (const p of this.prints) {
      const isWet = this.tint(p.x + 1, p.y + 1);
      g.fillStyle(darker((isWet ? wet : dry).dark, 0.75), printAlpha(p, now));
      g.fillRect(p.x, p.y, p.w, p.h);
    }
    for (const t of this.thrown) {
      for (const c of t.clods) {
        const at = clodAt(c, now - t.at);
        if (!at) continue;
        // A step off the sheet's own tones, or the clods vanish into the bed they sit on.
        g.fillStyle(
          c.dark ? darker(dry.dark, 0.55) : darker(dry.lit, 1.5),
          at.alpha,
        );
        g.fillRect(
          t.tx * this.ts + at.x,
          t.ty * this.ts + at.y,
          c.size,
          c.size,
        );
      }
    }
  }

  clear(): void {
    this.thrown = [];
    this.prints = [];
    this.walked = 0;
    if (this.drawn) this.gfx.clear();
    this.drawn = false;
  }
}
