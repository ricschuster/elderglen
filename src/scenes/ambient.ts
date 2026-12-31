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
import { smokeAmount, smokePuff, SMOKE, windowGlow } from "../core/cottagelook";
import type { Season } from "../core/calendar";
import { glimpseKey } from "../core/artseason";
import { artAnchor } from "./art-anchors";
import { DEPTH, sortDepth } from "./depth";

/**
 * Ambient movement (note 119 step 11.7b, look only): water glints, bobbing lily pads,
 * butterflies over the meadows and birds that fly off when the player comes near. The
 * ground painter (`art-terrain.ts`) makes the pad and glint sprites and leaves what it
 * knows here (`setAmbientSources`); `Ambient` animates them and adds the butterflies and
 * birds. Only on an outdoor map with the glimpse art on (all four seasons; no butterflies in fall or winter) (the ground painter sets
 * no sources elsewhere). The wind's sway goes through `TouchMotion` (`touch.ts`).
 */

/** What the ground painter leaves for the ambient movement of one map. */
export interface AmbientSources {
  seed: number;
  /** The season the map is drawn in: picks the ambient sheet and whether butterflies fly. */
  season: Season;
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

/** The warm spill of a lit window on the ground (step 12.15): three soft ellipses, drawn in code. */
const SPILL = { key: "cottage-spill", w: 44, h: 16 } as const;

function ensureSpill(scene: Phaser.Scene): void {
  if (scene.textures.exists(SPILL.key)) return;
  const tex = scene.textures.createCanvas(SPILL.key, SPILL.w, SPILL.h);
  if (!tex) return;
  const ctx = tex.getContext();
  ctx.fillStyle = "rgba(255, 210, 122, 0.07)";
  for (let i = 1; i <= 3; i++) {
    ctx.beginPath();
    ctx.ellipse(
      SPILL.w / 2,
      SPILL.h / 2,
      (SPILL.w / 2) * (i / 3),
      (SPILL.h / 2) * (i / 3),
      0,
      0,
      Math.PI * 2,
    );
    ctx.fill();
  }
  tex.refresh();
}

/** Make the glint pictures once (drawn in code, a few pixels each). */
export function ensureAmbientTextures(scene: Phaser.Scene): void {
  ensureSpill(scene);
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
export function footOrigin(
  image: Phaser.GameObjects.Image,
  key: string,
): Phaser.GameObjects.Image {
  const { width, height } = image.frame;
  const [ax, ay] = artAnchor(key) ?? [Math.floor(width / 2), height - 1];
  return image.setOrigin(ax / width, (ay + 1) / height);
}

/**
 * The origin of a sheet picture on its top left pixel (the name file's anchor), for a
 * picture placed by its corner, such as the lit panes over a window.
 */
export function cornerOrigin(
  image: Phaser.GameObjects.Image,
  key: string,
): Phaser.GameObjects.Image {
  const { width, height } = image.frame;
  const [ax, ay] = artAnchor(key) ?? [0, 0];
  return image.setOrigin(ax / width, ay / height);
}

// Spring keys, mapped to the season's sheet with `glimpseKey` (note 120 package 3).
const SMOKE_KEYS = [
  "smoke-spring-a",
  "smoke-spring-b",
  "smoke-spring-c",
] as const;
const LIT_KEY = "cottage-lit-spring";

/** The drawn songbird and butterflies (note 119 step 12.18), keys of `art/objects/ambient-spring`. */
const BIRD_KEYS: Record<BirdFrame, string> = {
  sit: "bird-spring-sit",
  peck: "bird-spring-peck",
  up: "bird-spring-up",
  down: "bird-spring-down",
};
/** The butterflies' colours by index: blue and red-brown read over a yellow meadow, cream last. */
const FLY_COLOURS = ["blue", "red", "blue", "red", "cream"] as const;
const flyKey = (index: number, frame: 0 | 1, season: Season): string =>
  glimpseKey(
    `butterfly-spring-${FLY_COLOURS[index % FLY_COLOURS.length]}-${frame === 0 ? "open" : "closed"}`,
    season,
  );
/** Butterflies fly in spring and summer only (note 120 package 3). */
const hasButterflies = (season: Season): boolean =>
  season === "spring" || season === "summer";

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
  cottageDetails.delete(scene);
}

/**
 * Where the cottage's chimney and windows are on this map (world pixels), left by the
 * structure pass when the cottage draws (note 119 step 12.15) and read when the ambient
 * sprites are made: the smoke's start, the top left of each window's lit panes, and the
 * ground under each window for the warm spill.
 */
export interface CottageDetails {
  /** The chimneys' smoke starts: the main one, then the second from house tier 1. */
  smokes: { x: number; y: number }[];
  windows: { x: number; y: number }[];
  spill: { x: number; y: number }[];
}
const cottageDetails = new WeakMap<Phaser.Scene, CottageDetails>();

export function setCottageDetails(
  scene: Phaser.Scene,
  details: CottageDetails,
): void {
  cottageDetails.set(scene, details);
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
  private season: Season = "spring";
  private wind?: WindField;
  private flies: { b: Butterfly; image: Phaser.GameObjects.Image }[] = [];
  private birds?: Birds;
  private birdImages: Phaser.GameObjects.Image[] = [];
  private padState: number[] = [];
  private glintState: number[] = [];
  private flowerState: number[] = [];
  /** The chimney's smoke puffs, the lit panes, the warm spill under them (step 12.15). */
  private smoke: Phaser.GameObjects.Image[] = [];
  private smokeAts: { x: number; y: number }[] = [];
  private lit: Phaser.GameObjects.Image[] = [];
  private spill: Phaser.GameObjects.Image[] = [];
  private glowState = -1;
  /** The smoke thins in and out with the fire: 0 none to 1 all of it. */
  private smoking = 0;
  /** The scene to make the butterflies and birds in, until they are made. */
  private pending?: Phaser.Scene;
  /** For look scripts: when set, the clock the motion reads, in place of the scene's. */
  frozenAt?: number;
  /** Whether a fire burns in the farmhouse: no fire, no smoke (note 150). Read once in a while, by `FarmScene`. */
  fire = false;

  /** `adopt` is called with each sprite made (to keep it off the interface camera). */
  constructor(
    private readonly adopt: (
      image: Phaser.GameObjects.Image,
    ) => void = () => {},
  ) {}

  private birdKey(frame: BirdFrame): string {
    return glimpseKey(BIRD_KEYS[frame], this.season);
  }

  private smokeKey(frame: 0 | 1 | 2): string {
    return glimpseKey(SMOKE_KEYS[frame], this.season);
  }

  private litKey(): string {
    return glimpseKey(LIT_KEY, this.season);
  }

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
    for (const im of [...this.smoke, ...this.lit, ...this.spill]) im.destroy();
    this.smoke = [];
    this.lit = [];
    this.spill = [];
    this.smokeAts = [];
    this.glowState = -1;
    this.flies = [];
    this.birdImages = [];
    this.birds = undefined;
    this.src = src;
    this.season = src?.season ?? "spring";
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
    if (!scene.textures.exists(this.birdKey("sit"))) return;
    this.spawnCottage(scene);
    const patches = hasButterflies(this.season) ? src.patches : [];
    this.flies = butterflies(patches, src.seed).map((b) => {
      const image = scene.add
        .image(0, 0, flyKey(b.index, 0, this.season))
        .setVisible(false);
      this.adopt(image);
      return { b, image };
    });
    this.birds = new Birds(
      src.perchOf(perchExtras(perchPictures.get(scene) ?? [])),
      src.ts,
      src.seed,
    );
    for (let i = 0; i < this.birds.size; i++) {
      const image = scene.add
        .image(0, 0, this.birdKey("sit"))
        .setVisible(false);
      this.adopt(image);
      this.birdImages.push(image);
    }
  }

