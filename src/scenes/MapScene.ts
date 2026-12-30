import { lightTip } from "./farm-tap";
import { audio } from "../audio/engine";
import { isGuest } from "../net/session";
import Phaser from "phaser";
import { HALL_ART_MAP } from "../core/hall-art";
import { headTop } from "../core/portrait";
import {
  currentGoal,
  openGoals,
  type GoalView,
  HALL_PIN,
  HALL_WAY,
} from "../core/goals";
import type { GameState } from "../core/save";
import {
  areaOf,
  sightOf,
  stepArea,
  VALLEY_AREAS,
  type Sight,
  type ValleyArea,
} from "../core/valleymap";
import { legWords } from "../core/homeway";
import { holdsOf } from "../core/worldflags";
import { dressedLook } from "../core/look";
import { playerLook } from "../core/mirror";
import { personLookOf } from "./art";
import { BODY_H, BODY_W, paintBody } from "./art-body";
import type { FarmScene } from "./FarmScene";
import { footWords, frame } from "./panel";
import { STATE_KEY } from "./state";
import { button, INK, TEXT, type UiButton } from "./ui-kit";
import { COMPASS_AT, paintValleyMap } from "./valley-map-draw";

/** Where the drawing stands in the menu box, and its units per art pixel. */
const MAP_X = 48;
const MAP_Y = 56;
const S = 2;
const SIDE_X = 720;
/** The lowest the button under the words may stand: above the farmer's own line. */
const LEAD_LOW = 366;
const SIDE_W = 188;
/** Vellum, behind the lettering so it reads over the drawing. */
const HALO = "#f8dcac";

/** How far under its mark, in art pixels, each name is lettered. */
const LABEL_DY: Record<string, number> = {
  farm: 30,
  hearthwell: 29,
  forest: 31,
  "secret-woods": 27,
  mountain: 27,
  mines: 24,
  quarry: 18,
  delta: 20,
  beach: 22,
  cove: 17,
};

/** Where the pin's head stands from its mark, in menu units, so it hides no name. */
const PIN_AT: Record<string, [number, number]> = {
  farm: [-30, -44],
  quarry: [46, -30],
};

const at = (a: ValleyArea) => ({ x: MAP_X + a.x * S, y: MAP_Y + a.y * S });

/**
 * The Map tab (note 56): a drawn map of the home valley with the farmer's face
 * on the area where he stands. Point at, tap or arrow to a place to read its
 * name and a line about it beside the map. It only shows; there is no travel.
 */
export class MapScene extends Phaser.Scene {
  private shown: ValleyArea[] = [];
  private sights: Record<string, Sight> = {};
  private here = "farm";
  private selected = "farm";
  private ring!: Phaser.GameObjects.Graphics;
  private nameText!: Phaser.GameObjects.Text;
  private noteText!: Phaser.GameObjects.Text;
  private lineText!: Phaser.GameObjects.Text;
  private goalText!: Phaser.GameObjects.Text;
  private lead!: UiButton;
  private goals: GoalView[] = [];
  private current: GoalView | undefined;

  constructor() {
    super("map");
  }

  create(): void {
    const g = this.registry.get(STATE_KEY) as GameState;
    frame(this, "Map", () => undefined);
    const holds = holdsOf(g);
    this.sights = Object.fromEntries(
      VALLEY_AREAS.map((a) => [
        a.id,
        sightOf(a, holds, (id) => g.guide.visited(id)),
      ]),
    );
    this.shown = VALLEY_AREAS.filter((a) => this.sights[a.id] !== "hidden");
    const farm = this.scene.get("farm") as FarmScene;
    this.here = areaOf(farm.mapId, Math.floor((farm.player?.x ?? 0) / 16));
    this.selected = this.here;

    this.add
      .image(MAP_X, MAP_Y, paintValleyMap(this, this.sights))
      .setOrigin(0)
      .setScale(S);
    this.add
      .text(MAP_X + COMPASS_AT[0] * S, MAP_Y + COMPASS_AT[1] * S - 42, "N", {
        ...TEXT.body,
      })
      .setOrigin(0.5);
    this.ring = this.add.graphics();
    this.goals = openGoals(g);
    this.current = currentGoal(g);
    for (const a of this.shown) this.place(a);
    for (const a of this.shown) this.goalMark(a);
    this.marker(g);
    this.side(g);

    const kb = this.input.keyboard;
    for (const [key, dx, dy] of [
      ["LEFT", -1, 0],
      ["RIGHT", 1, 0],
      ["UP", 0, -1],
      ["DOWN", 0, 1],
    ] as const)
      kb?.on(`keydown-${key}`, () =>
        this.select(stepArea(this.shown, this.selected, dx, dy)),
      );
    this.select(this.here);
  }

