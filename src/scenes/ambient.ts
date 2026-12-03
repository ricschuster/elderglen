import type Phaser from "phaser";
import {
  birdsOut,
  Birds,
  type BirdFrame,
  butterflies,
  butterfliesOut,
  butterflyAt,
  type Butterfly,
  type Glint,
  glintFrame,
  padBob,
  type PatchLike,
  WindField,
  chunkSway,
  perchExtras,
  type Perch,
  type PerchExtras,
  type PerchPicture,
} from "../core/ambient";
import { artAnchor } from "./art-sheets";
import { DEPTH, sortDepth } from "./depth";

/**
 * Ambient movement (note 119 step 11.7b, look only): water glints, bobbing lily pads,
 * butterflies over the meadows and birds that fly off when the player comes near. The
 * ground painter (`art-terrain.ts`) makes the pad and glint sprites and leaves what it
 * knows here (`setAmbientSources`); `Ambient` animates them and adds the butterflies and
 * birds. Only on a farm map in spring with the glimpse art on (the ground painter sets
 * no sources elsewhere). The wind's sway goes through `TouchMotion` (`touch.ts`).
 */

/** What the ground painter leaves for the ambient movement of one map. */
export interface AmbientSources {
  seed: number;
  /** Map size in pixels, and tile size. */
  width: number;
  height: number;
  ts: number;
  /** The lily pad sprites, at rest, and their index for the bob's seed. */
  pads: { image: Phaser.GameObjects.Image; y: number }[];
  /** The glint sprites (hidden at rest) and their spots. */
  glints: { image: Phaser.GameObjects.Image; glint: Glint }[];
  /**
   * The meadow flowers' head layers (step 12.23), one per chunk, at rest at `x`: they
   * shift by the wind's grass lean as a gust passes.
   */
  flowers: {
    image: Phaser.GameObjects.Image;
    x: number;
    chunk: { x: number; y: number };
  }[];
  /** The meadow patches (tiles). */
  patches: PatchLike[];
  /**
   * The bird perches (map pixels): the open grass ones, and those on the pictures the
   * passes offered (`addPerchPicture`), made when the birds are.
   */
  perchOf: (extras: PerchExtras) => Perch[];
}

const sources = new WeakMap<Phaser.Scene, AmbientSources>();

export function ambientSourcesOf(
  scene: Phaser.Scene,
): AmbientSources | undefined {
  return sources.get(scene);
}

export function setAmbientSources(
  scene: Phaser.Scene,
  src: AmbientSources | undefined,
): void {
  if (src) sources.set(scene, src);
  else sources.delete(scene);
}

/** Home palette colours (art-source/palette/elderglen-home.gpl). */
const C = {
  water6: "#97c2bb",
  water7: "#c5e0d7",
} as const;

/** Pixel pictures, a row a string: `.` clear, a letter a colour of `C`. */
const PICTURES: Record<
  string,
  { rows: string[]; ink: Record<string, string> }
> = {
  "ambient-glint-1": { rows: ["w"], ink: { w: C.water7 } },
  "ambient-glint-2": { rows: ["sws"], ink: { s: C.water6, w: C.water7 } },
};

/** Make the glint pictures once (drawn in code, a few pixels each). */
export function ensureAmbientTextures(scene: Phaser.Scene): void {
  for (const [key, { rows, ink }] of Object.entries(PICTURES)) {
    if (scene.textures.exists(key)) continue;
    const w = Math.max(...rows.map((r) => r.length));
    const tex = scene.textures.createCanvas(key, w, rows.length);
    if (!tex) continue;
    const ctx = tex.getContext();
    rows.forEach((r, y) =>
      [...r].forEach((ch, x) => {
        const col = ink[ch];
        if (!col) return;
        ctx.fillStyle = col;
        ctx.fillRect(x, y, 1, 1);
      }),
    );
    tex.refresh();
  }
}

/**
 * The origin of a sheet picture on its foot point (the name file's anchor): whole pixels,
 * so a mirrored picture stays on the same pixels (the sheet's cells have odd widths).
 */
