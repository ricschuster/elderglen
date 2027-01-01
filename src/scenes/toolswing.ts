/**
 * Draws the farmer's tool use (note 146 G2): the body cell with one arm moved to the pose's hand
 * spot, and the tool's own icon turned round that hand. Both are baked at one game pixel on first
 * use, from the approved idle cell and the icon, so every body, look and tool tier works without
 * drawn sheets. Facing down or up, the hoe, axe and pickaxe are seen along the swing instead, from
 * the hand placed heads in `src/core/swingart.ts` and the icon's metal tones, and the watering can has
 * its front and back views there. The poses and times are in `src/core/swingpose.ts`.
 */
import type Phaser from "phaser";
import { type BodyDir, lookTones, sheetCell } from "../core/body";
import {
  CANS,
  canView,
  type ChopTool,
  metalRamp,
  toolView,
} from "../core/swingart";
import {
  CHOP_MS,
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
  playerShirtLayer,
  playerSkirtLayer,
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
/** The chop tools' handle is drawn this much longer than on the icon, so two hands fit on it. */
const HANDLE: Record<string, number> = { hoe: 4, axe: 2 };
/** The upper hand's place on the handle, from the lower one, in pixels. */
const HAND_GAP = 4;
/** The shirt's top row on a grown human: planted poses count from it. */
const GROUND_TOP = 19;
/** The can's spout from its grip, before the tilt. */
const SPOUT = { x: 12, y: -5 };
const DROP = 0x8fd0f0;

const hexRgb = (h: string): [number, number, number] => {
  const n = parseInt(h.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
};

/** The upper hand from the lower one, for a tool pointing to `angle`. */
const upperHand = (p: SwingPose): [number, number] => {
  const a = (p.angle * Math.PI) / 180;
  const gap = HAND_GAP * p.length;
  return [Math.round(Math.cos(a) * gap), Math.round(Math.sin(a) * gap)];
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

  /** True during a swing; a rod held still while fishing does not count. */
  get swinging(): boolean {
    return !!this.now && !this.now.held;
  }

  /** False while a hoe, axe or pickaxe is still on its way down. */
  get landed(): boolean {
    return this.now?.kind !== "chop" || this.now.ms >= CHOP_MS.over;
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

  /** The rod held back or out until `end`: the farm stands still while the player fishes. */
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
    const hy = p.planted ? GROUND_TOP + p.hand[1] : top + p.hand[1] + p.dip;
    const pose = `${hx},${hy},${p.angle},${p.dip},${p.lean},${p.nod},${p.two},${p.behind},${p.grip}`;
    const body = `swing:${who.join()}:${s.facing}:${pose}`;
    if (!this.scene.textures.exists(body))
      this.bakeBody(body, s.facing, p, hx, hy, top);
    this.player.setTexture(body);
    this.player.setOrigin(0.5, PLAYER_ORIGIN_Y);
    liftFigure(this.player, PLAYER_ORIGIN_Y, lift);
    this.hat.y += p.dip + p.nod;
    this.hat.x += p.flip ? -p.lean : p.lean;

    const seen = `${p.angle}:${p.length}:${p.view}:${p.reach}:${p.can}`;
    const tool = `swing-tool:${s.kind}:${s.icon}:${seen}:${look.skin}:${p.behind}`;
    if (!this.scene.textures.exists(tool))
      this.bakeTool(tool, s.kind, s.icon, p);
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
    let sx = SPOUT.x * Math.cos(a) - SPOUT.y * Math.sin(a);
    let sy = SPOUT.x * Math.sin(a) + SPOUT.y * Math.cos(a);
    // Seen from the front or back, the water leaves the rose of that picture.
    let spray: number | undefined;
    if (p.can) {
      const can = CANS[s.facing as "down" | "up"][p.can];
      sx = can.rose.x - 1;
      sy = can.rose.y;
      spray = can.spray;
    }
    this.drops.setDepth(depth).fillStyle(DROP);
    pourDrops(s.ms).forEach((d, i) => {
      // Facing away: two drops to each side.
      const out = spray === undefined ? 0 : spray + (i >> 1);
      const dx = spray === undefined ? sx + d.x : i % 2 ? out : -out - 1;
      this.drops.fillRect(
        x + side * Math.round(dx),
        y + Math.round(sy + d.y),
        1,
        2,
      );
    });
  }

  /** False for an empty can: it tilts and nothing falls. */
  pouring = true;

  /** One layer's idle cell as drawn (not recoloured): its pixels, or nothing drawn. */
  private layer(name: string, facing: BodyDir): Uint8ClampedArray {
    const f = { dir: facing, frame: 0, name: "" };
    const key = sheetCell(f, name, playerBody()).key;
    const c = canvas(BODY_W, BODY_H);
    if (this.scene.textures.exists(key))
      c.drawImage(
        this.scene.textures.get(key).getSourceImage() as CanvasImageSource,
        0,
        0,
      );
    return c.getImageData(0, 0, BODY_W, BODY_H).data;
  }

  /** The shirt's top row in the idle cell: where the arms hang from on this body. */
  private shoulderRow(facing: BodyDir): number {
    const id = `${playerBody()}:${playerShirtLayer()}:${facing}`;
    const known = this.rows.get(id);
    if (known !== undefined) return known;
    const d = this.layer(playerShirtLayer(), facing);
    let i = 3;
    while (i < d.length && d[i] === 0) i += 4;
    const row = i < d.length ? Math.floor(i / 4 / BODY_W) : GROUND_TOP;
    this.rows.set(id, row);
    return row;
  }
  private readonly rows = new Map<string, number>();

  /**
   * Take the resting arms off the idle cell. The sleeves are found in the shirt sheet, not by fixed
   * columns: a sleeve is a one pixel stripe between two dark lines at the cell's edge, wherever this
   * body wears it. `sides`: which arms go, seen from the front or behind.
   */
  private takeArms(
    c: Ctx,
    facing: BodyDir,
    top: number,
    sides: readonly ("left" | "right")[],
  ): void {
    const raw = this.layer(playerShirtLayer(), facing);
    const sum = (i: number) => raw[i]! + raw[i + 1]! + raw[i + 2]!;
    let dark = Infinity;
    for (let i = 0; i < raw.length; i += 4)
      if (raw[i + 3]) dark = Math.min(dark, sum(i));
    const at = (x: number, y: number) => (y * BODY_W + x) * 4;
    const on = (x: number, y: number) =>
      x >= 0 && x < BODY_W && raw[at(x, y) + 3]! > 0;
    const line = (x: number, y: number) => on(x, y) && sum(at(x, y)) === dark;

    const img = c.getImageData(0, 0, BODY_W, BODY_H);
    const d = img.data;
    const look = playerLook();
    const tones = (h: string[]) => h.map((t) => hexRgb(t).join());
    const cloth = lookTones(look.shirt, undefined);
    const skin = tones(lookTones(look.skin, "s"));
    const shirt = tones(cloth);
    // A piece's trims keep their drawn colours, and go with the sleeve they are on.
    if (playerShirtLayer() !== "shirt")
      for (let i = 0; i < raw.length; i += 4)
        if (raw[i + 3]) shirt.push([...raw.slice(i, i + 3)].join());
    const of = (x: number, y: number, list: string[]) => {
      const i = at(x, y);
      return d[i + 3]! > 0 && list.includes([...d.slice(i, i + 3)].join());
    };
    const end = Math.min(BODY_H, top + 11);
    if (facing === "left" || facing === "right") {
      // The near arm lies on the shirt: plain cloth over the hand and the sleeve's lines.
      const plain = [...hexRgb(cloth[3]!), 255];
      const edge = [...hexRgb(cloth[0]!), 255];
      for (let y = top + 1; y < end; y++) {
        const xs = [...Array(BODY_W).keys()].filter((x) => on(x, y));
        const first = xs[0] ?? BODY_W;
        const last = xs[xs.length - 1] ?? -1;
        for (let x = 1; x < BODY_W; x++) {
          if (of(x, y, skin)) {
            const open = x + 1 >= BODY_W || d[at(x + 1, y) + 3] === 0;
            d.set(
              !xs.length
                ? d.slice(at(x - 1, y), at(x - 1, y) + 4)
                : open
                  ? edge
                  : plain,
              at(x, y),
            );
          } else if (y < top + 7 && x > first && x < last && line(x, y))
            if (of(x, y, shirt)) d.set(plain, at(x, y));
        }
      }
    } else
      for (const side of sides) {
        const step = side === "left" ? 1 : -1;
        const edge = side === "left" ? 0 : BODY_W - 1;
        const wipe = (x: number, y: number) => {
          if (of(x, y, shirt)) d[at(x, y) + 3] = 0;
        };
        for (let y = top + 1; y < end; y++) {
          let x = edge;
          while (x >= 0 && x < BODY_W && !on(x, y)) x += step;
          const sleeve =
            line(x, y) &&
            on(x + step, y) &&
            !line(x + step, y) &&
            line(x + step * 2, y);
          if (sleeve) {
            wipe(x, y);
            wipe(x + step, y);
            // The chest keeps its own line; the sleeve's inner one goes where the two are apart.
            const next = x + step * 3;
            if (!on(next, y) || line(next, y)) wipe(x + step * 2, y);
          }
          // The hand: skin at the edge, below the sleeve.
          x = edge;
          while (Math.abs(x - edge) < 5 && d[at(x, y) + 3] === 0) x += step;
          for (; Math.abs(x - edge) < 5 && of(x, y, skin); x += step)
            d[at(x, y) + 3] = 0;
        }
      }
    c.putImageData(img, 0, 0);
  }

  /** Where the two arms hang from, in cell columns: the left or near one first. */
  private shoulders(facing: BodyDir, top: number): [number, number] {
    if (facing === "left" || facing === "right") return [6, 9];
    const d = this.layer(playerShirtLayer(), facing);
    const row = [...Array(BODY_W).keys()].filter(
      (x) => d[((top + 2) * BODY_W + x) * 4 + 3]! > 0,
    );
    return row.length ? [row[0]! + 1, row[row.length - 1]! - 2] : [2, 12];
  }

  /** The first row under the shirt's chest, and the first under its whole length (a skirt's hem). */
  private belt(facing: BodyDir, top: number): { waist: number; hem: number } {
    const d = this.layer(playerShirtLayer(), facing);
    const mid = (y: number, of = d) => of[(y * BODY_W + 8) * 4 + 3]! > 0;
    let waist = top + 2;
    while (waist < top + 7 && mid(waist)) waist++;
    let hem = BODY_H - 4;
    const skirt = playerSkirtLayer();
    const long = skirt ? this.layer(skirt, facing) : d;
    while (hem > waist && !mid(hem - 1, long)) hem--;
    return { waist, hem };
  }

  /** The idle cell with its working arms taken off, bent as the pose asks, and the arms drawn to the hands. */
  private bakeBody(
    key: string,
    facing: BodyDir,
    p: SwingPose,
    hx: number,
    hy: number,
    top: number,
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
    const work = dir === "up" ? "right" : "left";
    this.takeArms(c, dir, top, p.two ? ["left", "right"] : [work]);

    const out = tex.getContext();
    if (facing === "left") {
      out.translate(CELL_W, 0);
      out.scale(-1, 1);
    }

    const chest = Math.round(p.lean / 2);
    const [near, far] = this.shoulders(dir, top);
    const sy = top + 1 + p.dip;
    const [ux, uy] = upperHand(p);
    const lift = p.planted ? 0 : p.dip;
    const bend = (i: number): [number, number][] => {
      const e = p.elbows[i];
      return e ? [[e[0], top + e[1] + lift]] : [];
    };
    // One hand above the other on a handle, or side by side on the can.
    const g = p.grip;
    const lower: [number, number] = [hx + (g ?? 0), hy];
    const upper: [number, number] = g ? [hx - g, hy] : [hx + ux, hy + uy];
    const arm = (points: [number, number][], shade: number) => {
      const spots: [number, number][] = [points[0]!];
      for (let k = 1; k < points.length; k++) {
        const [ax, ay] = points[k - 1]!;
        const [bx, by] = points[k]!;
        const n = Math.max(Math.abs(bx - ax), Math.abs(by - ay), 1);
        for (let i = 1; i <= n; i++)
          spots.push([
            Math.round(ax + ((bx - ax) * i) / n),
            Math.round(ay + ((by - ay) * i) / n),
          ]);
      }
      const n = spots.length - 1;
      const dab = (i: number, colour: string, grow: number) => {
        const x = PAD + spots[i]![0];
        const y = spots[i]![1];
        out.fillStyle = colour;
        out.fillRect(x - grow, y, 2 + grow * 2, 2);
        out.fillRect(x, y - grow, 2, 2 + grow * 2);
      };
      for (let i = 0; i <= n; i++) dab(i, i > n - 2 ? skin[0]! : shirt[0]!, 1);
      for (let i = 0; i <= n - 2; i++) dab(i, shirt[shade]!, 0);
      for (let i = 0; i <= n - 2; i++) {
        out.fillStyle = shirt[shade + 1]!;
        out.fillRect(PAD + spots[i]![0], spots[i]![1], 1, 1);
      }
      dab(n, skin[4]!, 0);
    };
    const nearArm = () =>
      arm([[near + chest, sy], ...bend(0), dir === "right" ? lower : upper], 3);
    const farArm = () =>
      arm([[far + chest, sy], ...bend(1), dir === "right" ? upper : lower], 2);

    // Facing away with the tool ahead, the body hides the arms; from the side it hides the far one.
    const under = p.two && dir === "up" && p.behind;
    if (p.two && (under || dir === "right")) farArm();
    if (under) nearArm();

    // Everything over the shins sinks with the dip; the feet stay.
    const { waist, hem } = this.belt(dir, top);
    const shin = p.dip ? Math.max(BODY_H - 7, hem) : BODY_H;
    const band = (y0: number, y1: number, dx: number, dy: number) => {
      if (y1 > y0)
        out.drawImage(
          c.canvas,
          0,
          y0,
          BODY_W,
          y1 - y0,
          PAD + dx,
          y0 + dy,
          BODY_W,
          y1 - y0,
        );
    };
    band(shin + p.dip, BODY_H, 0, 0);
    band(waist, shin, 0, p.dip);
    const head = () => band(0, top, p.lean, p.dip + p.nod);
    if (dir === "up") head();
    band(top, waist, chest, p.dip);
    if (dir !== "up") head();

    if (!p.two) {
      const from = dir === "up" ? far : near;
      arm([[from, sy], lower], 3);
    } else if (!under) {
      if (dir !== "right") farArm();
      nearArm();
    }
    tex.refresh();
  }

  /** The tool's picture to turn: the icon, with a longer handle for some. Square, icon in the top right. */
  private toolPicture(icon: string, longer: number): Ctx {
    const size = 16 + longer;
    const f = this.scene.textures.getFrame(icon);
    const c = canvas(size, size);
    c.imageSmoothingEnabled = false;
    const img = f.source.image as CanvasImageSource;
    c.drawImage(
      img,
      f.cutX,
      f.cutY,
      f.cutWidth,
      f.cutHeight,
      longer,
      0,
      16,
      16,
    );
    // The handle runs down the diagonal: its lower end again, step by step further down.
    const end = 4;
    for (let i = 1; i <= longer; i++)
      c.drawImage(
        img,
        f.cutX,
        f.cutY + 16 - end,
        end,
        end,
        longer - i,
        16 - end + i,
        end,
        end,
      );
    return c;
  }

  /** The icon turned to the pose's angle round its grip, on whole pixels. */
  private turnIcon(
    out: Ctx,
    kind: SwingKind,
    icon: string,
    p: SwingPose,
  ): void {
    const size = TOOL_R * 2;
    const longer =
      kind === "chop"
        ? (Object.entries(HANDLE).find(([id]) => icon.includes(id))?.[1] ?? 0)
        : 0;
    const w = 16 + longer;
    const src = this.toolPicture(icon, longer).getImageData(0, 0, w, w).data;
    const img = out.createImageData(size, size);
    const g = GRIP[kind];
    const gy = g.y + longer;
    const a = (p.angle * Math.PI) / 180;
    const b = (g.points * Math.PI) / 180;
    for (let y = 0; y < size; y++)
      for (let x = 0; x < size; x++) {
        const dx = x + 0.5 - TOOL_R;
        const dy = y + 0.5 - TOOL_R;
        // Along the tool and across it, then the same spot on the unturned icon.
        const along = (dx * Math.cos(a) + dy * Math.sin(a)) / p.length;
        const across = dy * Math.cos(a) - dx * Math.sin(a);
        const u = Math.floor(
          g.x + 0.5 + along * Math.cos(b) - across * Math.sin(b),
        );
        const v = Math.floor(
          gy + 0.5 + along * Math.sin(b) + across * Math.cos(b),
        );
        if (u < 0 || v < 0 || u >= w || v >= w) continue;
        const i = (v * w + u) * 4;
        img.data.set(src.subarray(i, i + 4), (y * size + x) * 4);
      }
    out.putImageData(img, 0, 0);
  }

  /** An icon's pixels as hex colours, "" where there is none. */
  private pixels(icon: string): string[] {
    const d = this.toolPicture(icon, 0).getImageData(0, 0, 16, 16).data;
    return Array.from({ length: d.length / 4 }, (_, i) =>
      d[i * 4 + 3]
        ? `#${[...d.slice(i * 4, i * 4 + 3)].map((v) => v.toString(16).padStart(2, "0")).join("")}`
        : "",
    );
  }

  /** The hoe, axe or pickaxe towards or away from the viewer, in the metal of this tier's icon. */
  private drawView(out: Ctx, icon: string, p: SwingPose): void {
    const tool: ChopTool = icon.includes("pickaxe")
      ? "pickaxe"
      : icon.includes("axe")
        ? "axe"
        : "hoe";
    const ramp = metalRamp(this.pixels(`icon-${tool}`), this.pixels(icon));
    for (const c of toolView(tool, p.view!, p.angle, p.reach!, ramp)) {
      out.fillStyle = c.colour;
      out.fillRect(TOOL_R + c.x, TOOL_R + c.y, 1, 1);
    }
  }

  /** The watering can from the front or back, in the metal of this tier's icon. */
  private drawCan(out: Ctx, icon: string, facing: BodyDir, p: SwingPose): void {
    const ramp = metalRamp(this.pixels("icon-can"), this.pixels(icon));
    for (const c of canView(facing as "down" | "up", p.can!, ramp)) {
      out.fillStyle = c.colour;
      out.fillRect(TOOL_R + c.x, TOOL_R + c.y, 1, 1);
    }
  }

  /** The tool's baked picture for a pose, the fingers over the handle. */
  private bakeTool(
    key: string,
    kind: SwingKind,
    icon: string,
    p: SwingPose,
  ): void {
    const size = TOOL_R * 2;
    const tex = this.scene.textures.createCanvas(key, size, size);
    if (!tex) return;
    const out = tex.getContext();
    if (p.can) this.drawCan(out, icon, this.now!.facing, p);
    else if (p.view) this.drawView(out, icon, p);
    else this.turnIcon(out, kind, icon, p);
    if (!p.behind) {
      const skin = lookTones(playerLook().skin, "s");
      const fingers = (x: number, y: number) => {
        out.fillStyle = skin[4]!;
        out.fillRect(TOOL_R - 1 + x, TOOL_R - 1 + y, 2, 2);
        out.fillStyle = skin[2]!;
        out.fillRect(TOOL_R + x, TOOL_R + y, 1, 1);
      };
      if (p.grip) {
        fingers(-p.grip, 0);
        fingers(p.grip, 0);
      } else {
        fingers(0, 0);
        if (p.two) fingers(...upperHand(p));
      }
    }
    tex.refresh();
  }
}
