// A guest's heart event must reach the host (note 53: each player has their own friendship and events):
// the scene runs on the guest's copy, and the host's next record of that guest would otherwise undo it.
import { describe, expect, it } from "vitest";
import { newGame, serialize } from "../src/core/save";
import { HEART } from "../src/core/friendship";
import { eventById, finishRun } from "../src/core/heartevents";
import { savePlayer } from "../src/core/players";
import type { Intent } from "../src/core/protocol";
import { applyScreenIntent } from "../src/core/screenintents";
import type { GuestClient } from "../src/net/client";
import { GuestSession } from "../src/net/session";

const ID = "alder-store-6"; // gives 5 mixed seed, 9:00 to 13:00
const HAT_ID = "alder-burrow-garden-2"; // an earlier one of the same person

function mk() {
  const h = newGame("standard", "separate");
  const rec = h.players.add("p2", 500);
  h.day.clock.day = 11;
  h.day.clock.minutes = 600;
  rec.friendship.meet("alder");
  rec.friendship.award("alder", 6 * HEART);
  // The earlier ones of Alder are behind them, so this one is not held back.
  for (const id of [HAT_ID, "alder-burrow-garden-4"])
    rec.heartEvents.mark(id, 1);
  const client = { id: "p2", farm: serialize(h) } as unknown as GuestClient;
  const g = new GuestSession(client).loadFarm()!;
  return { h, rec, g, client };
}
const send = (h: ReturnType<typeof mk>["h"], intent: Intent) =>
  applyScreenIntent(h, "p2", intent);
const seed = (inv: { count(id: string): number }) => inv.count("mixed-seed");

describe("a guest's heart event", () => {
  it("is lost at the host's next record when it only runs on the guest's copy", () => {
    const { rec, g, client } = mk();
    finishRun(g, eventById(ID)!, 11, false);
    expect([g.heartEvents.seen(ID), seed(g.inventory)]).toEqual([true, 5]);
    client.onMessage!({ t: "player", id: "p2", rec: savePlayer(rec) });
    expect([g.heartEvents.seen(ID), seed(g.inventory)]).toEqual([false, 0]);
  });

  it("is recorded and paid on the host as that guest, once, and stays on the guest", () => {
    const { h, rec, g, client } = mk();
    finishRun(g, eventById(ID)!, 11, false);
    expect(send(h, { kind: "heart-event", id: ID })).toBeUndefined();
    expect([rec.heartEvents.seen(ID), seed(rec.inventory)]).toEqual([true, 5]);
    expect([h.heartEvents.seen(ID), seed(h.inventory)]).toEqual([false, 0]);
    // The guest's copy applies the same intent again: nothing is given twice.
    applyScreenIntent(g, "p2", { kind: "heart-event", id: ID });
    expect(seed(g.inventory)).toBe(5);
    client.onMessage!({ t: "player", id: "p2", rec: savePlayer(rec) });
    expect([g.heartEvents.seen(ID), seed(g.inventory)]).toEqual([true, 5]);
    expect(send(h, { kind: "heart-event", id: ID })).toBeTypeOf("string");
    expect(seed(rec.inventory)).toBe(5);
  });

  it("is posted to the guest when their pack is full", () => {
    const { h, rec } = mk();
    for (let n = 0; rec.inventory.add(`filler-${n}`); n++);
    expect(send(h, { kind: "heart-event", id: ID })).toBeUndefined();
    const post = (m: typeof rec.mail) => JSON.stringify(m.save());
    expect(post(rec.mail)).toContain(`${ID}-gift`);
    expect(post(h.mail)).not.toContain(`${ID}-gift`);
  });

  it("is refused when it is not one, not due, or too early in the day", () => {
    const { h, rec } = mk();
    const no = (id: unknown) =>
      expect(send(h, { kind: "heart-event", id })).toBeTypeOf("string");
    no(undefined);
    no("nothing");
    no("wedding-alder");
    no("alder-store-8"); // hearts not reached
    h.day.clock.minutes = 480;
    no(ID); // before its window opens
    h.day.clock.minutes = 600;
    rec.heartEvents.mark("aldreth-inn-6", 11); // one a day
    no(ID);
    expect(seed(rec.inventory)).toBe(0);
  });

  it("is taken when the clock ran past the window while the guest watched", () => {
    const { h } = mk();
    h.day.clock.minutes = 800;
    expect(send(h, { kind: "heart-event", id: ID })).toBeUndefined();
  });
});
