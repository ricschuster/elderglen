import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import { bearers } from "../src/core/berrybushes";
import type { Intent } from "../src/core/protocol";
import { Room } from "../src/core/room";
import { GameRoomWorld } from "../src/core/roomworld";
import { deserialize, newGame } from "../src/core/save";
import { applyStatePatch } from "../src/core/statepatch";
import { applyServerMsg } from "../src/net/guestapply";

function mk() {
  const g = newGame("standard", "separate");
  applyStatePatch(g, { season: "spring", dayOfSeason: 16, berries: true });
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
  const stand = (p: string, map: string, tx: number, ty: number) => {
    const ts = maps.get(map).tileSize;
    room.receive(p, {
      t: "pos",
      x: (tx + 0.5) * ts,
      y: (ty + 1) * ts - 2,
      map,
      ts: 0,
    });
  };
  let seq = 1;
  const send = (p: string, intent: Intent): string | undefined => {
    const n = seq++;
    room.receive(p, { t: "intent", seq: n, intent });
    let reason: string | undefined;
    guests.forEach((q, i) => {
      for (const m of room.drain(q)) {
        applyServerMsg(copies[i]!, m);
        if (q === p && m.t === "rejected" && m.seq === n) reason = m.reason;
      }
    });
    return reason;
  };
  return { g, copies, stand, send, ann: guests[0]!, bo: guests[1]! };
}

describe("a guest and a berry bush (note 152)", () => {
  for (const map of ["hearthwell", "forest"])
    it(`goes to whoever shakes it first, on every copy (${map})`, () => {
      const t = mk();
      const { x, y } = bearers(map)[0]!;
      const shake: Intent = { kind: "bush-shake", map, x, y };
      t.stand(t.ann, map, x, y + 1);
      t.stand(t.bo, map, x, y + 1);
      expect(t.send(t.ann, shake)).toBeUndefined();
      for (const s of [t.g, ...t.copies])
        expect(s.berries.has(map, x, y)).toBe(false);
      expect(t.send(t.bo, shake)).toBe("nothing here");
      expect(t.g.players.get(t.ann)!.inventory.count("salmonberry")).toBe(1);
      expect(t.g.players.get(t.bo)!.inventory.count("salmonberry")).toBe(0);
    });

  it("is refused from afar, from another map and with bad values", () => {
    const t = mk();
    const { x, y } = bearers("hearthwell")[0]!;
    const shake: Intent = { kind: "bush-shake", map: "hearthwell", x, y };
    t.stand(t.ann, "hearthwell", x, y + 6);
    expect(t.send(t.ann, shake)).toBe("Too far away.");
    t.stand(t.ann, "forest", x, y + 1);
    expect(t.send(t.ann, shake)).toBe("Too far away.");
    t.stand(t.ann, "hearthwell", x, y + 1);
    expect(t.send(t.ann, { ...shake, x: "1" })).toBe("bad bush-shake");
    expect(t.g.berries.has("hearthwell", x, y)).toBe(true);
  });
});
