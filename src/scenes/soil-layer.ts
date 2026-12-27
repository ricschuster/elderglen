import type Phaser from "phaser";
import {
  placeGroundAt,
  type HasGround,
  type PlacedPiece,
  type Spot,
} from "../core/dualgrid";
import { grassBesideBeds, SoilBeds, type BedPlot } from "../core/soilbeds";
import { DEPTH } from "./depth";
import { mapCanvas } from "./mapart";

/** The sheets the live soil is drawn from, by the key prefix of their pieces. */
export const SOIL_SHEETS = {
  tilled: "ground-tilled-spring-",
  wet: "ground-wet-spring-",
  tilledLip: "ground-tilled-lip-spring-",
  wetLip: "ground-wet-lip-spring-",
} as const;

/** Laid over the wet sheet. */
const WET = "rgba(22, 14, 30, 0.3)";

/** The grass the ground painter drew, so the soil layer can lay the same fringe over its beds. */
export interface GrassOver {
  has: HasGround;
  grass: ReadonlySet<string>;
  shade: ReadonlySet<string>;
  grassPrefix: string;
  shadePrefix: string;
  /** The ground's grass tone zones (note 119 step 10.2), laid on the fringe alike. */
  tones?: GrassToner;
}

/** Recolours a rectangle (map pixels) of a map sized canvas by the grass tone zones. */
export type GrassToner = (
  ctx: CanvasRenderingContext2D,
  left: number,
  top: number,
  w: number,
  h: number,
) => void;

/**
 * Tilled soil, dry and wet, as a live dual grid layer (note 116, note 119 step 6 part B):
 * one canvas over the painted ground, under the plots' fertilizer and crops. `sync` takes
 * the plots as they are and redraws only the spots `SoilBeds` lists, around the cells
 * that were hoed, watered, dried or cleared. Each spot owns one 16 px square of the
 * canvas (pieces sit on spots, a tile apart), so a spot is cleared and drawn again on its
 * own: the dry bed, the wet bed over it, then, where grass meets the bed, the soil one
 * step down under the grass shade mask (the lip) and the grass pieces again on top, so
 * the fringe hangs over the bed as it does over field earth. A bed hoed on grass (note
 * 119 step 9) takes its cells out of the grass, so the fringe rings it; when the bed is
 * cleared the spot is cleared and the painted ground, grass or earth, shows again.
 */
export class SoilLayer {
  private readonly beds: SoilBeds;
  private readonly ctx: CanvasRenderingContext2D;
  private readonly texture: Phaser.Textures.CanvasTexture;
  private readonly scratch: CanvasRenderingContext2D;
  private readonly mask: CanvasRenderingContext2D;
  readonly image: Phaser.GameObjects.Image;

  constructor(
    private readonly scene: Phaser.Scene,
    private readonly width: number,
    private readonly height: number,
    private readonly ts: number,
    private readonly pieces: Record<keyof typeof SOIL_SHEETS, Set<string>>,
    /** The season's sheet prefixes (`SOIL_SHEETS` mapped by `glimpseSheets`, step 12.11). */
    readonly sheets: Record<keyof typeof SOIL_SHEETS, string>,
    private readonly grass: GrassOver,
  ) {
    this.beds = new SoilBeds(width, height);
    this.texture = mapCanvas(scene, width * ts, height * ts);
    this.ctx = this.texture.getContext();
    this.ctx.imageSmoothingEnabled = false;
    const small = () => {
      const c = document.createElement("canvas");
      c.width = ts;
      c.height = ts;
      const ctx = c.getContext("2d")!;
      ctx.imageSmoothingEnabled = false;
      return ctx;
    };
    this.scratch = small();
    this.mask = small();
    // Over the painted map layers, under the decals drawn on a plot (fertilizer).
    this.image = scene.add
      .image(0, 0, this.texture)
      .setOrigin(0)
      .setDepth(DEPTH.decal - 0.5);
  }

  /** Take the plots as they are now and redraw the spots that changed. */
  sync(plots: Iterable<BedPlot>): void {
    const spots = this.beds.update(plots);
    if (!spots.length) return;
    this.redraw(spots);
    this.texture.refresh();
  }

