/**
 * Every picture of the lantern box (note 157): the shadow play on its screen, the cabinet
 * frame round it, and the names of the box's own sprites. `SPRITES` is the one place that
 * says which sheet picture each thing is (`art/lantern/`, from `art-source/lantern-box/`).
 * The play picture is drawn on a 384 by 216 canvas, as the art was made for.
 */
import type Phaser from "phaser";
import content from "../content/lamplighter.json";
import {
  PLATFORM_WIDTH,
  fallen,
  lampX,
  moverLeft,
  type Level,
} from "../core/lamplighter";
import type { LanternEvent, LanternGame } from "../core/lanterngame";
import { LAMPS } from "../core/lanternbox";
import type { MachineLoop } from "../core/machineloop";
import { FONT } from "./ui-kit";

export const PICTURE_W = 384;
export const PICTURE_H = 216;
const TILE = 14;
const HERO_SCREEN = 84;
const GROUND = 160;
const INK = "rgb(23,15,11)";
const PAPER = "#f6e3ae";
const WATER_ALPHA = 0.92;
/** The river under the strip, the water ramp's second step. */
const WATER_DEEP = "rgb(42,72,87)";
/** A drop: a cool night blue, deeper the further down, unlike the warm ground and hills. */
const DROP: readonly (readonly [number, string])[] = [
  [0, "rgba(36,54,76,0.55)"],
  [7, "rgba(36,54,76,0.8)"],
  [15, "rgb(27,44,61)"],
  [26, "rgb(16,25,41)"],
];
const LIP = "255,236,170";
/**
 * The size of the words, in picture pixels. They are not part of the picture: whoever shows it
 * draws them at the screen's own resolution on top, so they stay sharp (`Word`).
 */
export const TEXT_SIZE = 12;
export const TEXT_COLOUR = "rgb(23,15,11)";
/** The words' font at `k` screen pixels to a picture pixel. */
export const wordFont = (k: number) => `${TEXT_SIZE * k}px ${FONT}`;

/** Words over the picture, in picture pixels: `y` is the line the letters stand on. */
export interface Word {
  text: string;
  x: number;
  y: number;
  align: "left" | "center";
}
const { rules, tuning, parts, board } = content;

/** A sheet picture and its anchor, the point that sits on the game position. */
interface Sprite {
  keys: string[];
  anchor: readonly [number, number];
  /** Milliseconds a frame, for a loop. */
  ms?: number;
}

const s = (
  names: string,
  anchor: readonly [number, number],
  ms?: number,
): Sprite => ({
  keys: names.split(" ").map((n) => `lb-${n}`),
  anchor,
  ...(ms ? { ms } : {}),
});

export const SPRITES = {
  run: s(
    "hero-run-0 hero-run-1 hero-run-2 hero-run-3 hero-run-4 hero-run-5",
    [9, 24],
    80,
  ),
  rise: s("hero-rise", [9, 24]),
  fall: s("hero-fall", [9, 24]),
  land: s("hero-land", [9, 24]),
  idle: s("hero-idle-0 hero-idle-1", [9, 24], 500),
  out: s("hero-out", [9, 24]),
  unlit: s("lamp-unlit", [12, 48]),
  catch: s("lamp-catch-0 lamp-catch-1 lamp-catch-2", [12, 48], 150),
  lit: s("lamp-lit", [12, 48]),
  oil: s("oil-flask", [6, 6]),
  moth: s("moth-0 moth-1 moth-2 moth-1", [8, 7], 80),
  mothCounted: s("moth-caught", [0, 0]),
  mothEmpty: s("moth-empty", [0, 0]),
  life: s("flame-icon", [0, 0]),
  stone: s("stone-0 stone-1 stone-2", [6, 10]),
  tuft: s("tuft-0 tuft-1 tuft-2", [0, 4]),
  slab: s("crumble-0 crumble-1 crumble-2", [0, 0]),
  raft: s("board-left board-mid board-mid board-right", [0, 0]),
  water: s("water-0 water-1 water-2", [0, -6], 420),
  flagRight: s("flag-right-0 flag-right-1 flag-right-2", [3, 48], 130),
  flagLeft: s("flag-left-0 flag-left-1 flag-left-2", [17, 48], 130),
};

