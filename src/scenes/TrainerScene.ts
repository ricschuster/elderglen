import {
  SHOP_RINGS,
  STARTERS,
  buyBack,
  buyRing,
  recoveryFee,
  ringLocked,
  takeKept,
  takeStarter,
} from "../core/combat";
import { itemById } from "../core/items";
import { CounterScene, type CounterRow } from "./CounterScene";
import type { FarmScene } from "./FarmScene";

/** What each family feels like, in the trainer's placeholder words (note 22). */
const FAMILY_TALK = {
  blade: "A quick short arc. Good for everything.",
  club: "Slow and wide. It hits several at once.",
  sling: "Pebbles, soft and from afar.",
} as const;

/**
 * The trainer at the mine entrance (notes 22 and 153): she hands over the first
 * weapon free and teaches the three families on request, keeps what did not fit,
 * sells rings and sells lost things back. All of it is rows of the shared shop
 * screen. The farm is paused behind it.
 */
export class TrainerScene extends CounterScene {
  constructor() {
    super("trainer");
  }

  create(): void {
    this.openCounter({
      title: "The trainer",
      keeper: "trainer",
      rows: () => this.trainerRows(),
    });
    if (!this.state.combat.trainerMet)
      this.say(
        "Fighting is a choice here. Nobody has to. The dummy never hits back.",
      );
  }

  /** Say what happened, or why not. */
  private told(problem: string | undefined, done: string): void {
    if (problem) this.refuse(problem);
    else this.say(done);
  }

  private trainerRows(): CounterRow[] {
    const g = this.state;
    const named = (l: { id: string; count: number }) =>
      `${l.count} ${itemById(l.id)?.name ?? l.id}`;
    const starters = STARTERS.map((w): CounterRow => ({
      name: w.name,
      item: w.id,
      note: "free",
      ...(g.inventory.count(w.id) > 0 ? { why: "You have one" } : {}),
      about: `${w.name}: ${FAMILY_TALK[w.family]}`,
      stats: [{ mark: "damage", value: w.damage }],
      run: () => this.take(w.id, w.name),
    }));
    const kept = g.combat.kept.map((l, i): CounterRow => ({
      name: named(l),
      item: l.id,
      note: "yours",
      ...(g.inventory.room(l.id) < l.count ? { why: "No room" } : {}),
      about: "Yours. She keeps it for you.",
      run: () => this.told(takeKept(g, i), "You have it back."),
    }));
    const rings = SHOP_RINGS.map((r): CounterRow => {
      const locked = ringLocked(g, r);
      return {
        name: r.name,
        item: r.id,
        coin: r.shop?.price ?? 0,
        ...(locked ? { why: locked.replace(/\.$/, "") } : {}),
        about: r.name,
        ...(r.defense
          ? { stats: [{ mark: "shield" as const, value: r.defense }] }
          : {}),
        run: () =>
          this.told(buyRing(g, r.id), `You take the ${r.name.toLowerCase()}.`),
      };
    });
    const found = g.combat.counter.map((l, i): CounterRow => ({
      name: named(l),
      item: l.id,
      coin: recoveryFee(l),
      about: "Lost in the mine. Buy one back and the rest stay lost.",
      run: () => this.told(buyBack(g, i), "She slides it across the counter."),
    }));
    return [...starters, ...kept, ...rings, ...found];
  }

  private take(id: string, name: string): void {
    const g = this.state;
    const minded = g.combat.kept.length;
    const problem = takeStarter(g, id);
    const left = g.combat.kept[minded];
    // It went to the second row unseen, with the hoe still in hand (note 148, player m9).
    if (!problem) (this.scene.get("farm") as FarmScene).holdItem(id);
    this.told(
      problem,
      `You hold the ${name.toLowerCase()} in your hand.${
        left
          ? ` Your backpack was full: Maren keeps your ${itemById(left.id)?.name ?? left.id} for you.`
          : ""
      }`,
    );
  }
}
