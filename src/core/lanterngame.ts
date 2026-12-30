/**
 * A game being played at the lantern box (note 157): the waits before and after a stretch,
 * lives, lamps and the endless road. The scene feeds it time and the one button and reads
 * what happened; it draws nothing. Free of Phaser and the DOM.
 */
import content from "../content/lamplighter.json";
import {
  STEP,
  buildStretch,
  endlessPace,
  endlessScore,
  extendEndless,
  flameOut,
  lampX,
  lightLamp,
  mothsInPart,
  newEndless,
  newHero,
  stepHero,
  takeMoth,
  takeOil,
  type Endless,
  type Hero,
  type Level,
  type Run,
} from "./lamplighter";
import { LAMPS } from "./lanternbox";

const { rules, stretches, parts, pieces, tuning } = content;

/** The one speed the box runs at (note 157): the owner's "Normal". */
export const BOX_PACE = content.paces.find((p) => p.key === "normal")!.speed;

export type LanternPhase = "ready" | "play" | "out" | "lit" | "over" | "won";

export type LanternEvent =
  | "jump"
  | "land"
  | "oil"
  | "moth"
  | "life"
  | "splash"
  /** A windy stretch begins, or the hero passes one of its flags. */
  | "wind"
  /** Cracked ground is stepped on. */
  | "crack"
  | "out"
  | "lamp"
  /** The twelve lamps or the endless road is lost. */
  | "over"
  | "won"
  /** The run changed: keep it. */
  | "save";

export class LanternGame {
  level!: Level;
  hero!: Hero;
  phase: LanternPhase = "ready";
  /** Seconds left of the wait, or of the line while playing. */
  timer = 0;
  message = "";
  /** The last change of lives, and how long ago. */
  lifeChange = { delta: 0, age: 9, oil: false };
  /** How long the hero has been on the ground since landing, and the lamp lit. */
  landed = 9;
  litFor = 0;
  endlessOil = 0;
  endlessMoths = 0;
  private endless: Endless | null = null;
  private oilSeen = 0;
  private mothSeen = 0;
  private acc = 0;
  private wet = false;
  /** How far along the road the flags have been heard. */
  private flagX = 0;
  private events: LanternEvent[] = [];
  /** The run's counts when this stretch began, to go back to if it is left. */
  private mark = {
    lives: 0,
    oil: 0,
    taken: [] as string[],
    moths: [] as string[],
  };

  private constructor(readonly run: Run | null) {}

  /** The twelve lamps, going on from `run`. The run is changed in place. */
  static lamps(run: Run): LanternGame {
    const game = new LanternGame(run);
    game.startStretch();
    return game;
  }

  static endlessRoad(seed: number): LanternGame {
    const game = new LanternGame(null);
    game.endless = newEndless(seed, pieces);
    extendEndless(game.endless, 60);
    game.level = game.endless.level;
    game.hero = newHero();
    game.message = "One flame. How far can you go?";
    game.ready(1.2);
    return game;
  }

  get isEndless(): boolean {
    return this.run === null;
  }

  get part(): number {
    if (!this.run)
      return Math.floor(this.distance / 250) % content.parts.length;
    return Math.floor(this.stretch / rules.partSize);
  }

  /** The stretch being shown, from 0. */
  get stretch(): number {
    if (!this.run) return 0;
    const lit = this.phase === "lit" || this.phase === "won" ? 1 : 0;
    return Math.max(0, Math.min(this.run.lamps - lit, LAMPS - 1));
  }

  get distance(): number {
    return Math.max(0, Math.floor(this.hero.x - 2));
  }

  get score(): number {
    return endlessScore(
      this.hero.x - 2,
      this.endlessOil,
      this.endlessMoths,
      rules,
    );
  }

  /** Moths caught in the part being shown. */
  get partMoths(): number {
    return this.run ? mothsInPart(this.run, rules, this.part) : 0;
  }

