import { deckLift } from "../core/decklift";
import Phaser from "phaser";
import walkerData from "../content/walkers.json";
import { hallRestored } from "../core/bundles";
import { isFestivalMap, festivalToday } from "../core/festivals";
import { tileOf } from "../core/movement";
import { paradeHatColour, paradeJoinedAt } from "../core/parade";
import { spreadPresent, villagersOn, type Present } from "../core/townfolk";
import { TILES_PER_MINUTE } from "../core/walkers";
import { bodyFrame, type BodyDir } from "../core/body";
import { villagerLooks } from "../core/villager-look";
import { hatCell, PLAYER_ORIGIN_Y } from "./art-body";
import { VILLAGER_IDLE_FRAME, villagerKey } from "./art-people";
import { sortDepth, liftFigure } from "./depth";
import { lyingDepth } from "./room-pieces-draw";
import { FollowShadow } from "./shadows";
import { DEV_SPEED, PLAYER, TICK_MINUTES, TICK_MS } from "./farm-consts";
import type { FarmScene } from "./FarmScene";

// The villager sprites and their walking (note 79 decisions 1, 9, 10, 11).
// The schedule (`src/core/walkers.ts`) says where a person is at a game minute;
// this file draws it each frame, smoothly, and keeps each person's `lag`: game
// minutes behind the schedule, grown while the player talks to them or a tile
// ahead is blocked, then paid back by walking a little faster.

export interface VillagerSprite {
  box: Phaser.GameObjects.Image;
  /** The soft ground shadow under the feet (note 125 step 3). */
  shadow?: FollowShadow;
  /** The hat worn at the Hat Parade, drawn over the figure as the player's is. */
  hat?: Phaser.GameObjects.Image;
  /** The walk frame drawn last, which the hat follows. */
  frame?: number;
  /** The tile a marcher is gliding to, so the glide starts once per tile. */
  goal?: string;
  /** Where the box was last frame, the facing last drawn and the time spent walking. */
  last?: { x: number; y: number };
  dir?: BodyDir;
  walkMs?: number;
}

/** Show the walk frame, facing the way the sprite moved (left is the right frame mirrored). */
function animate(s: VillagerSprite, v: Present, dt: number): void {
  const last = s.last;
  s.last = { x: s.box.x, y: s.box.y };
  const dx = last ? s.box.x - last.x : 0;
  const dy = last ? s.box.y - last.y : 0;
  const moving = Math.abs(dx) + Math.abs(dy) > 0.05;
  let dir: BodyDir;
  if (moving)
    dir =
      Math.abs(dx) >= Math.abs(dy)
        ? dx < 0
          ? "left"
          : "right"
        : dy < 0
          ? "up"
          : "down";
  else if (v.look) dir = v.look;
  else dir = v.facing ? (v.facing < 0 ? "left" : "right") : "down";
  s.dir = dir;
  s.walkMs = moving ? (s.walkMs ?? 0) + dt * 1000 : 0;
  const f = bodyFrame(dir, moving, s.walkMs, false);
  s.frame = f.frame;
  s.box.setFrame(f.name);
}

const BODIES = new Map(villagerLooks().map((l) => [l.id, l.body]));

/** Keep someone's hat on their head: the same cell, place and depth as the figure. */
function followHat(id: string, s: VillagerSprite): void {
  const body = BODIES.get(id);
  if (!s.hat || !body) return;
  const cell = hatCell(s.dir ?? "down", s.frame ?? 0, body);
  if (s.hat.texture.key !== cell.key) s.hat.setTexture(cell.key);
  s.hat
    .setFlipX(cell.flip)
    .setOrigin(0.5, s.box.originY)
    .setPosition(s.box.x, s.box.y)
    .setDepth(s.box.depth + 0.01)
    .setVisible(s.box.visible && s.box.angle === 0);
}

/** Game minutes per real second (the clock runs 10 minutes per tick). */
const MIN_PER_SEC = (TICK_MINUTES / (TICK_MS / 1000)) * DEV_SPEED;

export class WalkState {
  /** Game minutes each person is behind their schedule. */
  lag: Record<string, number> = {};
  /** Real seconds a person has waited on a blocked tile. */
  waited: Record<string, number> = {};
  /** Milliseconds a person still stands for a talk. They run only while the farm does, not under the talk box. */
  held = new Map<string, number>();
  /**
   * People whose sprite a scripted animation moves (the feast reveal): the
   * walker does not place or pause them. Add an id to take a sprite over,
   * delete it to hand it back.
   */
  busy = new Set<string>();