/** The far shapes of each part: two pictures, where they stand and their foot heights. */
const FAR: { name: string; x: number; foot: number }[][] = [
  [
    { name: "far-tree", x: 170, foot: 138 },
    { name: "far-milestone", x: 294, foot: 142 },
  ],
  [
    { name: "far-stones", x: 160, foot: 140 },
    { name: "far-arch", x: 286, foot: 144 },
  ],
  [
    { name: "far-pine", x: 180, foot: 142 },
    { name: "far-cairn", x: 310, foot: 142 },
  ],
  [
    { name: "far-tower", x: 142, foot: 134 },
    { name: "far-bridge", x: 294, foot: 138 },
  ],
];
/** The far shapes come round again after this many pixels. */
const FAR_PERIOD = 520;

/** The cabinet in the world: its frames are the furniture piece's own (`lantern-box-0` first). */
export const CABINET_LOOP: MachineLoop = {
  order: [0, 1, 2, 3, 4, 5],
  durs: [180, 180, 180, 180, 180, 180],
  frames: 6,
  cellWidth: 32,
  particles: null,
};
export const cabinetKey = (frame: number) => `lantern-box-${frame}`;

type Rgb = [number, number, number];
interface Look {
  sky: Rgb[]; // dim and warm: edge, glow
  hills: Rgb[];
  shape: (x: number, layer: number) => number;
}
const hex = (s: string): Rgb => [
  parseInt(s.slice(0, 2), 16),
  parseInt(s.slice(2, 4), 16),
  parseInt(s.slice(4, 6), 16),
];
const tri = (x: number) => Math.abs((((x % 2) + 2) % 2) - 1);
const LOOKS: Record<string, Look> = {
  rolling: {
    sky: [hex("a97a4c"), hex("c99a62"), hex("f7bd5c"), hex("ffe3a0")],
    hills: [hex("e59d48"), hex("b86e34")],
    shape: (x, l) =>
      Math.sin(x / (47 - l * 9)) * 13 + Math.sin(x / 19 + l * 2) * 6,
  },
  crags: {
    sky: [hex("96685a"), hex("bd8b70"), hex("ee9f62"), hex("ffd2a0")],
    hills: [hex("d98a58"), hex("b0653f")],
    shape: (x, l) =>
      Math.round((Math.sin(x / (37 + l * 5)) + Math.sin(x / 13 + l)) * 2.2) * 8,
  },
  peaks: {
    sky: [hex("7d6668"), hex("a88780"), hex("dc9a6e"), hex("f8d4a4")],
    hills: [hex("c4877a"), hex("9c6258")],
    shape: (x, l) => tri(x / (58 - l * 8) + l) * 42 - 20 + tri(x / 21) * 8,
  },
  woods: {
    sky: [hex("a07238"), hex("c79246"), hex("fbb43c"), hex("fff0b4")],
    hills: [hex("d98e2c"), hex("9c5a22")],
    shape: (x, l) =>
      Math.sin(x / (61 - l * 7)) * 9 +
      Math.abs(Math.sin(x / (7 - l) + l)) * (6 + l * 4),
  },
};

const css = (c: Rgb) => `rgb(${c[0]},${c[1]},${c[2]})`;
const mix = (a: Rgb, b: Rgb, t: number): Rgb => [
  Math.round(a[0] + (b[0] - a[0]) * t),
  Math.round(a[1] + (b[1] - a[1]) * t),
  Math.round(a[2] + (b[2] - a[2]) * t),
];

const SCREEN_KEY = "lantern-screen";

export class LanternArt {
  readonly key = SCREEN_KEY;
  private readonly tex: Phaser.Textures.CanvasTexture;
  private readonly ctx: CanvasRenderingContext2D;
  private clock = 0;
  private puffs: {
    x: number;
    y: number;
    vx: number;
    vy: number;
    age: number;
    water: boolean;
  }[] = [];
  private floats: { x: number; y: number; text: string; age: number }[] = [];
  private game: LanternGame | null = null;
  private words: Word[] = [];
  private pending: { x: number; top: number }[] = [];
  /** What this device calls the jump: "Tap" on touch. */
  press = "Press";

