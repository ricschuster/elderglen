import { HAT_HOW } from "../core/hats";
import { counterName, type CounterEntry } from "../core/festivals";
import { claimHotDrink, drinkProblem } from "../core/marketpier";
import {
  buyAtStall,
  marketClosedLine,
  marketProblem,
  marketStock,
  stallName,
  type Stall,
} from "../core/nightmarket";
import { briefWhy, rowWhy, type CounterId } from "../core/shopkeepers";
import { currentSession, GuestSession } from "../net/session";
import { audio } from "../audio/engine";
import { CounterScene, type CounterRow } from "./CounterScene";
import { festivalAsk } from "./farm-festival-net";
import { closeWhenDone } from "./guestlive";
import { entryLook } from "./entry-look";

/**
 * One Winter Night Market stall (note 14), opened from a `market-stall` service on the Hearthwell
 * square, on the shared shop screen (note 153): before 17:00 and after midnight the goods are
 * faded, otherwise the evening's stock. It buys nothing. Rules live in `core/nightmarket.ts`.
 */
export interface MarketData {
  stall: Stall;
}

const KEEPERS: Record<Stall, CounterId> = {
  lantern: "market-lantern",
  curio: "market-curio",
  trader: "trader",
  hatmaker: "market-hats",
};

export class MarketScene extends CounterScene {
  private stall: Stall = "lantern";

  constructor() {
    super("market");
  }

  override init(data?: MarketData): void {
    super.init();
    this.stall = data?.stall ?? "lantern";
  }

  create(): void {
    closeWhenDone(this);
    this.openCounter({
      title: stallName(this.stall),
      keeper: KEEPERS[this.stall],
      rows: () => this.goods(),
    });
    const closed = marketClosedLine(
      this.state.day.clock.day,
      this.state.day.clock.minutes,
    );
    if (closed) this.say(closed);
  }

  private goods(): CounterRow[] {
    const g = this.state;
    const day = g.day.clock.day;
    const drink: CounterRow[] = [];
    if (this.stall === "trader") {
      const problem = drinkProblem(g);
      const why = problem && (briefWhy(problem) ?? "Not now");
      drink.push({
        name: "Hot drink",
        item: "herb-tea",
        note: "free",
        ...(why ? { why } : {}),
        about: problem ?? "Free, once an evening.",
        run: () => this.drink(),
      });
    }
    const rows = marketStock(this.stall, day).map((e): CounterRow => {
      const look = entryLook(this, g, e);
      return {
        name: counterName(e),
        ...look,
        coin: e.price,
        ...rowWhy(g, marketProblem(g, this.stall, e), look.about, e.price),
        run: () => this.purchase(e),
      };
    });
    if (drink.length + rows.length > 0) return [...drink, ...rows];
    const empty = marketClosedLine(day, g.day.clock.minutes);
    return [
      {
        name: "Nothing for sale",
        why: "Closed",
        about: empty,
        run: () => this.refuse(empty),
      },
    ];
  }

  private bought(e: CounterEntry): void {
    audio.sfx("money.buy");
    this.say(`You buy the ${counterName(e)}.${e.hat ? ` ${HAT_HOW}` : ""}`);
  }

  private purchase(e: CounterEntry): void {
    const g = this.state;
    const net = currentSession();
    if (net instanceof GuestSession) {
      // The host judges it and the stock is one for the world (note 108).
      const line = marketStock(this.stall, g.day.clock.day).findIndex(
        (s) => JSON.stringify(s) === JSON.stringify(e),
      );
      if (line >= 0)
        net.sendIntent({ kind: "market-buy", stall: this.stall, line });
      return;
    }
    const why = marketProblem(g, this.stall, e);
    if (why === undefined && buyAtStall(g, this.stall, e))
      return this.bought(e);
    this.refuse(why ?? "");
  }

  /** The road trader's free hot drink, once an evening (note 14, attraction 1). */
  private drink(): void {
    // In a session the host gives the drink to this player (their own energy and their own "once", note 111).
    const net = currentSession();
    if (net) {
      festivalAsk(net, { kind: "pier-drink" }, (why) =>
        this.say(why ?? "You take the hot drink."),
      );
      return;
    }
    this.say(claimHotDrink(this.state).line);
  }
}
