import Phaser from "phaser";
import { audio } from "../audio/engine";
import { mapFiles, maps } from "../content/maps";
import { BUILDINGS, SILO_BUILD_DAYS } from "../core/animals";
import { farmTypeById } from "../core/farmtypes";
import {
  clampSpot,
  clampView,
  edgePush,
  firstSpot,
  judgeSpot,
  pressMeans,
  spotUnder,
  standingRect,
  thingRect,
  viewShowing,
  type Spot,
  type Thing,
} from "../core/placeview";
import { POND_BUILD_DAYS } from "../core/pond";
import type { Intent } from "../core/protocol";
import type { GameState } from "../core/save";
import { cornerScroll, menuZoom, type Rect } from "../core/view";
import { currentSession } from "../net/session";
import { drawnHolds } from "./art-options";
import { outsideColour } from "./art-interiors";
import { DEPTH, sortDepth } from "./depth";
import { takeEsc } from "./escape";
import { syncAnimals } from "./farm-animals";
import { thingParts } from "./farm-draw";
import { syncPet } from "./farm-pet";
import { FarmScene, type SceneData } from "./FarmScene";
import { dispatch } from "./guestlive";
import { updateLoops } from "./machine-loops";
import { drawMapArtBeside } from "./mapart";
import { UI_SIZE_KEY } from "./panel";
import { updatePonds } from "./pond-draw";
import { STATE_KEY } from "./state";
import { INK, TEXT, button, panel } from "./ui-kit";

export interface PlacementData {
  building: Thing;
  /** The cabin to move (`building` "cabin" only; always a move). */
  cabinId?: number;
  /** Order a new building on the spot, or move the one that stands. */
  mode: "order" | "move";
}

/** How fast the view moves at an edge or by WASD, in tiles a second. */
const VIEW_SPEED = 20;
/** How near the window's edge the pointer moves the view, in screen pixels. */
const RIM = 36;
/** How near the edge a dragged spot moves it: a finger does not reach the glass's rim. */
const TOUCH_RIM = 72;
/** With other players the farm may change under the view: how often it is looked at again. */
const LOOK_AGAIN_MS = 1000;
/** Nobody stands on the farm while it is shown: far from every tree, light and animal. */
const NOWHERE = -99999;
const STILL = { x: 0, y: 0 };
const GREEN = 0x35c759;
const RED = 0xe0321f;
/** The sign, and the buttons at the bottom right, in interface units. */
const SIGN_W = 560;
const SIGN_H = 116;
const BUTTON = { w: 150, h: 44, gap: 14 };

/** The words for a placeable: its name on the sign and the noun in a sentence. */
function wordsOf(b: Thing): { name: string; noun: string } {
  if (b === "pond") return { name: "Fish pond", noun: "pond" };
  if (b === "cabin") return { name: "Cabin", noun: "cabin" };
  if (b === "silo") return { name: "Silo", noun: "silo" };
  return b === "greenhouse"
    ? { name: "Greenhouse", noun: "greenhouse" }
    : BUILDINGS[b];
}

/**
 * Placing a building on the real farm (`docs/design/160_building_placing_view.md`), from the carpenter's counter.
 * It is the farm scene under its own key, drawing the farm and nothing else: none of what makes the farm run is
 * started here. The play scene stays paused at the counter below, on its own map and tile, so the save, the clock,
 * the music and what other players see come from there as at any counter.
 */
