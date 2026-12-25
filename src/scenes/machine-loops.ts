import type Phaser from "phaser";
import decorLoopData from "../content/decor-loops.json";
import machineLoopData from "../content/machine-loops.json";
import {
  loadMachineLoops,
  loopFrame,
  lightWorkKey,
  loopLocalTime,
  particleAt,
  particlePool,
  workKey,
  type MachineLoop,
  type ParticleNow,
} from "../core/machineloop";
import { glimpseArtOff } from "./art-sheets";
import type { FarmScene } from "./FarmScene";

// Working loops of placed machines (note 115, IR16w-B): frames from the working sheet and
// code particles. A looper is rebuilt on each `drawGround` and played by `updateLoops`.

const LOOPS = loadMachineLoops(machineLoopData);
/** The always burning fire lights' loops (ID4b), played by the same code as the machines. */
const LIGHT_LOOPS = loadMachineLoops(decorLoopData);
type KeyFn = (id: string, n: number) => string;
const CELL_H = 32;

/** One pooled particle: a body pixel, and a wing pixel for the bees. */
interface Mote {
  body: Phaser.GameObjects.Rectangle;
  wing?: Phaser.GameObjects.Rectangle;
}

/** A working machine on the scene: its picture, its tile, and its particle pool. */
export interface Looper {
  image: Phaser.GameObjects.Image;
  id: string;
  loop: MachineLoop;
  tx: number;
  ty: number;
  frame: number;
  key: KeyFn;
  motes: Mote[];
  colour: number;
  wingColour: number;
}

const rgb = (c: [number, number, number]): number =>
  (c[0] << 16) | (c[1] << 8) | c[2];

/** The scene's reusable particle reading, so playing allocates nothing per frame. */
const scratch: ParticleNow = { spawn: 0, age: 0 };

/** Whether a machine id has a loop whose sheet is loaded (and "Glimpse art off" is not set). */
export function hasWorkingLoop(
  farm: FarmScene,
  id: string,
  loops = LOOPS,
  key: KeyFn = workKey,
): boolean {
  return (
    !glimpseArtOff() &&
    loops[id] !== undefined &&
    farm.textures.exists(key(id, 0))
  );
}

/** Stop and hide everything: destroy the particles; the images are the scene's sprites. */
export function clearLoops(farm: FarmScene): void {
  for (const l of farm.loopers)
    for (const m of l.motes) {
      m.body.destroy();
      m.wing?.destroy();
    }
  farm.loopers = [];
}

/**
 * Starts a loop on a drawn still picture: it takes the working sheet's frame 0 (the 20 px cell
 * keeps the same bottom centre foot, depth and sort) and a particle pool above it.
 */
export function startLoop(
  farm: FarmScene,
  image: Phaser.GameObjects.Image,
  id: string,
  tx: number,
  ty: number,
  light = false,
): void {
  const loops = light ? LIGHT_LOOPS : LOOPS;
  const key: KeyFn = light ? lightWorkKey : workKey;
  if (!hasWorkingLoop(farm, id, loops, key)) return;
  const loop = loops[id]!;
  image.setTexture(key(id, 0));
  const p = loop.particles;
  const motes: Mote[] = [];
  if (p) {
    const make = (c: number) => {
      const r = farm.add
        .rectangle(0, 0, p.size, p.size, c)
        .setOrigin(0, 0)
        .setDepth(image.depth + 0.5)
        .setVisible(false);
      farm.uiCamera.ignore(r);
      return r;
    };
    for (let i = 0; i < particlePool(p); i++)
      motes.push({
        body: make(rgb(p.colour)),
        wing: p.wing ? make(rgb(p.wing)) : undefined,
      });
  }
  farm.loopers.push({
    image,
    id,
    loop,
    tx,
    ty,
    frame: 0,
    key,
    motes,
    colour: p ? rgb(p.colour) : 0,
    wingColour: p?.wing ? rgb(p.wing) : 0,
  });
}

/** Play a loop of its own keys on a picture already drawn, with no particles (the shrine's candle flames). */
export function playLoop(
  farm: FarmScene,
  image: Phaser.GameObjects.Image,
  id: string,
  loop: MachineLoop,
  tile: { x: number; y: number },
  key: (n: number) => string,
): void {
  farm.loopers.push({
    image,
    id,
    loop,
    tx: tile.x,
    ty: tile.y,
    frame: 0,
    key: (_id, n) => key(n),
    motes: [],
    colour: 0,
    wingColour: 0,
  });
}

/** Per frame: set each working machine's frame when it changes, and move its particles. */
export function updateLoops(farm: FarmScene, timeMs: number): void {
  for (const l of farm.loopers) {
    const f = loopFrame(l.loop, timeMs, l.tx, l.ty);
    if (f !== l.frame) {
      l.frame = f;
      l.image.setTexture(l.key(l.id, f));
    }
    const p = l.loop.particles;
    if (!p) continue;
    const t = loopLocalTime(l.loop, timeMs, l.tx, l.ty);
    const left = l.image.x - l.loop.cellWidth / 2;
    const top = l.image.y - CELL_H;
    for (let i = 0; i < l.motes.length; i++) {
      const m = l.motes[i]!;
      const now = particleAt(p, t, i, l.motes.length, scratch);
      if (!now) {
        if (m.body.visible) {
          m.body.setVisible(false);
          m.wing?.setVisible(false);
        }
        continue;
      }
      const s = p.spawn[now.spawn]!;
      const k = now.age / p.life;
      const sway =
        p.kind === "bee" ? Math.round(Math.sin(now.age / 180) * 2) : 0;
      const x = Math.round(left + s[0] + sway);
      const y = Math.round(top + s[1] - p.rise * k);
      m.body.setPosition(x, y).setVisible(true);
      m.body.setAlpha(k > 0.75 ? (1 - k) * 4 : 1);
      m.wing?.setPosition(x, y - 1).setVisible(true);
      m.wing?.setAlpha(k > 0.75 ? (1 - k) * 4 : 1);
    }
  }
}
