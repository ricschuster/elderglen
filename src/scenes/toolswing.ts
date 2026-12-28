/**
 * Draws the farmer's tool use (note 146 G2): the body cell with one arm moved to the pose's hand
 * spot, and the tool's own icon turned round that hand. Both are baked at one game pixel on first
 * use, from the approved idle cell and the icon, so every body, look and tool tier works without
 * drawn sheets. The poses and times are in `src/core/swingpose.ts`.
 */
import type Phaser from "phaser";
import { type BodyDir, lookTones, sheetCell } from "../core/body";
import {
  pourDrops,
  rodPose,
  type SwingKind,
  type SwingPose,
  swingPose,
} from "../core/swingpose";
import {
  BODY_H,
  BODY_W,
  PLAYER_BODY_KEY,
  PLAYER_ORIGIN_Y,
  playerBody,
  playerHair,
  playerLook,
} from "./art-body";
import { liftFigure } from "./depth";

/** The baked cells are wider than the body cell, so an arm can reach out. */
const PAD = 8;
const CELL_W = BODY_W + PAD * 2;
/** Baked tool pictures are square with the grip in the middle. */
const TOOL_R = 22;

/** Where the hand holds each icon (in its 16 by 16 cell) and which way the icon points. */
const GRIP: Record<SwingKind, { x: number; y: number; points: number }> = {
  chop: { x: 3, y: 12, points: -45 },
  sweep: { x: 3, y: 12, points: -45 },
  club: { x: 3, y: 12, points: -45 },
  rod: { x: 3, y: 12, points: -45 },
  pour: { x: 2, y: 7, points: 0 },
  sling: { x: 8, y: 13, points: 0 },
};
/** The can's spout from its grip, before the tilt. */
const SPOUT = { x: 12, y: -5 };
const DROP = 0x8fd0f0;