  constructor(private readonly scene: Phaser.Scene) {
    if (scene.textures.exists(SCREEN_KEY)) scene.textures.remove(SCREEN_KEY);
    this.tex = scene.textures.createCanvas(SCREEN_KEY, PICTURE_W, PICTURE_H)!;
    this.ctx = this.tex.getContext();
    this.ctx.imageSmoothingEnabled = false;
  }

  /** The smoke, the splash and the points that go with what happened. */
  happened(e: LanternEvent, game: LanternGame): void {
    const { hero } = game;
    if (e === "moth" && game.isEndless)
      this.floats.push({
        x: hero.x,
        y: hero.y + 2.4,
        text: `+${rules.mothPoints}`,
        age: 0,
      });
    if (e !== "out" && e !== "splash") return;
    const water = e === "splash";
    for (let i = 0; i < (water ? 10 : 14); i++)
      this.puffs.push({
        x: hero.x + 0.3,
        y: water ? hero.y + 0.2 : Math.max(hero.y, -1) + 1,
        vx: (Math.random() - 0.5) * (water ? 3 : 1.5),
        vy: (water ? 2.5 : 0.6) + Math.random() * 1.8,
        age: water ? 0 : -Math.random() * 0.25,
        water,
      });
  }

  /**
   * Draws the picture and says what words go on it. `dt` is 0 while the game is paused, and
   * `quiet` leaves the banner off, so it does not stick out round a card.
   */
  draw(game: LanternGame | null, dt: number, quiet = false): Word[] {
    this.words = [];
    if (game !== this.game) {
      this.game = game;
      this.puffs = [];
      this.floats = [];
    }
    this.clock += dt;
    for (const f of this.floats) f.age += dt;
    this.floats = this.floats.filter((f) => f.age < 1.2);
    for (const p of this.puffs) {
      p.age += dt;
      if (p.age <= 0) continue;
      p.x += p.vx * dt;
      p.y += p.vy * dt;
      p.vx *= 0.97;
      if (p.water) p.vy -= 9 * dt;
    }
    this.puffs = this.puffs.filter((p) => p.age < (p.water ? 0.6 : 1.1));

    if (!game) {
      this.background(0, 0.7, this.clock * 30);
      this.put(SPRITES.lit, 60, GROUND);
      this.rect(0, GROUND, PICTURE_W, PICTURE_H - GROUND);
      this.tufts(0, PICTURE_W, GROUND, 0);
    } else this.play(game, quiet);
    this.tex.refresh();
    return this.words;
  }

  private play(game: LanternGame, quiet: boolean): void {
    const { level, hero } = game;
    const warmth = game.isEndless
      ? Math.min(1, 0.3 + game.distance / 700)
      : game.run!.lamps / LAMPS;
    this.background(game.part, warmth, hero.x * TILE);
    const sx = (x: number) => HERO_SCREEN + (x - hero.x) * TILE;
    const sy = (y: number) => GROUND - y * TILE;
    this.world(game, level, sx, sy);
    if (!game.isEndless) {
      this.lamp(sx(0.6), sy(0), true, 9);
      const at = lampX(level) + 1;
      const lit = game.phase === "lit" || game.phase === "won";
      this.lamp(sx(at), sy(this.groundAt(level, at)), lit, game.litFor);
    }
    this.hero(game, sx(hero.x), sy(hero.y));
    for (const f of this.floats)
      this.text(f.text, sx(f.x), sy(f.y) - f.age * 18 + 7, "center");
    for (const p of this.puffs) {
      if (p.age < 0) continue;
      const fade = 1 - p.age / (p.water ? 0.6 : 1.1);
      this.disc(
        sx(p.x),
        sy(p.y),
        p.water ? 2 : 2 + Math.floor(p.age * 4),
        p.water
          ? `rgba(255,240,200,${0.8 * fade})`
          : `rgba(70,45,38,${0.6 * fade})`,
      );
    }
    if (game.isEndless) this.scoreLine(game);
    else this.hud(game);
    const show =
      game.phase === "ready" ||
      game.phase === "lit" ||
      game.phase === "out" ||
      (game.phase === "play" && game.timer > 0);
    if (show && !quiet)
      this.banner(game.message.replace("{press}", this.press), 60);
  }

