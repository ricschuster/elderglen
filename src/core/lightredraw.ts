/**
 * Says whether the light map must be refilled (note 129): what was last drawn is remembered
 * in one reused number array, so the per frame test allocates nothing.
 */

/** A light as the light map draws it (the parts of `Glow` that reach the picture). */
export interface DrawnLight {
  x: number;
  y: number;
  radius: number;
  worn?: boolean;
}

export class LightRedraw {
  private map = "";
  private readonly drawn: number[] = [];
  private valid = false;

  /** Forget what was drawn: the texture is new, was hidden or lost its contents. */
  invalidate(): void {
    this.valid = false;
  }

  /**
   * True when the picture for these inputs differs from the last one asked about; they are
   * then remembered, so the caller must draw when told to.
   */
  changed(
    map: string,
    ox: number,
    oy: number,
    width: number,
    height: number,
    colour: number,
    lights: readonly DrawnLight[],
  ): boolean {
    const d = this.drawn;
    const length = 5 + lights.length * 4;
    let same = this.valid && this.map === map && d.length === length;
    const put = (i: number, v: number) => {
      if (d[i] !== v) {
        d[i] = v;
        same = false;
      }
    };
    put(0, ox);
    put(1, oy);
    put(2, width);
    put(3, height);
    put(4, colour);
    let i = 5;
    for (const l of lights) {
      put(i++, l.x);
      put(i++, l.y);
      put(i++, l.radius);
      put(i++, l.worn ? 1 : 0);
    }
    d.length = length;
    this.map = map;
    this.valid = true;
    return !same;
  }
}
