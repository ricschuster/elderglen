import Phaser from "phaser";
import type { FarmMap } from "../core/map";
import {
  dropAt,
  dropCount,
  newDrop,
  rainKind,
  RAIN,
  type RainKind,
  type RainView,
} from "../core/rainfall";
import type { Weather } from "../core/weather";
import { DEPTH } from "./depth";

const PALE = "#d6e6fa";
/** Splash pictures on ground and rings on water, as rows: `#` bright, `+` faint. */
const SPLASH = [
  [".......", ".......", "...#...", "..+#+.."],
  [".......", ".#...#.", ".......", "..+.+.."],
  [".......", ".......", "+.....+", "......."],
];
const RING = [
  [".......", ".......", "..###..", "......."],
  [".......", "..+++..", ".#...#.", "..###.."],
  [".......", ".++.++.", "+.....+", ".++.++."],
];

const streakKey = (kind: RainKind): string => `rainfall-${kind}`;
const splashKey = (water: boolean, frame: number): string =>
  `rainfall-${water ? "ring" : "splash"}-${frame}`;

/** The width of a streak's canvas. Its lower end is the bottom right pixel. */
const streakWidth = (kind: RainKind): number => {
  const { length, slant } = RAIN.kinds[kind];
  return Math.round((length - 1) * slant) + 1;
};

function paint(
  scene: Phaser.Scene,
  key: string,
  w: number,
  h: number,
  draw: (dot: (x: number, y: number, a: number) => void) => void,
): void {
  if (scene.textures.exists(key)) return;
  const canvas = scene.textures.createCanvas(key, w, h);
  if (!canvas) return;
  const g = canvas.getContext();
  g.fillStyle = PALE;
  draw((x, y, a) => {
    g.globalAlpha = a;
    g.fillRect(x, y, 1, 1);
  });
  canvas.refresh();
}

function ensureTextures(scene: Phaser.Scene): void {
  for (const kind of Object.keys(RAIN.kinds) as RainKind[]) {
    const { length, slant } = RAIN.kinds[kind];
    paint(scene, streakKey(kind), streakWidth(kind), length, (dot) => {
      // Faint at the tail, bright at the lower end.
      for (let i = 0; i < length; i++)
        dot(Math.round(i * slant), i, 0.35 + (0.6 * i) / (length - 1));
    });
  }
  for (const [water, frames] of [
    [false, SPLASH],
    [true, RING],
  ] as const)
    frames.forEach((rows, frame) =>
      paint(scene, splashKey(water, frame), 7, 4, (dot) =>
        rows.forEach((row, y) =>
          [...row].forEach((c, x) => {
            if (c !== ".") dot(x, y, c === "#" ? 1 : 0.65);
          }),
        ),
      ),
    );
}

/**
 * The falling rain of a map in view (`src/core/rainfall.ts`): look only. A pool of one streak and one splash per drop,
 * made when the view first needs it and only shown, moved and hidden after that.
 */
export class Rainfall {
  private streaks: Phaser.GameObjects.Image[] = [];
  private splashes: Phaser.GameObjects.Image[] = [];
  private scene?: Phaser.Scene;
  private map?: FarmMap;
  private shown = false;
  private readonly drop = newDrop();

  /** `adopt` keeps a sprite off the interface camera. */
  constructor(
    private readonly adopt: (image: Phaser.GameObjects.Image) => void,
  ) {}

  /** A new map: drop the old pool. */
  load(scene: Phaser.Scene, map: FarmMap): void {
    for (const image of [...this.streaks, ...this.splashes]) image.destroy();
    this.streaks = [];
    this.splashes = [];
    this.shown = false;
    this.scene = scene;
    this.map = map;
  }

  private grow(count: number): void {
    const scene = this.scene!;
    const make = (key: string, depth: number) => {
      const image = scene.add
        .image(0, 0, key)
        .setOrigin(0)
        .setDepth(depth)
        .setVisible(false);
      this.adopt(image);
      return image;
    };
    ensureTextures(scene);
    while (this.streaks.length < count) {
      this.streaks.push(make(streakKey("rain"), DEPTH.rain));
      this.splashes.push(make(splashKey(false, 0), DEPTH.rainSplash));
    }
  }

  /** `open` is false indoors. `view` is the world rectangle the camera shows. */
  update(now: number, view: RainView, weather: Weather, open: boolean): void {
    const kind = open ? rainKind(weather) : undefined;
    const map = this.map;
    if (!kind || !map) {
      if (this.shown)
        for (const image of [...this.streaks, ...this.splashes])
          image.setVisible(false);
      this.shown = false;
      return;
    }
    const count = dropCount(view, kind);
    if (count > this.streaks.length) this.grow(count);
    this.shown = true;
    const key = streakKey(kind);
    const { length } = RAIN.kinds[kind];
    const lean = streakWidth(kind) - 1;
    const ts = map.tileSize;
    for (let i = 0; i < this.streaks.length; i++) {
      const streak = this.streaks[i]!;
      const splash = this.splashes[i]!;
      if (i >= count) {
        streak.setVisible(false);
        splash.setVisible(false);
        continue;
      }
      const drop = dropAt(i, now, view, kind, this.drop);
      const falling = drop.phase === "fall";
      streak.setVisible(falling);
      if (falling) {
        if (streak.texture.key !== key) streak.setTexture(key);
        streak.setPosition(drop.x - lean, drop.y - length + 1);
      }
      let lands = drop.phase === "splash";
      if (lands) {
        const tx = Math.floor(drop.landX / ts);
        const ty = Math.floor(drop.landY / ts);
        const water = map.isWater(tx, ty);
        // Nothing lands off the map, or where no ground is built.
        lands = water || map.groundAt(tx, ty) !== 0;
        if (lands)
          splash
            .setTexture(splashKey(water, drop.frame))
            .setPosition(drop.landX - 3, drop.landY - 3);
      }
      splash.setVisible(lands);
    }
  }
}