  private world(
    game: LanternGame,
    level: Level,
    sx: (x: number) => number,
    sy: (y: number) => number,
  ): void {
    const { hero } = game;
    const c = this.clock;
    for (const w of level.winds) {
      const x = w.x0 - 5;
      this.put(
        w.dir > 0 ? SPRITES.flagRight : SPRITES.flagLeft,
        sx(x),
        sy(this.groundAt(level, x)),
        this.frame(SPRITES.flagRight),
      );
      // While it blows on the lamplighter, it blows over the whole picture.
      const here = hero.x >= w.x0 && hero.x < w.x1;
      const from = here ? 0 : Math.max(0, sx(w.x0));
      const to = here ? PICTURE_W : Math.min(PICTURE_W, sx(w.x1));
      for (let i = 0; i < 26; i++) {
        const drift = i * 83 + c * (110 + (i % 3) * 30) * w.dir;
        const lx = Math.round(((drift % PICTURE_W) + PICTURE_W) % PICTURE_W);
        const ly = 42 + ((i * 47) % 108);
        const len = 10 + (i % 3) * 6;
        if (lx <= from || lx >= to - len) continue;
        // A thin tail behind a brighter, thicker head.
        this.rect(lx, ly, len, 1, "rgba(255,250,225,0.6)");
        const head = w.dir > 0 ? lx + len - 5 : lx;
        this.rect(head, ly - 1, 5, 2, "rgba(255,252,236,0.95)");
      }
    }
    this.drops(level, sx, sy);
    for (const g of level.ground) {
      const x0 = sx(g.x0);
      const x1 = sx(g.x1);
      if (x1 < 0 || x0 > PICTURE_W) continue;
      const top = sy(g.y);
      if (g.crumble === undefined) {
        this.rect(x0, top, x1 - x0, PICTURE_H - top);
        this.tufts(x0, x1, top, Math.round(g.x0));
        continue;
      }
      const from = hero.cracked[g.crumble];
      let drop = 0;
      let frame = from === undefined ? 0 : 1;
      if (fallen(hero, g, tuning)) {
        frame = 2;
        drop = Math.min(
          PICTURE_H,
          (hero.x - from! - tuning.crumbleTiles) ** 2 * 14,
        );
      }
      this.clip(x0, 0, x1 - x0, PICTURE_H, () => {
        for (let x = x0; x < x1 - 1; x += TILE)
          this.put(SPRITES.slab, x, top + drop, frame);
      });
    }
    for (const { x, top } of this.pending) {
      this.rect(x, top, 2, 9, `rgba(${LIP},0.95)`);
      this.rect(x, top + 9, 2, 8, `rgba(${LIP},0.5)`);
      this.rect(x, top + 17, 2, 8, `rgba(${LIP},0.2)`);
    }
    this.pending = [];
    for (const m of level.movers) {
      const x0 = sx(m.x0);
      const w = (m.x1 - m.x0) * TILE;
      if (x0 + w < 0 || x0 > PICTURE_W) continue;
      const y = sy(m.y);
      // The river, under the raft.
      this.clip(x0, 0, w, PICTURE_H, () => {
        this.ctx.globalAlpha = WATER_ALPHA;
        const wave = this.frame(SPRITES.water);
        for (let x = x0; x < x0 + w; x += TILE)
          this.put(SPRITES.water, x, y, wave);
        this.rect(x0, y + 14, w, PICTURE_H, WATER_DEEP);
        this.ctx.globalAlpha = 1;
      });
      const left = sx(moverLeft(m, hero.x));
      for (let i = 0; i < PLATFORM_WIDTH; i++)
        this.put(SPRITES.raft, left + i * TILE, y, i);
    }
    for (const stone of level.stones)
      this.put(
        SPRITES.stone,
        sx(stone.x),
        sy(stone.y),
        Math.abs(Math.floor(stone.x)) % 3,
      );
    for (const o of level.oils) {
      if (hero.got.includes(o.id)) continue;
      this.put(
        SPRITES.oil,
        sx(o.x),
        sy(o.y) + Math.round(Math.sin(c * 4 + o.id) * 1.5),
      );
    }
    for (const m of level.moths) {
      if (hero.moths.includes(m.id)) continue;
      const x = sx(m.x) + Math.round(Math.sin(c * 3 + m.id) * 2);
      const y = sy(m.y) + Math.round(Math.cos(c * 5) * 2);
      this.disc(x, y, 9, "rgba(255,255,225,0.43)");
      this.put(SPRITES.moth, x, y, this.frame(SPRITES.moth));
    }
  }

