// A redraw of the map keeps the pictures that did not change (note 150, play comment 18).
// Making and destroying two thousand sprites on each clock tick held frames up. Instead
// the last pass's images wait here; where the pass asks for the same picture at the same
// place, that image is set back to a new one's state and handed out again. The draw code
// then dresses it as it would a new image, so the result is the same either way.

/** Which kept image answers a call: the picture and the place it is asked for at. */
export const spriteSignature = (x: number, y: number, key: string): string =>
  `${key}|${x}|${y}`;

export class SpritePool<T> {
  private readonly kept = new Map<string, T[]>();

  /** Holds `item` for the next pass under its signature. */
  keep(signature: string, item: T): void {
    const list = this.kept.get(signature);
    if (list) list.push(item);
    else this.kept.set(signature, [item]);
  }

  /** An item kept under `signature`, first kept first, or nothing. */
  take(signature: string): T | undefined {
    return this.kept.get(signature)?.shift();
  }

  /** The items nobody took, last kept first; the pool is empty after. */
  drain(): T[] {
    const left = [...this.kept.values()].flat().reverse();
    this.kept.clear();
    return left;
  }
}
