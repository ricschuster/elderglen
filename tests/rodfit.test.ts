import { describe, expect, it } from "vitest";
import "../src/core/items";
import { rodById } from "../src/core/fishing";
import { Inventory, STACK_SIZE } from "../src/core/inventory";
import { sortPack } from "../src/core/packmenu";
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

  it("changes a worn lure for a fresh one of its kind, in the same place", () => {
    const t = new Tackle();
    const inv = pack(["glint-lure", 2]);
    t.rig(heron.id).lures = [
      { id: "glint-lure", left: 3 },
      { id: "moth-lure", left: LURE_CASTS },
    ];
    expect(fitFromSlot(t, inv, heron, 0).kind).toBe("done");
    expect(t.rig(heron.id).lures).toEqual([
      { id: "glint-lure", left: LURE_CASTS },
      { id: "moth-lure", left: LURE_CASTS },
    ]);
    expect(inv.count("glint-lure")).toBe(1);
    expect(inv.count("glint-lure#3")).toBe(1);
  });

  it("refuses the same lure with the same casts left", () => {
    const t = new Tackle();
    const inv = pack(["glint-lure#3", 1]);
    t.rig(heron.id).lures = [{ id: "glint-lure", left: 3 }];
    expect(fitFromSlot(t, inv, heron, 0)).toEqual({
      kind: "no",
      why: "A Glint Lure is on that rod already.",
    });
    expect(inv.slot(0)).toEqual({ id: "glint-lure#3", count: 1 });
  });

  it("keeps both lures of a kind when the worn one has no room", () => {
    const t = new Tackle();
    const inv = fill(pack(["glint-lure", 2]));
    t.rig(heron.id).lures = [{ id: "glint-lure", left: 3 }];
    const before = JSON.stringify([inv.save(), t.save()]);
    expect(fitFromSlot(t, inv, heron, 0).kind).toBe("no");
    expect(JSON.stringify([inv.save(), t.save()])).toBe(before);
  });

  it("changes nothing when what comes off has no room", () => {
    const t = new Tackle();
    const inv = fill(pack(["moth-lure", 2]));
    t.rig(heron.id).lures = [{ id: "glint-lure", left: LURE_CASTS }];
    const before = JSON.stringify([inv.save(), t.save()]);
    expect(fitFromSlot(t, inv, heron, 0).kind).toBe("no");
    expect(JSON.stringify([inv.save(), t.save()])).toBe(before);
  });

  it("swaps a used lure for a new one with no question, and fits it again", () => {
    const t = new Tackle();
    const inv = pack(["moth-lure", 1]);
    t.rig(heron.id).lures = [{ id: "glint-lure", left: 7 }];
    expect(fitFromSlot(t, inv, heron, 0).kind).toBe("done");
    expect(inv.slot(0)).toEqual({ id: "glint-lure#7", count: 1 });
    expect(onRod(t, heron.id)).toEqual(["moth-lure"]);
    expect(fitFromSlot(t, inv, heron, 0).kind).toBe("done");
    expect(t.rig(heron.id).lures).toEqual([{ id: "glint-lure", left: 7 }]);
    expect(inv.slot(0)).toEqual({ id: "moth-lure", count: 1 });
  });

  it("keeps a used lure on the rod when the pack is full", () => {
    const t = new Tackle();
    const inv = fill(pack());
    t.rig(heron.id).lures = [{ id: "glint-lure", left: 7 }];
    expect(takeOffRig(t, inv, heron)).toEqual({
      kind: "no",
      why: "No room in the backpack for the lure.",
    });
    expect(t.rig(heron.id).lures).toEqual([{ id: "glint-lure", left: 7 }]);
  });

  it("puts one used lure in a slot, apart from others", () => {
    const t = new Tackle();
    const inv = pack(["glint-lure", 1]);
    for (let i = 0; i < 2; i++) {
      t.rig(heron.id).lures = [{ id: "glint-lure", left: 7 }];
      expect(takeOffRig(t, inv, heron)?.kind).toBe("done");
    }
    expect(inv.save().slice(0, 3)).toEqual([
      { id: "glint-lure", count: 1 },
      { id: "glint-lure#7", count: 1 },
      { id: "glint-lure#7", count: 1 },
    ]);
    sortPack(inv);
    expect(inv.count("glint-lure#7")).toBe(2);
    expect(inv.save().filter((x) => x?.id === "glint-lure#7")).toHaveLength(2);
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