function footOrigin(
  image: Phaser.GameObjects.Image,
  key: string,
): Phaser.GameObjects.Image {
  const { width, height } = image.frame;
  const [ax, ay] = artAnchor(key) ?? [Math.floor(width / 2), height - 1];
  return image.setOrigin(ax / width, (ay + 1) / height);
}

/** The drawn songbird and butterflies (note 119 step 12.18), keys of `art/objects/ambient-spring`. */
const BIRD_KEYS: Record<BirdFrame, string> = {
  sit: "bird-spring-sit",
  peck: "bird-spring-peck",
  up: "bird-spring-up",
  down: "bird-spring-down",
};
/** The butterflies' colours by index: blue and red-brown read over a yellow meadow, cream last. */
const FLY_COLOURS = ["blue", "red", "blue", "red", "cream"] as const;
const flyKey = (index: number, frame: 0 | 1): string =>
  `butterfly-spring-${FLY_COLOURS[index % FLY_COLOURS.length]}-${frame === 0 ? "open" : "closed"}`;

/**
 * The first opaque row of each column of a picture (-1 for an empty column), read from
 * its texture: where a bird's feet can stand on its top edge. Cached by key.
 */
const topsCache = new Map<string, number[]>();
export function pictureTops(scene: Phaser.Scene, key: string): number[] {
  const hit = topsCache.get(key);
  if (hit) return hit;
  const src = scene.textures.get(key).getSourceImage() as HTMLCanvasElement;
  const { width, height } = src;
  const data = src.getContext("2d")!.getImageData(0, 0, width, height).data;
  const tops: number[] = [];
  for (let x = 0; x < width; x++) {
    let top = -1;
    for (let y = 0; y < height && top < 0; y++)
      if ((data[(y * width + x) * 4 + 3] ?? 0) > 0) top = y;
    tops.push(top);
  }
  topsCache.set(key, tops);
  return tops;
}

/**
 * The pictures standing on the map that birds perch on (tree crowns, fence posts,
 * hedgerows, the cottage roof), added by the passes that draw them and read when the
 * birds are made. Reset when a map starts painting (`resetPerchPictures`).
 */
const perchPictures = new WeakMap<Phaser.Scene, PerchPicture[]>();

export function resetPerchPictures(scene: Phaser.Scene): void {
  perchPictures.set(scene, []);
}

/** Offer a drawn picture to the birds: its sheet key, where its bottom middle stands, and how it sorts. */
export function addPerchPicture(
  scene: Phaser.Scene,
  key: string,
  pic: Pick<PerchPicture, "kind" | "footX" | "footY" | "flip" | "sortY">,
): void {
  const frame = scene.textures.get(key).getSourceImage() as HTMLCanvasElement;
  const list = perchPictures.get(scene) ?? [];
  list.push({
    ...pic,
    width: frame.width,
    height: frame.height,
    tops: pictureTops(scene, key),
  });
  perchPictures.set(scene, list);
}

/** Animates one map's ambient sprites. Each frame only what changed is set. */
export class Ambient {
  private src?: AmbientSources;
  private wind?: WindField;
  private flies: { b: Butterfly; image: Phaser.GameObjects.Image }[] = [];
  private birds?: Birds;
  private birdImages: Phaser.GameObjects.Image[] = [];
  private padState: number[] = [];
  private glintState: number[] = [];
  private flowerState: number[] = [];
  /** The scene to make the butterflies and birds in, until they are made. */
  private pending?: Phaser.Scene;
  /** For look scripts: when set, the clock the motion reads, in place of the scene's. */
  frozenAt?: number;

  /** `adopt` is called with each sprite made (to keep it off the interface camera). */
  constructor(
    private readonly adopt: (
      image: Phaser.GameObjects.Image,
    ) => void = () => {},
  ) {}

  /** The wind over this map, if the ambient movement is on here. */
  windField(): WindField | undefined {
    return this.wind;
  }

  /** The bird flock (look scripts and tests read it). */
  flock(): Birds | undefined {
    return this.birds;
  }

