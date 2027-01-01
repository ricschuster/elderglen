import { HAT_HOW } from "../core/hats";
import { hallRestored } from "../core/bundles";
import { isGuideScene } from "../core/guides";
import { HALL_ART_MAP } from "../core/hall-art";
import {
  asEvent,
  DOORSTOP,
  finishStory,
  STORY_LINES,
  storySceneById,
  type StoryScene,
} from "../core/storyscenes";
import { bodyFrame, type BodyDir, type DrawnBodyId } from "../core/body";
import { resolveMapId } from "../core/farmtypes";
import { villagerLook } from "../core/villager-look";
import { skullTop } from "./portrait";
import { bridgeState } from "../core/bridge";
import { paintHall } from "./hall-draw";
import { propKind, propTexture } from "./story-props";
import Phaser from "phaser";
import { Rainfall } from "./rainfall";
import { Snowfall } from "./snowfall";
import { Drift } from "./drift";
import { makeRainCast, showRainCast, type RainCast } from "./rain-cast";
import { isOutdoorMap } from "../core/blocking";
import { audio } from "../audio/engine";
import { isSfx } from "../core/audio";
import { finishWedding, isWeddingId, weddingEvent } from "../core/courtship";
import { GuestSession, currentSession } from "../net/session";
import { weddingGuests } from "../core/divorce";
import { actorName, SceneRun, worldOf } from "../core/eventrun";
import {
  eventById,
  finishRun,
  LINES,
  SIDES,
  type Cmd,
  type HeartEvent,
  replayMinutes,
} from "../core/heartevents";
import { wornColour } from "../core/look";
import { isGiftRibbon, ribbonHatKey } from "./art-ribbons";
import { dateOf } from "../core/calendar";
import { lampsLit, nightDepth } from "../core/clock";
import { nightTintOn } from "../core/woodlight";
import { festivalHolds } from "../core/festivalroutes";
import { festivalToday } from "../core/festivals";
import { sceneryGlows } from "../core/scenerymark";
import { houseGlows } from "../core/villagelights";
import { weddingDress } from "../core/weddingdress";
import { drawnMinutes } from "../core/festivalclock";
import { pieceById } from "../core/songs";
import { isRaining } from "../core/weather";
import {
  layersAtTier,
  markTile,
  pathTiles,
  stageNames,
  type TiledMapJson,
} from "../core/map";
import type { GameState } from "../core/save";
import { cameraBounds, worldZoom } from "../core/view";
import { holdsOf } from "../core/worldflags";
import { mapFiles, maps } from "../content/maps";
import stages from "../content/heart-event-stages.json";
import {
  BODY_H,
  hatCell,
  PLAYER_BODY_KEY,
  PLAYER_ORIGIN_Y,
  playerBody,
} from "./art-body";
import { VILLAGER_IDLE_FRAME, villagerKey } from "./art-people";
import { DEPTH, sortDepth } from "./depth";
import { copyFarmPictures } from "./stage-farm";
import { StageCanopies, drawStageTrees, livingTrees } from "./stage-trees";
import { syncTreeShade } from "./tree-shade";
import { outsideColour } from "./art-interiors";
import { drawPiece, drawScenery, lightScenery } from "./art-scenery";
import { POOL_KEY, poolStamp, poolTexture } from "./night-pool";
import { drawMapArtBeside, type MapLayerArt } from "./mapart";
import { MAP_PASSES } from "./map-passes";
import { PLAYER_KEY } from "./placeholder-textures";
import { footWords, WINDOW_FILL, WORLD_ZOOM_KEY } from "./panel";
import { takeEsc } from "./escape";
import { STATE_KEY } from "./state";
import { dispatch } from "./guestlive";
import { loadDeviceSettings, resumeSave } from "./storage";
import { DialogueBox } from "./DialogueScene";
import { villagerById } from "../core/villagers";
import type { FarmScene } from "./FarmScene";
import { COLOR, INK, TEXT, button } from "./ui-kit";

export interface HeartEventData {
  id: string;
  /** A replay from the journal: no Result group, nothing recorded. */
  replay?: boolean;
  /** A scene to resume at the end instead of the farm (the Social tab, on a replay). */
  returnTo?: string;
}

const SLOTS = [
  { x: 480, y: 250 },
  { x: 330, y: 250 },
  { x: 630, y: 250 },
  { x: 180, y: 250 },
  { x: 780, y: 250 },
  { x: 405, y: 200 },
  { x: 555, y: 200 },
];

/** The in-world 16x16 people are drawn at this scale on the placeholder room (the real map draws them at 1). */
const ROOM_SCALE = 3;
/** A walk takes this long per tile (the farm player covers about five tiles a second). */
const TILE_MS = 220;
/** The heart over a head, the same picture as on the Social tab. */
const HEART_KEY = "ui-heart-full";
/** A pan or a zoom glides for this long. */
const GLIDE_MS = 700;

const STAGE_MAPS = stages.places as Record<string, { map: string }>;
/** Feet sit on row 14 of 16, as in the farm scene. */

interface Actor {
  box: Phaser.GameObjects.Image;
  /** Feet height at rest, so a pose can be undone. */
  baseY: number;
  /** Hidden by a `hide` (a `place` does not show it). */
  hidden: boolean;
  /** The body their hat sits on. */
  body: DrawnBodyId;
  /** The worn hat: the player's own, or a signature hat. */
  hat?: Phaser.GameObjects.Image;
  /** The hat picture for a body cell, when it is not the plain cell (a gift ribbon). */
  hatLook?: (cellKey: string) => string;
  /** The way they face, on a real map. */
  dir: BodyDir;
  /** Just placed or walked, and not turned since: they look up at the next spoken line. */
  fresh: boolean;
  /** Raised above their feet: on a ladder or a stone. */
  lift: number;
}

interface Prop {
  img: Phaser.GameObjects.Image;
  kind: string;
  /** Raised above its foot: it stands on a counter or a table. */
  up?: number;
  /** Who holds it, and where on them. */
  by?: { who: string; dx: number; dy: number };
}

