/**
 * The pictures a painter in a worker has at hand (note 150): it knows the names of all there
 * are, and gets the pictures themselves when it needs them. Free of Phaser and the DOM.
 */

/** Thrown when a picture is asked for that has not come yet. */
export class Missing extends Error {
  constructor(readonly key: string) {
    super(`picture not here: ${key}`);
  }
}

/** Stands in for Phaser's texture manager, as far as the ground's painters ask it. */
export class ArtStore<T> {
  private readonly pictures = new Map<string, T | undefined>();

  /** There are pictures of these names. */
  name(keys: Iterable<string>): void {
    for (const key of keys)
      if (!this.pictures.has(key)) this.pictures.set(key, undefined);
  }

  put(key: string, picture: T): void {
    this.pictures.set(key, picture);
  }

  exists(key: string): boolean {
    return this.pictures.has(key);
  }

  getTextureKeys(): string[] {
    return [...this.pictures.keys()];
  }

  get(key: string): { source: [T]; getSourceImage: () => T } {
    const picture = this.pictures.get(key);
    if (picture === undefined) throw new Missing(key);
    return { source: [picture], getSourceImage: () => picture };
  }

  /** The name of a picture given out by `get`. */
  keyOf(picture: T): string | undefined {
    for (const [key, p] of this.pictures) if (p === picture) return key;
    return undefined;
  }
}