export class PlacementScene extends FarmScene {
  private building: Thing = "coop";
  private mode: PlacementData["mode"] = "order";
  private cabinId = 0;
  /** The spot's top left tile, what is said of it, and if the building may stand there. */
  private gx = 0;
  private gy = 0;
  private free = false;
  private spot: Spot | undefined;
  /** What the window shows of the farm, in world pixels, and how far it may go. */
  private view: Rect = { x: 0, y: 0, w: 1, h: 1 };
  private limits: Rect = { x: 0, y: 0, w: 1, h: 1 };
  private washes!: Phaser.GameObjects.Graphics;
  private marks!: Phaser.GameObjects.Graphics;
  private parts: {
    image: Phaser.GameObjects.Image;
    over: Phaser.GameObjects.Image;
    x: number;
    y: number;
    foot?: number;
  }[] = [];
  private ui: { destroy(): void }[] = [];
  private line!: Phaser.GameObjects.Text;
  private touchUi = false;
  /** The mouse in the window, once it has moved there; the arrow keys take the spot from it. */
  private mouse: { x: number; y: number; leads: boolean } | undefined;
  /** A finger on the spot (with where it holds it, in tiles) or on the farm. */
  private finger:
    | {
        id: number;
        what: "drag" | "pan";
        x: number;
        y: number;
        dx: number;
        dy: number;
      }
    | undefined;
  private wasd: Phaser.Input.Keyboard.Key[] = [];
  private closing = false;
  private lookAgain = 0;

  constructor() {
    super("placement");
  }

