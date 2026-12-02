/**
 * The tilled soil beds as a live dual grid layer (note 116 "Tilled soil is drawn live",
 * note 119 step 6 part B). A bed keeps the soil it last drew, cell by cell, and on each
 * update says which spots changed: the spots around each cell that was hoed, watered,
 * dried or cleared (`spotsNear`), not the whole map. Free of Phaser and the DOM.
 */
import { spotsNear, type HasGround, type Spot } from "./dualgrid";

/** A cell's soil: none, tilled and dry, or tilled and watered. */
export const SOIL = { none: 0, dry: 1, wet: 2 } as const;

/** A tilled plot on the map, as the bed reads it. */
export interface BedPlot {
  x: number;
  y: number;
  wet: boolean;
}

/** The soil of every map cell, row by row; plots off the map are left out. */
export function soilCells(
  width: number,
  height: number,
  plots: Iterable<BedPlot>,
): Uint8Array {
  const out = new Uint8Array(width * height);
  for (const p of plots)
    if (p.x >= 0 && p.y >= 0 && p.x < width && p.y < height)
      out[p.y * width + p.x] = p.wet ? SOIL.wet : SOIL.dry;
  return out;
}

/** The cells whose soil differs between two maps of the same size, in rows. */
export function changedCells(
  before: Uint8Array,
  after: Uint8Array,
  width: number,
): Spot[] {
  const out: Spot[] = [];
  for (let i = 0; i < after.length; i++)
    if (before[i] !== after[i])
      out.push({ x: i % width, y: Math.floor(i / width) });
  return out;
}

/** One map's soil beds: what was drawn last, and the spots to redraw after a change. */
export class SoilBeds {
  private cells: Uint8Array;

  constructor(
    readonly width: number,
    readonly height: number,
  ) {
    this.cells = new Uint8Array(width * height);
  }

  /** Whether a cell is tilled (dry or wet), as of the last update. */
  tilled(x: number, y: number): boolean {
    return this.cells[y * this.width + x] !== SOIL.none;
  }

  /** Whether a cell is watered, as of the last update. */
  wet(x: number, y: number): boolean {
    return this.cells[y * this.width + x] === SOIL.wet;
  }

  /**
   * Take the plots as they are now; returns the spots whose pieces may differ from the
   * last update (none when nothing changed).
   */
  update(plots: Iterable<BedPlot>): Spot[] {
    const next = soilCells(this.width, this.height, plots);
    const changed = changedCells(this.cells, next, this.width);
    this.cells = next;
    return changed.length ? spotsNear(changed, this.width, this.height) : [];
  }
}

/**
 * The grass that hangs over the beds (note 119 step 9): the map's grass, less the cells
 * that are tilled. Grass tills, so a bed may lie on a grass cell; the fringe is laid round
 * the bed and not over it. Once the bed is gone the cell is grass again, as the map has it.
 */
export function grassBesideBeds(grass: HasGround, beds: SoilBeds): HasGround {
  return (x, y) => grass(x, y) && !beds.tilled(x, y);
}
