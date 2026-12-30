import { geodeFee, GEODE_KINDS } from "../core/geodes";
import { itemById } from "../core/items";
import { itemWords, withArticle } from "../core/itemwords";
import { keeperShown } from "../core/shopkeepers";
import {
  orderOf,
  orderReady,
  TIER_NAMES,
  UPGRADABLE,
  UPGRADE_BARS,
  UPGRADE_DAYS,
  upgradeBar,
  upgradeCost,
  type Upgradable,
} from "../core/upgrades";
import { TOOL_ICONS, toolTierKey } from "./art";
import { ask } from "./ask";
import { CounterScene, type CounterRow } from "./CounterScene";
import { closeWhenDone, dispatch } from "./guestlive";
import { oreBuying, oreGoods } from "./ore-rows";

/**
 * The Hearthwell smithy counter (notes 44, 69, 77 and 153). It asks first: ore and coal at the
 * dwarf's prices (owner, 2026-11-10, as Stardew's blacksmith), tool upgrades, or geode cracking,
 * each on the shared shop screen. Nobody here buys a geode uncracked (owner answer 7). Weapons
 * and the furnace gift are the dwarf's (`SmithScene`).
 */

const TOOL_NAMES: Record<Upgradable, string> = {
  hoe: "hoe",
  can: "watering can",
  pickaxe: "pickaxe",
  axe: "axe",
};

/** "Steel watering can" */
const graded = (tool: Upgradable, tier: number): string =>
  `${TIER_NAMES[tier]} ${TOOL_NAMES[tool]}`;

export class SmithyScene extends CounterScene {
  constructor() {
    super("smithy");
  }

  create(): void {
    closeWhenDone(this);
    const g = this.state;
    const order = orderOf(g);
    const ready = order && orderReady(g) ? order : undefined;
    const tool = ready && TOOL_NAMES[ready.tool];
    ask(
      this,
      keeperShown(g, "smithy"),
      tool ? `Your ${tool} is done. Good as new. Better.` : "Hm. What is it?",
      [
        ...(tool
          ? [
              {
                text: `Collect your ${tool}`,
                run: () => {
                  this.upgrades();
                  this.collect();
                },
              },
            ]
          : []),
        { text: "Shop", run: () => this.shop() },
        { text: "Upgrade tools", run: () => this.upgrades() },
        { text: "Crack geodes", run: () => this.geodes() },
        { text: "Leave", run: () => this.close() },
      ],
    );
  }

  private shop(): void {
    const g = this.state;
    this.openCounter({
      title: "The smithy: ore and coal",
      keeper: "smithy",
      rows: () => oreGoods(g, (i, done) => this.act(i, done)),
      buys: oreBuying(g, (i) => dispatch(g, i)),
    });
  }

  private geodes(): void {
    this.openCounter({
      title: "The smithy: geodes",
      keeper: "smithy-geodes",
      rows: () => this.geodeRows(),
    });
  }

  private upgrades(): void {
    this.openCounter({
      title: "The smithy: tools",
      keeper: "smithy-upgrade",
      rows: () => this.toolRows(),
    });
  }

  private geodeRows(): CounterRow[] {
    const g = this.state;
    const fee = geodeFee(g.skills);
    const rows = GEODE_KINDS.filter((k) => g.inventory.count(k) > 0).map(
      (kind): CounterRow => ({
        name: `Crack ${withArticle(itemWords(kind))}`,
        item: kind,
        have: g.inventory.count(kind),
        ...(fee > 0 ? { coin: fee } : { note: "Free" }),
        about: `${itemById(kind)!.name}: the smith splits it open, and what is inside is yours.`,
        run: () => this.crack(kind),
      }),
    );
    if (rows.length > 0) return rows;
    return [
      {
        name: "Crack a geode",
        item: GEODE_KINDS[0]!,
        why: "You have none",
        about: "Geodes turn up in the rocks of the Mines.",
        run: () => this.refuse("You have no geode to crack."),
      },
    ];
  }

  private crack(kind: string): void {
    const counts = () => {
      const all = new Map<string, number>();
      for (const s of this.state.inventory.save())
        if (s) all.set(s.id, (all.get(s.id) ?? 0) + s.count);
      return all;
    };
    const before = counts();
    this.act(
      { kind: "smithy-crack", geode: kind },
      () => {
        const got = [...counts()].find(([id, n]) => n > (before.get(id) ?? 0));
        if (!got) return `It splits open: ${itemWords(kind)} cracked.`;
        const n = got[1] - (before.get(got[0]) ?? 0);
        return `It splits open: ${itemWords(got[0])}${n > 1 ? ` x${n}` : ""}.`;
      },
      "mine.geode",
    );
  }

  private collect(): void {
    const order = orderOf(this.state);
    if (!order) return;
    this.act(
      { kind: "smithy-collect" },
      `Your ${TOOL_NAMES[order.tool]} is now ${TIER_NAMES[order.tier]?.toLowerCase()}.`,
      "ui.confirm",
    );
  }

  /** Hand a tool over for its next grade, or collect it (note 44). */
  private toolRows(): CounterRow[] {
    const g = this.state;
    const order = orderOf(g);
    const rows: CounterRow[] = [];
    if (order) {
      const ready = orderReady(g);
      const name = graded(order.tool, order.tier);
      rows.push({
        name: ready ? `Collect: ${name.toLowerCase()}` : name,
        icon: toolTierKey(TOOL_ICONS[order.tool], order.tier),
        ...(ready ? {} : { why: `Ready on day ${order.readyDay}` }),
        about: ready
          ? "It is done. Take it back."
          : "The smith has it on the anvil. One tool at a time.",
        run: () =>
          ready
            ? this.collect()
            : this.refuse(`It will be ready on day ${order.readyDay}.`),
      });
    }
    for (const tool of UPGRADABLE) {
      if (order?.tool === tool) continue;
      const tier = g.toolTiers[tool];
      const coin = upgradeCost(tier);
      const bar = upgradeBar(tier);
      const best = coin === undefined || bar === undefined;
      const next = best ? tier : tier + 1;
      const run = () =>
        this.act(
          { kind: "smithy-tool", tool },
          "It will be ready in two days.",
        );
      const icon = toolTierKey(TOOL_ICONS[tool], next);
      if (best)
        rows.push({
          name: graded(tool, tier),
          icon,
          why: "The best there is",
          about: `Your ${TOOL_NAMES[tool]} cannot be made any better.`,
          run,
        });
      else
        rows.push({
          name: graded(tool, next),
          icon,
          coin,
          goods: [{ id: bar, n: UPGRADE_BARS }],
          ...(order ? { why: "Smith is busy" } : {}),
          about: `Hand over your ${graded(tool, tier).toLowerCase()} and get it back better in ${UPGRADE_DAYS} days.`,
          run,
        });
    }
    return rows;
  }
}
