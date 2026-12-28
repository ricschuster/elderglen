import type Phaser from "phaser";
import { rankWays, type WayOut } from "../core/ways";
import { WAIT, spend, type Work } from "../core/work";
import { bakeAheadWork } from "./art-terrain";
import { setWorkers } from "./away";
import AwayWorker from "./away-worker?worker&inline";
import type { MapArtOptions } from "./mapart";
import { setPainters } from "./paint-away";

setWorkers(() => new AwayWorker());
setPainters(() => new AwayWorker());

/**
 * Milliseconds of a frame given to the painting, the least and the most: while the player
 * moves, at rest, and while the screen goes dark. Between the two it takes what the frame
 * before left over.
 */
const SHARE = { moving: [3, 5], resting: [8, 13], dark: [24, 24] } as const;
export type Pace = keyof typeof SHARE;
/** A map has shown this long before painting starts under a walking player. */
const SETTLE_MS = 1000;
/** What a frame may take in all, of the 16.7 ms there are at 60 a second. */
const FRAME_MS = 14;

/** The game's last frame, without the painting ahead: how long it worked, and how long it was. */
interface Frame {
  from: number;
  busy: number;
  gap: number;
}
/** A frame longer than this came late: the picture is slow to draw, though not on this thread. */
const LATE_MS = 18;

const frames = new WeakMap<Phaser.Game, Frame>();
let painted = 0;

function frameOf(game: Phaser.Game): Frame {
  let f = frames.get(game);
  if (!f) {
    const made = (f = {
      from: performance.now(),
      busy: FRAME_MS,
      gap: LATE_MS,
    });
    frames.set(game, made);
    game.events.on("prestep", () => {
      const now = performance.now();
      made.gap = now - made.from - painted;
      made.from = now;
      painted = 0;
    });
    game.events.on("postrender", () => {
      made.busy = performance.now() - made.from - painted;
    });
  }
  return f;
}

/**
 * Paints the ground of the maps next door while the player is still on this one (note 147 W3),
 * a few milliseconds a frame, so the first visit to a big map is as quick as the later ones.
 * The map the player walks towards comes first; what was begun for another is kept, and goes
 * on while this one waits for the workers.
 */
export class BakeAhead {
  /** The work of each map begun from here; undefined once there is no more to do. */
  private works = new Map<string, Work<void> | undefined>();
  private last: { x: number; y: number } | undefined;
  private heading = { x: 0, y: 0 };
  private shown = 0;

  constructor(
    private readonly scene: Phaser.Scene,
    private readonly ways: () => WayOut[],
    /** How a map would be drawn today, or undefined for one that is not outdoors. */
    private readonly options: (map: string) => MapArtOptions | undefined,
  ) {}

  /** The scene shows another map now. */
  reset(map: string): void {
    this.works = new Map([[map, undefined]]);
    this.last = undefined;
    this.shown = 0;
    this.heading = { x: 0, y: 0 };
  }

  /** One frame's painting. `at` is where the player is, `to` the map being gone to. */
  step(pace: Pace, at?: { x: number; y: number }, to?: string): void {
    this.steer(at);
    this.shown ||= performance.now();
    if (pace === "moving" && performance.now() - this.shown < SETTLE_MS) return;
    const [least, most] = SHARE[pace];
    const { busy, gap } = frameOf(this.scene.game);
    const left = gap > LATE_MS ? 0 : FRAME_MS - busy;
    const from = performance.now();
    const end = from + Math.min(most, Math.max(least, left));
    const maps = rankWays(this.ways(), this.heading).map((w) => w.map);
    if (to) maps.unshift(to);
    for (const map of new Set(maps)) {
      if (this.go(map, end) === "more" || performance.now() >= end) break;
    }
    painted = performance.now() - from;
  }

  /** Whether nothing of a map is left to paint. */
  ready(map: string): boolean {
    return this.works.has(map) && !this.works.get(map);
  }

  private go(map: string, end: number): "done" | "more" | typeof WAIT {
    if (this.ready(map)) return "done";
    let work = this.works.get(map);
    if (!work) {
      const options = this.options(map);
      work = options && bakeAheadWork(this.scene, options);
      this.works.set(map, work);
      if (!work) return "done";
      if (performance.now() >= end) return "more";
    }
    const state = spend(work, end);
    if (state === "done") this.works.set(map, undefined);
    return state;
  }

  /** The way the player has gone in about the last half second. */
  private steer(at?: { x: number; y: number }): void {
    if (at && this.last) {
      const dx = at.x - this.last.x;
      const dy = at.y - this.last.y;
      const d = Math.hypot(dx, dy);
      // At rest the last way stays the likeliest.
      if (d > 0.01) {
        this.heading.x += (dx / d - this.heading.x) * 0.08;
        this.heading.y += (dy / d - this.heading.y) * 0.08;
      }
    }
    this.last = at && { ...at };
  }
}