  /**
   * Every gap in the road as a drop: dark towards the bottom, with a lit edge at each lip.
   * Cracked ground has a drop under it too; a river has its water instead.
   */
  private drops(
    level: Level,
    sx: (x: number) => number,
    sy: (y: number) => number,
  ): void {
    const solid = level.ground
      .filter((g) => g.crumble === undefined)
      .sort((a, b) => a.x0 - b.x0);
    let last: { x1: number; y: number } | undefined;
    for (const g of solid) {
      if (!last || g.x0 > last.x1 + 0.01) {
        const left = last ? sx(last.x1) : 0;
        const right = sx(g.x0);
        const top = sy(Math.min(g.y, last?.y ?? g.y));
        const river = level.movers.some(
          (m) => m.x0 < g.x0 && m.x1 > (last?.x1 ?? -Infinity),
        );
        if (right > 0 && left < PICTURE_W && !river) {
          for (const [down, colour] of DROP) {
            const next = DROP.find(([d]) => d > down)?.[0] ?? PICTURE_H;
            this.rect(left, top + down, right - left, next - down, colour);
          }
          if (last) this.lip(left - 2, sy(last.y));
          this.lip(right, sy(g.y));
        }
      }
      if (!last || g.x1 >= last.x1) last = g;
    }
  }

  private lip(x: number, top: number): void {
    this.pending.push({ x, top });
  }

  private lamp(x: number, foot: number, lit: boolean, since: number): void {
    const catching = lit && since < 0.45;
    if (lit && !catching) {
      this.disc(x, foot - 34, 17, "rgba(255,240,180,0.35)");
      this.disc(x, foot - 34, 11, "rgba(255,246,205,0.55)");
    }
    if (catching)
      this.put(SPRITES.catch, x, foot, Math.min(2, Math.floor(since / 0.15)));
    else this.put(lit ? SPRITES.lit : SPRITES.unlit, x, foot);
  }

  private hero(game: LanternGame, x: number, y: number): void {
    const { hero, level, phase } = game;
    if (phase === "over") return;
    // Under the river there is only the splash.
    if (
      level.movers.some(
        (m) => hero.x >= m.x0 && hero.x < m.x1 && hero.y < m.y - 0.45,
      )
    )
      return;
    let pose: Sprite = SPRITES.run;
    if (phase === "out") pose = SPRITES.out;
    else if (!hero.grounded) pose = hero.vy > 0 ? SPRITES.rise : SPRITES.fall;
    else if (phase !== "play") pose = SPRITES.idle;
    else if (game.landed < 0.1) pose = SPRITES.land;
    if (pose !== SPRITES.out)
      this.disc(x + 12, y - 15, 9, "rgba(255,236,150,0.47)");
    this.put(pose, x, y, this.frame(pose));
  }

  private background(part: number, warmth: number, scrolled: number): void {
    const look = LOOKS[parts[part]!.look]!;
    const [edge, glow] = [0, 1].map((i) =>
      mix(look.sky[i]!, look.sky[i + 2]!, warmth),
    );
    this.rect(0, 0, PICTURE_W, PICTURE_H, css(edge!));
    const radii = [230, 180, 130, 84];
    radii.forEach((r, i) =>
      this.disc(
        PICTURE_W * 0.6,
        112,
        r,
        css(mix(edge!, glow!, (i + 1) / radii.length)),
      ),
    );
    look.hills.forEach((colour, l) => {
      const scroll = scrolled * (0.18 + l * 0.22);
      this.ctx.fillStyle = css(
        mix(mix(colour, look.sky[0]!, 0.35), colour, warmth),
      );
      for (let x = 0; x < PICTURE_W; x += 2) {
        const top =
          Math.round((118 + l * 26 - look.shape(x + scroll, l)) / 2) * 2;
        this.ctx.fillRect(x, top, 2, PICTURE_H - top);
      }
      if (l > 0) return;
      this.ctx.globalAlpha = 0.35;
      for (const far of FAR[part]!) {
        const x =
          ((((far.x - scroll + 80) % FAR_PERIOD) + FAR_PERIOD) % FAR_PERIOD) -
          80;
        const img = this.image(`lb-${far.name}`);
        if (img)
          this.ctx.drawImage(
            img,
            Math.round(x - img.width / 2),
            far.foot - img.height,
          );
      }
      this.ctx.globalAlpha = 1;
    });
  }