/**
 * The heart event runner (note 62, #600 slice 2). An overlay over the paused
 * farm, like the summit scene: the stage is a placeholder room (stage marks per
 * map are not built, so each new mark name takes the next free slot), people
 * are the in-world sprites (the farm scene's textures). Control is taken for the whole scene. Enter,
 * Space or a tap goes on; Escape or the Skip button ends it early (a first run
 * still counts as seen and gives its rewards, a PLACEHOLDER rule). A first run
 * records the event only when it ends.
 */
export class HeartEventScene extends Phaser.Scene {
  private state!: GameState;
  private event!: HeartEvent;
  private replay = false;
  private returnTo: string | undefined;
  private run!: SceneRun;
  private token = 0;
  private actors = new Map<string, Actor>();
  private marks = new Map<string, { x: number; y: number }>();
  /** The event's own map, when its place has one: the real camera and tiles (note 62). */
  private json: TiledMapJson | undefined;
  private cam: Phaser.Cameras.Scene2D.Camera | undefined;
  private ts = 16;
  private baseZoom = 1;
  private releaseArt: (() => void) | undefined;
  private box!: DialogueBox;
  private fadeRect!: Phaser.GameObjects.Rectangle;
  private extra: Phaser.GameObjects.GameObject[] = [];
  private awaitTap: (() => void) | undefined;
  private over = false;
  /** A story scene (note 144): story state started it, not friendship. */
  private story: StoryScene | undefined;
  private props = new Map<string, Prop>();
  private canopies: StageCanopies | undefined;
  /** Falling rain over an outdoor stage (note 161). */
  private rain?: Rainfall;
  /** Falling snow over an outdoor stage (note 162). */
  private snow?: Snowfall;
  private drift?: Drift;
  /** The grey of a rainy day over an outdoor stage, as on the farm (note 161). */
  private rainCast: RainCast = [];

  constructor() {
    super("heart-event");
  }

