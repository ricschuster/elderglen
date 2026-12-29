import { withArticle } from "../core/itemwords";
import Phaser from "phaser";
import type { GameState } from "../core/save";
import { COPPER_ORE } from "../core/ore";
import { FORGED, weaponPrice } from "../core/combat";
import {
  LIFE_ELIXIR,
  MINERS_TREAT,
  MINERS_TREAT_ENERGY,
  OIL_OF_GARLIC,
  itemById,
} from "../core/items";
import { BOMBS } from "../core/bombs";
import { buy } from "../core/shop";
import { BOOTS, comboId, ringById } from "../core/equipment";
import { COMBINE_COST, packRings, UNFORGE_RETURN } from "../core/forge";
import { iconKey } from "./art";
import { oreRows } from "./ore-rows";
import { frame, Menu, type Row, hintLine } from "./panel";
import { STATE_KEY } from "./state";
import type { Intent } from "../core/protocol";
import { closeWhenDone, dispatch, followGuest } from "./guestlive";

/**
 * The smith dwarf's counter in the forge hut (notes 22 and 74): she sells and
 * buys ore, sells coal (never bars) and sells the forged weapon tiers for coin.
 * The first copper ore handed to her makes her bring a furnace the next
 * morning. Tool upgrades and geodes are the Hearthwell smithy's. The farm is
 * paused behind this screen.
 */
export class SmithScene extends Phaser.Scene {
  private state!: GameState;
  private menu!: Menu;
  private money!: Phaser.GameObjects.Text;
  private message!: Phaser.GameObjects.Text;

  constructor() {
    super("smith");
  }

  init(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
  }

  create(): void {
    const { money, message } = frame(this, "The smith", () => this.close());
    this.money = money;
    this.message = message;
    hintLine(this, "Arrows: move   Enter: buy 1   Space: buy 5   Esc: close");
    this.menu = new Menu(this, {
      x: 24,
      y: 64,
      w: 600,
      title: "Ore, coal and weapons",
      buttonsOnly: true,
    });
    const kb = this.input.keyboard;
    kb?.on("keydown-UP", () => this.menu.move(-1));
    kb?.on("keydown-DOWN", () => this.menu.move(1));
    kb?.on("keydown-ENTER", () => this.menu.press(0));
    kb?.on("keydown-SPACE", () => this.menu.press(1));
    this.menu.setFocus(true);
    followGuest(
      this,
      () => this.refresh(),
      (text) => this.message.setText(text),
    );
    closeWhenDone(this);
    this.refresh();
  }

  private say(text: string): void {
    this.message.setText(text);
    this.refresh();
  }

  /** Send an action through the dispatcher (note 108 group 5). `done` is the line when it worked; a guest's answer comes later. */
  private act(intent: Intent, done: string): void {
    const why = dispatch(this.state, intent);
    if (why === "sent") return;
    this.say(why ?? done);
  }

  private refresh(): void {
    const g = this.state;
    this.money.setText(`Money ${g.money}g`);
    // She sells ore and coal and buys raw ore for coin (note 74).
    const rows: Row[] = oreRows(g, (i, done) => this.act(i, done));
    if (!g.mines.copperHandedIn)
      rows.push({
        label: "Show her a copper ore",
        icon: iconKey(COPPER_ORE),
        detail: "She will bring a furnace",
        dim: g.inventory.count(COPPER_ORE) < 1,
        buttons: [
          {
            text: "Hand over",
            run: () =>
              this.act(
                { kind: "smith-copper" },
                "She turns it over and grins. Look by your house tomorrow.",
              ),
          },
        ],
      });
    rows.push(
      ...this.weaponRows(),
      ...this.bootsRows(),
      ...this.bombRows(),
      ...this.ringRows(),
    );
    this.menu.setRows(rows);
  }

  /** The forged tiers, sold for coin (owner, 2026-11-09). Forging is off for now. */
  private weaponRows(): Row[] {
    const g = this.state;
    return FORGED.map((w) => {
      const price = weaponPrice(w);
      return {
        label: w.name,
        icon: iconKey(w.id),
        detail: `${price}g, damage ${w.damage}`,
        dim: g.money < price || g.inventory.count(w.id) > 0,
        buttons: [
          {
            text: "Buy",
            run: () =>
              this.act(
                { kind: "smith-buy", what: "weapon", id: w.id },
                `She hands you ${withArticle(w.name.toLowerCase())}.`,
              ),
          },
        ],
      };
    });
  }

