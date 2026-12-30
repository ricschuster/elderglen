/**
 * The footprints behind everyone who walks on snow (note 159): one Blitter drawing a fixed
 * pool of marks, fed once a frame from what the scene already draws. The rules are
 * `core/footprints.ts`. Only for looks: nothing saved, nothing sent.
 */
import type Phaser from "phaser";
import { snowCoversGround } from "../core/artseason";
import { areaOf } from "../core/audio";
import { dateOf } from "../core/calendar";
import { isFarmMap } from "../core/farmtypes";
import {
  newTrail,
  PRINT_POOL,
  PrintPool,
  printGround,
  printStrength,
  restartTrail,
  walkTrail,
  type PrintGround,
  type Trail,
  type WalkerKind,
} from "../core/footprints";
import { pierRunning } from "../core/marketpier";
import { TRACK_RIM } from "../core/wintertrack";
import { DEPTH } from "./depth";
import type { FarmScene } from "./FarmScene";

const SHEET = "footprint-marks";
const CELL = 8;

/** A mark walking right and one walking down and right; the other six are turns of these. */
const MARKS = {
  boot: [
    ["X.XXX", "X.XXX", "..XX."],
    ["XX...", "X....", "..XX.", "..XXX", "...XX"],
  ],
  paws: [
    ["XX", "XX", "..", "XX", "XX"],
    ["...XX", "...XX", ".....", "XX...", "XX..."],
  ],
  dots: [
    ["X", ".", ".", "X"],
    ["..X", "...", "X.."],
  ],
} as const;

const MARK_OF: Readonly<Record<WalkerKind, keyof typeof MARKS>> = {
  person: "boot",
  horse: "paws",
  animal: "paws",
  small: "dots",
};
const SHAPES = Object.keys(MARKS) as (keyof typeof MARKS)[];
/** One step darker than what it lies on: open snow, or the trodden track. */
const TONES: Readonly<Record<PrintGround, readonly number[]>> = {
  snow: TRACK_RIM[1]!,
  // The track is itself trodden and mottled: its mark is a step under the track's own rim.
  track: [132, 153, 177],
};
const GROUNDS = Object.keys(TONES) as PrintGround[];

const frameOf = (kind: WalkerKind, dir: number, ground: PrintGround): number =>
  (GROUNDS.indexOf(ground) * SHAPES.length + SHAPES.indexOf(MARK_OF[kind])) *
    8 +
  dir;

/** The rows of a mark turned to one of the eight ways. */
function turned(shape: keyof typeof MARKS, dir: number): string[] {
  const flip = (r: readonly string[]) =>
    r.map((s) => [...s].reverse().join(""));
  const transpose = (r: readonly string[]) =>
    [...r[0]!].map((_, x) => r.map((s) => s[x]).join(""));
  const [right, slant] = MARKS[shape] as readonly (readonly string[])[];
  if (dir % 2 === 0) {
    const along = dir % 4 === 0 ? [...right!] : transpose(right!);
    if (dir === 4) return flip(along);
    return dir === 6 ? along.reverse() : along;
  }
  const s = dir === 3 || dir === 5 ? flip(slant!) : [...slant!];
  return dir === 5 || dir === 7 ? s.reverse() : s;
}

/** Paint every mark once into one sheet, frames numbered as `frameOf` counts them. */
function paintMarks(scene: Phaser.Scene): void {
  if (scene.textures.exists(SHEET)) return;
  const rows = GROUNDS.length * SHAPES.length;
  const tex = scene.textures.createCanvas(SHEET, CELL * 8, CELL * rows)!;
  const ctx = tex.getContext();
  GROUNDS.forEach((ground, g) =>
    SHAPES.forEach((shape, s) => {
      const row = g * SHAPES.length + s;
      ctx.fillStyle = `rgb(${TONES[ground].join(",")})`;
      for (let dir = 0; dir < 8; dir++) {
        const mark = turned(shape, dir);
        const ox = dir * CELL + ((CELL - mark[0]!.length) >> 1);
        const oy = row * CELL + ((CELL - mark.length) >> 1);
        mark.forEach((line, y) =>
          [...line].forEach((c, x) => {
            if (c === "X") ctx.fillRect(ox + x, oy + y, 1, 1);
          }),
        );
        tex.add(row * 8 + dir, 0, dir * CELL, row * CELL, CELL, CELL);
      }
    }),
  );
  tex.refresh();
}

interface Walked extends Trail {
  /** The frame it was last fed: a walker out of sight for one starts a new trail. */
  seen: number;
}

export class FootprintLayer {
  private readonly blitter: Phaser.GameObjects.Blitter;
  private readonly bobs: Phaser.GameObjects.Bob[] = [];
  readonly pool = new PrintPool();
  private trails = new WeakMap<object, Walked>();
  /** The clock that moves walkers: it stands while the farm is paused. */
  private now = 0;
  private frame = 0;
  private day = -1;
  private on = false;

