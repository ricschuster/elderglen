import Phaser from "phaser";
import { cakeDishes, cakeProblem, handInCake } from "../core/cakeday";
import { itemById, itemLabel } from "../core/items";
import { splitQuality } from "../core/quality";
import type { GameState } from "../core/save";
import { frame, hintLine } from "./panel";
import { STATE_KEY } from "./state";
import { currentSession } from "../net/session";
import { festivalAsk } from "./farm-festival-net";
import { BackpackGrid, PACK_W } from "./backpack-grid";
import { tipOn } from "./marks";
import { button, TEXT, INK } from "./ui-kit";
import { itemCell } from "./ui-items";

const PACK_X = 480 - PACK_W / 2;

/**
 * The Cake Day table (note 82): pick which cooked dish from the pack goes on
 * the table, one a year. The dishes are cells, with the backpack under them
 * (note 167): pick a dish in either, then put it on the table.
 */
export class CakeScene extends Phaser.Scene {
  private state!: GameState;
  private message!: Phaser.GameObjects.Text;
  private pack!: BackpackGrid;
  private parts: { destroy(): void }[] = [];
  private picked: string | undefined;

  constructor() {
    super("cake");
  }

  init(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.parts = [];
    this.picked = undefined;
  }

  create(): void {
    const { message } = frame(this, "Cake Day table", () => this.close());
    this.message = message;
    this.pack = new BackpackGrid(this, this.state, {
      x: PACK_X,
      y: 278,
      look: (id) => ({ dim: !cakeDishes(this.state).includes(id) }),
      onClick: (i) => {
        const id = this.state.inventory.slot(i)?.id;
        if (id && cakeDishes(this.state).includes(id)) this.pick(id);
      },
      onHover: () => {},
    });
    const kb = this.input.keyboard;
    kb?.on("keydown-LEFT", () => this.step(-1));
    kb?.on("keydown-RIGHT", () => this.step(1));
    kb?.on("keydown-ENTER", () =>
      this.picked ? this.give(this.picked) : this.taste(),
    );
    kb?.on("keydown-T", () => this.taste());
    hintLine(this, "Left/Right: pick   Enter: put on table   Esc: close");
    this.refresh();
  }

  private step(by: number): void {
    const dishes = cakeDishes(this.state);
    if (dishes.length === 0) return;
    const at = dishes.indexOf(this.picked ?? "");
    this.pick(dishes[(at + by + dishes.length) % dishes.length]!);
  }

  private pick(id: string): void {
    this.picked = id;
    this.refresh();
  }

  private refresh(): void {
    for (const o of this.parts.splice(0)) o.destroy();
    const dishes = cakeDishes(this.state);
    if (!this.picked || !dishes.includes(this.picked)) this.picked = dishes[0];
    this.pack.draw(undefined);
    const say = (
      x: number,
      y: number,
      words: string,
      ink: string = INK.ink,
    ) => {
      const t = this.add
        .text(x, y, words, { ...TEXT.body, color: ink })
        .setOrigin(0.5);
      this.parts.push(t);
    };
    if (dishes.length === 0)
      say(
        480,
        150,
        cakeProblem(this.state, "") === "Your dish is already on the table."
          ? "Your dish is already on the table."
          : "You have no cooked dish to put on the table.",
      );
    const step = 72;
    dishes.forEach((id, i) => {
      const cell = itemCell(
        this,
        480 - (dishes.length * step - 8) / 2 + i * step,
        80,
        {
          item: id,
          count: this.state.inventory.count(id),
          selected: id === this.picked,
        },
      );
      cell.hit.on("pointerdown", () =>
        // After this event: the redraw destroys the cell that sent it.
        this.time.delayedCall(0, () => this.pick(id)),
      );
      tipOn(cell.hit, this.words(id));
      this.parts.push(cell);
    });
    if (this.picked) {
      const id = this.picked;
      say(480, 176, this.words(id), INK.gold);
      this.parts.push(
        button(this, 370, 196, 220, 44, "Put on table", () => this.give(id)),
      );
    }
    // With other players the table is shared: anyone may ask for the tasting, and a missing dish makes it poor.
    if (currentSession()) {
      const taste = button(this, 740, 196, 160, 44, "Taste now", () =>
        this.taste(),
      );
      this.parts.push(taste);
      say(480, 258, "Players with no dish on the table make it the poor one.");
    }
  }

  private words(id: string): string {
    const { quality } = splitQuality(id);
    return `${itemById(id)?.name ?? id}, ${quality}`;
  }

  private taste(): void {
    const net = currentSession();
    if (!net) return;
    festivalAsk(net, { kind: "cake-taste" }, (why) =>
      this.message.setText(why ?? "Everyone tastes the cake."),
    );
  }

  private give(id: string): void {
    const net = currentSession();
    if (net) {
      festivalAsk(net, { kind: "cake-give", item: id }, (why) => {
        if (why !== undefined) return this.message.setText(why);
        this.message.setText(
          `Your ${itemLabel(id, "dish")} is on the table. Everyone tastes once every dish is in.`,
        );
        this.time.delayedCall(1600, () => this.close());
      });
      return;
    }
    const r = handInCake(this.state, id);
    if (!r) return this.refresh();
    this.message.setText(
      `Everyone tastes your ${itemLabel(id, "dish")} (${r.quality}). They like you a little more.`,
    );
    this.refresh();
    this.time.delayedCall(1600, () => this.close());
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