  /** The name of a place and the spot that picks it. */
  private place(a: ValleyArea): void {
    const { x, y } = at(a);
    const label = this.add
      .text(x, y + (LABEL_DY[a.id] ?? 20) * S, a.name, TEXT.body)
      .setOrigin(0.5)
      .setStroke(HALO, 6)
      .setAlpha(this.sights[a.id] === "faint" ? 0.6 : 1);
    const pick = () => this.select(a.id);
    // The hall is no place of its own on the map, and players look for it there (note 148, player n14).
    if (a.id === "hearthwell")
      this.add
        .text(x, label.y + 20, "and the village hall", TEXT.small)
        .setOrigin(0.5)
        .setStroke(HALO, 6);
    for (const zone of [
      this.add.zone(x, y, 88, 64),
      this.add.zone(label.x, label.y, Math.max(88, label.width + 8), 28),
    ]) {
      zone.setInteractive();
      zone.on("pointerover", pick);
      zone.on("pointerdown", pick);
    }
  }

  /** A gold star where the current goal is, and a fainter, smaller one where others are (note 148). */
  private goalMark(a: ValleyArea): void {
    const now = this.current?.where === a.id;
    if (!now && !this.goals.some((o) => o.where === a.id)) return;
    const { x, y } = at(a);
    const star = this.add
      .star(x + 34, y - 20, 5, now ? 7 : 4, now ? 15 : 9, 0xf2c14e)
      .setStrokeStyle(now ? 4 : 2, 0x3d211f)
      .setAlpha(now ? 1 : 0.6);
    if (now)
      this.tweens.add({
        targets: star,
        scale: 1.2,
        duration: 700,
        yoyo: true,
        repeat: -1,
        ease: "Sine.inOut",
      });
  }

  /** What to do at a place: its most pressing goals, the current one first. */
  /** What there is to do at a place, the fullest words first and shorter ones for when they do not fit. */
  private goalsAt(id: string): string[] {
    const here = this.goals.filter((o) => o.where === id);
    const first = here.find((o) => o.id === this.current?.id) ?? here[0];
    if (!first) return [];
    const more = here.length - 1;
    const way = first.spot ? `\n${first.spot}. ${HALL_WAY}` : "";
    const line = `Goal: ${first.line}`;
    const rest = more > 0 ? `\n(and ${more} more in the journal)` : "";
    return [line + way + rest, line + rest, line];
  }

  /** The farmer's face on a pin above the area he stands in. */
  private marker(g: GameState): void {
    const a = this.shown.find((s) => s.id === this.here);
    if (!a) return;
    const { x, y } = at(a);
    const [dx, dy] = PIN_AT[a.id] ?? [0, -52];
    const pin = this.add.container(x + dx, Math.max(MAP_Y + 26, y + dy));
    const back = this.add.graphics();
    back.fillStyle(0x3d211f).fillTriangle(-9, 16, 9, 16, 0, 32);
    back.fillCircle(0, 0, 22).fillStyle(0xf7f2e1).fillCircle(0, 0, 18);
    pin.add([back, this.face(g, 0, 0, 2)]);
    this.tweens.add({
      targets: pin,
      y: pin.y - 4,
      duration: 600,
      yoyo: true,
      repeat: -1,
      ease: "Sine.inOut",
    });
  }

  /** The farmer's head, centred on (x, y). */
  private face(
    g: GameState,
    x: number,
    y: number,
    scale: number,
  ): Phaser.GameObjects.Image {
    const look = dressedLook(playerLook(g, g.players.localId), g.wardrobe);
    const key = "map-face";
    paintBody(
      this,
      "map-body",
      look.body,
      personLookOf(look),
      look.hairStyle,
      key,
    );
    const source = this.textures.get(key).getSourceImage() as CanvasImageSource;
    const probe = document.createElement("canvas");
    probe.width = BODY_W;
    probe.height = BODY_H;
    const ctx = probe.getContext("2d", { willReadFrequently: true })!;
    ctx.drawImage(source, 0, 0);
    const top = headTop(ctx.getImageData(0, 0, BODY_W, BODY_H).data, BODY_W);
    const crop = { y: top, h: 15 };
    return this.add
      .image(x, y, key)
      .setOrigin(0.5, (crop.y + crop.h / 2) / BODY_H)
      .setCrop(0, crop.y, BODY_W, crop.h)
      .setScale(scale);
  }

