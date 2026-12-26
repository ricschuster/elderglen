/**
 * A large picture put together from thousands of small strips (note 147 E5). A canvas call for
 * each strip is slow, so they are copied as plain numbers into square blocks, and only the blocks
 * that hold something are drawn. A pixel is one number, red in the lowest byte, as `ImageData` has
 * it. Pure: no DOM.
 */

/** Pixels of a picture, row by row. */
export interface Pixels {
  data: Uint32Array;
  width: number;
}

export const BLOCK = 128;

export class PixelBlocks {
  /** Each used block by its number: `row * columns + column`. */
  readonly blocks = new Map<number, Uint32Array>();
  readonly columns: number;

  constructor(
    readonly width: number,
    readonly height: number,
  ) {
    this.columns = Math.ceil(width / BLOCK);
  }

  private block(bx: number, by: number): Uint32Array {
    const key = by * this.columns + bx;
    let block = this.blocks.get(key);
    if (!block) this.blocks.set(key, (block = new Uint32Array(BLOCK * BLOCK)));
    return block;
  }

  /** Copy a part of a picture; its clear pixels leave what is there. `flip` mirrors the part. */
  blit(
    from: Pixels,
    sx: number,
    sy: number,
    w: number,
    h: number,
    dx: number,
    dy: number,
    flip = false,
  ): void {
    const { data, width } = from;
    const step = flip ? -1 : 1;
    const x0 = Math.max(0, dx);
    const x1 = Math.min(this.width, dx + w);
    const y0 = Math.max(0, dy);
    const y1 = Math.min(this.height, dy + h);
    // Most strips are narrow and tall: block by block across, then row by row.
    for (let left = x0; left < x1;) {
      const bx = Math.floor(left / BLOCK);
      const right = Math.min(x1, (bx + 1) * BLOCK);
      const first = flip ? sx + w - 1 - (left - dx) : sx + left - dx;
      let row = -1;
      let block: Uint32Array | undefined;
      for (let y = y0; y < y1; y++) {
        const by = Math.floor(y / BLOCK);
        if (by !== row || !block) block = this.block(bx, (row = by));
        let s = (sy + y - dy) * width + first;
        let d = (y - by * BLOCK) * BLOCK + left - bx * BLOCK;
        for (let x = left; x < right; x++, s += step, d++) {
          const v = data[s]!;
          if (v >>> 24) block[d] = v;
        }
      }
      left = right;
    }
  }

  /** Lay a clear tone (alpha from 0 to 1) over a box; on an empty pixel it stays a clear tone. */
  shade(
    tone: readonly [number, number, number, number],
    x: number,
    y: number,
    w: number,
    h: number,
  ): void {
    const [r, g, b, a] = tone;
    const clear =
      ((Math.round(a * 255) << 24) | (b << 16) | (g << 8) | r) >>> 0;
    const mix = (v: number, to: number) => Math.round(v + (to - v) * a);
    const x1 = Math.min(this.width, x + w);
    const y1 = Math.min(this.height, y + h);
    let column = -1;
    let row = -1;
    let block: Uint32Array | undefined;
    for (let py = Math.max(0, y); py < y1; py++) {
      const by = Math.floor(py / BLOCK);
      for (let px = Math.max(0, x); px < x1; px++) {
        const bx = Math.floor(px / BLOCK);
        if (bx !== column || by !== row || !block)
          block = this.block((column = bx), (row = by));
        const d = (py - by * BLOCK) * BLOCK + px - bx * BLOCK;
        const v = block[d]!;
        if (v === 0) block[d] = clear;
        else if (v >>> 24 === 255)
          block[d] =
            ((255 << 24) |
              (mix((v >>> 16) & 255, b) << 16) |
              (mix((v >>> 8) & 255, g) << 8) |
              mix(v & 255, r)) >>>
            0;
      }
    }
  }
}