  private redraw(spots: readonly Spot[]): void {
    const { width, height, ts, ctx, pieces, beds } = this;
    const tilled: HasGround = (x, y) => beds.tilled(x, y);
    const wet: HasGround = (x, y) => beds.wet(x, y);
    // Straight pieces only: a hoed tile shows as a whole square of soil and an unhoed one
    // as grass, the fringe only softening the edge (no diagonal across a bed's corner).
    const at = (has: HasGround, ground: string, cells: ReadonlySet<string>) =>
      group(
        placeGroundAt(width, height, has, ground, cells, spots, true),
        width,
      );
    const dry = at(tilled, "tilled", pieces.tilled);
    const damp = at(wet, "wet", pieces.wet);
    const grass = at(
      grassBesideBeds(this.grass.has, beds),
      "grass",
      this.grass.grass,
    );
    for (const s of spots) {
      const k = s.y * (width + 1) + s.x;
      const left = s.x * ts - ts / 2;
      const top = s.y * ts - ts / 2;
      ctx.clearRect(left, top, ts, ts);
      const d = dry.get(k);
      if (!d) continue; // no soil at this spot: the painted ground shows
      const w = damp.get(k);
      this.draw(ctx, d, this.sheets.tilled, left, top);
      if (w) {
        const wetOne = this.scratch;
        wetOne.globalCompositeOperation = "source-over";
        wetOne.clearRect(0, 0, ts, ts);
        this.draw(wetOne, w, this.sheets.wet, 0, 0);
        this.soak(wetOne);
        ctx.drawImage(wetOne.canvas, left, top);
      }
      const g = grass.get(k);
      if (!g) continue;
      // The lip: the soil one step down, kept only under the grass shade pieces.
      const sc = this.scratch;
      const mk = this.mask;
      sc.globalCompositeOperation = "source-over";
      sc.clearRect(0, 0, ts, ts);
      mk.clearRect(0, 0, ts, ts);
      this.draw(sc, d, this.sheets.tilledLip, 0, 0, pieces.tilledLip);
      if (w) this.draw(sc, w, this.sheets.wetLip, 0, 0, pieces.wetLip);
      if (w) this.soak(sc);
      this.draw(mk, g, this.grass.shadePrefix, 0, 0, this.grass.shade);
      sc.globalCompositeOperation = "destination-in";
      sc.drawImage(mk.canvas, 0, 0);
      sc.globalCompositeOperation = "source-over";
      ctx.drawImage(sc.canvas, left, top);
      this.draw(ctx, g, this.grass.grassPrefix, left, top);
      this.grass.tones?.(ctx, left, top, ts, ts);
    }
  }

  /** Wet soil a step darker and cooler than its sheet: seven new players could not tell it from dry (note 148). */
  private soak(ctx: CanvasRenderingContext2D): void {
    ctx.globalCompositeOperation = "source-atop";
    ctx.fillStyle = WET;
    ctx.fillRect(0, 0, this.ts, this.ts);
    ctx.globalCompositeOperation = "source-over";
  }

  private draw(
    ctx: CanvasRenderingContext2D,
    names: readonly string[],
    prefix: string,
    left: number,
    top: number,
    has?: ReadonlySet<string>,
  ): void {
    for (const name of names) {
      if (has && !has.has(name)) continue;
      const source = this.scene.textures
        .get(prefix + name)
        .getSourceImage() as CanvasImageSource;
      ctx.drawImage(source, left, top);
    }
  }

  /** Every soil sheet gave its pieces (`full` at least), so the layer can draw. */
  static ready(pieces: Record<keyof typeof SOIL_SHEETS, Set<string>>): boolean {
    return Object.values(pieces).every((p) => p.has("full"));
  }
}

/** Placed pieces by spot index (y * (width + 1) + x), in draw order. */
function group(
  placed: readonly PlacedPiece[],
  width: number,
): Map<number, string[]> {
  const out = new Map<number, string[]>();
  for (const p of placed) {
    const k = p.y * (width + 1) + p.x;
    const names = out.get(k);
    if (names) names.push(p.name);
    else out.set(k, [p.name]);
  }
  return out;
}

/** The live soil layer of a scene's current map, when the glimpse ground drew it. */
const layers = new WeakMap<Phaser.Scene, SoilLayer>();

export function soilLayerOf(scene: Phaser.Scene): SoilLayer | undefined {
  return layers.get(scene);
}

export function setSoilLayer(
  scene: Phaser.Scene,
  layer: SoilLayer | undefined,
): void {
  if (layer) layers.set(scene, layer);
  else layers.delete(scene);
}
