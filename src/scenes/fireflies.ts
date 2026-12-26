import Phaser from "phaser";
import type { Season } from "../core/calendar";
import {
  fireflies,
  fireflyAt,
  fireflyCount,
  fireflyGlow,
  FIREFLIES,
  type Firefly,
} from "../core/fireflies";
import type { FarmMap } from "../core/map";
import { DEPTH } from "./depth";

const KEY = "firefly";
/** Warm yellow of the lantern flames, drawn as light over the night. */
const CORE = "#ffe9a0";
const GLOW = "#d9a63a";

/** A 7 px light: a bright middle with a faint cross round it. */
function ensureTexture(scene: Phaser.Scene): void {
  if (scene.textures.exists(KEY)) return;
  const canvas = scene.textures.createCanvas(KEY, 7, 7);
  if (!canvas) return;
  const g = canvas.getContext();
  const dot = (x: number, y: number, w: number, h: number, a: number) => {
    g.globalAlpha = a;
    g.fillRect(x, y, w, h);
  };
  g.fillStyle = GLOW;
  dot(2, 0, 3, 7, 0.16);
  dot(0, 2, 7, 3, 0.16);
  dot(1, 1, 5, 5, 0.16);
  dot(2, 2, 3, 3, 0.45);
  g.fillStyle = CORE;
  dot(3, 2, 1, 3, 0.8);
  dot(2, 3, 3, 1, 0.8);
  dot(3, 3, 1, 1, 1);
  canvas.refresh();
}

/** The fireflies of the map in view (`src/core/fireflies.ts`): look only, none on most maps. */
export class Fireflies {
  private flies: { fly: Firefly; image: Phaser.GameObjects.Image }[] = [];
  private ts = 16;

  /** `adopt` keeps a sprite off the interface camera. */
  constructor(
    private readonly adopt: (image: Phaser.GameObjects.Image) => void,
  ) {}

  /** A new map: drop the old lights and make this map's. */
  load(
    scene: Phaser.Scene,
    mapId: string,
    map: FarmMap,
    season: Season,
    raining: boolean,
  ): void {
    for (const { image } of this.flies) image.destroy();
    this.ts = map.tileSize;
    const count = fireflyCount(mapId, season, raining);
    if (count === 0) {
      this.flies = [];
      return;
    }
    ensureTexture(scene);
    const wet = (x: number, y: number) =>
      [-2, 0, 2].some((dx) =>
        [-2, 0, 2].some((dy) => map.isWater(x + dx, y + dy)),
      );
    const everywhere = FIREFLIES.everywhere.includes(mapId);
    const isBank = (x: number, y: number) =>
      !map.isBlocked(x, y) || (map.isWater(x, y) && !this.deep(map, x, y))
        ? everywhere || wet(x, y)
        : false;
    this.flies = fireflies(map.width, map.height, isBank, count).map((fly) => {
      const image = scene.add
        .image(0, 0, KEY)
        .setBlendMode(Phaser.BlendModes.ADD)
        .setDepth(DEPTH.glow + 1)
        .setVisible(false);
      this.adopt(image);
      return { fly, image };
    });
  }

  /** Open water, two tiles or more from any bank. */
  private deep(map: FarmMap, x: number, y: number): boolean {
    return [-2, 0, 2].every((dx) =>
      [-2, 0, 2].every((dy) => map.isWater(x + dx, y + dy)),
    );
  }

  update(now: number, depth: number): void {
    const glow = fireflyGlow(depth);
    for (const { fly, image } of this.flies) {
      if (glow === 0) {
        image.setVisible(false);
        continue;
      }
      const at = fireflyAt(fly, this.ts, now);
      image
        .setPosition(at.x, at.y)
        .setAlpha(at.light * glow)
        .setVisible(at.light > 0);
    }
  }
}
