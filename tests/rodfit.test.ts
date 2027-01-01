import { describe, expect, it } from "vitest";
import "../src/core/items";
import { rodById } from "../src/core/fishing";
import { Inventory, STACK_SIZE } from "../src/core/inventory";
import { fitFromSlot, onRod, rigLines, takeOffRig } from "../src/core/rodfit";
import { LURE_CASTS, Tackle } from "../src/core/tackle";

const heron = rodById("heron-rod")!;
const hazel = rodById("hazel-rod")!;
const pole = rodById("reed-pole")!;

function pack(...stacks: [string, number][]): Inventory {
  const inv = new Inventory(12);
  inv.load(stacks.map(([id, count]) => ({ id, count })));
  return inv;
}
/** Fill every free slot with its own full stack. */
function fill(inv: Inventory): Inventory {
  const slots = inv.save();
  inv.load(slots.map((s) => s ?? { id: "wood", count: STACK_SIZE }));
  return inv;
}

describe("fitting a rod from the pack", () => {
  it("fits bait and swaps it into the held slot, a full pack included", () => {
    const t = new Tackle();
    const inv = fill(pack(["plain-bait", 20], ["fine-bait", 5]));
    expect(fitFromSlot(t, inv, hazel, 0).kind).toBe("done");
    expect(t.rig(hazel.id).bait).toEqual({ id: "plain-bait", count: 20 });
    expect(inv.slot(0)).toBeUndefined();
    inv.add("wood", STACK_SIZE);
    expect(fitFromSlot(t, inv, hazel, 1).kind).toBe("done");
    expect(t.rig(hazel.id).bait).toEqual({ id: "fine-bait", count: 5 });
    expect(inv.slot(1)).toEqual({ id: "plain-bait", count: 20 });
  });

  it("adds the same bait to the line", () => {
    const t = new Tackle();
    const inv = pack(["plain-bait", 3]);
    t.rig(hazel.id).bait = { id: "plain-bait", count: 4 };
    fitFromSlot(t, inv, hazel, 0);
    expect(t.rig(hazel.id).bait?.count).toBe(7);
    expect(inv.count("plain-bait")).toBe(0);
  });

  it("swaps an unused lure in a full pack", () => {
    const t = new Tackle();
    const inv = fill(pack(["glint-lure", 1], ["moth-lure", 1]));
    fitFromSlot(t, inv, heron, 0);
    inv.add("wood", STACK_SIZE);
    expect(fitFromSlot(t, inv, heron, 1).kind).toBe("done");
    expect(onRod(t, heron.id)).toEqual(["moth-lure"]);
    expect(inv.slot(1)).toEqual({ id: "glint-lure", count: 1 });
    expect(inv.count("moth-lure")).toBe(0);
  });

  it("changes nothing when what comes off has no room", () => {
    const t = new Tackle();
    const inv = fill(pack(["moth-lure", 2]));
    t.rig(heron.id).lures = [{ id: "glint-lure", left: LURE_CASTS }];
    const before = JSON.stringify([inv.save(), t.save()]);
    expect(fitFromSlot(t, inv, heron, 0).kind).toBe("no");
    expect(JSON.stringify([inv.save(), t.save()])).toBe(before);
  });

  it("asks before a worn lure is thrown away", () => {
    const t = new Tackle();
    const inv = pack(["moth-lure", 1]);
    t.rig(heron.id).lures = [{ id: "glint-lure", left: 7 }];
    expect(fitFromSlot(t, inv, heron, 0).kind).toBe("ask");
    expect(takeOffRig(t, inv, heron)?.kind).toBe("ask");
    expect(inv.count("moth-lure")).toBe(1);
    expect(fitFromSlot(t, inv, heron, 0, true).kind).toBe("done");
    expect(inv.count("glint-lure")).toBe(0);
    expect(onRod(t, heron.id)).toEqual(["moth-lure"]);
  });

  it("says when a rod has no room for it", () => {
    const t = new Tackle();
    const inv = pack(["plain-bait", 2], ["moth-lure", 1]);
    expect(fitFromSlot(t, inv, pole, 0)).toEqual({
      kind: "no",
      why: "The Reed Pole takes no bait or lures.",
    });
    expect(fitFromSlot(t, inv, hazel, 1)).toEqual({
      kind: "no",
      why: "The Hazel Rod has no room for a lure.",
    });
    expect(inv.count("plain-bait") + inv.count("moth-lure")).toBe(3);
  });

  it("takes off the lure, then the bait, and stays put when full", () => {
    const t = new Tackle();
    const inv = pack();
    t.rig(heron.id).bait = { id: "plain-bait", count: 9 };
    t.rig(heron.id).lures = [{ id: "moth-lure", left: LURE_CASTS }];
    expect(rigLines(t, heron.id)).toEqual([
      "Plain Bait x9",
      "Moth Lure: 20 casts left",
    ]);
    takeOffRig(t, inv, heron);
    expect(inv.count("moth-lure")).toBe(1);
    expect(t.rig(heron.id).bait?.count).toBe(9);
    fill(inv);
    expect(takeOffRig(t, inv, heron)?.kind).toBe("no");
    expect(t.rig(heron.id).bait?.count).toBe(9);
    expect(takeOffRig(t, pack(), heron)?.kind).toBe("done");
    expect(takeOffRig(t, pack(), heron)).toBeUndefined();
  });
});