  /**
   * The chimney's puffs and the lit windows, where the structure pass left a cottage
   * (step 12.15) and the sheet has the pictures. The panes and spill draw over the dusk
   * wash so they read as light; the smoke over the roof, under the wash.
   */
  private spawnCottage(scene: Phaser.Scene): void {
    const at = cottageDetails.get(scene);
    if (!at || !scene.textures.exists(this.litKey())) return;
    this.smokeAts = at.smokes;
    // Lit before the farmer came out, it smokes already.
    this.smoking = this.fire ? 1 : 0;
    for (let i = 0; i < SMOKE.puffs * at.smokes.length; i++) {
      const image = scene.add
        .image(0, 0, this.smokeKey(0))
        .setVisible(false)
        .setDepth(DEPTH.above - 1);
      this.adopt(image);
      this.smoke.push(image);
    }
    for (const w of at.windows) {
      const image = cornerOrigin(
        scene.add.image(w.x, w.y, this.litKey()),
        this.litKey(),
      )
        .setVisible(false)
        .setAlpha(0)
        .setDepth(DEPTH.glow + 1);
      this.adopt(image);
      this.lit.push(image);
    }
    for (const g of at.spill) {
      const image = scene.add
        .image(g.x, g.y, SPILL.key)
        .setVisible(false)
        .setAlpha(0)
        .setDepth(DEPTH.glow + 0.5);
      this.adopt(image);
      this.spill.push(image);
    }
  }

  /** Move the smoke to `t`: a few puffs, thinned by the hour, leaning with a gust. */
  private stepSmoke(t: number, minutes: number, seed: number): void {
    if (this.smokeAts.length === 0) return;
    this.smoking += ((this.fire ? 1 : 0) - this.smoking) * 0.02;
    const amount = smokeAmount(minutes) * this.smoking;
    this.smoke.forEach((image, n) => {
      // Each chimney has its own run of puffs, a little out of step with the others.
      const chimney = Math.floor(n / SMOKE.puffs);
      const at = this.smokeAts[chimney]!;
      const i = n % SMOKE.puffs;
      const gust = this.wind ? this.wind.strength(t, at.x, at.y) : 0;
      const p =
        amount > 0 ? smokePuff(seed + chimney * 7, i, t, gust) : undefined;
      const alpha = p ? p.alpha * amount : 0;
      image.setVisible(alpha > 0.01);
      if (!p || alpha <= 0.01) return;
      const key = this.smokeKey(p.frame);
      if (image.texture.key !== key) image.setTexture(key);
      footOrigin(image, key)
        .setPosition(at.x + p.x, at.y + p.y)
        .setAlpha(alpha);
    });
  }

  /** Light the windows with the dusk: set only when the glow's step changes. */
  private stepWindows(dark: number): void {
    const glow = windowGlow(dark);
    if (glow === this.glowState) return;
    this.glowState = glow;
    for (const image of [...this.lit, ...this.spill])
      image.setVisible(glow > 0).setAlpha(glow);
  }

  /**
   * Move everything to `now`; `minutes` is the day clock, (px, py) the player's feet and
   * `dark` the outdoor darkness (0 day to 1 night, the dusk wash's own value).
   */
  update(now: number, minutes: number, px: number, py: number, dark = 0): void {
    const src = this.src;
    if (!src) return;
    if (this.pending) {
      this.spawn(this.pending, src);
      this.pending = undefined;
    }
    const t = this.frozenAt ?? now;
    this.stepSmoke(t, minutes, src.seed);
    this.stepWindows(dark);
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
      const key = flyKey(b.index, at.frame, this.season);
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
      const key = this.birdKey(v.frame);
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
