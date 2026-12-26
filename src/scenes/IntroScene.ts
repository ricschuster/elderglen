import Phaser from "phaser";
import { audio } from "../audio/engine";
import { resolveMapId } from "../core/farmtypes";
import { markTile } from "../core/map";
import type { GameState } from "../core/save";
import { ARRIVAL_SCENE, finishStory, STORY_LINES } from "../core/storyscenes";
import { coverStep } from "../core/titleview";
import { bodyFrame } from "../core/body";
import { mapFiles } from "../content/maps";
import { paintVillagers, PLAYER_BODY_KEY, PLAYER_ORIGIN_Y } from "./art-body";
import { villagerKey } from "./art-people";
import { DialogueBox } from "./DialogueScene";
import { WINDOW_FILL } from "./panel";
import { STATE_KEY } from "./state";
import { propTexture } from "./story-props";
import { titleBackdrop } from "./title-flow";
import { COLOR, fontPx, INK, panel, TEXT } from "./ui-kit";

const LANE_LINES = [1, 2, 3, 4, 5].map((n) => `ar.lane.${n}`);
/** Where the wheels stand, in picture pixels below the middle of the window; the talk box starts at 23. */
const ROAD_Y = 20;
/** The cart's middle: a little left, so the mule and the cart are centred together. */
const CART_X = -14;
/** Milliseconds a picture: the wheel's three make one spoke's turn, the mule's four a stride. */
const WHEEL_MS = 92;
const MULE_MS = 170;
/** How fast the near ground goes by, in picture pixels a second. */
const PACE = 34;

/** A strip that tiles sideways and goes by: farther ones slower. */
interface Strip {
  key: string;
  y: number;
  speed: number;
}
const STRIPS: Strip[] = [
  { key: "intro-hills", y: ROAD_Y + 50, speed: 0.25 },
  // The wheels stand on row 27 of its 188.
  { key: "intro-road", y: ROAD_Y + 161, speed: 1 },
];

/**
 * How a new game opens (note 148): Oriel's letter, then the cart into the valley with Lane.
 * Cuthbert's welcome follows on the farm as a story scene (`arrival`). A press goes on; Escape
 * or Skip goes straight to the farm, past the welcome too.
 */
export class IntroScene extends Phaser.Scene {
  private state!: GameState;
  private onPress: (() => void) | undefined;
  private box: DialogueBox | undefined;
  private strips: { o: Phaser.GameObjects.TileSprite; speed: number }[] = [];
  private riders: { o: Phaser.GameObjects.Image; y: number }[] = [];
  private mule: Phaser.GameObjects.Image | undefined;
  private leaving = false;

  constructor() {
    super("intro");
  }

  create(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.onPress = undefined;
    this.box = undefined;
    this.strips = [];
    this.riders = [];
    this.mule = undefined;
    this.leaving = false;
    titleBackdrop(this);
    const press = () => this.onPress?.();
    this.input.on("pointerdown", press);
    const kb = this.input.keyboard;
    for (const key of ["ENTER", "SPACE", "X", "C"])
      kb?.on(`keydown-${key}`, press);
    kb?.on("keydown-ESC", () => this.leave(true));
    this.letter();
  }

  update(time: number, delta: number): void {
    this.box?.tick();
    const step = (PACE * delta) / 1000;
    for (const s of this.strips) s.o.tilePositionX += step * s.speed;
    // The cart rocks by whole pixels; the riders a beat behind it.
    this.riders.forEach((r, i) =>
      r.o.setY(r.y - (Math.sin(time / 190 - i * 0.7) > 0.55 ? 1 : 0)),
    );
    if (this.mule?.texture.has("intro-mule-0"))
      this.mule.setFrame(`intro-mule-${Math.floor(time / 170) % 4}`);
  }

  private words(id: string): string {
    return (STORY_LINES[id] ?? id).replace(
      "{name}",
      this.state.look.name || "Our farmer",
    );
  }

  private skipButton(): void {
    this.add
      .text(930, 14, "Skip (Esc)", {
        ...TEXT.body,
        color: INK.light,
        stroke: INK.outline,
        strokeThickness: 4,
      })
      .setOrigin(1, 0)
      .setDepth(60)
      .setInteractive({ useHandCursor: true })
      .on("pointerdown", (...x: unknown[]) => {
        (x[3] as Phaser.Types.Input.EventData).stopPropagation();
        this.leave(true);
      });
  }