  private hud(game: LanternGame): void {
    const run = game.run!;
    this.rect(3, 3, 124, 15, PAPER);
    for (let i = 0; i < LAMPS; i++)
      this.lampMark(
        6 + i * 9 + Math.floor(i / rules.partSize) * 4,
        5,
        i < run.lamps,
      );
    const fx = game.lifeChange;
    // A flame and the number of lives, always in the same place.
    this.rect(5, 19, 35, 16, PAPER);
    this.put(SPRITES.life, 8, 21);
    this.text(`x${run.lives}`, 20, 30);
    if (fx.age < 1.8 && fx.delta) {
      this.rect(9, 37, 24, 14, PAPER);
      this.text(`${fx.delta > 0 ? "+" : ""}${fx.delta}`, 21, 47, "center");
    }
    // The flask fills with oil, and pours into the flame when it is full.
    const pour = fx.oil && fx.age < 1.2;
    this.rect(43, 19, 48, 16, PAPER);
    this.put(SPRITES.oil, 52, 27);
    this.text(`${run.oil}/${rules.oilForLife}`, 61, 30);
    if (pour)
      for (let i = 0; i < 6; i++) {
        const t = (fx.age * 1.8 + i / 6) % 1;
        this.disc(52 - t * 40, 26 - Math.sin(t * Math.PI) * 10, 2, "#c9781f");
      }
    this.rect(94, 19, 55, 16, PAPER);
    for (let i = 0; i < rules.partMoths; i++)
      this.put(
        i < game.partMoths ? SPRITES.mothCounted : SPRITES.mothEmpty,
        96 + i * 17,
        19,
      );
  }

  /** A small street lamp, 7 by 11: its glass dark, or bright with a glow round it. */
  private lampMark(x: number, y: number, lit: boolean): void {
    if (lit) this.disc(x + 3, y + 4, 5, "rgba(255,150,20,0.6)");
    this.rect(x + 3, y, 1, 1);
    this.rect(x + 2, y + 1, 3, 1);
    this.rect(x + 1, y + 2, 5, 5);
    this.rect(x + 3, y + 7, 1, 3);
    this.rect(x + 2, y + 10, 3, 1);
    this.rect(x + 2, y + 3, 3, 3, lit ? "#ffd23c" : "#5a3a30");
    if (lit) this.rect(x + 3, y + 4, 1, 2, "#fffbe0");
  }

  private scoreLine(game: LanternGame): void {
    const next = [...board]
      .sort((a, b) => a.score - b.score)
      .find((b) => b.score > game.score);
    const lines = [`Score ${game.score}`];
    if (next) lines.push(`Next: ${next.name} ${next.score}`);
    lines.forEach((line, i) => {
      this.rect(5, 5 + i * 15, this.widthOf(line) + 8, 13, PAPER);
      this.text(line, 9, 15 + i * 15);
    });
  }

  private banner(message: string, y: number): void {
    if (!message) return;
    const lines = [""];
    for (const word of message.split(" ")) {
      const last = lines.length - 1;
      const next = lines[last] ? `${lines[last]} ${word}` : word;
      if (this.widthOf(next) > 260 && lines[last]) lines.push(word);
      else lines[last] = next;
    }
    const w = Math.max(...lines.map((l) => this.widthOf(l))) + 16;
    const x = Math.round((PICTURE_W - w) / 2);
    this.rect(x, y, w, lines.length * 11 + 8);
    this.rect(x + 1, y + 1, w - 2, lines.length * 11 + 6, PAPER);
    lines.forEach((l, i) =>
      this.text(l, PICTURE_W / 2, y + 13 + i * 11, "center"),
    );
  }