  /** Ring combining and unforging (note 95): two different rings for ore, or split one free. */
  private ringRows(): Row[] {
    const g = this.state;
    const { base, combos } = packRings(g.inventory);
    const rows: Row[] = [];
    for (let i = 0; i < base.length; i++)
      for (let j = i + 1; j < base.length; j++) {
        const a = base[i]!;
        const b = base[j]!;
        rows.push({
          label: `Combine ${ringById(a)!.name.toLowerCase()} and ${ringById(b)!.name.toLowerCase()}`,
          icon: iconKey(comboId(a, b)),
          detail: `${COMBINE_COST} hearthsilver ore, both effects in one ring`,
          dim: g.inventory.count("hearthsilver-ore") < COMBINE_COST,
          buttons: [
            {
              text: "Forge",
              run: () =>
                this.act(
                  { kind: "smith-ring", op: "combine", a, b },
                  "She hammers them into one ring.",
                ),
            },
          ],
        });
      }
    for (const id of combos)
      rows.push({
        label: `Unforge ${ringById(id)!.name.toLowerCase()}`,
        icon: iconKey(id),
        detail: `Free, you get ${UNFORGE_RETURN} ore back`,
        buttons: [
          {
            text: "Split",
            run: () =>
              this.act(
                { kind: "smith-ring", op: "split", id },
                "She splits it in two.",
              ),
          },
        ],
      });
    return rows;
  }

  /** Boots for coin (placeholder source, note 37). */
  private bootsRows(): Row[] {
    const g = this.state;
    return BOOTS.map((b) => ({
      label: b.name,
      icon: iconKey(b.id),
      detail: `${b.price}g, defense ${b.defense}, immunity ${b.immunity}`,
      dim:
        g.money < b.price ||
        g.inventory.count(b.id) > 0 ||
        g.equipment.wornBoots() === b.id,
      buttons: [
        {
          text: "Buy",
          run: () =>
            this.act(
              { kind: "smith-buy", what: "boots", id: b.id },
              `She hands you ${b.name.toLowerCase()}.`,
            ),
        },
      ],
    }));
  }

  /** The three bombs, for coin (note 89, Stardew's Forge prices as placeholders). */
  private bombRows(): Row[] {
    const g = this.state;
    return BOMBS.map((b) => ({
      label: b.name,
      icon: iconKey(b.id),
      detail: `${b.price}g, blast ${b.radius} tile${b.radius === 1 ? "" : "s"}, you carry ${g.inventory.count(b.id)}`,
      dim: g.money < b.price,
      buttons: [
        {
          text: "Buy",
          run: () =>
            this.act(
              { kind: "smith-buy", what: "bomb", id: b.id },
              `She hands you ${withArticle(b.name.toLowerCase())}.`,
            ),
        },
      ],
    }));
  }

  /** Life Elixir, Miner's Treat and Oil of Garlic (note 89), for coin. */
  private goodsRows(): Row[] {
    const g = this.state;
    const what: Record<string, string> = {
      [LIFE_ELIXIR]: "health to full",
      [MINERS_TREAT]: `${MINERS_TREAT_ENERGY} energy`,
      [OIL_OF_GARLIC]: "weaker monsters ignore you for the day",
    };
    return [LIFE_ELIXIR, MINERS_TREAT, OIL_OF_GARLIC].map((id) => {
      const def = itemById(id)!;
      return {
        label: def.name,
        icon: iconKey(id),
        detail: `${def.buyPrice}g, ${what[id]}, you carry ${g.inventory.count(id)}`,
        dim: g.money < (def.buyPrice ?? 0),
        buttons: [
          {
            text: "Buy",
            run: () =>
              this.say(
                buy(g.inventory, g, id)
                  ? `She hands you ${def.name.toLowerCase()}.`
                  : "You cannot afford it, or your pack is full.",
              ),
          },
        ],
      };
    });
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
