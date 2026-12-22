import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import { farmTypeById } from "../src/core/farmtypes";
import { isLitNow, toggleFire } from "../src/core/lights";
import type { Intent, ServerMsg } from "../src/core/protocol";
import { Room } from "../src/core/room";
import { GameRoomWorld } from "../src/core/roomworld";
import { deserialize, newGame, type GameState } from "../src/core/save";
import { applyServerMsg } from "../src/net/guestapply";

const FARM = farmTypeById("standard").map;
const AT = { x: 10, y: 10 };

function mk(id = "campfire", key = "farm", map = FARM) {
  const g = newGame("standard", "separate");
  g.placed.add(key, { ...AT, id });
  // eslint-disable-next-line prefer-const
  let room!: Room;
  const world = new GameRoomWorld(g, {
    random: () => 0.5,
    where: (p) => room.position(p),
  });
  room = new Room(world);
  const guests = [room.join("Ann")!, room.join("Bo")!];
  const copies = guests.map((p) => {
    room.drain(p);
    return deserialize(world.snapshot())!;
  });
  const stand = (p: string, on: string, tx: number, ty: number) => {
    const ts = maps.ids.includes(on) ? maps.get(on).tileSize : 16;
    room.receive(p, {
      t: "pos",
      x: (tx + 0.5) * ts,
      y: (ty + 1) * ts - 2,
      map: on,
      ts: 0,
    });
  };
  /** Each guest copy takes what the host has sent it. */
  const deliver = (): ServerMsg[] =>
    guests.flatMap((p, i) => {
      const out = room.drain(p);
      for (const m of out) applyServerMsg(copies[i]!, m);
      return out;
    });
  let seq = 1;
  const send = (intent: Intent): string | undefined => {
    const n = seq++;
    room.receive(guests[0]!, { t: "intent", seq: n, intent });
    const rej = deliver().find((m) => m.t === "rejected" && m.seq === n);
    return rej?.t === "rejected" ? rej.reason : undefined;
  };
  const set = (lit: unknown, over: Record<string, unknown> = {}) =>
    send({ kind: "fire-set", map, ...AT, lit, ...over });
  stand(guests[0]!, map, AT.x, AT.y + 1);
  const burns = (s: GameState) => {
    const p = s.placed.get(key, AT.x, AT.y)!;
    return isLitNow(s, p, key, true);
  };
  return {
    g,
    world,
    room,
    copies,
    stand,
    deliver,
    set,
    burns,
    ann: guests[0]!,
  };
}

describe("a guest and a campfire or brazier (note 129)", () => {
  it("lights and puts out, and every copy follows", () => {
    for (const id of ["campfire", "wood-brazier", "stone-brazier"]) {
      const t = mk(id);
      expect(t.set(true)).toBeUndefined();
      expect([t.g, ...t.copies].map(t.burns)).toEqual([true, true, true]);
      // Asking for what it already is does not flip it back.
      expect(t.set(true)).toBeUndefined();
      expect([t.g, ...t.copies].map(t.burns)).toEqual([true, true, true]);
      expect(t.set(false)).toBeUndefined();
      expect([t.g, ...t.copies].map(t.burns)).toEqual([false, false, false]);
    }
  });

  it("works in a house", () => {
    const t = mk("stone-brazier", "house-1", "house-1");
    expect(t.set(true)).toBeUndefined();
    expect([t.g, ...t.copies].map(t.burns)).toEqual([true, true, true]);
  });

  it("is refused out of reach, from another map, with no fire there and with bad values", () => {
    const t = mk();
    t.stand(t.ann, FARM, AT.x + 3, AT.y);
    expect(t.set(true)).toBe("Too far away.");
    t.stand(t.ann, "forest", AT.x, AT.y + 1);
    expect(t.set(true)).toBe("Too far away.");
    expect(t.set(true, { map: "forest" })).toBe("nothing to light");
    t.stand(t.ann, FARM, AT.x, AT.y + 1);
    expect(t.set(true, { x: AT.x + 1 })).toBe("nothing to light");
    expect(t.set("yes")).toBe("bad fire-set");
    expect(t.set(true, { x: AT.x + 0.5 })).toBe("bad fire-set");
    expect(t.set(true, { y: "10" })).toBe("bad fire-set");
    expect(t.set(true, { map: 7 })).toBe("bad fire-set");
    expect(t.burns(t.g)).toBe(false);
    const torch = mk("torch");
    expect(torch.set(true)).toBe("nothing to light");
  });

  it("sends the host's own lighting and lifting to the guests", () => {
    const t = mk();
    t.room.tick(1000);
    t.deliver();
    toggleFire(t.g, "farm", AT.x, AT.y);
    t.room.tick(1000);
    t.deliver();
    expect(t.copies.map(t.burns)).toEqual([true, true]);
    t.g.placed.remove("farm", AT.x, AT.y);
    t.room.tick(1000);
    t.deliver();
    expect(t.copies.map((c) => c.placed.get("farm", AT.x, AT.y))).toEqual([
      undefined,
      undefined,
    ]);
  });

  it("sends torches and lamps the host places, swaps and lifts", () => {
    const t = mk("torch");
    const ids = () => t.copies.map((c) => c.placed.get("farm", AT.x, AT.y)?.id);
    const settle = () => {
      t.room.tick(1000);
      t.deliver();
    };
    settle();
    t.g.placed.add("farm", { x: AT.x + 2, y: AT.y, id: "torch" });
    t.g.placed.remove("farm", AT.x, AT.y);
    t.g.placed.add("farm", { ...AT, id: "campfire" });
    settle();
    expect(ids()).toEqual(["campfire", "campfire"]);
    expect(
      t.copies.map((c) => c.placed.get("farm", AT.x + 2, AT.y)?.id),
    ).toEqual(["torch", "torch"]);
    t.g.placed.remove("farm", AT.x, AT.y);
    settle();
    expect(ids()).toEqual([undefined, undefined]);
  });

  it("drops a malformed light row from the host", () => {
    const t = mk();
    applyServerMsg(t.copies[0]!, {
      t: "worldfx",
      map: FARM,
      fx: {
        "g:lights": {
          set: {
            a: { map: "farm", x: 1, y: 1, id: "chest", lit: true },
            b: { map: "farm", x: -1, y: 1, id: "campfire", lit: true },
            c: { map: "farm", x: 2, y: 2, id: "campfire", lit: "yes" },
          },
        },
      },
    });
    const copy = t.copies[0]!;
    expect([...copy.placed.each("farm")].map((p) => p.id)).toEqual([
      "campfire",
    ]);
    expect(t.burns(copy)).toBe(false);
  });
});
