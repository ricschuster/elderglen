import { HAT_HOW } from "../core/hats";
import { withArticle } from "../core/itemwords";
import Phaser from "phaser";
import { paintPlayer } from "./art";
import { bootsById } from "../core/equipment";
import { itemById } from "../core/items";
import type { GameState } from "../core/save";
import type { TailorKind } from "../core/clothes";
import {
  POT_COLOURS,
  bootsTailorProblem,
  packBoots,
  pieceName,
  potColourOf,
  sewProblem,
  sewableSpool,
  spoolRowOf,
} from "../core/tailoring";
import { frame, Menu, type Row, hintLine } from "./panel";
import { STATE_KEY } from "./state";
import type { Intent } from "../core/protocol";
import { closeWhenDone, dispatch, followGuest } from "./guestlive";

/**
 * The Hatter's sewing machine and dye pots (note 96). Mode `sew` lists what the pack
 * can put on the spool; mode `dye` dyes a worn hat, shirt or pants with six items from
 * the pack, one per pot, and a hue, saturation and value choice. Placeholder screen.
 */
export class TailorScene extends Phaser.Scene {
  private state!: GameState;
  private mode: "sew" | "dye" = "sew";
  private menu!: Menu;
  private message!: Phaser.GameObjects.Text;
  private bootsFeed?: string;
  private tint = { h: 200, s: 0.6, v: 0.9 };

  constructor() {
    super("tailor");
  }