  /** Game seconds that pass in one second of play. */
  get speed(): number {
    if (!this.run)
      return (
        BOX_PACE *
        endlessPace(this.distance, rules.endlessTopPace, rules.endlessRampTiles)
      );
    return BOX_PACE * (this.run.easy ? rules.easyPace : 1);
  }

  private ready(seconds: number): void {
    this.phase = "ready";
    this.timer = seconds;
    this.lifeChange.age = 9;
  }

  private startStretch(): void {
    const run = this.run!;
    this.mark = {
      lives: run.lives,
      oil: run.oil,
      taken: [...run.taken],
      moths: [...run.moths],
    };
    this.level = buildStretch(stretches[run.lamps]!.road);
    this.hero = newHero();
    // Oil and moths caught before stay caught.
    const mine = (list: string[]) =>
      list
        .filter((k) => k.startsWith(`${run.lamps}:`))
        .map((k) => Number(k.split(":")[1]));
    this.hero.got = mine(run.taken);
    this.hero.moths = mine(run.moths);
    this.oilSeen = this.hero.got.length;
    this.mothSeen = this.hero.moths.length;
    this.wet = false;
    this.flagX = 0;
    this.litFor = 0;
    this.message = stretches[run.lamps]!.hint;
    if (run.lamps % rules.partSize === 0)
      this.message = `${parts[run.lamps / rules.partSize]!.name}. ${this.message}`;
    this.ready(1.4);
  }

  /**
   * Passes `dt` seconds. `held` is the button being down, `pressed` that it went down
   * since the last call. Returns what happened.
   */
  tick(dt: number, held: boolean, pressed: boolean): LanternEvent[] {
    this.events = [];
    this.lifeChange.age += dt;
    this.landed += dt;
    if (this.phase === "play") {
      this.timer = Math.max(0, this.timer - dt);
      this.acc += dt * this.speed;
      let first = pressed;
      while (this.acc >= STEP && this.phase === "play") {
        this.step(held || first, first);
        first = false;
        this.acc -= STEP;
      }
      // A press between two steps is kept by the rules' jump memory.
      if (first) this.hero.buffer = tuning.bufferTime;
    } else if (this.phase !== "over" && this.phase !== "won") {
      this.timer -= dt;
      if (this.phase === "lit") this.litFor += dt;
      // A press skips the wait before a stretch, once it has been seen.
      if (this.phase === "ready" && pressed && this.timer < 0.8) this.timer = 0;
      if (this.timer <= 0) this.afterWait();
    }
    return this.events;
  }

  private afterWait(): void {
    if (this.phase === "ready") {
      this.phase = "play";
      this.acc = 0;
      this.timer = 1.6;
      if (this.level.winds.length) this.events.push("wind");
    } else if (this.phase === "out") {
      if (this.run && this.run.lives > 0) return this.startStretch();
      this.phase = "over";
      this.events.push("over");
    } else if (this.run!.lamps < LAMPS) this.startStretch();
    else {
      this.phase = "won";
      this.events.push("won");
    }
  }

  private step(held: boolean, pressed: boolean): void {
    if (this.endless) {
      extendEndless(this.endless, this.hero.x + 40);
      const behind = this.hero.x - 20;
      this.level.ground = this.level.ground.filter((g) => g.x1 > behind);
    }
    const slabs = Object.keys(this.hero.cracked).length;
    const fromX = this.hero.x;
    for (const e of stepHero(
      this.level,
      this.hero,
      { held, pressed },
      tuning,
      this.run?.easy ? rules.easyWind : 1,
    )) {
      if (e === "jump") this.events.push("jump");
      if (e === "land") {
        this.events.push("land");
        this.landed = 0;
      }
    }
    if (Object.keys(this.hero.cracked).length > slabs)
      this.events.push("crack");
    this.passFlags(fromX);
    this.splash();
    this.takeOils();
    this.takeMoths();
    if (this.hero.out) this.goOut();
    else if (this.run && this.hero.x >= lampX(this.level)) this.lampReached();
  }