  /** Pause a person for a moment because the player talked to them, or for `ms` while the player walks up. */
  hold(id: string, ms = walkerData.talkHoldSeconds * 1000): void {
    this.held.set(id, ms);
  }
}

/** The game minute, run on between clock ticks so a walker moves smoothly. */
function frameMinutes(farm: FarmScene, smooth: boolean): number {
  const clock = farm.state.day.clock;
  if (!smooth || isFestivalMap(farm.mapId)) return clock.minutes;
  return (
    clock.minutes +
    Math.min(1, farm.tickMs / (TICK_MS / DEV_SPEED)) * TICK_MINUTES
  );
}

/** How fast a marcher closes on their place in the line, per second. */
const MARCH_EASE = 12;

/** Update each walker's lag from last frame's list: held for a talk, waiting on a blocker, or catching up. */
function updateLags(farm: FarmScene, dt: number): void {
  const ws = farm.walkers;
  const ts = farm.map.tileSize;
  const me = tileOf(farm.pos, PLAYER, ts);
  const maxWait = walkerData.waitSeconds;
  const lagStep = dt * MIN_PER_SEC;
  for (const [id, ms] of ws.held)
    if (ms > dt * 1000) ws.held.set(id, ms - dt * 1000);
    else ws.held.delete(id);
  for (const p of farm.villagers) {
    if (ws.busy.has(p.id)) continue;
    if (!p.ahead) {
      // Standing: nothing to catch up on.
      delete ws.lag[p.id];
      delete ws.waited[p.id];
      continue;
    }
    let lag = ws.lag[p.id] ?? 0;
    const held = ws.held.has(p.id);
    const a = p.ahead;
    const blocked =
      (a.x === me.x && a.y === me.y) ||
      farm.villagers.some(
        (o) => o.id !== p.id && o.x === a.x && o.y === a.y && !o.marching,
      );
    if (held) lag += lagStep;
    else if (blocked) {
      lag += lagStep;
      const w = (ws.waited[p.id] ?? 0) + dt;
      if (w >= maxWait) {
        // Waited long enough: step around, two tiles on.
        lag = Math.max(0, lag - 2 / TILES_PER_MINUTE);
        ws.waited[p.id] = 0;
      } else ws.waited[p.id] = w;
    } else {
      ws.waited[p.id] = 0;
      lag = Math.max(0, lag - lagStep * walkerData.catchUp);
    }
    // Far behind, they walk on from where they are: back at the schedule at once was a jump across the map (note 150).
    lag = Math.min(lag, walkerData.maxLagMinutes);
    if (lag > 0) ws.lag[p.id] = lag;
    else delete ws.lag[p.id];
  }
}

/**
 * Show the villagers the schedule puts on this map. Runs every frame: the list
 * (`farm.villagers`, for talking and taps) and the sprites follow the walkers
 * between tiles. `smooth` is false for a guest, whose clock follows the host.
 */