  init(data: { mode?: "sew" | "dye" }): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.mode = data.mode ?? "sew";
  }

  create(): void {
    const f = frame(
      this,
      this.mode === "sew" ? "Sewing machine" : "Dye pots",
      () => this.close(),
    );
    this.message = f.message;
    hintLine(this, "Arrows: move   Enter: choose   Esc: close");
    this.menu = new Menu(this, { x: 24, y: 64, w: 912, title: "Choose" });
    this.menu.setFocus(true);
    const kb = this.input.keyboard;
    kb?.on("keydown-UP", () => this.menu.move(-1));
    kb?.on("keydown-DOWN", () => this.menu.move(1));
    kb?.on("keydown-ENTER", () => this.menu.press(0));
    kb?.on("keydown-ESC", () => this.close());
    // A guest's actions go to the host; the screen redraws when its answer arrives (note 108 group 5).
    followGuest(
      this,
      () => this.refresh(),
      (text) => this.message.setText(text),
    );
    closeWhenDone(this);
    this.refresh();
  }

  /** Send an action through the dispatcher. `done` is the line when it worked; a guest's answer comes later. */
  private act(intent: Intent, done: string): void {
    const why = dispatch(this.state, intent);
    if (why !== "sent") this.message.setText(why ?? done);
    this.refresh();
  }

  private refresh(): void {
    paintPlayer(this, this.state);
    this.menu.setRows(this.mode === "sew" ? this.sewRows() : this.dyeRows());
  }

  private sewRows(): Row[] {
    const g = this.state;
    this.message.setText("One cloth in the feed, one item on the spool.");
    const rows: Row[] = sewableSpool(g).map((item) => {
      const row = spoolRowOf(item)!;
      const problem = sewProblem(g, item);
      return {
        label: `Spool ${itemById(item)?.name ?? item}`,
        detail: `${pieceName(row.kind, row.id)}${problem ? ` (${problem})` : ""}`,
        dim: problem !== undefined,
        buttons: [
          {
            text: "Sew",
            run: () =>
              this.act(
                { kind: "tailor-sew", item },
                `You sew ${withArticle(pieceName(row.kind, row.id).toLowerCase())}.${row.kind === "hat" ? ` ${HAT_HOW}` : ""}`,
              ),
          },
        ],
      };
    });
    rows.push(...this.bootsRows());
    if (rows.length === 0)
      rows.push({ label: "Nothing in your pack fits the spool", buttons: [] });
    return rows;
  }

  /**
   * Boots (notes 37 and 96): one pair is the feed, whose look and name stay; each other
   * pair can go on the spool, giving its stats and used up. Placeholder picker, no cloth.
   */
  private bootsRows(): Row[] {
    const g = this.state;
    const pairs = packBoots(g);
    if (pairs.length < 2) return [];
    const feed =
      this.bootsFeed && pairs.includes(this.bootsFeed)
        ? this.bootsFeed
        : pairs[0]!;
    const name = (id: string): string => bootsById(id)?.name ?? id;
    const stats = (id: string): string => {
      const b = bootsById(id);
      return b ? `Defense ${b.defense}, immunity ${b.immunity}` : "";
    };
    const rows: Row[] = [
      {
        label: `Boots in the feed: ${name(feed)}`,
        detail: stats(feed),
        buttons: [
          {
            text: "Next",
            run: () => {
              this.bootsFeed = pairs[(pairs.indexOf(feed) + 1) % pairs.length];
              this.refresh();
            },
          },
        ],
      },
    ];
    for (const spool of pairs) {
      if (spool === feed) continue;
      const problem = bootsTailorProblem(g, feed, spool);
      rows.push({
        label: `Spool ${name(spool)}`,
        detail: `${stats(spool)}${problem ? ` (${problem})` : ""}`,
        dim: problem !== undefined,
        buttons: [
          {
            text: "Tailor",
            run: () => {
              this.bootsFeed = undefined;
              this.act(
                { kind: "tailor-boots", feed, spool },
                "You make a new pair.",
              );
            },
          },
        ],
      });
    }
    return rows;
  }

  private dyeRows(): Row[] {
    const g = this.state;
    const w = g.wardrobe;
    this.message.setText("Six items, one for each pot, then pick the color.");
    const t = this.tint;
    const adjust = (key: "h" | "s" | "v", d: number): void => {
      if (key === "h") t.h = (t.h + d + 360) % 360;
      else
        t[key] = Math.min(1, Math.max(0, Math.round((t[key] + d) * 100) / 100));
      this.refresh();
    };
    const rows: Row[] = [
      {
        label: "Hue",
        detail: `${t.h}`,
        buttons: [
          { text: "-", run: () => adjust("h", -20) },
          { text: "+", run: () => adjust("h", 20) },
        ],
      },
      {
        label: "Saturation",
        detail: `${Math.round(t.s * 100)}%`,
        buttons: [
          { text: "-", run: () => adjust("s", -0.1) },
          { text: "+", run: () => adjust("s", 0.1) },
        ],
      },
      {
        label: "Value",
        detail: `${Math.round(t.v * 100)}%`,
        buttons: [
          { text: "-", run: () => adjust("v", -0.1) },
          { text: "+", run: () => adjust("v", 0.1) },
        ],
      },
    ];
    for (const kind of ["hat", "shirt", "pants"] as TailorKind[]) {
      const id = w.wornOf(kind);
      if (!id) continue;
      rows.push({
        label: `Dye your ${kind}: ${pieceName(kind, id)}`,
        detail: w.tintOf(kind, id) ? "dyed" : undefined,
        buttons: [
          {
            text: "Dye",
            run: () => {
              const pots = this.pickPots();
              if (!pots) {
                this.message.setText(
                  `You need one item for each of the ${POT_COLOURS.join(", ")} pots.`,
                );
                return this.refresh();
              }
              this.act(
                { kind: "tailor-dye", piece: kind, id, pots, tint: { ...t } },
                "The color takes.",
              );
            },
          },
          {
            text: "Undo",
            run: () =>
              this.act(
                { kind: "tailor-undye", piece: kind, id },
                "The dye is gone.",
              ),
          },
        ],
      });
    }
    if (rows.length === 3)
      rows.push({ label: "Wear a hat, shirt or pants to dye it", buttons: [] });
    return rows;
  }

  /** The first pack item that stains each pot, or undefined when a pot has none. */
  private pickPots(): string[] | undefined {
    const g = this.state;
    const used = new Map<string, number>();
    const out: string[] = [];
    for (const colour of POT_COLOURS) {
      let found: string | undefined;
      for (let i = 0; i < g.inventory.size && !found; i++) {
        const slot = g.inventory.slot(i);
        if (
          slot &&
          potColourOf(slot.id) === colour &&
          slot.count > (used.get(slot.id) ?? 0)
        )
          found = slot.id;
      }
      if (!found) return undefined;
      used.set(found, (used.get(found) ?? 0) + 1);
      out.push(found);
    }
    return out;
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
