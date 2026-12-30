import { HAT_HOW } from "../core/hats";
import { dateOf } from "../core/calendar";
import {
  buyAtCounter,
  counterName,
  counterOf,
  counterProblem,
  festivalDayToday,
  type CounterEntry,
  type Festival,
} from "../core/festivals";
import { rowWhy, type CounterId } from "../core/shopkeepers";
import { showTokens } from "../core/showing";
import { currentSession } from "../net/session";
import { audio } from "../audio/engine";
import { CounterScene, type CounterRow } from "./CounterScene";
import { entryLook } from "./entry-look";
import { festivalAsk } from "./farm-festival-net";
import { closeWhenDone } from "./guestlive";

/**
 * A festival's counter on the shared shop screen (note 153), opened by `FestivalScene`. It buys
 * nothing. A line paid in show tokens shows the tokens, and they are counted under the purse.
 */
export class FairScene extends CounterScene {
  /** True when the festival screen is waiting underneath (its "Counter" tab). */
  private back = false;

  constructor() {
    super("fair");
  }

  override init(data?: { back?: boolean }): void {
    super.init();
    this.back = data?.back === true;
  }

  create(): void {
    closeWhenDone(this);
    const f = festivalDayToday(this.state.day.clock.day);
    if (!f) return this.close();
    this.openCounter({
      title: f.name,
      keeper: `fair-${f.id}` as CounterId,
      rows: () => this.goods(f),
      ...(f.activity === "showing"
        ? { purseNote: () => `${showTokens(this.state)} tokens` }
        : {}),
    });
  }

  private entries(f: Festival): readonly CounterEntry[] {
    return counterOf(f, dateOf(this.state.day.clock.day).year);
  }

  private goods(f: Festival): CounterRow[] {
    const g = this.state;
    return this.entries(f).map((e): CounterRow => {
      const look = entryLook(this, g, e);
      const problem = counterProblem(g, f, e);
      const lacks = e.tokens ? e.price - showTokens(g) : 0;
      return {
        name: counterName(e),
        ...look,
        ...(e.tokens ? { tokens: e.price } : { coin: e.price }),
        ...(lacks > 0 && /show tokens/.test(problem ?? "")
          ? { why: `${lacks} tokens short` }
          : rowWhy(g, problem, look.about, e.tokens ? 0 : e.price)),
        run: () => this.purchase(f, e),
      };
    });
  }

  private bought(e: CounterEntry): void {
    audio.sfx("money.buy");
    this.say(`You buy the ${counterName(e)}.${e.hat ? ` ${HAT_HOW}` : ""}`);
  }

  private purchase(f: Festival, e: CounterEntry): void {
    const net = currentSession();
    if (net) {
      const entry = this.entries(f).indexOf(e);
      festivalAsk(net, { kind: "festival-buy", entry }, (why) => {
        // A moment later, when the host's answer has reached this copy.
        this.time.delayedCall(200, () =>
          why === undefined ? this.bought(e) : this.refuse(why),
        );
      });
      return;
    }
    const why = counterProblem(this.state, f, e);
    if (why === undefined && buyAtCounter(this.state, f, e))
      return this.bought(e);
    this.refuse(why ?? "");
  }

  protected override close(): void {
    this.scene.stop();
    this.scene.resume(this.back ? "festival" : "farm");
  }
}
