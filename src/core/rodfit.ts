import { rodById, type RodDef } from "./fishing";
import type { Inventory } from "./inventory";
import {
  baitById,
  equipBait,
  equipLure,
  LURE_CASTS,
  lureById,
  removeBait,
  removeLure,
  type Rig,
  type Tackle,
} from "./tackle";

/**
 * Bait and lures on a rod from the Pack (note 168, ruling 3). A held stack goes
 * on the rod and what it pushes off comes back. All or nothing: on a refusal the
 * pack and the rig stay as they were. A worn lure is thrown away when it comes
 * off (`removeLure`), so the first press asks. Pure rules, no Phaser.
 */
export type RigResult =
  | { kind: "done"; said: string }
  | { kind: "ask"; why: string }
  | { kind: "no"; why: string };

export const isTackle = (id: string) => !!(baitById(id) || lureById(id));

const nameOf = (id: string) => (baitById(id) ?? lureById(id))?.name ?? id;

/** What a take off would move next: the last lure, then the bait. */
export function lastOnRod(t: Tackle, rodId: string): string | undefined {
  if (!rodById(rodId)) return undefined;
  const rig = t.rig(rodId);
  const id = rig.lures.at(-1)?.id ?? rig.bait?.id;
  return id === undefined ? undefined : nameOf(id);
}

/** The small pictures on a rod's cell: the bait, then the lures. */
export function onRod(t: Tackle, rodId: string): string[] {
  if (!rodById(rodId)) return [];
  const rig = t.rig(rodId);
  return [...(rig.bait ? [rig.bait.id] : []), ...rig.lures.map((l) => l.id)];
}

/** The tooltip lines of a rod: the bait with its count and each lure with its casts left. */
export function rigLines(t: Tackle, rodId: string): string[] {
  const rod = rodById(rodId);
  if (!rod) return [];
  if (!rod.bait) return ["Takes no bait or lures."];
  const rig = t.rig(rodId);
  const lines = [
    rig.bait ? `${nameOf(rig.bait.id)} x${rig.bait.count}` : "No bait.",
    ...rig.lures.map((l) => `${nameOf(l.id)}: ${l.left} casts left`),
  ];
  if (rod.lures > rig.lures.length)
    lines.push(rig.lures.length ? "Room for one more lure." : "No lure.");
  return lines;
}

/** Run `change` on the pack and the rig, and put both back if it gives a reason. */
function whole(
  t: Tackle,
  inv: Inventory,
  rod: RodDef,
  change: (rig: Rig) => string | undefined,
): string | undefined {
  const rig = t.rig(rod.id);
  const slots = inv.save();
  const bait = rig.bait && { ...rig.bait };
  const lures = rig.lures.map((l) => ({ ...l }));
  const why = change(rig);
  if (why !== undefined) {
    inv.load(slots, true);
    rig.bait = bait;
    rig.lures = lures;
  }
  return why;
}

/** Put what came off into the slot the new one left, else wherever it fits. */
function giveBack(
  inv: Inventory,
  from: number,
  id: string,
  n: number,
): boolean {
  if (inv.slot(from)) return inv.add(id, n);
  const slots = inv.save();
  slots[from] = { id, count: n };
  inv.load(slots, true);
  return true;
}

const NO_ROOM = "No room in the backpack for what is on the rod.";

const thrown = (slot: { id: string; left: number }) =>
  `The ${nameOf(slot.id)} is worn (${slot.left} casts left) and would be thrown away.`;

/** Fit the bait or lure held in pack slot `from` to a rod. */
export function fitFromSlot(
  t: Tackle,
  inv: Inventory,
  rod: RodDef,
  from: number,
  confirmed = false,
): RigResult {
  const id = inv.slot(from)?.id;
  if (id === undefined || !isTackle(id))
    return { kind: "no", why: "That does not go on a rod." };
  if (!rod.bait)
    return { kind: "no", why: `The ${rod.name} takes no bait or lures.` };
  const bait = baitById(id);
  if (!bait && rod.lures === 0)
    return { kind: "no", why: `The ${rod.name} has no room for a lure.` };
  const rig = t.rig(rod.id);
  if (!bait && rig.lures.some((l) => l.id === id))
    return { kind: "no", why: `A ${nameOf(id)} is on that rod already.` };
  const full = !bait && rig.lures.length >= rod.lures;
  const off = full ? rig.lures.at(-1) : undefined;
  if (off && off.left < LURE_CASTS && !confirmed)
    return { kind: "ask", why: `${thrown(off)} Do it again to swap.` };
  let came: string | undefined;
  const why = whole(t, inv, rod, (r) => {
    if (bait) {
      const old = r.bait && r.bait.id !== id ? r.bait : undefined;
      if (old) r.bait = undefined;
      const no = equipBait(t, inv, rod, id);
      if (no !== undefined) return no;
      if (!old) return undefined;
      came = `${nameOf(old.id)} came back.`;
      return giveBack(inv, from, old.id, old.count) ? undefined : NO_ROOM;
    }
    const old = full ? r.lures.pop() : undefined;
    // The one held, not the first of its kind in the pack.
    const held = inv.slot(from)!;
    const slots = inv.save();
    slots[from] = held.count > 1 ? { id, count: held.count - 1 } : null;
    const no = equipLure(t, inv, rod, id);
    if (no !== undefined) return no;
    inv.load(slots, true);
    if (!old) return undefined;
    if (old.left < LURE_CASTS) {
      came = `The worn ${nameOf(old.id)} was thrown away.`;
      return undefined;
    }
    came = `${nameOf(old.id)} came back.`;
    return giveBack(inv, from, old.id, 1) ? undefined : NO_ROOM;
  });
  if (why !== undefined) return { kind: "no", why };
  const sea = bait?.sea ? "It helps at sea only." : undefined;
  return {
    kind: "done",
    said: [`${nameOf(id)} is on the ${rod.name}.`, sea, came]
      .filter(Boolean)
      .join(" "),
  };
}

/** Take the last lure off a rod, or the bait when no lure is on. */
export function takeOffRig(
  t: Tackle,
  inv: Inventory,
  rod: RodDef,
  confirmed = false,
): RigResult | undefined {
  const rig = t.rig(rod.id);
  const lure = rig.lures.at(-1);
  if (!lure && !rig.bait) return undefined;
  if (lure && lure.left < LURE_CASTS && !confirmed)
    return { kind: "ask", why: `${thrown(lure)} Do it again to take it off.` };
  const name = nameOf(lure?.id ?? rig.bait!.id);
  const why = lure
    ? removeLure(t, inv, rod, rig.lures.length - 1)
    : removeBait(t, inv, rod);
  if (why !== undefined) return { kind: "no", why };
  return {
    kind: "done",
    said:
      lure && lure.left < LURE_CASTS
        ? `The worn ${name} was thrown away.`
        : `${name} came off the ${rod.name}.`,
  };
}