  /** A new map: drop the old butterflies and birds and take this map's sources. */
  load(scene: Phaser.Scene, src: AmbientSources | undefined): void {
    for (const f of this.flies) f.image.destroy();
    for (const im of this.birdImages) im.destroy();
    this.flies = [];
    this.birdImages = [];
    this.birds = undefined;
    this.src = src;
    this.wind = src
      ? new WindField(src.seed, src.width, src.height)
      : undefined;
    this.padState = src ? src.pads.map(() => 0) : [];
    this.glintState = src ? src.glints.map(() => 0) : [];
    this.flowerState = src ? src.flowers.map(() => 0) : [];
    this.pending = src ? scene : undefined;
  }

  /**
   * Make the butterflies and birds, on the first update after a load: at map load the
   * interface camera that must ignore them may not exist yet.
   */
  private spawn(scene: Phaser.Scene, src: AmbientSources): void {
    ensureAmbientTextures(scene);
    // Without the ambient sheet (no glimpse art) there is nothing to draw.
    if (!scene.textures.exists(BIRD_KEYS.sit)) return;
    this.flies = butterflies(src.patches, src.seed).map((b) => {
      const image = scene.add.image(0, 0, flyKey(b.index, 0)).setVisible(false);
      this.adopt(image);
      return { b, image };
    });
    this.birds = new Birds(
      src.perchOf(perchExtras(perchPictures.get(scene) ?? [])),
      src.ts,
      src.seed,
    );
    for (let i = 0; i < this.birds.size; i++) {
      const image = scene.add.image(0, 0, BIRD_KEYS.sit).setVisible(false);
      this.adopt(image);
      this.birdImages.push(image);
    }
  }

  /** Move everything to `now`; `minutes` is the day clock, (px, py) the player's feet. */
  update(now: number, minutes: number, px: number, py: number): void {
    const src = this.src;
    if (!src) return;
    if (this.pending) {
      this.spawn(this.pending, src);
      this.pending = undefined;
    }
    const t = this.frozenAt ?? now;
    src.pads.forEach((p, i) => {
      const dy = padBob(src.seed, i, t);
      if (dy === this.padState[i] || !p.image.active) return;
      this.padState[i] = dy;
      p.image.setY(p.y + dy);
    });
    src.glints.forEach((g, i) => {
      const f = glintFrame(g.glint, t);
      if (f === this.glintState[i] || !g.image.active) return;
      this.glintState[i] = f;
      g.image.setVisible(f > 0);
      if (f > 0)
        g.image
          .setTexture(`ambient-glint-${f}`)
          .setX(g.glint.x + (f === 1 ? 1 : 0));
    });
    // The meadow flowers sway in a gust (step 12.23); in the calm only a chunk still
    // leaning is set back.
    const wind = this.wind;
    if (wind && (wind.live(t) || this.flowerState.some((v) => v !== 0)))
      src.flowers.forEach((f, i) => {
        const dx = chunkSway(wind, t, f.chunk);
        if (dx === this.flowerState[i] || !f.image.active) return;
        this.flowerState[i] = dx;
        f.image.setX(f.x + dx);
      });
    const fliesOut = butterfliesOut(minutes);
    for (const { b, image } of this.flies) {
      image.setVisible(fliesOut);
      if (!fliesOut) continue;
      const at = butterflyAt(b, src.ts, src.seed, t);
      const key = flyKey(b.index, at.frame);
      footOrigin(image.setTexture(key), key)
        .setPosition(at.x, at.y)
        .setFlipX(at.left)
        .setDepth(sortDepth(at.y + 14));
    }
    if (!this.birds) return;
    const out = birdsOut(minutes);
    const views = this.birds.step(t, px, py);
    views.forEach((v, i) => {
      const image = this.birdImages[i]!;
      image.setVisible(out && v.visible);
      if (!out || !v.visible) return;
      const flying = v.mode === "fleeing" || v.mode === "landing";
      const key = BIRD_KEYS[v.frame];
      // Flying birds draw over the canopies. A bird perched on a tree, fence, hedge or
      // the roof draws just over that object (its sort line), a grass one by its feet.
      const perched =
        v.sortY === undefined ? sortDepth(v.y) : sortDepth(v.sortY) + 0.01;
      footOrigin(image.setTexture(key), key)
        .setPosition(v.x, v.y)
        .setFlipX(v.left)
        .setDepth(flying ? DEPTH.above + 1 : perched);
    });
  }
}
