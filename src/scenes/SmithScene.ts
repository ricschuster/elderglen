import { BOMBS } from "../core/bombs";
import { FORGED, weaponPrice } from "../core/combat";
import { BOOTS, comboId, ringById } from "../core/equipment";
import { COMBINE_COST, packRings, UNFORGE_RETURN } from "../core/forge";
import { withArticle } from "../core/itemwords";
import { COPPER_ORE } from "../core/ore";
import { keeperShown, type CounterId } from "../core/shopkeepers";
import { iconKey } from "./art";
import { ask, type Answer } from "./ask";
import { CounterScene, type CounterRow } from "./CounterScene";
import { closeWhenDone, dispatch } from "./guestlive";
import { oreBuying, oreGoods } from "./ore-rows";

/**
 * The smith dwarf's counter in the forge hut (notes 22, 74 and 153). She sells and
 * buys ore, sells coal (never bars) and the forged weapon tiers, boots and bombs
 * for coin, and works on rings. The first copper ore handed to her makes her bring
 * a furnace the next morning. She asks first what the player wants; each answer
 * opens the shared shop screen. Tool upgrades and geodes are the Hearthwell
 * smithy's. The farm is paused behind this screen.
 */
export class SmithScene extends CounterScene {
  constructor() {
    super("smith");
  }

  create(): void {
    closeWhenDone(this);
    const g = this.state;
    const answers: Answer[] = [];
    // First in the list: the gift is the one thing here that is easy to miss.
    if (!g.mines.copperHandedIn) {
      const has = g.inventory.count(COPPER_ORE) > 0;
      answers.push({
        text: has
          ? "Show her a copper ore: she brings a furnace"
          : "Show her a copper ore: you have none",
        faded: !has,
        run: () => this.showCopper(),
      });
    }
    answers.push(
      { text: "Ore and coal", run: () => this.ore() },
      { text: "Weapons, boots and bombs", run: () => this.arms() },
    );
    if (this.ringRows().length > 0)
      answers.push({ text: "Work on rings", run: () => this.rings() });
    answers.push({ text: "Leave", run: () => this.close() });
    ask(this, keeperShown(g, "forge"), "What do you need? Quickly.", answers);
  }

  private counter(
    title: string,
    keeper: CounterId,
    rows: () => CounterRow[],
  ): void {
    const g = this.state;
    this.openCounter({
      title,
      keeper,
      rows,
      buys: oreBuying(g, (i) => dispatch(g, i)),
    });
  }

  private ore(): void {
    this.counter("The forge: ore and coal", "forge", () =>
      oreGoods(this.state, (i, done) => this.act(i, done)),
    );
  }

  private arms(): void {
    this.counter("The forge: arms and boots", "forge-arms", () => [
      ...this.weaponRows(),
      ...this.bootsRows(),
      ...this.bombRows(),
    ]);
  }

  private rings(): void {
    this.counter("The forge: rings", "forge-rings", () => {
      const rows = this.ringRows();
      if (rows.length > 0) return rows;
      const why = "Bring two different rings";
      return [{ name: "Combine rings", why, run: () => this.refuse(why) }];
    });
  }

  /** The first copper ore: hand it over on the ore screen, which then says what she said. */
  private showCopper(): void {
    this.ore();
    this.act(
      { kind: "smith-copper" },
      "She turns it over and grins. Look by your house tomorrow.",
      "ui.confirm",
    );
  }

  /** The forged tiers, sold for coin (owner, 2026-11-09). Forging is off for now. */
  private weaponRows(): CounterRow[] {
    const g = this.state;
    return FORGED.map((w) => ({
      name: w.name,
      item: w.id,
      coin: weaponPrice(w),
      ...(g.inventory.count(w.id) > 0 ? { why: "You have one" } : {}),
      about: w.name,
      stats: [{ mark: "damage", value: w.damage }],
      run: () =>
        this.act(
          { kind: "smith-buy", what: "weapon", id: w.id },
          `She hands you ${withArticle(w.name.toLowerCase())}.`,
        ),
    }));
  }

  /** Ring combining and unforging (note 95): two different rings for ore, or split one free. */
  private ringRows(): CounterRow[] {
    const g = this.state;
    const { base, combos } = packRings(g.inventory);
    const rows: CounterRow[] = [];
    for (let i = 0; i < base.length; i++)
      for (let j = i + 1; j < base.length; j++) {
        const a = base[i]!;
        const b = base[j]!;
        const both = `${ringById(a)!.name} and ${ringById(b)!.name.toLowerCase()}`;
        rows.push({
          name: `Combine ${both.toLowerCase()}`,
          icon: iconKey(comboId(a, b)) ?? "",
          goods: [{ id: "hearthsilver-ore", n: COMBINE_COST }],
          about: `She makes one ring with both effects, for ${COMBINE_COST} hearthsilver ore.`,
          run: () =>
            this.act(
              { kind: "smith-ring", op: "combine", a, b },
              "She hammers them into one ring.",
              "ui.confirm",
            ),
        });
      }
    for (const id of combos)
      rows.push({
        name: `Unforge ${ringById(id)!.name.toLowerCase()}`,
        icon: iconKey(id) ?? "",
        note: "free",
        about: `She splits it in two. You get ${UNFORGE_RETURN} ore back.`,
        run: () =>
          this.act(
            { kind: "smith-ring", op: "split", id },
            "She splits it in two.",
            "ui.confirm",
          ),
      });
    return rows;
  }

  /** Boots for coin (placeholder source, note 37). */
  private bootsRows(): CounterRow[] {
    const g = this.state;
    return BOOTS.map((b) => ({
      name: b.name,
      item: b.id,
      coin: b.price,
      ...(g.inventory.count(b.id) > 0 || g.equipment.wornBoots() === b.id
        ? { why: "You have them" }
        : {}),
      about: `${b.name}. Immunity ${b.immunity}.`,
      stats: [{ mark: "shield", value: b.defense }],
      run: () =>
        this.act(
          { kind: "smith-buy", what: "boots", id: b.id },
          `She hands you ${b.name.toLowerCase()}.`,
        ),
    }));
  }

  /** The three bombs, for coin (note 89, Stardew's Forge prices as placeholders). */
  private bombRows(): CounterRow[] {
    const g = this.state;
    return BOMBS.map((b) => ({
      name: b.name,
      item: b.id,
      have: g.inventory.count(b.id),
      coin: b.price,
      about: `${b.name}: blasts ${b.radius} tile${b.radius === 1 ? "" : "s"} around it.`,
      run: () =>
        this.act(
          { kind: "smith-buy", what: "bomb", id: b.id },
          `She hands you ${withArticle(b.name.toLowerCase())}.`,
        ),
    }));
  }
}
