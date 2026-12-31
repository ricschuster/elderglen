import Phaser from "phaser";
import type { GameState } from "../core/save";
import { BANDS, BUILT_FLOORS, mineMapId } from "../core/mines";
import { ROCK_KEYS } from "./art";
import { mark, tipOn } from "./marks";
import { frame, hintLine } from "./panel";
import { STATE_KEY } from "./state";
import { button, COLOR, inset, TEXT } from "./ui-kit";

/** Floor plates in a line; a band of 40 floors is two lines. */
const COLS = 20;
const PLATE = { x: 132, w: 38, h: 46, step: 39, line: 49 };
const TOP = 96;
const BAND_H = 108;

/**
 * The mine lift, drawn over the paused mine hall. It stops at every floor the
 * player has reached (note 22, decision 13) and takes them there at once. The
 * floors are plates, a band to a block with its ores beside it (note 167).
 */
export class LiftScene extends Phaser.Scene {
  private state!: GameState;
  private cursor = 0;
  private top = 0;
  private ring!: Phaser.GameObjects.Rectangle;

  constructor() {
    super("lift");
  }

  init(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
  }

  create(): void {
    frame(this, "Lift", () => this.close());
    this.top = Math.min(this.state.mines.deepest, BUILT_FLOORS);
    if (this.top < 1) {
      this.add.text(48, TOP, "The lift has not reached any floor yet.", {
        ...TEXT.body,
      });
      hintLine(this, "Esc: close");
      return;
    }
    hintLine(this, "Arrows: move   Enter: go   Esc: close");
    BANDS.forEach((band, i) => this.band(band, TOP + i * BAND_H));
    const deepest = this.at(this.top);
    this.add
      .rectangle(deepest.x, deepest.y, PLATE.w, PLATE.h)
      .setOrigin(0)
      .setStrokeStyle(3, COLOR.light);
    mark(
      this,
      deepest.x + PLATE.w - 14,
      deepest.y - 10,
      "pin",
      `Floor ${this.top}, the deepest reached`,
      16,
    );
    this.ring = this.add
      .rectangle(0, 0, PLATE.w, PLATE.h)
      .setOrigin(0)
      .setStrokeStyle(4, COLOR.gold);
    this.pick(this.top);
    const kb = this.input.keyboard;
    kb?.on("keydown-LEFT", () => this.pick(this.cursor - 1));
    kb?.on("keydown-RIGHT", () => this.pick(this.cursor + 1));
    kb?.on("keydown-UP", () => this.pick(this.cursor - COLS));
    kb?.on("keydown-DOWN", () => this.pick(this.cursor + COLS));
    kb?.on("keydown-ENTER", () => this.go(this.cursor));
  }

  private at(floor: number): { x: number; y: number } {
    const i = floor - 1;
    const band = BANDS.findIndex((b) => floor <= b.floors[1]!);
    const n = i - (BANDS[band]!.floors[0]! - 1);
    return {
      x: PLATE.x + (n % COLS) * PLATE.step,
      y: TOP + band * BAND_H + Math.floor(n / COLS) * PLATE.line,
    };
  }

  /** One band's ore pictures and plates; a band not reached is not shown. */
  private band(band: (typeof BANDS)[number], y: number): void {
    const [first, last] = [band.floors[0]!, band.floors[1]!];
    if (first > this.top) return;
    const words = `${band.name}, floors ${first} to ${last}`;
    band.ores.forEach((ore, i) => {
      const rock = this.add
        .image(28 + i * 32, y + 32, ROCK_KEYS[ore.kind])
        .setOrigin(0)
        .setScale(2);
      tipOn(rock, `${words}: ${ore.kind} ore`);
    });
    for (let floor = first; floor <= last; floor++) {
      const p = this.at(floor);
      if (floor > this.top)
        inset(this, p.x, p.y, PLATE.w, PLATE.h).setAlpha(0.35);
      else
        button(this, p.x, p.y, PLATE.w, PLATE.h, String(floor), () =>
          this.go(floor),
        );
    }
  }

  private pick(floor: number): void {
    this.cursor = Phaser.Math.Clamp(floor, 1, this.top);
    const p = this.at(this.cursor);
    this.ring.setPosition(p.x, p.y);
  }

  private go(floor: number): void {
    this.scene.stop();
    this.scene.resume("farm", {
      goto: { map: mineMapId(floor), entry: "from_above" },
    });
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