  /** The column beside the map, so what is read never covers it. */
  private side(g: GameState): void {
    const wrap = { wordWrap: { width: SIDE_W } };
    this.nameText = this.add.text(SIDE_X, 64, "", {
      ...TEXT.title,
      color: INK.gold,
      ...wrap,
    });
    this.lineText = this.add.text(SIDE_X, 0, "", { ...TEXT.body, ...wrap });
    this.noteText = this.add.text(SIDE_X, 0, "", { ...TEXT.small, ...wrap });
    this.goalText = this.add.text(SIDE_X, 0, "", {
      ...TEXT.body,
      color: INK.gold,
      ...wrap,
    });
    this.lead = button(this, SIDE_X, 340, SIDE_W, 40, "Lead me there", () =>
      this.leadOn(),
    );
    this.input.keyboard?.on("keydown-ENTER", () => this.leadOn());
    // The map shows each place as one mark, so it cannot show where on the farm the player stands (note 148).
    const way = (this.scene.get("farm") as FarmScene).wayHome();
    this.face(g, SIDE_X + 16, 424, 2);
    this.add
      .text(
        SIDE_X + 40,
        424,
        way.length ? `Home: ${legWords(way.slice(0, 2))}` : "You are here",
        { ...TEXT.body, wordWrap: { width: SIDE_W - 40 } },
      )
      .setOrigin(0, 0.5);
    this.add.text(
      SIDE_X,
      448,
      this.sys.game.device.input.touch
        ? footWords("Tap a place.")
        : "Arrows pick a place.",
      { ...TEXT.small, ...wrap },
    );
  }

  /** "From here: south, then west.": a player looked for the way to the delta half a day long (note 148, player 24). */
  private wayTo(id: string): string {
    const farm = this.scene.get("farm") as FarmScene;
    if (id === this.here || this.sights[id] !== "open") return "";
    const go = farm.wayToArea(id);
    if (!go) return "";
    // The mines are drawn north-east, and the way there begins north-west: say what it leads by (player m9).
    const via = farm.viaArea(id);
    return via
      ? `The way leads by ${via}. First go ${go}.`
      : `From here: ${go}.`;
  }

  /**
   * What the button leads to. The village is one mark on the map, and the hall stands far north of it out of sight: a
   * player searched it for two hours (note 148, player m19). The way to it leads through the village anyway.
   */
  private leadsTo(id: string): string {
    return id === "hearthwell" ? HALL_PIN : id;
  }

  private farmMap(): string {
    return (this.scene.get("farm") as FarmScene).mapId;
  }

  /** Whether the farm can lead the farmer there: somewhere else, open, and not in a guest's game. */
  private canLead(id: string): boolean {
    if (id === "hearthwell" && this.farmMap() === HALL_ART_MAP) return false;
    const home =
      id === "farm" &&
      (this.scene.get("farm") as FarmScene).wayHome().length > 0;
    return (
      (id !== this.here || id === "hearthwell" || home) &&
      this.sights[id] === "open" &&
      !isGuest()
    );
  }

  /** Lead to the chosen place in the box under the clock, or stop (note 148, player 30). */
  private leadOn(): void {
    if (!this.canLead(this.selected)) return;
    const farm = this.scene.get("farm") as FarmScene;
    const to = this.leadsTo(this.selected);
    farm.pinArea(farm.pinned === to ? undefined : to);
    audio.sfx("ui.confirm");
    this.select(this.selected);
  }

  private select(id: string): void {
    const a = this.shown.find((s) => s.id === id);
    if (!a) return;
    this.selected = id;
    this.nameText.setText(a.name);
    const way = this.wayTo(id);
    this.lineText
      .setText(way ? `${a.line}\n${way}` : a.line)
      .setY(this.nameText.y + this.nameText.height + 12);
    this.noteText
      .setText(this.sights[id] === "faint" ? "No way there yet." : "")
      .setY(this.lineText.y + this.lineText.height + 16);
    const farm = this.scene.get("farm") as FarmScene;
    const led = farm.pinned === this.leadsTo(id);
    this.lead.setLabel(
      led
        ? "Stop leading"
        : id === "hearthwell"
          ? "Lead me to the hall"
          : id === "farm"
            ? "Lead me home"
            : "Lead me there",
    );
    this.lead.setVisible(this.canLead(id));
    if (led)
      this.noteText.setText(
        `The box under the clock leads you there today. ${lightTip(farm)}`,
      );
    this.goalText
      .setText("")
      .setY(
        this.noteText.y + (this.noteText.text ? this.noteText.height + 12 : 0),
      );
    // The words used to run on behind the button (player m1).
    for (const words of this.goalsAt(id)) {
      const { y, height } = this.goalText.setText(words);
      if (y + height + 12 <= LEAD_LOW) break;
      // Where even the shortest has no room there is none (player n13).
      this.goalText.setText("");
    }
    this.lead.move(
      SIDE_X,
      // Always in one place, so that a finger finds it again for the next one.
      LEAD_LOW,
    );
    // A broken gold ring round the chosen mark.
    const { x, y } = at(a);
    this.ring.clear().lineStyle(4, 0x946221);
    for (let i = 0; i < 16; i += 2)
      this.ring
        .beginPath()
        .arc(x, y, 46, (i * Math.PI) / 8, ((i + 1.3) * Math.PI) / 8)
        .strokePath();
  }
}
