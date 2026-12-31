import Phaser from "phaser";
import type { RainView } from "../core/rainfall";
import { flakeAt, flakeCount, newFlake, SNOW, snows } from "../core/snowfall";
import type { Weather } from "../core/weather";
import { DEPTH } from "./depth";

const WHITE = "#ffffff";
/** The cool shade under and beside a flake, so it reads against snow. */
const SHADE = "#4f70ac";
/** Flake pictures by size, as rows: `#` white, `s` shade, `-` faint shade. */
const FLAKES: Record<number, string[]> = {
  1: ["#s", "s-"],
  2: ["##s", "##s", "ss-"],
  3: [" #s ", "###s", "s#s-", " s- "],
};
const INK: Record<string, [string, number]> = {
  "#": [WHITE, 1],
  s: [SHADE, 1],
  "-": [SHADE, 0.55],
};

const flakeKey = (size: number): string => `snowfall-${size}`;

function ensureTextures(scene: Phaser.Scene): void {
  for (const { size } of SNOW.sizes) {
    const rows = FLAKES[size]!;
    const key = flakeKey(size);
    if (scene.textures.exists(key)) continue;
    const canvas = scene.textures.createCanvas(
      key,
      rows[0]!.length,
      rows.length,
    );
    if (!canvas) continue;
    const g = canvas.getContext();
    rows.forEach((row, y) =>
      [...row].forEach((c, x) => {
        const ink = INK[c];
        if (!ink) return;
        g.fillStyle = ink[0];
        g.globalAlpha = ink[1];
        g.fillRect(x, y, 1, 1);
      }),
    );
    canvas.refresh();
  }
}

/**
 * The falling snow of a map in view (`src/core/snowfall.ts`): look only. A pool of one sprite per flake, made when
 * the view first needs it and only shown, moved, faded and hidden after that.
 */
export class Snowfall {
  private flakes: Phaser.GameObjects.Image[] = [];
  private scene?: Phaser.Scene;
  private shown = false;
  private readonly flake = newFlake();

  /** `adopt` keeps a sprite off the interface camera. */
  constructor(
    private readonly adopt: (image: Phaser.GameObjects.Image) => void,
  ) {}

  /** A new map: drop the old pool. */
  load(scene: Phaser.Scene): void {
    for (const image of this.flakes) image.destroy();
    this.flakes = [];
    this.shown = false;
    this.scene = scene;
  }

  private grow(count: number): void {
    const scene = this.scene!;
    ensureTextures(scene);
    while (this.flakes.length < count) {
      // Flake `i` keeps its size, so its picture is set once.
      const { size } = flakeAt(
        this.flakes.length,
        0,
        { x: 0, y: 0, width: 1, height: 1 },
        this.flake,
      );
      const image = scene.add
        .image(0, 0, flakeKey(size))
        .setOrigin(0)
        .setDepth(DEPTH.rain)
        .setVisible(false);
      this.adopt(image);
      this.flakes.push(image);
    }
  }

  /** `open` is false indoors. `view` is the world rectangle the camera shows. */
  update(now: number, view: RainView, weather: Weather, open: boolean): void {
    if (!open || !snows(weather) || !this.scene) {
      if (this.shown) for (const image of this.flakes) image.setVisible(false);
      this.shown = false;
      return;
    }
    const count = flakeCount(view);
    if (count > this.flakes.length) this.grow(count);
    this.shown = true;
    for (let i = 0; i < this.flakes.length; i++) {
      const image = this.flakes[i]!;
      if (i >= count) {
        image.setVisible(false);
        continue;
      }
      const flake = flakeAt(i, now, view, this.flake);
      const seen = flake.phase !== "gone";
      image.setVisible(seen);
      if (!seen) continue;
      // The white of the picture sits on the spot; its shade hangs past it.
      const half = flake.size >> 1;
      image.setPosition(flake.x - half, flake.y - half).setAlpha(flake.alpha);
    }
  }
}