  /** A wind's flag stands five tiles before it. */
  private passFlags(fromX: number): void {
    for (const w of this.level.winds) {
      const x = w.x0 - 5;
      if (x > this.flagX && fromX < x && this.hero.x >= x) {
        this.flagX = x;
        this.events.push("wind");
      }
    }
  }

  /** The raft crossings are water: falling under its surface makes a splash, once. */
  private splash(): void {
    const { x, y, grounded } = this.hero;
    if (this.wet || grounded) return;
    if (!this.level.movers.some((m) => x >= m.x0 && x < m.x1 && y < m.y - 0.45))
      return;
    this.wet = true;
    this.events.push("splash");
  }

  private takeOils(): void {
    while (this.hero.got.length > this.oilSeen) {
      const id = this.hero.got[this.oilSeen++]!;
      this.events.push("oil");
      if (!this.run) this.endlessOil++;
      else if (takeOil(this.run, rules, id))
        this.gainLife("+1. The flask is full: one more life.", true);
    }
  }

  private takeMoths(): void {
    while (this.hero.moths.length > this.mothSeen) {
      const id = this.hero.moths[this.mothSeen++]!;
      this.events.push("moth");
      if (!this.run) {
        this.endlessMoths++;
        continue;
      }
      const got = takeMoth(this.run, rules, id);
      if (got.life) this.gainLife("+1. All three moths: one more life.", false);
      else if (got.caught && this.run.moths.length === 1) {
        const by = (this.part + 1) * rules.partSize;
        this.message = `A moth. Catch all three before lamp ${by} for one more life.`;
        this.timer = 3;
      }
    }
  }

  private gainLife(message: string, oil: boolean): void {
    this.events.push("life", "save");
    this.lifeChange = { delta: 1, age: 0, oil };
    this.message = message;
    this.timer = 2.5;
  }

  private goOut(): void {
    this.phase = "out";
    this.timer = 1.2;
    this.message = "";
    this.events.push("out");
    if (!this.run) return;
    // The life goes now, so the count changes while the smoke is up.
    flameOut(this.run);
    this.lifeChange = { delta: -1, age: 0, oil: false };
    const n = this.run.lives;
    this.message =
      n > 0
        ? `-1. ${n} ${n === 1 ? "life" : "lives"} left.`
        : "-1. No lives left.";
    this.timer = 2;
    this.events.push("save");
  }

  private lampReached(): void {
    const run = this.run!;
    this.phase = "lit";
    this.timer = 2.2;
    this.litFor = 0;
    this.events.push("lamp");
    const end = lightLamp(run, rules, LAMPS);
    this.message = `Lamp ${run.lamps} of ${LAMPS} is lit.`;
    if (end) {
      if (end.refilled) {
        this.message += " Lives filled up.";
        this.lifeChange = { delta: end.refilled, age: 0, oil: false };
      }
      this.message += ` Moths ${mothsInPart(run, rules, end.part)} of ${rules.partMoths}.`;
      this.timer = 3.5;
    }
    this.events.push("save");
  }

  /**
   * The box is left during a stretch. In the air that is a fall (`byChoice`: not when the night
   * or a lost host closes the box). On the ground nothing is lost, and the oil, moths and lives
   * of this try go back to what they were, as the stretch begins again.
   */
  leave(byChoice = true): void {
    const run = this.run;
    if (!run || this.phase !== "play") return;
    if (byChoice && !this.hero.grounded) return this.goOut();
    Object.assign(run, {
      lives: this.mark.lives,
      oil: this.mark.oil,
      taken: [...this.mark.taken],
      moths: [...this.mark.moths],
    });
  }

  /** Dev and playtests: on to the lamp of this stretch. */
  skipToLamp(): void {
    if (this.phase === "ready") this.phase = "play";
    if (this.phase !== "play" || !this.run) return;
    const x = lampX(this.level) - 0.05;
    const ground = this.level.ground.find((g) => x >= g.x0 && x < g.x1);
    Object.assign(this.hero, {
      x,
      y: ground?.y ?? 0,
      vy: 0,
      grounded: true,
    });
  }
}
