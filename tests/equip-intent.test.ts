import { describe, expect, it } from "vitest";
import { dropOnTrash, handSlot } from "../src/core/packmenu";
import { LOCAL_PLAYER } from "../src/core/players";
import { applyScreenIntent } from "../src/core/screenintents";
import { newGame } from "../src/core/save";

/** Rings and boots go through the host, so a guest's stay on (note 167). */
describe("the equip intent", () => {
  it("wears and takes off on the sender's own body", () => {
    const g = newGame("standard", "separate");
    g.players.add("g2", 0);
    const guest = g.players.get("g2");
    const host = g.players.get(LOCAL_PLAYER);
    guest.inventory.add("small-glow-ring", 1);
    const send = (intent: object) =>
      applyScreenIntent(g, "g2", { kind: "equip", ...intent } as never);
    expect(send({ id: "small-glow-ring" })).toBeUndefined();
    expect(guest.equipment.worn()[0]).toBe("small-glow-ring");
    expect(host.equipment.worn()[0]).toBeUndefined();
    expect(guest.inventory.count("small-glow-ring")).toBe(0);
    expect(send({ slot: 0 })).toBeUndefined();
    expect(guest.inventory.count("small-glow-ring")).toBe(1);
    expect(send({ id: "small-glow-ring", slot: "boots" })).toBe(
      "That cannot be worn.",
    );
    expect(send({ slot: 9 })).toBe("bad equip");
    expect(send({})).toBe("bad equip");
  });
});

/** The Pack's hat, shirt and trousers slots send the same intent (note 169). */
describe("the equip intent for hats and clothes", () => {
  const OLD = "hat:straw-boater";
  const DYED = "hat:straw-boater#210.500.800";

  it("swaps with the pack slot pressed, refuses a wrong slot, takes off", () => {
    const g = newGame("standard", "separate");
    const inv = g.inventory;
    const send = (intent: object) =>
      applyScreenIntent(g, LOCAL_PLAYER, {
        kind: "equip",
        ...intent,
      } as never);
    const slots = () => inv.save().map((s) => s?.id);
    inv.add(OLD, 1);
    inv.add(DYED, 1);
    const first = slots().indexOf(OLD);
    const second = slots().indexOf(DYED);
    expect(send({ id: OLD, slot: "hat", from: first })).toBeUndefined();
    const before = slots();
    expect(send({ id: DYED, slot: "hat", from: second })).toBeUndefined();
    expect(g.wardrobe.wornItem("hat")).toBe(DYED);
    expect(handSlot(inv, before, OLD, second)).toBe(second);
    expect(send({ id: OLD, slot: "shirt", from: second })).toBe(
      "That cannot be worn.",
    );
    expect(send({ id: OLD, slot: 0 })).toBe("That cannot be worn.");
    inv.add("small-glow-ring", 1);
    expect(send({ id: "small-glow-ring", slot: "pants" })).toBe(
      "That cannot be worn.",
    );
    const held = slots();
    expect(send({ slot: "hat" })).toBeUndefined();
    const at = handSlot(inv, held, DYED)!;
    expect(inv.slot(at)?.id).toBe(DYED);
    expect(dropOnTrash(inv, at, false, true).kind).toBe("confirm");
  });

  it("finds nothing to hold when the pack has not changed, as for a guest", () => {
    const g = newGame("standard", "separate");
    g.inventory.add(OLD, 1);
    const before = g.inventory.save().map((s) => s?.id);
    expect(handSlot(g.inventory, before, OLD)).toBeUndefined();
  });

  it("does not ship a hat", () => {
    const g = newGame("standard", "separate");
    g.inventory.add(OLD, 1);
    expect(g.bin.ship(g.inventory, OLD, 1, 1, LOCAL_PLAYER)).toBe(0);
    expect(g.inventory.count(OLD)).toBe(1);
  });
});
