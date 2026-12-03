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
} from "../core/ambient";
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
  /** The meadow patches (tiles) and the bird perches (map pixels). */
  patches: PatchLike[];
  perches: { x: number; y: number }[];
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
  bark0: "#291418",
  bark2: "#57382d",
  bark4: "#8f7256",
  wall4: "#f5a845",
  wall5: "#ffd470",
  stone4: "#c2bfae",
} as const;

/** Pixel pictures, a row a string: `.` clear, a letter a colour of `C`. */
const PICTURES: Record<
  string,
  { rows: string[]; ink: Record<string, string> }
> = {
  "ambient-glint-1": { rows: ["w"], ink: { w: C.water7 } },
  "ambient-glint-2": { rows: ["sws"], ink: { s: C.water6, w: C.water7 } },
  "ambient-fly-a-0": {
    rows: ["yy.yy", "yybyy", ".y.y."],
    ink: { y: C.wall5, b: C.bark2 },
  },
  "ambient-fly-a-1": {
    rows: [".y.y.", "..b..", "....."],
    ink: { y: C.wall5, b: C.bark2 },
  },
  "ambient-fly-b-0": {
    rows: ["ww.ww", "wwbww", ".w.w."],
    ink: { w: C.stone4, b: C.bark2 },
  },
  "ambient-fly-b-1": {
    rows: [".w.w.", "..b..", "....."],
    ink: { w: C.stone4, b: C.bark2 },
  },
  "ambient-bird-sit": {
    rows: ["...dk", ".dddo", "llddd", "..d.."],
    ink: { d: C.bark2, l: C.bark4, k: C.bark0, o: C.wall4 },
  },
  "ambient-bird-peck": {
    rows: [".....", ".ddd.", "llddk", "..d.o"],
    ink: { d: C.bark2, l: C.bark4, k: C.bark0, o: C.wall4 },
  },
  "ambient-bird-up": {
    rows: ["l.....l", ".lddkl.", "...d..."],
    ink: { d: C.bark2, l: C.bark4, k: C.bark0 },
  },
  "ambient-bird-down": {
    rows: [".......", ".lddkl.", "l..d..l"],
    ink: { d: C.bark2, l: C.bark4, k: C.bark0 },
  },
};

/** Make the placeholder pictures once (drawn in code, a few pixels each). */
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

/** Whole pixel origin: the middle column (left of middle for an even width), the bottom row. */
function footOrigin(image: Phaser.GameObjects.Image): Phaser.GameObjects.Image {
  const w = image.frame.width;
  return image.setOrigin(Math.floor(w / 2) / w, 1);
}

const BIRD_KEYS: Record<BirdFrame, string> = {
  sit: "ambient-bird-sit",
  peck: "ambient-bird-peck",
  up: "ambient-bird-up",
  down: "ambient-bird-down",
};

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
    this.flies = butterflies(src.patches, src.seed).map((b) => {
      const image = scene.add
        .image(0, 0, `ambient-fly-${b.index % 2 ? "b" : "a"}-0`)
        .setVisible(false);
      footOrigin(image);
      this.adopt(image);
      return { b, image };
    });
    this.birds = new Birds(src.perches, src.ts, src.seed);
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
      footOrigin(
        image.setTexture(`ambient-fly-${b.index % 2 ? "b" : "a"}-${at.frame}`),
      )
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
      footOrigin(image.setTexture(BIRD_KEYS[v.frame]))
        .setPosition(v.x, v.y)
        .setFlipX(v.left)
        .setDepth(flying ? DEPTH.above + 1 : sortDepth(v.y));
    });
  }
}
