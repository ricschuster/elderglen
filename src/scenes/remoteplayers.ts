// The other players on the farm (note 53): their figure and a name label each, from
// the session's snapshots. Only players on the map this scene shows are drawn. Kept out of
// FarmScene (note 106); the scene makes one layer in create and calls `sync` each frame.
import { deckLift, type DeckMap } from "../core/decklift";
import Phaser from "phaser";
import { RemoteInterpolator } from "../net/interp";
import type { NetSession } from "../net/session";
import { sortDepth, liftFigure } from "./depth";
import { PLAYER_ORIGIN_Y } from "./art-body";
import { type BodyDir, bodyFrame, dirFromIndex } from "../core/body";
import type { HatDrawn } from "./art-hats";
import { TEXT } from "./ui-kit";

/** A tint per player slot, on the name, so players can be told apart. */
const TINTS = [0xffffff, 0x9ec9ff, 0xffb3b3, 0xb8f0a8, 0xffe08a, 0xd9b3ff];

/** The tint for a player slot (the number in "p2"), shared with the Social tab. */
export const tintForSlot = (n: number): number => TINTS[n % TINTS.length]!;

interface Figure {
  body: Phaser.GameObjects.Image;
  hat?: Phaser.GameObjects.Image;
  label: Phaser.GameObjects.Text;
  lastX?: number;
  lastY?: number;
  walkMs: number;
  lastAt: number;
}

export class RemotePlayerLayer {
  private readonly figures = new Map<string, Figure>();
  private readonly interp = new RemoteInterpolator();

  constructor(
    private readonly scene: Phaser.Scene,
    private readonly session: NetSession,
    private readonly mapId: string,
    /** Hide a new object from the UI camera, which does not draw the world. */
    private readonly ignoreInUi: (o: Phaser.GameObjects.GameObject) => void,
    private readonly map: () => DeckMap,
    /** Paint a player's figure with their own face and clothes; returns the texture key. */
    private readonly figureKey: (id: string) => string,
    /** The hat to draw over that figure, if they wear one. */
    private readonly hatOf: (
      id: string,
      dir: BodyDir,
      frame: number,
    ) => HatDrawn | undefined,
  ) {}

  /** Move, add and remove figures to match the session. */
  sync(): void {
    const seen = new Set<string>();
    const now = performance.now();
    const raw = this.session.remotes();
    this.interp.observe(raw, now);
    for (const r of this.interp.sample(raw, now)) {
      if (r.map !== this.mapId) continue;
      seen.add(r.id);
      // Repainted only when their look changes.
      const key = this.figureKey(r.id);
      let f = this.figures.get(r.id);
      if (!f) {
        const n = Number(r.id.slice(1)) || 0;
        const body = this.scene.add
          .image(r.x, r.y, key, "down-0")
          .setOrigin(0.5, PLAYER_ORIGIN_Y);
        const label = this.scene.add
          .text(r.x, r.y, r.name, { ...TEXT.small, color: "#ffffff" })
          .setOrigin(0.5, 1)
          .setTint(tintForSlot(n));
        this.ignoreInUi(body);
        this.ignoreInUi(label);
        f = { body, label, walkMs: 0, lastAt: now };
        this.figures.set(r.id, f);
      }
      const depth = sortDepth(r.y);
      // The wire carries a facing but no walking flag: moving is a changed position.
      const moved =
        f.lastX !== undefined && (f.lastX !== r.x || f.lastY !== r.y);
      f.lastX = r.x;
      f.lastY = r.y;
      f.walkMs = moved ? f.walkMs + (now - f.lastAt) : 0;
      f.lastAt = now;
      const frame = bodyFrame(dirFromIndex(r.dir), moved, f.walkMs, false);
      if (f.body.frame.name !== frame.name) f.body.setFrame(frame.name);
      f.body.setPosition(r.x, r.y).setDepth(depth);
      const lift = deckLift(this.map(), r.x, r.y);
      liftFigure(f.body, PLAYER_ORIGIN_Y, lift);
      this.drawHat(f, this.hatOf(r.id, frame.dir, frame.frame), lift);
      if (f.label.text !== r.name) f.label.setText(r.name);
      f.label.setPosition(r.x, r.y - 34 - lift).setDepth(depth + 0.1);
    }
    for (const [id, f] of this.figures)
      if (!seen.has(id)) {
        f.body.destroy();
        f.hat?.destroy();
        f.label.destroy();
        this.figures.delete(id);
      }
  }

  /** Put the hat on the figure, or take it off. */
  private drawHat(f: Figure, h: HatDrawn | undefined, lift: number): void {
    if (!h) {
      f.hat?.destroy();
      f.hat = undefined;
      return;
    }
    if (!f.hat) {
      f.hat = this.scene.add.image(0, 0, h.key).setOrigin(0.5, PLAYER_ORIGIN_Y);
      this.ignoreInUi(f.hat);
    }
    if (f.hat.texture.key !== h.key) f.hat.setTexture(h.key, "__BASE");
    f.hat
      .setFlipX(h.flip)
      .setTint(h.tint)
      .setPosition(f.body.x, f.body.y)
      .setDepth(f.body.depth + 0.01);
    liftFigure(f.hat, PLAYER_ORIGIN_Y, lift);
  }

  /** Each figure drawn: its picture, and where its feet are (note 159's footprints). */
  eachFigure(see: (key: object, x: number, y: number) => void): void {
    for (const f of this.figures.values()) see(f.body, f.body.x, f.body.y);
  }

  destroy(): void {
    for (const f of this.figures.values()) {
      f.body.destroy();
      f.hat?.destroy();
      f.label.destroy();
    }
    this.figures.clear();
  }
}
