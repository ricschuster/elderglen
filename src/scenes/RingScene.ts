import { rowWhy } from "../core/shopkeepers";
import { buyRing, RING_GOLD, RING_GOODS, ringProblem } from "../core/stew";
import { CounterScene, type CounterRow } from "./CounterScene";

/**
 * Rosmarin's ring shop (note 113) on the shared shop screen (note 153): the one ring she sells in
 * ring 1, its price in gold and goods shown in parts. It buys nothing.
 */

const ABOUT = "It grows on your farm and takes you to the shore.";

export class RingScene extends CounterScene {
  constructor() {
    super("ring");
  }

  create(): void {
    this.openCounter({
      title: "Rosmarin's rings",
      keeper: "ring",
      rows: () => this.ring(),
    });
  }

  private ring(): CounterRow[] {
    const g = this.state;
    const goods = RING_GOODS.map((r) => ({ id: r.item, n: r.count }));
    return [
      {
        name: "A beach ring",
        item: "cockleshell",
        coin: RING_GOLD,
        goods,
        ...rowWhy(g, ringProblem(g), ABOUT, RING_GOLD, goods),
        run: () => this.buyIt(),
      },
    ];
  }

  private buyIt(): void {
    if (!buyRing(this.state)) return this.refuse(ringProblem(this.state) ?? "");
    this.say("She tips a sackful of something into your pocket.");
    this.time.delayedCall(900, () => this.close());
  }
}
