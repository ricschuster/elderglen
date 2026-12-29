import { sellMultiplier } from "../core/professions";
import { itemById } from "../core/items";
import type { Intent } from "../core/protocol";
import { sell } from "../core/shop";
import { keeperShown, type CounterId } from "../core/shopkeepers";
import {
  furnStyle,
  offerIds,
  offerPrice,
  shopBuy,
  type ShopStock,
} from "../core/shopoffers";
import { currentSession, GuestSession } from "../net/session";
import { audio } from "../audio/engine";
import {
  CounterScene,
  type CounterBuys,
  type CounterRow,
  type Sale,
} from "./CounterScene";
import { closeWhenDone } from "./guestlive";

/** The general store and every special counter of its kind, on the shared shop screen (note 153). */

const TITLES: Partial<Record<ShopStock, string>> = {
  fisher: "Fishing gear",
  pin: "Beach stall",
  trader: "Goods off the road",
  rain: "Under the awning",
  hermit: "The hermit's fruit",
  herb: "Herb stall",
};

export class ShopScene extends CounterScene {
  /** The special counter this screen shows, if any. */
  private stockName: ShopStock | undefined;

  constructor() {
    super("shop");
  }

  override init(data?: { stock?: ShopStock }): void {
    super.init();
    this.stockName = data?.stock;
  }

  create(): void {
    closeWhenDone(this);
    const keeper: CounterId = this.stockName ?? "store";
    this.openCounter({
      title: this.title(keeper),
      keeper,
      rows: () => this.goods(),
      buys: this.buying(),
    });
  }

  private title(keeper: CounterId): string {
    if (!furnStyle(this.stockName))
      return (this.stockName && TITLES[this.stockName]) ?? "General store";
    const who = keeperShown(this.state, keeper);
    return who.portrait ? `${who.name}'s furniture corner` : "Furniture corner";
  }

  private goods(): CounterRow[] {
    const g = this.state;
    return offerIds(g, this.stockName).map((id) => ({
      name: itemById(id)!.name,
      item: id,
      have: g.inventory.count(id),
      coin: offerPrice(g, this.stockName, id),
      five: !furnStyle(this.stockName),
      run: (n) => this.buyGood(id, n),
    }));
  }

  /**
   * A guest's buy or sell becomes an intent for the host; the shop redraws when the `applied`
   * comes back. True when this was a guest's click (handled), so the caller stops.
   */
  private guestAsks(intent: Intent): boolean {
    const net = currentSession();
    if (!(net instanceof GuestSession)) return false;
    net.sendIntent(intent);
    return true;
  }

  private buyGood(id: string, n: number): void {
    const g = this.state;
    const stock = this.stockName;
    const price = offerPrice(g, stock, id);
    if (this.guestAsks({ kind: "buy", id, n, stock })) return;
    const refused = shopBuy(g, stock, id, n);
    if (refused !== undefined) return this.refuse(refused);
    audio.sfx("money.buy");
    this.say(
      stock === "hermit"
        ? `Bought an elderfruit for ${price}g and ate it.`
        : `Bought ${itemById(id)!.name}${n > 1 ? ` x${n}` : ""} for ${price * n}g.`,
    );
  }

  private buying(): CounterBuys {
    const g = this.state;
    return {
      takes: (id) => {
        const def = itemById(id);
        return !!def && !def.keep;
      },
      unit: (id) =>
        Math.floor(
          (itemById(id)?.sellPrice ?? 0) * sellMultiplier(g.skills, id),
        ),
      sell: (id, n): Sale => {
        if (this.guestAsks({ kind: "sell", id, n })) return "sent";
        const mult = sellMultiplier(g.skills, id);
        const earned = sell(g.inventory, g, id, n, mult);
        g.cave.addEarnings(earned, g.day.clock.day + 1);
        return { earned };
      },
    };
  }
}