  constructor(
    private readonly farm: FarmScene,
    readonly mapId: string,
  ) {
    paintMarks(farm);
    this.blitter = farm.add.blitter(0, 0, SHEET).setDepth(DEPTH.decal - 0.2);
    farm.uiCamera.ignore(this.blitter);
    for (let i = 0; i < PRINT_POOL; i++) {
      const bob = this.blitter.create(0, 0, 0);
      bob.visible = false;
      this.bobs.push(bob);
    }
  }

  get alive(): boolean {
    return this.blitter.active && this.mapId === this.farm.mapId;
  }

  /** Is there snow to tread here today. */
  private snowy(): boolean {
    const day = this.farm.state.day.clock.day;
    if (day !== this.day) {
      this.day = day;
      this.on =
        snowCoversGround(dateOf(day).season) &&
        areaOf(this.farm.mapId, this.farm.floor).outdoors;
      if (!this.on) this.clear();
    }
    return this.on;
  }

  /** One walker's feet this frame; `key` is whatever stands for them from frame to frame. */
  walker(key: object, kind: WalkerKind, x: number, y: number): void {
    const t = this.trails.get(key);
    if (!t) {
      this.trails.set(key, { ...newTrail(x, y), seen: this.frame });
      return;
    }
    const gap = this.frame - t.seen > 1;
    t.seen = this.frame;
    if (gap) return restartTrail(t, x, y);
    if (walkTrail(t, x, y, kind)) this.print(kind, t);
  }

  private print(kind: WalkerKind, t: Trail): void {
    const farm = this.farm;
    const ts = farm.map.tileSize;
    const x = Math.floor(t.printX / ts);
    const y = Math.floor(t.printY / ts);
    const clock = farm.state.day.clock;
    const ground = printGround({
      mapId: farm.mapId,
      floor: farm.floor,
      season: dateOf(clock.day).season,
      x,
      y,
      map: farm.map,
      tilled: isFarmMap(farm.mapId) && !!farm.state.farm.plotAt(x, y),
      marketPier: pierRunning(clock.day, clock.minutes),
    });
    if (!ground) return;
    const bob = this.bobs[this.pool.take(this.now)]!;
    bob.reset(
      Math.round(t.printX) - CELL / 2,
      Math.round(t.printY) - CELL / 2,
      frameOf(kind, t.dir, ground),
    );
    bob.alpha = 1;
    bob.visible = true;
  }

  private fade(): void {
    const born = this.pool.born;
    for (let i = 0; i < born.length; i++) {
      if (born[i]! < 0) continue;
      const strength = printStrength(this.now - born[i]!);
      if (strength > 0) this.bobs[i]!.alpha = strength;
      else {
        this.bobs[i]!.visible = false;
        this.pool.drop(i);
      }
    }
  }

  /** Age the prints by `ms` and take each walker's feet from what the scene draws. */
  update(ms: number): void {
    if (!this.snowy()) return;
    this.now += ms;
    this.frame++;
    this.fade();
    this.feed();
  }

  private feed(): void {
    const farm = this.farm;
    const riding = farm.state.animals.mounted;
    // A scene that walks, seats or lays the farmer down leaves nothing.
    const led = farm.marching || farm.lying || farm.sitting || farm.petScene;
    if (farm.player.visible && !led)
      this.walker(
        riding ? farm.steed : farm.player,
        riding ? "horse" : "person",
        farm.pos.x,
        farm.pos.y + 1,
      );
    for (const v of farm.villagers) {
      const s = farm.villagerSprites.get(v.id);
      if (!s || v.marching || farm.walkers.busy.has(v.id)) continue;
      const box = s.box;
      if (box.visible && box.angle === 0)
        this.walker(box, "person", box.x, box.y + 1);
    }
    farm.remote?.eachFigure((key, x, y) =>
      this.walker(key, "person", x, y + 1),
    );
    const herd = farm.animalHerd;
    if (herd)
      for (const a of herd.actors.values()) {
        const small = a.building === "coop";
        this.walker(a, small ? "small" : "animal", a.x, a.y);
      }
    const pet = farm.petActor;
    if (pet) this.walker(pet, "small", pet.x, pet.y);
  }

  clear(): void {
    this.pool.clear();
    this.trails = new WeakMap();
    for (const bob of this.bobs) bob.visible = false;
  }
}

/** The layer for the map on screen, made anew after a change of map, aged and fed. */
export function syncFootprints(
  farm: FarmScene,
  layer: FootprintLayer | undefined,
  ms: number,
): FootprintLayer {
  const live = layer?.alive ? layer : new FootprintLayer(farm, farm.mapId);
  live.update(ms);
  return live;
}