  init(data: HeartEventData): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.story = storySceneById(data.id);
    this.props = new Map();
    // A wedding is built from the id; former spouses keep their own marks among the guests (note 12).
    this.event = this.story
      ? asEvent(this.story)
      : isWeddingId(data.id)
        ? weddingEvent(
            data.id.slice("wedding-".length),
            weddingGuests(this.state, data.id.slice("wedding-".length)),
          )
        : eventById(data.id)!;
    this.replay = data.replay === true;
    this.returnTo = data.returnTo;
    this.run = SceneRun.of(this.event, this.replay, worldOf(this.state));
    this.token = 0;
    this.actors = new Map();
    this.marks = new Map();
    this.json = undefined;
    this.cam = undefined;
    this.releaseArt = undefined;
    this.canopies = undefined;
    this.rain = undefined;
    this.snow = undefined;
    this.drift = undefined;
    this.rainCast = [];
    this.extra = [];
    this.awaitTap = undefined;
    this.over = false;
  }

  create(): void {
    audio.sfx("event.start");
    this.buildStage();
    // The stage covers the whole screen, so the paused farm under it need not be drawn.
    if (this.cam) this.scene.setVisible(false, "farm");
    this.events.once("shutdown", () => this.endStage());
    // The UI sits on the menu camera (main), the map and the people on the stage camera.
    // The farm stays paused beneath, so its clock does not tick and nothing of it moves.
    this.ui(
      this.add
        .rectangle(
          480,
          270,
          WINDOW_FILL,
          WINDOW_FILL,
          COLOR.outline,
          this.cam ? 0 : 0.97,
        )
        .setInteractive(),
    );
    if (!this.cam) this.add.rectangle(480, 290, 760, 190, 0x6b4a2e, 1);
    this.box = new DialogueBox(this, (o) => this.ui(o));
    this.fadeRect = this.ui(
      this.add
        .rectangle(480, 270, WINDOW_FILL, WINDOW_FILL, 0x000000, 0)
        .setDepth(50),
    );
    const skip = this.add
      .text(930, 14, footWords("Skip (Esc)"), {
        ...TEXT.body,
        color: INK.light,
        stroke: INK.outline,
        strokeThickness: 4,
      })
      .setOrigin(1, 0)
      .setDepth(60)
      .setInteractive({ useHandCursor: true });
    this.ui(skip);
    skip.on("pointerdown", () => this.skipAll());
    const go = (): void => {
      const f = this.awaitTap;
      this.awaitTap = undefined;
      f?.();
    };
    this.input.keyboard?.on("keydown-ENTER", go);
    this.input.keyboard?.on("keydown-SPACE", go);
    this.input.keyboard?.on("keydown-ESC", () => {
      takeEsc(this);
      this.skipAll();
    });
    this.input.on("pointerdown", go);
    this.step();
  }

  // ---- Running the commands -------------------------------------------------

  /** Show the current command. Each one calls `next` when it is done. */
  private step(): void {
    if (this.over) return;
    const c = this.run.current();
    if (!c) return this.finish();
    const t = ++this.token;
    const next = (): void => {
      if (t !== this.token || this.over) return;
      this.run.advance();
      this.step();
    };
    const after = (ms: number): void => void this.time.delayedCall(ms, next);
    this.show(c, next, after);
  }

  private show(c: Cmd, next: () => void, after: (ms: number) => void): void {
    // The box leaves while things move: always in a story scene, in a heart event for
    // whatever takes a while, so it does not blink between two lines.
    const long =
      c.cmd === "walk" ||
      c.cmd === "move" ||
      c.cmd === "fade" ||
      c.cmd === "together" ||
      (c.cmd === "wait" && c.ms >= 900);
    if (c.cmd !== "say" && (this.story || long)) this.box.away();
    switch (c.cmd) {
      case "put":
        this.put(c);
        return next();
      case "move":
        return this.moveProp(c, next);
      case "carry": {
        const p = this.props.get(c.prop);
        if (p) {
          this.tweens.killTweensOf(p.img);
          // On the head: two rows down over the hair, at any height.
          const top = c.head ? skullTop(this, c.who) : 0;
          const dy = c.head ? top + 2 - PLAYER_ORIGIN_Y * BODY_H : (c.dy ?? 0);
          p.by = { who: c.who, dx: c.dx ?? 0, dy };
          this.carried();
        }
        return next();
      }
      case "remove":
        this.props.get(c.prop)?.img.destroy();
        this.props.delete(c.prop);
        return next();
      case "anim":
        this.animate(c.prop, c.anim, c.ms ?? 600);
        return after(c.ms ?? 600);
      case "hop":
        return this.hop(c.who, c.to, c.ms ?? 450, next);
      case "hat":
        this.wear(this.actor(c.who), c.color);
        return next();
      case "lift": {
        const a = this.actor(c.who);
        this.tweens.add({
          targets: a,
          lift: c.by,
          duration: c.ms ?? 250,
          onUpdate: () => {
            a.box.setY(a.baseY - a.lift);
            this.follow(c.who);
          },
          onComplete: next,
        });
        return;
      }
      case "together": {
        let left = c.cmds.length;
        const t = this.token;
        const done = (): void => {
          left -= 1;
          if (left === 0 && t === this.token) next();
        };
        for (const k of c.cmds)
          this.show(k, done, (ms) => void this.time.delayedCall(ms, done));
        return;
      }
      case "place":
        this.reposition(c.who, c.mark);
        return next();
      case "walk":
        return this.walk(c, next);
      case "hide":
      case "show": {
        const a = this.actor(c.who);
        a.hidden = c.cmd === "hide";
        this.setShown(a, !a.hidden);
        return next();
      }
      case "pose":
        return this.pose(c.who, c.pose, next);
      case "pan": {
        const to = this.panTarget(c.to);
        const ms = c.ms ?? GLIDE_MS;
        if (this.cam && to) {
          this.cam.pan(to.x, to.y, ms, "Sine.easeInOut", true);
          return after(ms + 30);
        }
        // The placeholder room has no camera, so a pan outlines the person.
        this.outline(c.to);
        return next();
      }
      case "face": {
        const a = this.actor(c.who);
        a.fresh = false;
        if (this.turns()) {
          const side = SIDES[c.toward];
          const to = this.pointOf(c.toward);
          if (side) this.turn(a, side[0], side[1]);
          else if (to) this.turn(a, to.x - a.box.x, to.y - a.baseY);
          this.follow(c.who);
          return next();
        }
        // The placeholder room: one frame, flipped toward the other.
        const b = this.actor(c.toward);
        if (b.box.x !== a.box.x) a.box.setFlipX(b.box.x < a.box.x);
        return next();
      }
      case "snap": {
        this.outline(undefined);
        if (!this.cam) return next();
        const home = this.panTarget("player");
        if (home) this.cam.pan(home.x, home.y, GLIDE_MS, "Sine.easeInOut");
        this.cam.zoomTo(this.baseZoom, GLIDE_MS, "Sine.easeInOut");
        return after(GLIDE_MS + 30);
      }
      case "zoom":
        if (this.cam) {
          this.cam.zoomTo(this.baseZoom * c.scale, GLIDE_MS, "Sine.easeInOut");
          return after(GLIDE_MS + 30);
        }
        return next();
      case "hold":
      case "wait":
        return after(c.ms);
      case "say":
        this.outline(c.who);
        this.meetEyes(c.who);
        this.say(this.speakerName(c.who), this.lineText(c.line), c.who, next);
        return;
      case "emote": {
        const a = this.actor(c.who);
        // Every emote has a picture (note 143 A1); words if it is not loaded.
        const picture =
          c.emote === "heart" ? HEART_KEY : `story-prop-emote-${c.emote}`;
        const drawn = this.textures.exists(picture);
        const top = a.box.y - (drawn ? 36 : 18) * this.unit();
        const e = drawn
          ? this.add.image(a.box.x, top, picture).setScale(this.unit())
          : this.add
              .text(a.box.x, top, `(${c.emote})`, {
                ...TEXT.body,
                color: INK.light,
                stroke: INK.outline,
                strokeThickness: 4,
              })
              .setScale(this.cam ? 1 / this.baseZoom : 1);
        e.setOrigin(0.5).setDepth(DEPTH.fx);
        if (this.cam) this.world(e);
        else this.ui(e);
        if (drawn)
          this.tweens.add({
            targets: e,
            y: top - 6 * this.unit(),
            duration: 700,
          });
        this.extra.push(e);
        this.time.delayedCall(700, () => e.destroy());
        return after(750);
      }
      case "choose":
        return this.showChoices(c);
      case "fade":
        this.tweens.add({
          targets: this.fadeRect,
          fillAlpha: c.to === "black" ? 1 : 0,
          duration: 400,
          onComplete: next,
        });
        return;
      case "shake":
        (this.cam ?? this.cameras.main).shake(c.ms, 0.004);
        return after(c.ms);
      case "sfx":
        // Event data may name any effect id; an unknown one is ignored.
        if (isSfx(c.id)) audio.sfx(c.id);
        return next();
      default:
        // music, tint, weather: not drawn yet (no weather on the stage).
        // Music is the director's: the scene always plays the `heart-event` slot, so the
        // event's own music ids (aliases in audio-rules.json) need no handling here.
        // The Result group is applied at the end.
        return next();
    }
  }

  private showChoices(c: Extract<Cmd, { cmd: "choose" }>): void {
    this.box.cover();
    const objs: Phaser.GameObjects.GameObject[] = [];
    const pick = (i: number): void => {
      for (const o of objs) o.destroy();
      this.token += 1;
      this.run.choose(i);
      this.step();
    };
    c.answers.forEach((a, i) => {
      const y = 384 + i * 36;
      const b = button(
        this,
        130,
        y,
        700,
        32,
        `${i + 1}. ${this.lineText(a.line)}`,
        () => pick(i),
      );
      // A press must not also advance the scene behind the button.
      b.hit.on("pointerdown", (...x: unknown[]) =>
        (x[3] as Phaser.Types.Input.EventData).stopPropagation(),
      );
      for (const o of [b.face, b.hit, b.label]) objs.push(this.ui(o));
    });
    const keys = ["ONE", "TWO", "THREE"] as const;
    c.answers.slice(0, 3).forEach((_, i) =>
      this.input.keyboard?.once(`keydown-${keys[i]}`, () => {
        if (!this.over && objs.some((o) => o.active)) pick(i);
      }),
    );
  }

  /** A spoken line in the shared dialogue box; a tap finishes the page, then goes on. */
  private say(
    name: string,
    text: string,
    who: string | undefined,
    next: () => void,
  ): void {
    const portrait = who && villagerById(who) ? who : undefined;
    this.box.say(name, text, portrait, next);
    const tap = (): void => {
      // Closing the box runs `next`, which may open the next line and set its own tap.
      this.awaitTap = undefined;
      if (this.box.press()) this.awaitTap = tap;
    };
    this.awaitTap = tap;
  }

  update(): void {
    this.box.tick();
    this.carried();
    this.canopies?.update(
      [...this.actors.values()]
        .filter((a) => a.box.visible)
        .map((a) => ({ x: a.box.x, y: a.baseY })),
    );
    if (this.cam) {
      const view = this.cam.worldView;
      this.rain?.update(this.time.now, view, this.state.weather, true);
      this.snow?.update(this.time.now, view, this.state.weather, true);
      const { day } = this.state.day.clock;
      this.drift?.update(
        this.time.now,
        view,
        this.state.weather,
        dateOf(day).season,
        day,
        true,
      );
      showRainCast(this.rainCast, view, isRaining(this.state.weather));
    }
  }

  private speakerName(who: string): string {
    return who === "" ? "" : actorName(who);
  }

  private lineText(id: string): string {
    // A story line may have a second wording for a touch screen.
    const touch =
      this.story && loadDeviceSettings().profile === "touch"
        ? STORY_LINES[`${id}.touch`]
        : undefined;
    const text = touch ?? (this.story ? STORY_LINES : LINES)[id] ?? id;
    return text.replace("{name}", this.state.look.name || "Our farmer");
  }

  // ---- Stage ---------------------------------------------------------------

  /** Mark a UI object: the stage camera does not draw it. */
  private ui<T extends Phaser.GameObjects.GameObject>(o: T): T {
    this.cam?.ignore(o);
    return o;
  }
  /** Mark a world object: the menu (UI) camera does not draw it. */
  private world<T extends Phaser.GameObjects.GameObject>(o: T): T {
    if (this.cam) this.cameras.main.ignore(o);
    return o;
  }
  /** Pixels per sprite pixel: 1 on the real map (the camera zooms), 3 on the placeholder room. */
  private unit(): number {
    return this.cam ? 1 : ROOM_SCALE;
  }

  /**
   * Draw the event's own map with its own camera under the menu camera (note 62). A place
   * with no map keeps the brown placeholder room. The farm stays paused behind it, so
   * the clock is frozen and the player, map and camera are as they were when it ends.
   */
  private buildStage(): void {
    const id = this.mapIdOf() ?? "";
    const json = id ? mapFiles[id] : undefined;

    if (!id || !json) return;
    const holds = holdsOf(this.state);
    const day = this.state.day.clock.day;
    // A song or tale is played where the player stands, on the map as it is that hour: with its
    // festival, and by lantern light after dark. Reread from the shelf, it is an ordinary day.
    const live = !this.replay && pieceById(this.event.id) !== undefined;
    if (live)
      for (const h of festivalHolds(day, hallRestored(this.state.hall)))
        holds.add(h);
    const { art, release } = drawMapArtBeside(
      this,
      {
        mapId: id,
        json,
        layers: layersAtTier(json, 0, holds).filter(
          (l) => l.type === "tilelayer" && l.visible !== false,
        ),
        outdoors: json.layers.some((l) => l.name === "objects"),
        season: dateOf(day).season,
        houseTier: this.state.houseTier,
        hallRestored: hallRestored(this.state.hall),
        bridge: bridgeState(this.state),
      },
      MAP_PASSES,
    );
    this.releaseArt = release;
    this.json = json;
    this.ts = json.tilewidth;
    const cam = this.cameras.add(
      0,
      0,
      this.scale.gameSize.width,
      this.scale.gameSize.height,
    );
    // Drawn first, so the menu camera's dialogue lies over it.
    this.cameras.cameras.splice(this.cameras.cameras.indexOf(cam), 1);
    this.cameras.cameras.unshift(cam);
    cam.setBackgroundColor(outsideColour(this, this.mapIdOf()!));
    this.cam = cam;
    const { season } = dateOf(day);
    art.push(...drawScenery(this, json, 0, holds, season));
    if (isWeddingId(this.event.id))
      for (const mark of weddingDress(season))
        for (const o of drawPiece(this, mark, season)) this.world(o);
    const trees =
      copyFarmPictures(this, id) ??
      drawStageTrees(this, this.state, id, season, this.ts);
    for (const o of trees) this.world(o);
    syncTreeShade(this, livingTrees(this.state, id));
    this.canopies = new StageCanopies(art, trees);
    for (const layer of art) for (const o of layer.objects) this.world(o);
    if (id === HALL_ART_MAP) this.dressHall();
    const map = maps.getWith(id, holds, 0);
    if (isOutdoorMap(map, id)) {
      this.darkenStage(id, json, holds, art);
      this.rain = new Rainfall((image) => this.world(image));
      this.rain.load(this, map);
      this.snow = new Snowfall((image) => this.world(image));
      this.snow.load(this);
      this.drift = new Drift((image) => this.world(image));
      this.drift.load(this);
      this.rainCast = makeRainCast(this).map((r) => this.world(r));
    }
    this.layoutStage();
    this.scale.on(Phaser.Scale.Events.RESIZE, this.layoutStage, this);
    const first =
      this.event.scene.find((c) => c.cmd === "place" && c.who === "player") ??
      this.event.scene.find((c) => c.cmd === "place");
    const at = first?.cmd === "place" ? this.markPoint(first.mark) : undefined;
    if (at) cam.centerOn(at.x, at.y + this.low());
  }

  /** The night over an outdoor stage, as the farm draws it: its colour, with a pool at each light. */
  private darkenStage(
    id: string,
    json: TiledMapJson,
    holds: ReadonlySet<string>,
    art: readonly MapLayerArt[],
  ): void {
    const { day } = this.state.day.clock;
    const { season } = dateOf(day);
    const minutes = this.stageMinutes(id);
    if (minutes === undefined) return;
    const depth = nightDepth(season, minutes);
    if (depth <= 0) return;
    const on = lampsLit(season, minutes);
    lightScenery(art, on);
    poolTexture(this);
    const ts = this.ts;
    const map = maps.getWith(id, holds, 0);
    // The painted ground runs on past the map's edge, and so does the dark.
    const past = 16 * ts;
    const tint = nightTintOn(id, depth, isRaining(this.state.weather));
    const night = this.world(
      this.add
        .renderTexture(
          -past,
          -past,
          json.width * ts + 2 * past,
          json.height * ts + 2 * past,
        )
        .setOrigin(0)
        .setRenderMode("all")
        .setBlendMode(Phaser.BlendModes.MULTIPLY)
        .setDepth(DEPTH.night),
    );
    const [r, g, b] = tint.map((v) => Math.round(255 * v));
    night.fill((r! << 16) | (g! << 8) | b!, 1);
    if (!on) return;
    const size = this.textures.getFrame(POOL_KEY).width;
    for (const l of [
      ...sceneryGlows(map.scenery),
      ...houseGlows(
        map,
        id,
        hallRestored(this.state.hall),
        festivalToday(day) !== undefined,
      ),
    ])
      night.stamp(
        ...poolStamp(
          l,
          depth,
          (l.x + 0.5) * ts + past,
          (l.y + 0.5) * ts + past,
          (l.radius * 2 * ts) / size,
          season === "winter",
        ),
      );
  }

  /**
   * The hour the stage is lit for: the clock's when it plays live. A replay shows the event's own
   * time of day, whatever the clock says, and an ordinary day when it has none.
   */
  private stageMinutes(id: string): number | undefined {
    // From the debug menu the clock counts, so any hour can be tried.
    if (this.replay && this.returnTo !== "debug")
      return replayMinutes(this.event);
    // Lamplight Evening is drawn at dusk here too, whatever the clock says.
    return drawnMinutes(this.state, id, hallRestored(this.state.hall));
  }

  /** Size the stage camera to the window, and keep the map within its bounds. */
  private layoutStage(): void {
    const cam = this.cam;
    if (!cam) return;
    const { width, height } = this.scale.gameSize;
    const percent =
      (this.registry.get(WORLD_ZOOM_KEY) as number | undefined) ?? 100;
    this.baseZoom = worldZoom(percent, width, height);
    const built = maps.get(this.mapIdOf()!).bounds;
    const ts = this.ts;
    const b = cameraBounds(
      built.w * ts,
      built.h * ts,
      width / this.baseZoom,
      height / this.baseZoom,
      built.x * ts,
      built.y * ts,
    );
    cam
      .setSize(width, height)
      .setZoom(this.baseZoom)
      // Room below the map's edge, so a small room can stand clear of the talk box.
      .setBounds(b.x, b.y, b.w, b.h + (this.story ? 0 : 2 * this.low()));
  }

  private mapIdOf(): string | undefined {
    // The farm is the map of this save's farm type.
    if (this.story?.map === "farm")
      return resolveMapId("farm", this.state.farmType);
    return this.story?.map ?? STAGE_MAPS[this.event.place]?.map;
  }

  /** The hall's own pictures over the map, and the doorstop by the door. */
  private dressHall(): void {
    paintHall(this.state.hall, false, (x, y, key, depth) => {
      if (!this.textures.exists(key)) return undefined;
      return this.world(
        this.add.image(x, y, key).setOrigin(0, 0).setDepth(depth),
      );
    });
    if (!this.story) return;
    const p = this.tilePoint(DOORSTOP);
    this.put({
      cmd: "put",
      prop: "doorstop",
      kind: "doorstop",
      xy: [p.x - 10, p.y], // west of the door case's post
    });
  }

  // ---- Props (note 144) ------------------------------------------------------

  private season(): string {
    return dateOf(this.state.day.clock.day).season;
  }

  private put(c: Extract<Cmd, { cmd: "put" }>): void {
    const def = propKind(c.kind);
    if (!def) return;
    const at = c.xy
      ? { x: c.xy[0], y: c.xy[1] }
      : this.markPoint(c.at ?? c.prop);
    const x = at.x + (c.dx ?? 0);
    const y = at.y + (c.dy ?? 0);
    let p = this.props.get(c.prop);
    if (!p) {
      const img = this.world(
        this.add
          .image(x, y, propTexture(this, c.kind, this.season()))
          // Wall lamps and the plates are placed by their top left.
          .setOrigin(c.xy && c.prop !== "doorstop" ? 0 : 0.5, c.xy ? 0 : 1),
      );
      if (c.xy && c.prop === "doorstop") img.setOrigin(0.5, 1);
      p = { img, kind: c.kind };
      this.props.set(c.prop, p);
    }
    p.by = undefined;
    p.up = c.up;
    p.img.setPosition(x, y - (c.up ?? 0));
    this.sortProp(p);
    if (c.kind === "water") p.img.setScale(1, 0.05);
    if (c.kind === "fish") p.img.setAlpha(0);
  }

  private sortProp(p: Prop): void {
    const def = propKind(p.kind)!;
    const up = p.up ?? 0;
    const foot = p.img.y + p.img.displayHeight * (1 - p.img.originY) + up;
    // On a counter it is drawn over it, and still behind whoever stands in front.
    p.img.setDepth(
      def.flat
        ? DEPTH.decal + 0.6
        : sortDepth(foot + (up > 0 ? 5 : 1) - (def.sink ?? 0)),
    );
  }

  /** Held things go where their holder goes. */
  private carried(): void {
    for (const p of this.props.values()) {
      if (!p.by) continue;
      const a = this.actors.get(p.by.who);
      if (!a) continue;
      p.img.setPosition(a.box.x + p.by.dx, a.box.y + p.by.dy);
      // In front whichever way they face: what is carried is what the scene is about.
      p.img.setDepth(sortDepth(a.baseY) + 0.02);
      p.img.setVisible(a.box.visible);
    }
  }

  private moveProp(c: Extract<Cmd, { cmd: "move" }>, next: () => void): void {
    const p = this.props.get(c.prop);
    if (!p) return next();
    p.by = undefined;
    p.up = undefined;
    this.tweens.killTweensOf(p.img);
    const dx = c.dx ?? 0;
    const dy = c.dy ?? 0;
    let points: { x: number; y: number }[];
    if (c.path) {
      const tiles = this.walkSteps(p.img, c.path);
      points = tiles?.map((t) => this.tilePoint(t)) ?? [];
    } else {
      const to = c.to ? this.pointOf(c.to) : undefined;
      points = to ? [{ x: p.img.x, y: p.img.y }, to] : [];
    }
    if (points.length < 2) return next();
    points = points.map((q, i) =>
      i === 0 ? { x: p.img.x, y: p.img.y } : { x: q.x + dx, y: q.y + dy },
    );
    const per = c.ms ?? TILE_MS;
    if (c.follow) this.cam?.startFollow(p.img, true, 0.15, 0.15);
    this.glide(
      points,
      (points.length - 1) * per,
      c.tug === true,
      (x, y, step) => {
        if (c.roll) p.img.setOrigin(0.5, 0.5).setAngle(p.img.angle + step * 24);
        p.img.setPosition(x, y - (c.roll ? p.img.height / 2 : 0));
        this.sortProp(p);
      },
      () => {
        if (c.follow) this.cam?.stopFollow();
        if (c.roll) {
          p.img.setOrigin(0.5, 1).setAngle(0);
          const end = points[points.length - 1]!;
          p.img.setPosition(end.x, end.y);
        }
        this.sortProp(p);
        next();
      },
    );
  }

  /** Run along a line of points. `tug` goes in jerks. `step` is the pixels gone since last time. */
  private glide(
    points: { x: number; y: number }[],
    duration: number,
    tug: boolean,
    at: (x: number, y: number, step: number) => void,
    done: () => void,
  ): void {
    const n = points.length - 1;
    const progress = { v: 0 };
    let last = points[0]!;
    const place = (v: number): void => {
      const i = Math.min(n - 1, Math.floor(v));
      const f = v - i;
      const g = tug ? Math.max(0, f - 0.5) * 2 : f;
      const p = points[i]!;
      const q = points[i + 1]!;
      const here = { x: p.x + (q.x - p.x) * g, y: p.y + (q.y - p.y) * g };
      const step = Math.hypot(here.x - last.x, here.y - last.y);
      last = here;
      at(here.x, here.y, step);
    };
    this.tweens.add({
      targets: progress,
      v: n,
      duration,
      ease: "Linear",
      onUpdate: () => place(progress.v),
      onComplete: () => {
        place(n);
        done();
      },
    });
  }

  private animate(prop: string, anim: string, ms: number): void {
    const p = this.props.get(prop);
    if (!p) return;
    const img = p.img;
    if (anim === "fill")
      this.tweens.add({ targets: img, scaleY: 1, duration: ms });
    else if (anim === "swim") {
      img.setAlpha(1);
      this.tweens.add({
        targets: img,
        x: img.x + 3,
        duration: 700,
        yoyo: true,
        repeat: -1,
        ease: "Sine.easeInOut",
      });
    } else if (anim === "flicker")
      this.tweens.add({
        targets: img,
        scaleY: 1.18,
        duration: 140,
        yoyo: true,
        repeat: -1,
      });
    else if (anim === "sway")
      this.tweens.add({
        targets: img,
        angle: 12,
        duration: ms / 4,
        yoyo: true,
        repeat: 1,
      });
    else if (p.kind === "soot")
      this.tweens.add({
        targets: img,
        y: img.y + 10,
        scale: 2.4,
        alpha: 0.2,
        duration: ms,
      });
    else
      this.tweens.add({
        targets: img,
        angle: 38,
        x: img.x + 4,
        duration: ms,
        ease: "Bounce.easeOut",
      });
  }

  /** Where a person, a prop or a mark is. */
  private pointOf(name: string): { x: number; y: number } | undefined {
    const a = this.actors.get(name);
    if (a) return { x: a.box.x, y: a.baseY };
    const p = this.props.get(name);
    if (p) return { x: p.img.x, y: p.img.y };
    return this.json && markTile(this.json, name)
      ? this.markPoint(name)
      : undefined;
  }

  // ---- People ----------------------------------------------------------------

  /** On a real map people turn four ways and step; the placeholder room only flips them. */
  private turns(): boolean {
    return this.cam !== undefined;
  }

  /** Heart events: whoever has just arrived looks at the other one when somebody speaks. */
  private meetEyes(speaker: string): void {
    if (this.story || !this.turns()) return;
    const at = this.actors.get(speaker);
    const player = this.actors.get("player");
    if (!at || !player || at === player) return;
    for (const [a, b, id] of [
      [at, player, speaker],
      [player, at, "player"],
    ] as const) {
      if (!a.fresh || !b.box.visible) continue;
      a.fresh = false;
      this.turn(a, b.box.x - a.box.x, b.baseY - a.baseY);
      this.follow(id);
    }
  }

  private setFrame(a: Actor, moving: boolean, ms: number): void {
    a.box.setFrame(bodyFrame(a.dir, moving, ms, false).name);
  }

  private turn(a: Actor, dx: number, dy: number): void {
    if (dx === 0 && dy === 0) return;
    a.dir =
      Math.abs(dx) > Math.abs(dy)
        ? dx < 0
          ? "left"
          : "right"
        : dy < 0
          ? "up"
          : "down";
    this.setFrame(a, false, 0);
  }

  private hop(who: string, to: string, ms: number, next: () => void): void {
    const a = this.actor(who);
    this.undoPose(a);
    const end = this.markPoint(to);
    const from = { x: a.box.x, y: a.baseY };
    this.turn(a, end.x - from.x, end.y - from.y);
    const progress = { v: 0 };
    this.tweens.add({
      targets: progress,
      v: 1,
      duration: ms,
      onUpdate: () => {
        const v = progress.v;
        a.baseY = from.y + (end.y - from.y) * v;
        a.box.setPosition(
          from.x + (end.x - from.x) * v,
          a.baseY - a.lift - Math.sin(Math.PI * v) * 10,
        );
        this.follow(who);
      },
      onComplete: () => {
        a.baseY = end.y;
        a.box.setPosition(end.x, end.y - a.lift);
        this.follow(who);
        next();
      },
    });
  }

  /** The feet of a person standing on a tile, in world pixels. */
  private tilePoint(t: { x: number; y: number }): { x: number; y: number } {
    return { x: (t.x + 0.5) * this.ts, y: (t.y + 1) * this.ts - 2 };
  }

  private markPoint(name: string): { x: number; y: number } {
    let p = this.marks.get(name);
    if (p) return p;
    if (this.json) {
      let t = markTile(this.json, name);
      if (!t) {
        // A name the map does not have (the test forbids it): stand on its first mark.
        console.warn(`Heart event ${this.event.id}: no mark "${name}"`);
        const first = stageNames(this.json).marks[0];
        t = (first ? markTile(this.json, first) : undefined) ?? { x: 1, y: 1 };
      }
      p = this.tilePoint(t);
    } else p = SLOTS[this.marks.size % SLOTS.length]!;
    this.marks.set(name, p);
    return p;
  }

  /** Where the camera goes for a pan or a snap: a person on the stage, else a mark. */
  private panTarget(name: string): { x: number; y: number } | undefined {
    const low = this.low();
    const a = this.actors.get(name);
    if (a?.box.visible) return { x: a.box.x, y: a.box.y - 8 + low };
    const p = this.story ? this.pointOf(name) : undefined;
    if (p) return { x: p.x, y: p.y + low };
    if (!this.json || !markTile(this.json, name)) return undefined;
    const m = this.markPoint(name);
    return { x: m.x, y: m.y + low };
  }

  /** The camera aims this far below its target, so the talk box does not cover the people. */
  private low(): number {
    return this.story ? 38 : 58;
  }

  private actor(who: string): Actor {
    let a = this.actors.get(who);
    if (a) return a;
    const unit = this.unit();
    const self = this.turns() ? PLAYER_BODY_KEY : PLAYER_KEY;
    const key = who === "player" ? self : villagerKey(who);
    const box = this.world(
      this.add
        .image(
          -100,
          -100,
          key,
          who === "player" && !this.turns() ? undefined : VILLAGER_IDLE_FRAME,
        )
        .setOrigin(0.5, PLAYER_ORIGIN_Y)
        .setScale(unit)
        .setVisible(false),
    );
    const body =
      who === "player" ? playerBody() : (villagerLook(who)?.body ?? "human-m");
    a = {
      box,
      body,
      baseY: -100,
      hidden: false,
      dir: "down",
      fresh: true,
      lift: 0,
    };
    const worn = who === "player" ? this.state.wardrobe.worn : undefined;
    const color = worn
      ? wornColour(this.state.wardrobe, "hat")
      : this.story?.hats?.[who];
    if (color) this.wear(a, color, worn);
    this.actors.set(who, a);
    return a;
  }

  /** Put a hat of this colour on someone, or take it off. */
  private wear(a: Actor, color: string | undefined, hatId?: string): void {
    a.hat?.destroy();
    a.hat = undefined;
    a.hatLook = undefined;
    if (!color) return;
    // A gift ribbon colours only the band of the straw hat, so it takes no tint.
    const ribbon = hatId && isGiftRibbon(hatId) ? hatId : undefined;
    if (ribbon)
      a.hatLook = (cellKey) => ribbonHatKey(this, ribbon, color, cellKey);
    const down = hatCell("down", 0, a.body).key;
    a.hat = this.world(
      this.add
        .image(a.box.x, a.box.y, a.hatLook?.(down) ?? down)
        .setOrigin(0.5, PLAYER_ORIGIN_Y)
        .setScale(this.unit())
        .setTint(
          ribbon
            ? 0xffffff
            : Phaser.Display.Color.HexStringToColor(color).color,
        )
        .setVisible(a.box.visible),
    );
    if (this.cam) a.hat.setDepth(sortDepth(a.baseY) + 0.01);
  }

  private setShown(a: Actor, shown: boolean): void {
    a.box.setVisible(shown);
    a.hat?.setVisible(shown);
  }

  private reposition(who: string, mark: string): void {
    const p = this.markPoint(mark);
    const a = this.actor(who);
    this.undoPose(a);
    a.box.setPosition(p.x, p.y);
    a.baseY = p.y;
    a.lift = 0;
    if (this.turns() && !this.story) this.turn(a, 0, 1);
    a.fresh = true;
    if (!a.hidden) this.setShown(a, true);
    this.follow(who);
  }

  /** Keep the hat and the draw order with the person. */
  private follow(who: string): void {
    const a = this.actor(who);
    // The player's hat is a full 16 by 32 cell on the same origin as the body.
    a.hat?.setPosition(a.box.x, a.box.y);
    if (a.hat && this.turns()) {
      const cell = hatCell(a.dir, 0, a.body);
      a.hat.setTexture(a.hatLook?.(cell.key) ?? cell.key).setFlipX(cell.flip);
    }
    if (this.cam) {
      a.box.setDepth(sortDepth(a.baseY));
      a.hat?.setDepth(sortDepth(a.baseY) + 0.01);
    }
  }

  private undoPose(a: Actor): void {
    this.tweens.killTweensOf(a.box);
    a.box.setAngle(0).setY(a.baseY - a.lift);
  }

  /** The tiles to cross for a named path, one step at a time, starting where the person stands. */
  private walkSteps(
    from: { x: number; y: number },
    path: string,
  ): { x: number; y: number }[] | undefined {
    const tiles = this.json ? pathTiles(this.json, path) : undefined;
    if (!tiles) return undefined;
    const ts = this.ts;
    let cur = {
      x: Math.floor(from.x / ts),
      y: Math.floor((from.y + 2) / ts) - 1,
    };
    const out = [cur];
    for (const goal of tiles) {
      while (cur.x !== goal.x || cur.y !== goal.y) {
        const dx = goal.x - cur.x;
        const dy = goal.y - cur.y;
        cur =
          Math.abs(dx) >= Math.abs(dy)
            ? { x: cur.x + Math.sign(dx), y: cur.y }
            : { x: cur.x, y: cur.y + Math.sign(dy) };
        out.push(cur);
      }
    }
    return out;
  }

  /** `walk`: tile by tile along the named path, facing the way they go. */
  private walk(c: Extract<Cmd, { cmd: "walk" }>, next: () => void): void {
    const { who, path } = c;
    const a = this.actor(who);
    if (!this.json) {
      // The placeholder room: slide to the slot.
      const p = this.markPoint(path);
      this.tweens.add({
        targets: a.box,
        x: p.x,
        y: p.y,
        duration: 600,
        onUpdate: () => this.follow(who),
        onComplete: next,
      });
      return;
    }
    const steps = this.walkSteps({ x: a.box.x, y: a.baseY }, path);
    if (!steps) {
      console.warn(`Heart event ${this.event.id}: no path "${path}"`);
      return next();
    }
    if (steps.length < 2) return next();
    this.undoPose(a);
    const points = steps.map((t) => this.tilePoint(t));
    const per = c.ms ?? TILE_MS;
    const total = (points.length - 1) * per;
    if (c.follow) this.cam?.startFollow(a.box, true, 0.15, 0.15, 0, -20);
    let gone = 0;
    let last = points[0]!;
    this.glide(
      points,
      total,
      false,
      (x, y, step) => {
        const dx = x - last.x;
        if (this.turns()) {
          const back = c.back ? -1 : 1;
          if (step > 0) this.turn(a, dx * back, (y - last.y) * back);
          gone += step;
          this.setFrame(a, true, (gone / this.ts) * TILE_MS);
        } else if (dx !== 0) a.box.setFlipX(dx < 0);
        last = { x, y };
        a.baseY = y;
        a.box.setPosition(x, y - a.lift);
        this.follow(who);
      },
      () => {
        if (c.follow) this.cam?.stopFollow();
        if (this.turns()) this.setFrame(a, false, 0);
        a.fresh = true;
        if (c.off) {
          a.hidden = true;
          this.setShown(a, false);
        }
        next();
      },
    );
  }

  /** `pose`: a small effect on the one-frame sprite (note 62). */
  private pose(who: string, pose: string, next: () => void): void {
    const a = this.actor(who);
    this.undoPose(a);
    // Up in a tree a pose is done on the branch, not on the ground.
    const base = a.baseY - a.lift;
    const u = this.unit();
    const lean = a.box.flipX || a.dir === "left" ? -1 : 1;
    const run = (props: object, ms: number, extra: object = {}): void => {
      this.tweens.add({
        targets: a.box,
        ...props,
        duration: ms,
        ease: "Sine.easeInOut",
        onUpdate: () => this.follow(who),
        onComplete: next,
        ...extra,
      });
    };
    switch (pose) {
      case "sit":
        return run({ y: base + 3 * u }, 250);
      case "slump":
        return run({ y: base + 2 * u, angle: 14 * lean }, 400);
      case "rub":
        return run({ x: a.box.x + 2 * u }, 110, { yoyo: true, repeat: 3 });
      case "lie":
        return run({ y: base - 4 * u, angle: -90 }, 350);
      case "bow":
        return run({ angle: 28 * lean }, 300, { yoyo: true, hold: 350 });
      case "surprise":
        return run({ y: base - 6 * u }, 140, { yoyo: true, repeat: 1 });
      case "laugh":
        return run({ y: base - 3 * u }, 100, { yoyo: true, repeat: 3 });
      default:
        return next();
    }
  }

  /**
   * In the placeholder room the others fade a little behind whoever speaks. On a real map nobody does:
   * the ground showed through them, so the speaker stood out of the rain and the dark. The talk box names them.
   */
  private outline(who: string | undefined): void {
    if (this.turns()) return;
    for (const [id, a] of this.actors)
      a.box.setAlpha(who === undefined || who === id ? 1 : 0.75);
  }

  // ---- Ending --------------------------------------------------------------

  private skipAll(): void {
    if (this.over || !this.run || this.run.finished) return;
    this.token += 1;
    this.awaitTap = undefined;
    this.run.skip();
    this.finish();
  }

  /** The scene is over: record a first run and give its results. */
  private finish(): void {
    if (this.over) return;
    this.token += 1;
    this.fadeRect.setFillStyle(0x000000, 0);
    if (this.replay) return this.close();
    if (this.story) {
      const words = finishStory(this.state, this.story.id);
      resumeSave(this.state);
      const farm = this.scene.get("farm") as FarmScene;
      // Said on the farm, so a skip is still one press.
      if (words) farm.message = words;
      const me = this.actors.get("player");
      if (me && !this.run.wasSkipped && isGuideScene(this.story.id))
        farm.standAt(
          {
            x: Math.floor(me.box.x / this.ts),
            y: Math.floor(me.baseY / this.ts),
          },
          me.dir,
        );
      return this.close();
    }
    if (isWeddingId(this.event.id)) {
      finishWedding(this.state);
      // A guest's wedding counts on the host too, against their own marriage (note 12).
      const net = currentSession();
      if (net instanceof GuestSession)
        net.sendIntent({ kind: "villager-wedding" });
    }
    const words = finishRun(
      this.state,
      this.event,
      this.state.day.clock.day,
      false,
    );
    // A guest's copy shows it at once; the host records and pays it against their own record (note 53).
    if (currentSession() instanceof GuestSession && !isWeddingId(this.event.id))
      dispatch(this.state, { kind: "heart-event", id: this.event.id });
    resumeSave(this.state);
    if (words.length === 0) return this.close();
    this.say(
      "",
      `You were given ${words.join(", ")}${words.some((w) => w.startsWith("A hat:")) ? `. ${HAT_HOW}` : ""}`,
      undefined,
      () => this.close(),
    );
  }

  /** Give the camera and the map textures back (the farm's own are untouched). */
  private endStage(): void {
    this.scale.off(Phaser.Scale.Events.RESIZE, this.layoutStage, this);
    if (this.cam) this.cameras.remove(this.cam);
    this.cam = undefined;
    this.releaseArt?.();
    this.releaseArt = undefined;
    this.scene.setVisible(true, "farm");
  }

  private close(): void {
    if (this.over) return;
    this.over = true;
    for (const o of this.extra) o.destroy();
    this.endStage();
    this.scene.stop();
    // A replay from the Social tab goes back to it; the farm was never touched, so the
    // player, map, facing and clock are as they were (note 62, decision 8).
    this.scene.resume(this.returnTo ?? "farm");
  }
}