const hexRgb = (h: string): [number, number, number] => {
  const n = parseInt(h.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
};

type Ctx = CanvasRenderingContext2D;

function canvas(w: number, h: number): Ctx {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  return c.getContext("2d", { willReadFrequently: true })!;
}

export class ToolSwing {
  private readonly tool: Phaser.GameObjects.Image;
  private readonly drops: Phaser.GameObjects.Graphics;
  private now?: {
    kind: SwingKind;
    icon: string;
    facing: BodyDir;
    ms: number;
    held?: "back" | "out";
  };

  constructor(
    private readonly scene: Phaser.Scene,
    private readonly player: Phaser.GameObjects.Image,
    private readonly hat: Phaser.GameObjects.Image,
  ) {
    this.tool = scene.add.image(0, 0, "__DEFAULT").setVisible(false);
    this.drops = scene.add.graphics();
  }

  /** True during a swing; the rod held under the fishing screen does not count. */
  get swinging(): boolean {
    return !!this.now && !this.now.held;
  }

  /** The world objects, for the interface camera to skip. */
  objects(): Phaser.GameObjects.GameObject[] {
    return [this.tool, this.drops];
  }

  /** The hit happens now: show it from its strike pose. */
  start(kind: SwingKind, icon: string | undefined, facing: BodyDir): void {
    if (icon && this.scene.textures.exists(icon))
      this.now = { kind, icon, facing, ms: 0 };
  }

  /** The rod held back or out until `end`: the farm stands still under the fishing screen. */
  rod(icon: string | undefined, facing: BodyDir, held: "back" | "out"): void {
    if (icon && this.scene.textures.exists(icon))
      this.now = { kind: "rod", icon, facing, ms: 0, held };
  }

  end(): void {
    this.now = undefined;
    this.tool.setVisible(false);
    this.drops.clear();
  }

  /**
   * After the walk frame and the hat are set: put the swing over them. `dtMs` is the time since the
   * last frame.
   */
  update(dtMs: number, again: boolean, moving: boolean, lift: number): void {
    const s = this.now;
    if (!s) return;
    const p = s.held
      ? rodPose(s.facing, s.held === "out")
      : swingPose(s.kind, s.facing, s.ms, again, moving);
    if (!p || !this.player.visible) return this.end();
    this.draw(p, lift);
    s.ms += dtMs;
  }

  private draw(p: SwingPose, lift: number): void {
    const s = this.now!;
    const look = playerLook();
    const who = [playerBody(), look.skin, look.shirt, look.hair, look.pants];
    who.push(look.boots, look.eyes ?? "", playerHair());
    const top = this.shoulderRow(s.facing);
    const hx = p.hand[0];
    const hy = top + p.hand[1] + (p.dip ? 1 : 0);
    const body = `swing:${who.join()}:${s.facing}:${hx},${hy},${p.dip}`;
    if (!this.scene.textures.exists(body))
      this.bakeBody(body, s.facing, hx, hy, top, p.dip);
    this.player.setTexture(body);
    this.player.setOrigin(0.5, PLAYER_ORIGIN_Y);
    liftFigure(this.player, PLAYER_ORIGIN_Y, lift);
    if (p.dip) this.hat.y += 1;

    const tool = `swing-tool:${s.icon}:${p.angle}:${look.skin}:${look.shirt}:${p.behind}`;
    if (!this.scene.textures.exists(tool))
      this.bakeTool(tool, s.kind, s.icon, p.angle, p.behind);
    const side = p.flip ? -1 : 1;
    // The body cell's left and top edges on the ground, then the hand in it.
    const x = this.player.x + side * (hx + 1 - BODY_W / 2);
    const y = this.player.y - PLAYER_ORIGIN_Y * BODY_H - lift + hy + 1;
    const depth = this.player.depth + (p.behind ? -0.001 : 0.001);
    this.tool
      .setTexture(tool)
      .setFlipX(p.flip)
      .setPosition(x, y)
      .setDepth(depth)
      .setVisible(true);
    this.drops.clear();
    if (s.kind !== "pour" || !this.pouring) return;
    const a = (p.angle * Math.PI) / 180;
    const sx = SPOUT.x * Math.cos(a) - SPOUT.y * Math.sin(a);
    const sy = SPOUT.x * Math.sin(a) + SPOUT.y * Math.cos(a);
    this.drops.setDepth(depth).fillStyle(DROP);
    for (const d of pourDrops(s.ms))
      this.drops.fillRect(
        x + side * Math.round(sx + d.x),
        y + Math.round(sy + d.y),
        1,
        2,
      );
  }

  /** False for an empty can: it tilts and nothing falls. */
  pouring = true;

  /** The shirt's top row in the idle cell: where the arms hang from on this body. */
  private shoulderRow(facing: BodyDir): number {
    const f = { dir: facing, frame: 0, name: "" };
    const key = sheetCell(f, "shirt", playerBody()).key;
    const known = this.rows.get(key);
    if (known !== undefined) return known;
    const c = canvas(BODY_W, BODY_H);
    if (this.scene.textures.exists(key))
      c.drawImage(
        this.scene.textures.get(key).getSourceImage() as CanvasImageSource,
        0,
        0,
      );
    const d = c.getImageData(0, 0, BODY_W, BODY_H).data;
    let i = 3;
    while (i < d.length && d[i] === 0) i += 4;
    const row = i < d.length ? Math.floor(i / 4 / BODY_W) : 19;
    this.rows.set(key, row);
    return row;
  }
  private readonly rows = new Map<string, number>();

  /** The idle cell with its near arm taken off, dipped when asked, and the arm drawn to the hand. */
  private bakeBody(
    key: string,
    facing: BodyDir,
    hx: number,
    hy: number,
    top: number,
    dip: boolean,
  ): void {
    const tex = this.scene.textures.createCanvas(key, CELL_W, BODY_H);
    if (!tex) return;
    const look = playerLook();
    const skin = lookTones(look.skin, "s");
    const shirt = lookTones(look.shirt, undefined);
    const dir = facing === "left" ? "right" : facing;
    const c = canvas(BODY_W, BODY_H);
    const from = this.scene.textures.getFrame(PLAYER_BODY_KEY, `${dir}-0`);
    c.drawImage(
      from.source.image as CanvasImageSource,
      from.cutX,
      from.cutY,
      BODY_W,
      BODY_H,
      0,
      0,
      BODY_W,
      BODY_H,
    );
    if (dir === "right") {
      // The near hand lies on the shirt: paint cloth over it.
      const img = c.getImageData(0, top + 1, BODY_W, 8);
      const tones = skin.map((h) => hexRgb(h).join());
      const cloth = hexRgb(shirt[3]!);
      for (let i = 0; i < img.data.length; i += 4)
        if (tones.includes([...img.data.slice(i, i + 3)].join()))
          img.data.set(cloth, i);
      c.putImageData(img, 0, top + 1);
    } else c.clearRect(dir === "down" ? 0 : BODY_W - 3, top, 3, 11);

    const out = tex.getContext();
    if (facing === "left") {
      out.translate(CELL_W, 0);
      out.scale(-1, 1);
    }
    out.drawImage(c.canvas, PAD, 0);
    if (dip) {
      // Everything over the shins sinks a row; the feet stay.
      const h = BODY_H - 7;
      out.clearRect(PAD, 0, BODY_W, h + 1);
      out.drawImage(c.canvas, 0, 0, BODY_W, h, PAD, 1, BODY_W, h);
    }
    const sx = dir === "down" ? 2 : dir === "up" ? 12 : 6;
    const sy = top + 1 + (dip ? 1 : 0);
    const n = Math.max(Math.abs(hx - sx), Math.abs(hy - sy), 1);
    const at = (i: number): [number, number] => [
      PAD + Math.round(sx + ((hx - sx) * i) / n),
      Math.round(sy + ((hy - sy) * i) / n),
    ];
    const dab = (i: number, colour: string, grow: number) => {
      const [x, y] = at(i);
      out.fillStyle = colour;
      out.fillRect(x - grow, y, 2 + grow * 2, 2);
      out.fillRect(x, y - grow, 2, 2 + grow * 2);
    };
    for (let i = 0; i <= n; i++) dab(i, i > n - 2 ? skin[0]! : shirt[0]!, 1);
    for (let i = 0; i <= n - 2; i++) dab(i, shirt[3]!, 0);
    for (let i = 0; i <= n - 2; i++) {
      const [x, y] = at(i);
      out.fillStyle = shirt[4]!;
      out.fillRect(x, y, 1, 1);
    }
    dab(n, skin[4]!, 0);
    tex.refresh();
  }

  /** The icon turned to `angle` round its grip, on whole pixels, the fingers over the handle. */
  private bakeTool(
    key: string,
    kind: SwingKind,
    icon: string,
    angle: number,
    behind: boolean,
  ): void {
    const size = TOOL_R * 2;
    const tex = this.scene.textures.createCanvas(key, size, size);
    if (!tex) return;
    const f = this.scene.textures.getFrame(icon);
    const c = canvas(16, 16);
    c.imageSmoothingEnabled = false;
    c.drawImage(
      f.source.image as CanvasImageSource,
      f.cutX,
      f.cutY,
      f.cutWidth,
      f.cutHeight,
      0,
      0,
      16,
      16,
    );
    const src = c.getImageData(0, 0, 16, 16).data;
    const out = tex.getContext();
    const img = out.createImageData(size, size);
    const g = GRIP[kind];
    const a = ((angle - g.points) * Math.PI) / 180;
    const cos = Math.cos(a);
    const sin = Math.sin(a);
    for (let y = 0; y < size; y++)
      for (let x = 0; x < size; x++) {
        const dx = x + 0.5 - TOOL_R;
        const dy = y + 0.5 - TOOL_R;
        const u = Math.floor(g.x + 0.5 + dx * cos + dy * sin);
        const v = Math.floor(g.y + 0.5 - dx * sin + dy * cos);
        if (u < 0 || v < 0 || u > 15 || v > 15) continue;
        const i = (v * 16 + u) * 4;
        img.data.set(src.subarray(i, i + 4), (y * size + x) * 4);
      }
    out.putImageData(img, 0, 0);
    if (!behind) {
      const skin = lookTones(playerLook().skin, "s");
      out.fillStyle = skin[4]!;
      out.fillRect(TOOL_R - 1, TOOL_R - 1, 2, 2);
      out.fillStyle = skin[2]!;
      out.fillRect(TOOL_R, TOOL_R, 1, 1);
    }
    tex.refresh();
  }
}