export function syncVillagers(
  farm: FarmScene,
  dt: number,
  smooth: boolean,
  world?: Phaser.GameObjects.GameObject[],
): void {
  const clock = farm.state.day.clock;
  const ws = farm.walkers;
  updateLags(farm, dt);
  const minutes = frameMinutes(farm, smooth);
  // People who stand on one schedule tile each get their own (stationary people only).
  const list: Present[] = spreadPresent(
    villagersOn(farm.state, farm.mapId, clock.day, minutes, {
      hallRestored: hallRestored(farm.state.hall),
      paradeJoinedAt: paradeJoinedAt(farm.state),
      lag: festivalToday(clock.day) ? {} : ws.lag,
    }),
    (x, y) => !farm.map.isBlocked(x, y),
  );
  farm.villagers = list;
  const ts = farm.map.tileSize;
  const here = new Set(list.map((v) => v.id));
  for (const [id, s] of farm.villagerSprites)
    if (!here.has(id)) {
      s.box.destroy();
      s.shadow?.destroy();
      s.hat?.destroy();
      farm.villagerSprites.delete(id);
      delete ws.lag[id];
      delete ws.waited[id];
    }
  for (const v of list) {
    let s = farm.villagerSprites.get(v.id);
    if (!s) {
      const box = farm.add
        .image(0, 0, villagerKey(v.id), VILLAGER_IDLE_FRAME)
        .setOrigin(0.5, PLAYER_ORIGIN_Y);
      const shadow = new FollowShadow(farm, 10);
      const colour = paradeHatColour(v.id, clock.day);
      const hat = colour
        ? farm.add
            .image(0, 0, hatCell("down", 0, BODIES.get(v.id)!).key)
            .setTint(Phaser.Display.Color.HexStringToColor(colour).color)
        : undefined;
      const drawn = [box, shadow.image, ...(hat ? [hat] : [])];
      if (world) world.push(...drawn);
      else farm.uiCamera.ignore(drawn);
      s = { box, shadow, ...(hat ? { hat } : {}) };
      farm.villagerSprites.set(v.id, s);
    }
    if (ws.busy.has(v.id)) continue;
    const px = ((v.fx ?? v.x) + 0.5) * ts;
    const py = ((v.fy ?? v.y) + 1) * ts - 1;
    // Placeholder lying pose (note 80 "Bedtime"): the one-frame sprite turned on its side, its
    // lower edge on the bed tile's floor. Standing again undoes it.
    const lying = v.lying === true;
    if (lying !== (s.box.angle !== 0)) {
      s.box
        .setOrigin(0.5, lying ? 0.5 : PLAYER_ORIGIN_Y)
        .setAngle(lying ? 90 : 0);
      if (lying) s.box.setDepth(lyingDepth(farm, farm.mapId, v.x, v.y));
    }
    if (lying) {
      s.box.setFrame(VILLAGER_IDLE_FRAME);
      s.box.setPosition(px, py - s.box.width / 2);
      liftFigure(s.box, 0.5, 0);
      continue;
    }
    animate(s, v, dt);
    if (v.marching && smooth && s.box.x !== 0) {
      // On the line's own path, easing in from where they stood when the clock jumps to two o'clock.
      const k = Math.min(1, dt * MARCH_EASE);
      const x = s.box.x + (px - s.box.x) * k;
      const y = s.box.y + (py - s.box.y) * k;
      s.box.setPosition(x, y).setDepth(sortDepth(y));
    } else if (v.marching && s.box.x !== 0 && s.box.x !== px) {
      // A guest's clock steps, so a marcher glides to the next tile instead of jumping.
      const goal = `${px},${py}`;
      if (s.goal === goal) continue;
      const sprite = s;
      sprite.goal = goal;
      farm.tweens.killTweensOf(sprite.box);
      farm.tweens.add({
        targets: sprite.box,
        x: px,
        y: py,
        duration: 600,
        onUpdate: () => {
          sprite.box.setDepth(sortDepth(sprite.box.y));
        },
      });
    } else {
      s.box.setPosition(px, py).setDepth(sortDepth(py));
    }
  }
  // The shadows follow the figures, whether they were placed, tweened or lying down.
  // On an arch bridge the figure is drawn up onto the deck (note 146 G14).
  for (const [id, s] of farm.villagerSprites) {
    const standing = s.box.angle === 0;
    const lift = standing ? deckLift(farm.map, s.box.x, s.box.y) : 0;
    if (standing) liftFigure(s.box, PLAYER_ORIGIN_Y, lift);
    s.shadow?.place(s.box.x, s.box.y - lift, standing && s.box.visible);
    followHat(id, s);
  }
  clearCounterTags(farm);
}

/** The least a head can stand above the feet, for a picture that reads as empty. */
const LEAST_HEAD = 13;
const headTops = new Map<string, number>();

/** How far the top of a villager's head stands above the feet: a Brimmer is shorter than a human. */
export function headTop(box: Phaser.GameObjects.Image): number {
  const key = box.texture.key;
  const known = headTops.get(key);
  if (known !== undefined) return known;
  const f = box.texture.get(VILLAGER_IDLE_FRAME);
  const canvas = document.createElement("canvas");
  canvas.width = f.cutWidth;
  canvas.height = f.cutHeight;
  const c = canvas.getContext("2d", { willReadFrequently: true })!;
  c.drawImage(
    f.source.image as CanvasImageSource,
    f.cutX,
    f.cutY,
    f.cutWidth,
    f.cutHeight,
    0,
    0,
    f.cutWidth,
    f.cutHeight,
  );
  const { data } = c.getImageData(0, 0, f.cutWidth, f.cutHeight);
  let top = 0;
  while (top < data.length / 4 && data[top * 4 + 3] === 0) top++;
  const row = Math.floor(top / f.cutWidth);
  const height = Math.max(
    LEAST_HEAD,
    Math.round(PLAYER_ORIGIN_Y * f.cutHeight) - row,
  );
  headTops.set(key, height);
  return height;
}

/** A counter's or board's own tag makes way for whoever stands behind it, so they are seen. */
function clearCounterTags(farm: FarmScene): void {
  for (const t of farm.labelTags)
    t.yields =
      t.service &&
      farm.villagers.some(
        (v) =>
          v.x >= t.rect.x - 1 &&
          v.x <= t.rect.x + t.rect.w &&
          v.y >= t.rect.y - 2 &&
          v.y < t.rect.y,
      );
}