  /** Oriel's letter: one page of vellum over the valley. */
  private letter(): void {
    const page = [
      panel(this, 220, 70, 520, 372),
      this.add.text(264, 118, this.words("ar.letter"), {
        ...TEXT.body,
        lineSpacing: 6,
        wordWrap: { width: 432 },
      }),
      this.add
        .text(696, 382, "Oriel Thimblemoss", { ...fontPx(2), color: INK.gold })
        .setOrigin(1, 0),
      this.add
        .text(480, 470, "Press to go on", {
          ...TEXT.body,
          color: INK.light,
          stroke: INK.outline,
          strokeThickness: 4,
        })
        .setOrigin(0.5),
    ];
    this.skipButton();
    audio.sfx("ui.open");
    // A press left over from the new game screen must not turn the page unread.
    this.time.delayedCall(400, () => {
      this.onPress = () => {
        this.onPress = undefined;
        this.fade(() => {
          for (const o of page) o.destroy();
          this.cart();
        });
      };
    });
  }

  /** To black, change what is seen, and back. */
  private fade(change: () => void): void {
    const dark = this.add
      .rectangle(480, 270, WINDOW_FILL, WINDOW_FILL, COLOR.outline)
      .setDepth(50)
      .setAlpha(0);
    this.tweens.add({
      targets: dark,
      alpha: 1,
      duration: 350,
      onComplete: () => {
        change();
        this.tweens.add({
          targets: dark,
          alpha: 0,
          duration: 350,
          onComplete: () => dark.destroy(),
        });
      },
    });
  }

  /** The road into the valley, drawn in the title picture's own pixels. */
  private cart(): void {
    if (!this.textures.exists(villagerKey("aldreth"))) paintVillagers(this);
    const world = this.add.container(480, 270);
    const fit = () => {
      const { width, height } = this.scale.gameSize;
      world.setScale(coverStep(width, height) / this.cameras.main.zoom);
    };
    this.events.on("prerender", fit);
    this.events.once("shutdown", () => this.events.off("prerender", fit));
    fit();

    for (const s of STRIPS) {
      if (!this.textures.exists(s.key)) continue;
      const { height } = this.textures.get(s.key).getSourceImage();
      const o = this.add
        .tileSprite(0, s.y, 640, height, s.key)
        .setOrigin(0.5, 1);
      world.add(o);
      this.strips.push({ o, speed: s.speed });
    }
    const ride = (o: Phaser.GameObjects.Image, y: number) => {
      world.add(o);
      this.riders.push({ o, y });
    };
    const side = bodyFrame("right", false, 0, false);
    const seat = (key: string, x: number, y: number) =>
      ride(
        this.add.image(x, y, key, side.name).setOrigin(0.5, PLAYER_ORIGIN_Y),
        y,
      );
    seat(PLAYER_BODY_KEY, CART_X - 10, ROAD_Y - 18);
    seat(villagerKey("aldreth"), CART_X + 5, ROAD_Y - 18);
    const cart = this.textures.exists("intro-cart")
      ? "intro-cart"
      : propTexture(this, "handcart");
    const body = this.add.image(CART_X, ROAD_Y, cart).setOrigin(0.5, 1);
    ride(body, ROAD_Y);
    if (this.textures.exists("intro-mule-0")) {
      this.mule = this.add
        .image(CART_X + 38, ROAD_Y, "intro-mule-0")
        .setOrigin(0.5, 1);
      world.add(this.mule);
    }
    // Each picture of a sheet is a texture of its own, so a step is a new texture.
    const cycle = (
      o: Phaser.GameObjects.Image | undefined,
      delay: number,
      keys: string[],
    ) => {
      if (!o || !keys.every((k) => this.textures.exists(k))) return;
      let i = 0;
      const callback = () => o.setTexture(keys[++i % keys.length]!);
      this.time.addEvent({ delay, loop: true, callback });
    };
    cycle(body, WHEEL_MS, ["intro-cart", "intro-cart-1", "intro-cart-2"]);
    cycle(
      this.mule,
      MULE_MS,
      [0, 1, 2, 3].map((n) => `intro-mule-${n}`),
    );
    this.box = new DialogueBox(this);
    this.time.delayedCall(900, () => this.speak(0));
  }

  private speak(i: number): void {
    const line = LANE_LINES[i];
    if (this.leaving) return;
    if (!line) return this.leave(false);
    const box = this.box!;
    box.say("Lane", this.words(line), "aldreth", () => this.speak(i + 1));
    const tap = (): void => {
      this.onPress = undefined;
      if (box.press()) this.onPress = tap;
    };
    this.onPress = tap;
  }

  /** On to the farm, where the player stands when Cuthbert's welcome is over. */
  private leave(skip: boolean): void {
    if (this.leaving) return;
    this.leaving = true;
    this.onPress = undefined;
    if (skip) finishStory(this.state, ARRIVAL_SCENE);
    const json = mapFiles[resolveMapId("farm", this.state.farmType)]!;
    this.scene.start("farm", {
      map: "farm",
      entry: "from_house",
      ...markTile(json, "ar_player"),
    });
  }
}
