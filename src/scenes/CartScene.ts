import Phaser from "phaser";
import {
  CART_STOPS,
  cartArrival,
  cartDestinations,
  type CartStop,
} from "../core/roomrewards";
import type { GameState } from "../core/save";
import { mark } from "./marks";
import { frame, hintLine } from "./panel";
import { STATE_KEY } from "./state";
import { button, COLOR, TEXT } from "./ui-kit";
import { paintValleyMap, valleySights } from "./valley-map-draw";

/** Where each stop lies on the valley map's drawing, in its art pixels. */
const SPOTS: Record<string, [number, number]> = {
  farm: [96, 108],
  square: [188, 122],
  hall: [236, 86],
  mine: [222, 42],
};
/** The part of the drawing that holds the stops, and where it stands, at 2 units a pixel. */
const CUT = { y: 10, h: 170 };
const VIEW = { x: 152, y: 96, s: 2 };
const PLATE = { w: 150, h: 36 };

/**
 * The cart screen (note 16, the Hearth room's reward). Free: pick a stop on the
 * valley map and ride (note 167). The farm scene reads `goto` from the resume
 * data and travels.
 */
export class CartScene extends Phaser.Scene {
  private state!: GameState;
  private from!: string;
  private stops: CartStop[] = [];
  private cursor = 0;
  private ring!: Phaser.GameObjects.Rectangle;

  constructor() {
    super("cart");
  }

  init(data: { from: string }): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.from = data.from;
  }

  create(): void {
    const { message } = frame(this, "The cart", () => this.close());
    message.setText("Where to? The ride is free.");
    hintLine(this, "Arrows: move   Enter: ride   Esc: close");
    this.add
      .image(
        VIEW.x,
        VIEW.y - CUT.y * VIEW.s,
        paintValleyMap(this, valleySights(this.state)),
      )
      .setOrigin(0)
      .setScale(VIEW.s)
      .setCrop(0, CUT.y, 328, CUT.h);
    this.add
      .rectangle(VIEW.x, VIEW.y, 328 * VIEW.s, CUT.h * VIEW.s, 0, 0)
      .setOrigin(0)
      .setStrokeStyle(4, COLOR.ink);
    this.stops = cartDestinations(this.from, this.state.day.clock.day);
    for (const stop of this.stops) {
      const at = this.pinAt(stop, "pin", stop.name);
      button(
        this,
        at.x - PLATE.w / 2,
        at.y + 4,
        PLATE.w,
        PLATE.h,
        stop.name,
        () => this.ride(stop),
      );
    }
    const here = CART_STOPS.find((s) => s.id === this.from);
    if (here) this.pinAt(here, "tick", `You are here: ${here.name}`);
    this.ring = this.add
      .rectangle(0, 0, PLATE.w, PLATE.h)
      .setOrigin(0)
      .setStrokeStyle(4, COLOR.gold);
    this.cursor = 0;
    this.pick(0);
    const kb = this.input.keyboard;
    for (const key of ["LEFT", "UP"])
      kb?.on(`keydown-${key}`, () => this.pick(-1));
    for (const key of ["RIGHT", "DOWN"])
      kb?.on(`keydown-${key}`, () => this.pick(1));
    kb?.on("keydown-ENTER", () => {
      const stop = this.stops[this.cursor];
      if (stop) this.ride(stop);
    });
    kb?.on("keydown-ESC", () => this.close());
  }

  /** A mark standing on the stop's spot; gives the spot on the screen. */
  private pinAt(
    stop: CartStop,
    name: "pin" | "tick",
    words: string,
  ): { x: number; y: number } {
    const [mx, my] = SPOTS[stop.id] ?? [164, 90];
    const x = VIEW.x + mx * VIEW.s;
    const y = VIEW.y + (my - CUT.y) * VIEW.s;
    mark(this, x - 16, y - 30, name, words);
    if (name === "tick")
      this.add
        .text(x, y + 14, stop.name, TEXT.small)
        .setOrigin(0.5)
        .setBackgroundColor("#f2ddb0")
        .setPadding(6, 2);
    return { x, y };
  }

  private pick(step: number): void {
    const n = this.stops.length;
    if (!n) return void this.ring.setVisible(false);
    this.cursor = (this.cursor + step + n) % n;
    const [mx, my] = SPOTS[this.stops[this.cursor]!.id] ?? [164, 90];
    this.ring.setPosition(
      VIEW.x + mx * VIEW.s - PLATE.w / 2,
      VIEW.y + (my - CUT.y) * VIEW.s + 4,
    );
  }

  private ride(stop: CartStop): void {
    this.scene.stop();
    this.scene.resume("farm", { goto: cartArrival(this.state, stop) });
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