  // ---- small drawing

  private frame(sprite: Sprite): number {
    return sprite.ms
      ? Math.floor((this.clock * 1000) / sprite.ms) % sprite.keys.length
      : 0;
  }

  private image(
    key: string,
  ): (CanvasImageSource & { width: number; height: number }) | undefined {
    if (!this.scene.textures.exists(key)) return undefined;
    return this.scene.textures.get(key).getSourceImage() as HTMLCanvasElement;
  }

  private put(sprite: Sprite, x: number, y: number, frame = 0): void {
    const img = this.image(sprite.keys[frame % sprite.keys.length]!);
    if (img)
      this.ctx.drawImage(
        img,
        Math.round(x) - sprite.anchor[0],
        Math.round(y) - sprite.anchor[1],
      );
  }

  private tufts(x0: number, x1: number, top: number, start: number): void {
    // Only whole tufts, and only those on the screen.
    const first = Math.max(0, Math.floor(-x0 / TILE));
    for (let i = first; ; i++) {
      const x = x0 + i * TILE;
      if (x + TILE > x1 || x > PICTURE_W) return;
      this.put(SPRITES.tuft, x, top, Math.abs(start + i) * 2);
    }
  }

  private groundAt(level: Level, x: number): number {
    return level.ground.find((g) => x >= g.x0 && x < g.x1)?.y ?? 0;
  }

  private clip(
    x: number,
    y: number,
    w: number,
    h: number,
    draw: () => void,
  ): void {
    this.ctx.save();
    this.ctx.beginPath();
    this.ctx.rect(Math.round(x), y, Math.round(w), h);
    this.ctx.clip();
    draw();
    this.ctx.restore();
  }

  private rect(x: number, y: number, w: number, h: number, colour = INK): void {
    this.ctx.fillStyle = colour;
    this.ctx.fillRect(
      Math.round(x),
      Math.round(y),
      Math.round(w),
      Math.round(h),
    );
  }

  private disc(x: number, y: number, r: number, colour: string): void {
    this.ctx.fillStyle = colour;
    for (let dy = -r; dy <= r; dy++) {
      const w = Math.round(Math.sqrt(r * r - dy * dy));
      this.ctx.fillRect(Math.round(x) - w, Math.round(y) + dy, w * 2, 1);
    }
  }

  private text(
    text: string,
    x: number,
    y: number,
    align: Word["align"] = "left",
  ): void {
    this.words.push({ text, x, y, align });
  }

  /** How wide words will be on the picture, for the card behind them. */
  private widthOf(text: string): number {
    this.ctx.font = wordFont(1);
    return Math.ceil(this.ctx.measureText(text).width);
  }
}

/**
 * The cabinet round the picture: dark wood, a lighter bevel and brass corner studs.
 * `x`, `y`, `w`, `h` is the picture; `edge` the frame's thickness, in the same units.
 */
export function drawCabinetFrame(
  g: Phaser.GameObjects.Graphics,
  x: number,
  y: number,
  w: number,
  h: number,
  edge: number,
): void {
  const band = (out: number, colour: number) =>
    g.fillStyle(colour).fillRect(x - out, y - out, w + out * 2, h + out * 2);
  g.clear();
  band(edge, 0x170f0b);
  band(edge * 0.84, 0x5a3522);
  band(edge * 0.55, 0x3d211f);
  band(edge * 0.25, 0x946221);
  band(edge * 0.12, 0x170f0b);
  for (const cx of [x - edge * 0.55, x + w + edge * 0.55])
    for (const cy of [y - edge * 0.55, y + h + edge * 0.55]) {
      g.fillStyle(0x946221).fillRect(
        cx - edge * 0.2,
        cy - edge * 0.2,
        edge * 0.4,
        edge * 0.4,
      );
      g.fillStyle(0xf0d040).fillRect(
        cx - edge * 0.1,
        cy - edge * 0.1,
        edge * 0.15,
        edge * 0.15,
      );
    }
}
