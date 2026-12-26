import Phaser from "phaser";
import {
  MAX_CANDLES,
  evaluate,
  finishFirstScene,
  firstSceneBeats,
} from "../core/shrine";
import type { ShrineBeat } from "../core/shrine";
import type { GameState } from "../core/save";
import { dateOf, type Season } from "../core/calendar";
import { loopFrame } from "../core/machineloop";
import {
  FLAME_LOOP,
  RING_KEY,
  WICKS,
  flameKey,
  hasShrineArt,
  standKey,
  stoneKey,
} from "./shrine-draw";
import { resumeSave } from "./storage";
import { STATE_KEY } from "./state";
import { footWords, fullPanel } from "./panel";
import { TEXT, INK } from "./ui-kit";

/**
 * The ancestors' evaluation (`docs/design/83_grandpa_shrine.md`, decisions 9
 * and 15). Two modes. "first": the long scene at the start of year 3, three
 * ancestors speak while the candles light one at a time, then a closing line;
 * ends with `finishFirstScene` (Oriel's letter goes in the post). "redo": a
 * Diamond was set in the shrine, the candles relight and one line shows.
 * The pictures are the farm's own (`shrine-draw.ts`), the lines placeholders.
 * Enter or a tap advances.
 */
export interface ShrineSceneData {
  mode: "first" | "redo";
  /** The candles earned, scored by the caller for a redo. */
  candles?: number;
  /** The one line of a redo. */
  line?: string;
}

/** The view: whole grass tiles at ZOOM, the stone's foot at (FOOT_X, FOOT_Y) in it. */
const ZOOM = 3;
const VIEW = { x: 192, y: 84, cols: 12, rows: 5 };
const FOOT_X = 534;
const FOOT_Y = 236;
const OAK = { x: 294, y: 312 };
/** Each stand's foot from the stone's, in art pixels, as on the farm map, in lighting order. */
const STANDS = [
  { x: -32, y: -16 },
  { x: 32, y: -16 },
  { x: -32, y: 16 },
  { x: 32, y: 16 },
];

export class ShrineScene extends Phaser.Scene {
  private state!: GameState;
  private mode: "first" | "redo" = "first";
  private candles = 0;
  private line = "";
  private beats: ShrineBeat[] = [];
  private index = 0;
  private done = false;
  private speakerText!: Phaser.GameObjects.Text;
  private lineText!: Phaser.GameObjects.Text;
  private season: Season = "spring";
  private stands: Phaser.GameObjects.Image[] = [];
  private flames: Phaser.GameObjects.Image[] = [];

  constructor() {
    super("shrine");
  }

  init(data: ShrineSceneData): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.mode = data?.mode ?? "first";
    // The first scene scores the farm as it stands when the scene opens.
    this.candles =
      this.mode === "first"
        ? evaluate(this.state)
        : (data?.candles ?? this.state.shrine.candles);
    this.line = data?.line ?? "";
    this.index = 0;
    this.done = false;
    this.season = dateOf(this.state.day.clock.day).season;
    this.stands = [];
    this.flames = [];
  }

  create(): void {
    if (this.mode === "first") {
      this.beats = firstSceneBeats(this.candles);
    }
    fullPanel(this);
    this.add
      .text(480, 68, "The old tree", { ...TEXT.title, color: INK.gold })
      .setOrigin(0.5);
    this.drawShrine();
    this.speakerText = this.add
      .text(480, 354, "", { ...TEXT.body, color: INK.gold })
      .setOrigin(0.5);
    this.lineText = this.add
      .text(480, 412, "", {
        ...TEXT.body,
        color: INK.ink,
        align: "center",
        wordWrap: { width: 720 },
      })
      .setOrigin(0.5);
    this.add
      .text(480, 484, footWords("Enter or tap: go on"), {
        ...TEXT.body,
        color: INK.inkSoft,
      })
      .setOrigin(0.5);
    this.input.keyboard?.on("keydown-ENTER", () => this.advance());
    this.input.on("pointerdown", () => this.advance());
    if (this.mode === "redo") {
      this.light(this.candles);
      this.lineText.setText(this.line);
    } else this.show();
  }

  /** The family stone and its four candle stands in the grass, the old oak beside them. */
  private drawShrine(): void {
    const { season } = this;
    if (!hasShrineArt(this, season)) return;
    const put = (x: number, y: number, key: string) =>
      this.add.image(x, y, key).setOrigin(0.5, 1).setScale(ZOOM);
    const shadow = (x: number, y: number, w: number) =>
      this.add.ellipse(x, y, w * ZOOM, 5 * ZOOM, 0x141e32, 0.35);
    const tile = 16 * ZOOM;
    const grass = `ground-grass-${season}-full`;
    if (this.textures.exists(grass))
      for (let i = 0; i < VIEW.cols * VIEW.rows; i++)
        this.add
          .image(
            VIEW.x + (i % VIEW.cols) * tile,
            VIEW.y + Math.floor(i / VIEW.cols) * tile,
            // The eight drawn looks, strewn so no row repeats.
            i % 8 ? `${grass}-v${((i * i + 3 * i) % 7) + 2}` : grass,
          )
          .setOrigin(0, 0)
          .setScale(ZOOM);
    const oak = `tree-oak-grown-${season}`;
    if (this.textures.exists(oak)) {
      // The old tree stands whole beside the ring, just inside the view.
      shadow(OAK.x, OAK.y, 20);
      put(OAK.x, OAK.y, oak);
    }
    put(FOOT_X, FOOT_Y, RING_KEY(season)).setOrigin(0.5, 0.5);
    STANDS.forEach((s, i) => {
      // The stone stands between the back pair and the front pair.
      if (i === 2) {
        shadow(FOOT_X, FOOT_Y, 26);
        put(
          FOOT_X,
          FOOT_Y,
          stoneKey(this.state.shrine, this.state.day.clock.day, season),
        );
      }
      const x = FOOT_X + s.x * ZOOM;
      const y = FOOT_Y + s.y * ZOOM;
      shadow(x, y, 15);
      this.stands.push(put(x, y, standKey(i, false, season)));
      const wick = WICKS[i]!;
      this.flames.push(
        put(x + wick.x * ZOOM, y + wick.y * ZOOM, flameKey(0)).setVisible(
          false,
        ),
      );
    });
  }

  update(time: number): void {
    this.flames.forEach((f, i) =>
      f.setTexture(flameKey(loopFrame(FLAME_LOOP, time, i, 0))),
    );
  }

  private light(n: number): void {
    const lit = Math.min(n, MAX_CANDLES);
    this.flames.forEach((f, i) => f.setVisible(i < lit));
    this.stands.forEach((s, i) =>
      s.setTexture(standKey(i, i < lit, this.season)),
    );
  }

  private show(): void {
    const beat = this.beats[this.index];
    if (!beat) return;
    this.speakerText.setText(`${beat.speaker}, ${beat.role}`);
    this.lineText.setText(beat.text);
    this.light(beat.lit);
  }

  private advance(): void {
    if (this.done) return;
    if (this.mode === "redo") return this.close();
    this.index += 1;
    if (this.index >= this.beats.length) return this.close();
    this.show();
  }

  private close(): void {
    this.done = true;
    if (this.mode === "first") finishFirstScene(this.state);
    resumeSave(this.state);
    this.scene.stop();
    this.scene.resume("farm");
  }
}
