import { describe, expect, it } from "vitest";
import { Inventory, STACK_SIZE } from "../src/core/inventory";
import { BOOTS, Equipment, RINGS } from "../src/core/equipment";
import {
  takeOff,
  wearFromPack,
  wearInSlot,
  moveStack,
  dropOnTrash,
  dropStack,
  needsTrashConfirm,
  sortPack,
  splitStack,
  trashSlot,
} from "../src/core/packmenu";

const inv = (...stacks: ([string, number] | null)[]): Inventory => {
  const i = new Inventory();
  i.load(stacks.map((s) => (s ? { id: s[0], count: s[1] } : null)));
  return i;
};

describe("moveStack", () => {
  it("moves into an empty slot", () => {
    const i = inv(["turnip", 3]);
    expect(moveStack(i, 0, 5)).toBe(true);
    expect(i.slot(0)).toBeUndefined();
    expect(i.slot(5)).toEqual({ id: "turnip", count: 3 });
  });
  it("swaps different items", () => {
    const i = inv(["turnip", 3], ["wood", 7]);
    moveStack(i, 0, 1);
    expect(i.slot(0)).toEqual({ id: "wood", count: 7 });
    expect(i.slot(1)).toEqual({ id: "turnip", count: 3 });
  });
  it("merges the same item and leaves the overflow", () => {
    const i = inv(["wood", 10], ["wood", STACK_SIZE - 4]);
    moveStack(i, 0, 1);
    expect(i.slot(1)?.count).toBe(STACK_SIZE);
    expect(i.slot(0)?.count).toBe(6);
  });
  it("refuses an empty source, the same slot and out of range", () => {
    const i = inv(["wood", 1]);
    expect(moveStack(i, 3, 4)).toBe(false);
    expect(moveStack(i, 0, 0)).toBe(false);
    expect(moveStack(i, 0, 99)).toBe(false);
  });
});

describe("splitStack", () => {
  it("moves half, rounded down", () => {
    const i = inv(["wood", 7]);
    expect(splitStack(i, 0, 1)).toBe(true);
    expect(i.slot(0)?.count).toBe(4);
    expect(i.slot(1)?.count).toBe(3);
  });
  it("adds to the same item and refuses a different one", () => {
    const i = inv(["wood", 4], ["wood", 1], ["stone", 2]);
    splitStack(i, 0, 1);
    expect(i.slot(1)?.count).toBe(3);
    expect(splitStack(i, 0, 2)).toBe(false);
  });
  it("cannot split a single item", () => {
    expect(splitStack(inv(["wood", 1]), 0, 1)).toBe(false);
  });
});

describe("sortPack", () => {
  it("merges stacks and packs to the front", () => {
    const i = inv(["wood", 2], null, ["wood", 3], null, ["stone", 1]);
    expect(sortPack(i)).toBe(true);
    const ids = i.save().filter(Boolean);
    expect(ids).toHaveLength(2);
    expect(i.count("wood")).toBe(5);
    expect(i.slot(0)).toBeDefined();
    expect(i.slot(2)).toBeUndefined();
  });
  it("reports no change on a sorted pack", () => {
    const i = inv(["wood", 2]);
    sortPack(i);
    expect(sortPack(i)).toBe(false);
  });
});

describe("trashSlot", () => {
  it("destroys the stack and returns it", () => {
    const i = inv(["wood", 4]);
    expect(trashSlot(i, 0)).toEqual({ id: "wood", count: 4 });
    expect(i.slot(0)).toBeUndefined();
    expect(trashSlot(i, 0)).toBeUndefined();
  });
  it("asks first for unknown or valuable stacks", () => {
    expect(needsTrashConfirm("no-such-item", 1)).toBe(true);
    expect(needsTrashConfirm("wood", 1)).toBe(false);
  });
});

