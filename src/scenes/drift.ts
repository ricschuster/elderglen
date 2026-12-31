import Phaser from "phaser";
import type { Season } from "../core/calendar";
import {
  driftKind,
  newPiece,
  pieceAt,
  pieceColor,
  pieceCount,
  type DriftKind,
} from "../core/drift";
import type { RainView } from "../core/rainfall";
import type { Weather } from "../core/weather";
import { DEPTH } from "./depth";

/**
 * The turning pictures, as rows: `l` light, `m` middle, `d` dark. Flat, on edge, flat the other way, on edge: a
 * piece flips over as it goes.
 */
const SHAPES: Record<DriftKind, string[][]> = {
  petal: [
    [".lll..", "lllmm.", "llmmmd", ".mmmd.", "..dd.."],
    ["..ll", ".llm", "llmd", "lmd.", ".d.."],
    ["..mm..", ".mmlld", "mmllll", ".dllm.", "..dd.."],
    ["lll...", ".mmmmd", "...dd."],
  ],
  leaf: [
    [
      "....lll.",
      "..lllmmd",
      ".llmmmmd",
      "llmdmmd.",
      "lmmmmd..",
      ".ddd....",
      "d.......",
    ],
    ["...ll", "..llm", ".llmd", ".lmmd", "lmmd.", ".md..", "d...."],
    [
      ".lll....",
      "llmmmm..",
      "lmmmmmm.",
      ".dmmdmmd",
      "..dmmmmd",
      "....ddd.",
      ".......d",
    ],
    ["lll.....", ".lmmmmm.", "...ddmmd", "d....dd."],
  ],
};

/** Light, middle and dark, one line for each color. */
const INKS: Record<DriftKind, [string, string, string][]> = {
  petal: [
    ["#ffe3ee", "#f79cc0", "#b8487a"],
    ["#fff0f6", "#fbb4d0", "#b8487a"],
    ["#ffb8d4", "#e86c9e", "#9a2f62"],
  ],
  leaf: [
    ["#ffe066", "#eda526", "#8a4c10"],
    ["#ff9050", "#dc4a1e", "#7a1e10"],
    ["#f2b45a", "#c2702a", "#6a3812"],
  ],
};

const pieceKey = (kind: DriftKind, color: number, frame: number): string =>
  `drift-${kind}-${color}-${frame}`;

function ensureTextures(scene: Phaser.Scene, kind: DriftKind): void {
  INKS[kind].forEach(([l, m, d], color) => {
    const ink: Record<string, string> = { l, m, d };
    SHAPES[kind].forEach((rows, frame) => {
      const key = pieceKey(kind, color, frame);
      if (scene.textures.exists(key)) return;
      const canvas = scene.textures.createCanvas(
        key,
        rows[0]!.length,
        rows.length,
      );
      if (!canvas) return;
      const g = canvas.getContext();
      rows.forEach((row, y) =>
        [...row].forEach((c, x) => {
          if (!ink[c]) return;
          g.fillStyle = ink[c];
          g.fillRect(x, y, 1, 1);
        }),
      );
      canvas.refresh();
    });
  });
}

/**
 * The petals and leaves of a windy day over a map in view (`src/core/drift.ts`): look only. A pool of one sprite per
 * piece, made when the view first needs it and only shown, moved, faded and hidden after that.
 */
export class Drift {
  private pieces: Phaser.GameObjects.Image[] = [];
  private scene?: Phaser.Scene;
  private shown = false;
  private readonly piece = newPiece();

  /** `adopt` keeps a sprite off the interface camera. */
  constructor(
    private readonly adopt: (image: Phaser.GameObjects.Image) => void,
  ) {}

  /** A new map: drop the old pool. */
  load(scene: Phaser.Scene): void {
    for (const image of this.pieces) image.destroy();
    this.pieces = [];
    this.shown = false;
    this.scene = scene;
  }

  /**
   * `open` is false indoors. `view` is the world rectangle the camera shows. `gust` is the wind over the map, where
   * the trees sway.
   */
  update(
    now: number,
    view: RainView,
    weather: Weather,
    season: Season,
    day: number,
    open: boolean,
    gust?: (t: number, x: number, y: number) => number,
  ): void {
    const kind = driftKind(weather, season);
    if (!open || !kind || !this.scene) {
      if (this.shown) for (const image of this.pieces) image.setVisible(false);
      this.shown = false;
      return;
    }
    ensureTextures(this.scene, kind);
    const count = pieceCount(view);
    while (this.pieces.length < count) {
      const image = this.scene.add
        .image(0, 0, pieceKey(kind, pieceColor(this.pieces.length), 0))
        .setOrigin(0)
        .setDepth(DEPTH.rain)
        .setVisible(false);
      this.adopt(image);
      this.pieces.push(image);
    }
    this.shown = true;
    for (let i = 0; i < this.pieces.length; i++) {
      const image = this.pieces[i]!;
      if (i >= count) {
        image.setVisible(false);
        continue;
      }
      const p = pieceAt(i, now, view, day, gust, this.piece);
      const seen = p.phase !== "gone";
      image.setVisible(seen);
      if (!seen) continue;
      const key = pieceKey(kind, p.color, p.frame);
      if (image.texture.key !== key) image.setTexture(key);
      // Whole pixels: the picture's own size sets its corner.
      image
        .setPosition(p.x - (image.width >> 1), p.y - (image.height >> 1))
        .setAlpha(p.alpha);
    }
  }
}
