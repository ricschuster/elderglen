/**
 * A small session cache for the map painter's slow, pure steps (note 128, MC2). The
 * painted ground of a map is the same every time for the same map cells, so the steps
 * that depend only on those cells (the grass tone zones, the meadow clumps) are
 * remembered under a key that holds everything the step reads. A change to the cells
 * (the farm's edits, the hall restored, a house tier that moves a layer) gives a new key
 * and so a new entry; nothing is ever served for a picture it was not made for, and no
 * explicit invalidation is needed. The cache is bounded: the oldest entries go first.
 * Free of Phaser and the DOM.
 */

import { finish, type Work } from "./work";

/** A memory bound: at most `max` entries, the least recently used dropped first. */
export class Memo<T> {
  private readonly entries = new Map<string, T>();
  hits = 0;
  misses = 0;

  constructor(
    readonly max: number,
    private readonly copy: (value: T) => T = (v) => v,
  ) {}

  /**
   * The value for `key`, made by `make` on the first ask. A copy is returned, so a caller
   * that changes its result cannot change what the next caller gets.
   */
  get(key: string, make: () => T): T {
    const have = this.entries.get(key);
    if (have !== undefined) {
      this.hits++;
      this.entries.delete(key);
      this.entries.set(key, have);
      return this.copy(have);
    }
    this.misses++;
    const value = make();
    this.entries.set(key, this.copy(value));
    while (this.entries.size > this.max)
      this.entries.delete(this.entries.keys().next().value as string);
    return value;
  }

  /** `get` for a value that is made a little at a time. */
  *work(key: string, make: () => Work<T>): Work<T> {
    if (!this.entries.has(key)) {
      const value = yield* make();
      return this.get(key, () => value);
    }
    return this.get(key, () => finish(make()));
  }

  get size(): number {
    return this.entries.size;
  }

  clear(): void {
    this.entries.clear();
  }
}

/** Two 32 bit FNV-1a passes over the bytes of a typed array, as a string key. */
export function hashBytes(data: ArrayBufferView): string {
  const bytes = new Uint8Array(data.buffer, data.byteOffset, data.byteLength);
  let a = 0x811c9dc5;
  let b = 0x01000193 ^ bytes.length;
  for (let i = 0; i < bytes.length; i++) {
    a = Math.imul(a ^ bytes[i]!, 0x01000193);
    b = Math.imul(b + bytes[i]!, 0x85ebca6b) ^ (b >>> 15);
  }
  return `${bytes.length}:${(a >>> 0).toString(36)}${(b >>> 0).toString(36)}`;
}

/** Every cell of a width by height map as a character per cell: one bit for each predicate. */
export function cellsKey(
  width: number,
  height: number,
  ...cells: readonly (((x: number, y: number) => boolean) | undefined)[]
): string {
  const out: string[] = [`${width}x${height}`];
  const row: string[] = [];
  for (let y = 0; y < height; y++) {
    row.length = 0;
    for (let x = 0; x < width; x++) {
      let bits = 0;
      for (let k = 0; k < cells.length; k++)
        if (cells[k]?.(x, y)) bits |= 1 << k;
      row.push(bits.toString(16));
    }
    out.push(row.join(""));
  }
  return out.join("|");
}

/** The caches of the map painter, so a test (or a save reload) can drop them all. */
const all: Memo<never>[] = [];

/** A memo registered with `clearMapCaches`. */
export function mapMemo<T>(max: number, copy?: (value: T) => T): Memo<T> {
  const memo = new Memo<T>(max, copy);
  all.push(memo as unknown as Memo<never>);
  return memo;
}

export function clearMapCaches(): void {
  for (const m of all) m.clear();
}

/** A copy of a typed array, so a shared entry is never handed out to be changed. */
export const copyBytes = <T extends Uint8Array | Float32Array>(a: T): T =>
  a.slice() as T;