describe("wearFromPack and takeOff", () => {
  const ringId = RINGS[0]!.id;
  const bootId = BOOTS[0]!.id;
  it("wears a ring into the first free slot", () => {
    const i = inv([ringId, 2]);
    const eq = new Equipment();
    expect(wearFromPack(eq, i, ringId)).toBe("ring");
    expect(wearFromPack(eq, i, ringId)).toBe("ring");
    expect(eq.worn()).toEqual([ringId, ringId]);
    expect(i.count(ringId)).toBe(0);
  });
  it("swaps into slot 1 when both are taken", () => {
    const other = RINGS[1]!.id;
    const i = inv([ringId, 1], [other, 1]);
    const eq = new Equipment();
    eq.wear(i, 0, ringId);
    eq.wear(i, 1, other);
    i.add(ringId, 1);
    expect(wearFromPack(eq, i, ringId)).toBe("ring");
    expect(eq.worn()[0]).toBe(ringId);
  });
  it("wears boots and takes them off", () => {
    const i = inv([bootId, 1]);
    const eq = new Equipment();
    expect(wearFromPack(eq, i, bootId)).toBe("boots");
    expect(eq.wornBoots()).toBe(bootId);
    expect(takeOff(eq, i, "boots")).toBe(true);
    expect(i.count(bootId)).toBe(1);
    expect(takeOff(eq, i, "boots")).toBe(false);
  });
  it("refuses a non-wearable item", () => {
    expect(wearFromPack(new Equipment(), inv(["turnip", 1]), "turnip")).toBe(
      "none",
    );
  });
});

describe("dropOnTrash and dropStack", () => {
  it("trashes cheap stacks, asks for valuable ones, refuses tools", () => {
    const i = inv(["wood", 2], ["tool:hoe", 1], ["no-such-item", 1]);
    expect(dropOnTrash(i, 0, false)).toEqual({
      kind: "trashed",
      id: "wood",
      count: 2,
    });
    expect(dropOnTrash(i, 0, false)).toEqual({ kind: "empty" });
    expect(dropOnTrash(i, 1, true)).toEqual({ kind: "refused" });
    expect(i.slot(1)?.id).toBe("tool:hoe");
    expect(dropOnTrash(i, 2, false)).toEqual({ kind: "confirm" });
    expect(i.slot(2)).not.toBeNull();
    expect(dropOnTrash(i, 2, true).kind).toBe("trashed");
  });
  it("asks first for even a cheap stack when askAlways is set", () => {
    const i = inv(["wood", 2]);
    expect(dropOnTrash(i, 0, false, true)).toEqual({ kind: "confirm" });
    expect(i.slot(0)).not.toBeNull();
    expect(dropOnTrash(i, 0, true, true).kind).toBe("trashed");
  });
  it("drops onto a slot like a move, and outside cancels", () => {
    const i = inv(["wood", 2]);
    expect(dropStack(i, 0, undefined)).toBe(false);
    expect(dropStack(i, 0, 2)).toBe(true);
    expect(i.slot(2)?.id).toBe("wood");
  });
});

describe("wearing in a chosen slot (note 146 G32)", () => {
  it("puts a ring in the ring slot asked for and hands the old one back", () => {
    const eq = new Equipment();
    const inv = new Inventory(12);
    const [a, b] = [RINGS[0]!.id, RINGS[1]!.id];
    inv.add(a, 1);
    inv.add(b, 1);
    expect(wearInSlot(eq, inv, a, 1)).toBe("ring");
    expect(eq.worn()).toEqual([undefined, a]);
    expect(wearInSlot(eq, inv, b, 1)).toBe("ring");
    expect(eq.worn()).toEqual([undefined, b]);
    expect(inv.count(a)).toBe(1);
  });

  it("takes only boots in the boots slot and only rings in a ring slot", () => {
    const eq = new Equipment();
    const inv = new Inventory(12);
    const ring = RINGS[0]!.id;
    const boots = BOOTS[0]!.id;
    inv.add(ring, 1);
    inv.add(boots, 1);
    expect(wearInSlot(eq, inv, ring, "boots")).toBe("none");
    expect(wearInSlot(eq, inv, boots, 0)).toBe("none");
    expect(wearInSlot(eq, inv, boots, "boots")).toBe("boots");
    expect(eq.wornBoots()).toBe(boots);
  });
});