  override init(data: Partial<SceneData> & Partial<PlacementData>): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.building = data.building ?? "coop";
    this.mode = data.mode ?? "order";
    this.cabinId = data.cabinId ?? 0;
    this.mapId = farmTypeById(this.state.farmType).map;
    this.lifted =
      this.mode === "move"
        ? {
            thing: this.building,
            ...(this.building === "cabin" ? { cabin: this.cabinId } : {}),
          }
        : undefined;
    this.pos = { x: NOWHERE, y: NOWHERE };
    this.conditional = [];
    this.animalHerd = undefined;
    this.petActor = undefined;
    this.petBowl = undefined;
    this.spot = undefined;
    this.parts = [];
    this.ui = [];
    this.mouse = undefined;
    this.finger = undefined;
    this.closing = false;
    this.lookAgain = 0;
  }

  /** The play scene, paused at the counter. */
  private get play(): FarmScene {
    return this.scene.get("farm") as FarmScene;
  }

  override create(): void {
    const { width, height } = this.scale.gameSize;
    this.uiCamera = this.cameras.add(0, 0, width, height);
    const json = mapFiles[this.mapId]!;
    const holds = drawnHolds(this.state, this.mapId);
    this.map = this.standingMap(json, holds);
    let release = () => {};
    const world = this.paintMap(json, holds, (scene, options, passes) => {
      const beside = drawMapArtBeside(scene, options, passes);
      release = beside.release;
      return beside.art;
    });
    this.refreshHolds();
    this.makeLight(world);
    this.washes = this.add.graphics().setDepth(DEPTH.decal + 4);
    this.marks = this.add.graphics().setDepth(DEPTH.glow + 1);
    this.uiCamera.ignore([...world, this.washes, this.marks]);
    this.render();
    this.touchUi = this.play.controls.profile === "touch";
    this.layout();
    // The animals and the pet are where one coming home would find them, and stand still.
    syncAnimals(this, 0);
    if (!currentSession()) syncPet(this, 0);

    this.makeGhost();
    const size = thingRect(this.building, 0, 0);
    const at = firstSpot(
      this.mode === "move"
        ? standingRect(this.state, this.mapId, this.building, this.cabinId)
        : undefined,
      this.map.entry("from_house"),
      size,
      this.map,
    );
    const ts = this.map.tileSize;
    this.view.x = (at.x + size.w / 2) * ts - this.view.w / 2;
    this.view.y = (at.y + size.h / 2) * ts - this.view.h / 2;
    this.setSpot(at.x, at.y);
    this.lookAt(this.view);

    this.listen();
    // Under this view the counter and the room round it would only cost drawing time.
    const below = ["farm", "carpenter"];
    for (const key of below) this.scene.setVisible(false, key);
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      for (const key of below) this.scene.setVisible(true, key);
      release();
      // Put down by someone else (the host is gone): the counter must not stay behind, paused.
      if (!this.closing) this.scene.stop("carpenter");
    });
  }

  private listen(): void {
    const { input } = this;
    input.on(
      "pointerdown",
      (p: Phaser.Input.Pointer, over: Phaser.GameObjects.GameObject[]) => {
        if (over.length === 0) this.press(p);
      },
    );
    input.on(
      "pointermove",
      (p: Phaser.Input.Pointer, over: Phaser.GameObjects.GameObject[]) =>
        this.pointed(p, over.length > 0),
    );
    input.on("pointerup", (p: Phaser.Input.Pointer) => {
      if (this.finger?.id === p.id) this.finger = undefined;
    });
    input.on("gameout", () => (this.mouse = undefined));
    const kb = input.keyboard;
    if (kb) {
      const keys = Phaser.Input.Keyboard.KeyCodes;
      this.wasd = [keys.A, keys.D, keys.W, keys.S].map((k) => kb.addKey(k));
      kb.on("keydown-LEFT", () => this.nudge(-1, 0));
      kb.on("keydown-RIGHT", () => this.nudge(1, 0));
      kb.on("keydown-UP", () => this.nudge(0, -1));
      kb.on("keydown-DOWN", () => this.nudge(0, 1));
      kb.on("keydown-ENTER", () => this.confirm());
      kb.on("keydown-ESC", () => {
        takeEsc(this);
        this.finish("");
      });
    }
    // The play scene lays itself out first, so its zoom is the new one here.
    const resized = () => {
      this.layout();
      this.showSpot();
    };
    this.scale.on(Phaser.Scale.Events.RESIZE, resized);
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () =>
      this.scale.off(Phaser.Scale.Events.RESIZE, resized),
    );
  }

  /** The cameras for the window: the farm at the zoom of play, and the sign and buttons over it. */
  private layout(): void {
    const { width, height } = this.scale.gameSize;
    const zoom = this.play.cameras.main.zoom;
    const percent =
      (this.registry.get(UI_SIZE_KEY) as number | undefined) ?? 100;
    const scale = menuZoom(percent, width, height);
    this.cameras.main
      .setSize(width, height)
      .setZoom(zoom)
      .setBackgroundColor(outsideColour(this, this.mapId));
    const corner = cornerScroll(width, height, scale);
    this.uiCamera
      .setSize(width, height)
      .setZoom(scale)
      .setScroll(corner.x, corner.y);
    // Room past the first and last rows, so that the sign and the buttons never lie over the farm's edge.
    const ground = this.groundRect(0);
    const farm = this.map.bounds;
    const ts = this.map.tileSize;
    const top = Math.min(ground.y, farm.y * ts - (SIGN_H * scale) / zoom);
    const foot = Math.max(
      ground.y + ground.h,
      (farm.y + farm.h) * ts + ((BUTTON.h + 2 * BUTTON.gap) * scale) / zoom,
    );
    this.limits = { x: ground.x, y: top, w: ground.w, h: foot - top };
    const middle = {
      x: this.view.x + this.view.w / 2,
      y: this.view.y + this.view.h / 2,
    };
    const w = width / zoom;
    const h = height / zoom;
    this.lookAt({ x: middle.x - w / 2, y: middle.y - h / 2, w, h });
    this.drawUi(width / scale, height / scale);
  }

  /** The sign at the top, Cancel at the bottom right, and Confirm beside it on touch. */
  private drawUi(w: number, h: number): void {
    for (const o of this.ui) o.destroy();
    const before = new Set(this.children.list);
    const x = Math.round((w - SIGN_W) / 2);
    const name = wordsOf(this.building).name;
    const verb = this.mode === "order" ? "Place" : "Move";
    const mid = x + SIGN_W / 2;
    panel(this, x, 0, SIGN_W, SIGN_H, "panel", false);
    this.add
      .text(mid, 40, `${verb}: ${name}`, TEXT.title)
      .setOrigin(0.5)
      .setName("sign-title");
    this.line = this.add
      .text(mid, 74, "", {
        ...TEXT.body,
        align: "center",
        wordWrap: { width: SIGN_W - 60 },
      })
      .setOrigin(0.5)
      .setName("sign-line");
    const y = h - BUTTON.h - BUTTON.gap;
    const right = w - BUTTON.w - BUTTON.gap;
    button(this, right, y, BUTTON.w, BUTTON.h, "Cancel", () => this.finish(""));
    if (this.touchUi)
      button(
        this,
        right - BUTTON.w - BUTTON.gap,
        y,
        BUTTON.w,
        BUTTON.h,
        "Confirm",
        () => this.confirm(),
      );
    this.ui = this.children.list.filter((o) => !before.has(o));
    this.cameras.main.ignore(this.ui as Phaser.GameObjects.GameObject[]);
    this.sayLine();
  }

  /** The building's own pictures, see-through, each sorted as the farm sorts it. */
  private makeGhost(): void {
    this.parts = thingParts(this, this.building, this.cabinId).map((p) => {
      const image = this.add.image(0, 0, p.key).setOrigin(0).setAlpha(0.6);
      // The night darkens the picture with the farm: a fainter one over the dark keeps the building readable.
      const over = this.add
        .image(0, 0, p.key)
        .setOrigin(0)
        .setAlpha(0.4)
        .setDepth(DEPTH.glow + 0.5)
        .setVisible(false);
      this.uiCamera.ignore([image, over]);
      return { ...p, image, over };
    });
  }

  /** Show `view`, kept on the farm. */
  private lookAt(view: Rect): void {
    this.view = clampView(view, this.limits);
    const cam = this.cameras.main;
    const { x, y, w, h } = this.view;
    const px = (v: number) => Math.round(v * cam.zoom) / cam.zoom;
    cam.setScroll(px(x) - (cam.width - w) / 2, px(y) - (cam.height - h) / 2);
    // Now, not when it is drawn: the night is laid over what the camera shows (`drawGlow`).
    (cam as unknown as { preRender(): void }).preRender();
  }

  private showSpot(): void {
    const ts = this.map.tileSize;
    const r = thingRect(this.building, this.gx, this.gy);
    this.lookAt(
      viewShowing(
        this.view,
        { x: r.x * ts, y: r.y * ts, w: r.w * ts, h: r.h * ts },
        { x: 3 * ts, top: 5 * ts, bottom: 4 * ts },
      ),
    );
  }

  /** The tile at a point of the window. */
  private tileAt(p: { x: number; y: number }): { x: number; y: number } {
    const { zoom } = this.cameras.main;
    const ts = this.map.tileSize;
    return {
      x: Math.floor((this.view.x + p.x / zoom) / ts),
      y: Math.floor((this.view.y + p.y / zoom) / ts),
    };
  }

  /** The spot the mouse means. */
  private spotOf(p: { x: number; y: number }): { x: number; y: number } {
    const size = thingRect(this.building, 0, 0);
    return clampSpot(spotUnder(this.tileAt(p), size), size, this.map);
  }

  private press(p: Phaser.Input.Pointer): void {
    if (this.closing) return;
    if (p.wasTouch) {
      if (this.finger) return;
      if (!this.touchUi) {
        this.touchUi = true;
        this.layout();
      }
      const t = this.tileAt(p);
      const r = thingRect(this.building, this.gx, this.gy);
      // A tile round the spot counts as the spot: a finger is wide.
      const onSpot =
        t.x >= r.x - 1 &&
        t.x <= r.x + r.w &&
        t.y >= r.y - 1 &&
        t.y <= r.y + r.h;
      const what = pressMeans({ touch: true, onSpot, free: this.free });
      this.finger = {
        id: p.id,
        what: what === "drag" ? "drag" : "pan",
        x: p.x,
        y: p.y,
        dx: t.x - this.gx,
        dy: t.y - this.gy,
      };
      return;
    }
    if (!p.leftButtonDown()) return;
    const at = this.spotOf(p);
    const onSpot = at.x === this.gx && at.y === this.gy;
    const what = pressMeans({ touch: false, onSpot, free: this.free });
    if (what === "build") this.confirm();
    else if (what === "refuse") this.refuse();
    else this.setSpot(at.x, at.y);
  }

  private pointed(p: Phaser.Input.Pointer, onButton: boolean): void {
    if (p.wasTouch) {
      const f = this.finger;
      if (!f || f.id !== p.id) return;
      if (f.what === "pan") {
        const { zoom } = this.cameras.main;
        this.lookAt({
          ...this.view,
          x: this.view.x - (p.x - f.x) / zoom,
          y: this.view.y - (p.y - f.y) / zoom,
        });
      }
      f.x = p.x;
      f.y = p.y;
      if (f.what === "drag") this.follow();
      return;
    }
    // Over a button the pointer is on its way to press it: neither the spot nor the view goes along.
    if (onButton) {
      this.mouse = undefined;
      return;
    }
    this.mouse ??= { x: 0, y: 0, leads: true };
    this.mouse.x = p.x;
    this.mouse.y = p.y;
    this.mouse.leads = true;
    this.follow();
  }

  /** The spot goes to the finger that holds it, or to the mouse. */
  private follow(): void {
    const f = this.finger;
    if (f?.what === "drag") {
      const t = this.tileAt(f);
      this.setSpot(t.x - f.dx, t.y - f.dy);
    } else if (this.mouse?.leads) {
      const at = this.spotOf(this.mouse);
      this.setSpot(at.x, at.y);
    }
  }

  private nudge(dx: number, dy: number): void {
    if (this.mouse) this.mouse.leads = false;
    this.moveTo(this.gx + dx, this.gy + dy);
  }

  /** Put the spot on a tile and bring it into view. */
  moveTo(x: number, y: number): void {
    this.setSpot(x, y);
    this.showSpot();
  }

  /** Put the spot on a tile. What blocks it is looked for only when the tile is another. */
  private setSpot(x: number, y: number, again = false): void {
    const at = clampSpot({ x, y }, thingRect(this.building, 0, 0), this.map);
    if (!again && this.spot && at.x === this.gx && at.y === this.gy) return;
    this.gx = at.x;
    this.gy = at.y;
    this.spot = judgeSpot(
      this.state,
      maps.get(this.mapId),
      this.mapId,
      this.building,
      at.x,
      at.y,
      this.cabinId,
    );
    this.free = this.spot.free;
    this.drawSpot();
    this.sayLine();
  }

  private sayLine(refused = false): void {
    if (!this.spot) return;
    this.line
      .setText(
        refused ? `You can't build here. ${this.spot.line}` : this.spot.line,
      )
      .setColor(this.free ? INK.ink : INK.danger);
  }

  private drawSpot(): void {
    const ts = this.map.tileSize;
    this.washes.clear();
    this.marks.clear();
    for (const s of this.spot?.squares ?? []) {
      const x = s.x * ts;
      const y = s.y * ts;
      const colour = s.free ? GREEN : RED;
      this.washes.fillStyle(colour, 0.6).fillRect(x, y, ts, ts);
      // Over the building, the trees and the night: a rim, and a cross where something is in the way.
      this.marks
        .fillStyle(colour, 0.16)
        .fillRect(x, y, ts, ts)
        .lineStyle(1, colour, 0.95)
        .strokeRect(x + 0.5, y + 0.5, ts - 1, ts - 1);
      if (!s.free)
        this.marks
          .lineStyle(2, RED, 1)
          .lineBetween(x + 4, y + 4, x + ts - 4, y + ts - 4)
          .lineBetween(x + ts - 4, y + 4, x + 4, y + ts - 4);
    }
    for (const p of this.parts) {
      p.over.setPosition(this.gx * ts + p.x, this.gy * ts + p.y);
      p.image
        .setPosition(this.gx * ts + p.x, this.gy * ts + p.y)
        .setDepth(
          p.foot === undefined
            ? DEPTH.decal + 4.5
            : sortDepth(this.gy * ts + p.foot),
        );
    }
  }

  private refuse(): void {
    audio.sfx("ui.error");
    this.sayLine(true);
  }

  private confirm(): void {
    if (this.closing) return;
    // The farm may have changed since the spot was judged, with others on it.
    this.setSpot(this.gx, this.gy, true);
    if (!this.free) return this.refuse();
    const b = this.building;
    const noun = wordsOf(b).noun;
    const at = { x: this.gx, y: this.gy };
    // The host judges every order and move (note 108 group 5); a guest's answer comes later.
    const send = (intent: Intent, done: string): void => {
      const why = dispatch(this.state, intent);
      audio.sfx(why && why !== "sent" ? "ui.error" : "world.place");
      this.finish(why === "sent" ? "Sent to the host." : (why ?? done));
    };
    if (b === "cabin")
      return send(
        { kind: "carp-cabin-move", id: this.cabinId, ...at },
        "The cabin now stands in its new place.",
      );
    if (b === "pond")
      return send(
        { kind: "carp-pond", ...at },
        `Ordered. The carpenter starts digging now and takes ${POND_BUILD_DAYS} days.`,
      );
    // The greenhouse is only ever moved: it is repaired, not ordered.
    if (this.mode === "order" && b !== "greenhouse")
      return send(
        { kind: "carp-build", building: b, ...at },
        `Ordered. The carpenter starts tomorrow and takes ${b === "silo" ? SILO_BUILD_DAYS : BUILDINGS[b].days} days.`,
      );
    send(
      { kind: "carp-move", building: b, ...at },
      `Your ${noun} now stands in its new place.`,
    );
  }

  /** Back to the counter, which says `message`; undefined leaves the counter's line as it is. */
  private finish(message: string | undefined): void {
    if (this.closing) return;
    this.closing = true;
    const carpenter = this.scene.get("carpenter");
    this.scene.stop();
    this.scene.resume("carpenter");
    if (message !== undefined) carpenter.events.emit("placed", message);
  }

  /** The view moves by WASD, by the mouse at the window's edge, or by a dragged spot near it. */
  private moveView(dt: number): void {
    const [left, right, up, down] = this.wasd;
    const on = (k?: Phaser.Input.Keyboard.Key) => (k?.isDown ? 1 : 0);
    let dx = on(right) - on(left);
    let dy = on(down) - on(up);
    const held = this.finger?.what === "drag" ? this.finger : undefined;
    const at = held ?? this.mouse;
    if (at) {
      const { width, height } = this.scale.gameSize;
      const push = edgePush(at.x, at.y, width, height, held ? TOUCH_RIM : RIM);
      dx ||= push.x;
      dy ||= push.y;
    }
    if (dx === 0 && dy === 0) return;
    const step = VIEW_SPEED * this.map.tileSize * dt;
    this.lookAt({
      ...this.view,
      x: this.view.x + dx * step,
      y: this.view.y + dy * step,
    });
    this.follow();
  }

  /**
   * True when the player is no longer at the counter: it closed, the night's report came, or the play scene went
   * on (a guest woken at home, the host gone).
   */
  private counterGone(): boolean {
    const { scene } = this;
    return (
      !scene.isPaused("carpenter") ||
      !scene.isPaused("farm") ||
      scene.isActive("report") ||
      this.registry.get(STATE_KEY) !== this.state
    );
  }

  override update(time: number, delta: number): void {
    if (this.closing) return;
    if (this.counterGone()) {
      if (this.scene.isPaused("carpenter")) return this.finish(undefined);
      this.closing = true;
      this.scene.stop();
      return;
    }
    this.swimMs += delta;
    this.moveView(Math.min(delta, 50) / 1000);
    updateLoops(this, time);
    updatePonds(this);
    this.touchUpdate(STILL);
    this.drawGlow();
    for (const p of this.parts) p.over.setVisible(this.night.visible);
    if (!currentSession()) return;
    this.lookAgain += delta;
    if (this.lookAgain < LOOK_AGAIN_MS) return;
    this.lookAgain = 0;
    this.render();
    this.setSpot(this.gx, this.gy, true);
  }

  /** No play buttons here. */
  override drawHud(): void {}
}
