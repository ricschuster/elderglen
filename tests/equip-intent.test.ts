import { describe, expect, it } from "vitest";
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
