// The `creatures` message rows carry state and facing to guests (note 141 C5b); saves do not.
import { describe, expect, it } from "vitest";
import { newCreature, saveCreature } from "../src/core/creatures";
import type { CreatureRow, ServerMsg } from "../src/core/protocol";
import { LOCAL_PLAYER } from "../src/core/players";
import { floorOf } from "../src/core/roommaps";
import { GameRoomWorld } from "../src/core/roomworld";
import { newGame } from "../src/core/save";
import type { Standing } from "../src/core/screens";
import { applyServerMsg } from "../src/net/guestapply";

const fresh = () => newGame("standard", "separate");

/** What a guest's copy holds after being sent one row. */
function received(extra: Record<string, unknown>) {
  const g = fresh();
  const row = {
    ...saveCreature(newCreature(900, "pebbleback", 128, 128)),
    ...extra,
  } as CreatureRow;
  applyServerMsg(g, { t: "creatures", map: "mine-5", rows: [row] });
  return floorOf(g, 5).creatures![0]!;
}

describe("creature rows", () => {
  it("carry the host's wind up state and facing", () => {
    const g = fresh();
    const pos = new Map<string, Standing>();
    const w = new GameRoomWorld(g, {
      random: () => 0.5,
      where: (id) => pos.get(id),
    });
    w.admit("p2", "Ann");
    w.addPlayer("p2", "Ann");
    pos.set("p2", { x: 168, y: 142, map: "mine-5" });
    const c = newCreature(900, "pebbleback", 128, 128);
    c.state = "windup";
    c.t = 5;
    c.face = 1.23456;
    floorOf(g, 5).creatures = [c];
    w.step(100);
    const msg = w
      .takeNotices()
      .map((n) => n.msg)
      .find(
        (m): m is Extract<ServerMsg, { t: "creatures" }> => m.t === "creatures",
      )!;
    expect(msg.rows[0]!.state).toBe("windup");
    expect(msg.rows[0]!.face).toBe(Math.round(c.face * 100) / 100);
  });

  it("reach a guest on the host's own map, unstepped, and are not made for the host alone", () => {
    const g = fresh();
    const pos = new Map<string, Standing>();
    const w = new GameRoomWorld(g, {
      random: () => 0.5,
      where: (id) => pos.get(id),
    });
    w.admit("p2", "Ann");
    w.addPlayer("p2", "Ann");
    pos.set(LOCAL_PLAYER, { x: 200, y: 142, map: "mine-5" });
    const c = newCreature(900, "pebbleback", 128, 128);
    c.state = "windup";
    c.t = 5;
    floorOf(g, 5).creatures = [c];
    const sent = () => w.takeNotices().filter((n) => n.msg.t === "creatures");
    w.step(100);
    expect(sent()).toEqual([]);
    pos.set("p2", { x: 168, y: 142, map: "mine-5" });
    w.step(100);
    const [n] = sent();
    expect(n!.to).toEqual(["p2"]);
    expect((n!.msg as { rows: CreatureRow[] }).rows[0]!.state).toBe("windup");
    // The host's scene steps them, so the room must not step them a second time.
    expect(c.t).toBe(5);
  });

  it("set the state and facing of the guest's copy", () => {
    const c = received({ state: "windup", face: -2.5 });
    expect(c.state).toBe("windup");
    expect(c.face).toBe(-2.5);
  });

  it("fall back when the values are missing, unknown or not finite", () => {
    const def = newCreature(1, "pebbleback", 0, 0);
    for (const extra of [
      {},
      { state: "asleep", face: NaN },
      { state: "toString", face: Infinity },
      { state: 3, face: "1" },
      { state: null, face: null },
    ]) {
      const c = received(extra);
      expect(c.state).toBe("wander");
      expect(c.face).toBe(def.face);
    }
  });

  it("add nothing to a saved creature", () => {
    const c = newCreature(900, "pebbleback", 128, 128);
    c.state = "windup";
    c.face = 1;
    const saved = saveCreature(c);
    expect(saved).not.toHaveProperty("state");
    expect(saved).not.toHaveProperty("face");
  });
});
