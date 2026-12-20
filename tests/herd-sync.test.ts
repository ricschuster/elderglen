import { describe, expect, it } from "vitest";
import {
  HerdBuffer,
  MAX_ASK_WAIT_MS,
  MAX_HERD_ROWS,
  blendRows,
  pickRunner,
  validRows,
  type HerdRow,
} from "../src/core/herd-sync";
import { decodeClient, encode } from "../src/core/protocol";
import { Room, type RoomWorld } from "../src/core/room";
import { GameRoomWorld } from "../src/core/roomworld";
import { newGame } from "../src/core/save";
import { farmTypeById } from "../src/core/farmtypes";
import type { Animal } from "../src/core/animals";

const row = (id: number, x: number, y: number, mode = 1): HerdRow => [
  id,
  x,
  y,
  0,
  mode,
  0,
];

describe("pickRunner", () => {
  it("takes the host first, then the lowest number, p2 before p10", () => {
    const at = (...ids: string[]) => ids.map((id) => ({ id, map: "farm" }));
    expect(pickRunner("farm", at("p3", "p1", "p2"))).toBe("p1");
    expect(pickRunner("farm", at("p10", "p3", "p2"))).toBe("p2");
    expect(pickRunner("farm", at("p10", "p9"))).toBe("p9");
  });
  it("counts only players on that map", () => {
    const ps = [
      { id: "p1", map: "coop" },
      { id: "p4", map: "farm" },
      { id: "p2", map: "house" },
    ];
    expect(pickRunner("farm", ps)).toBe("p4");
    expect(pickRunner("barn", ps)).toBeUndefined();
  });
});

describe("rows", () => {
  it("accepts good rows and refuses bad ones", () => {
    expect(validRows([row(1, 10, 20), row(2, 5.5, 6.5, 2)])).toBe(true);
    // The farmstead's yard cows have negative ids and ride on the forest map (note 140 A5).
    expect(validRows([row(-101, 1536, 367), row(-102, 1600, 400)])).toBe(true);
    expect(validRows([[1, NaN, 2, 0, 0, 0]])).toBe(false);
    expect(validRows([[1, 1, 2, 4, 0, 0]])).toBe(false);
    expect(validRows([[1, 1, 2, 0, 3, 0]])).toBe(false);
    expect(validRows([[1, 1, 2, 0, 0, 2]])).toBe(false);
    expect(validRows([[1.5, 1, 2, 0, 0, 0]])).toBe(false);
    expect(validRows([row(1, 1, 1), row(1, 2, 2)])).toBe(false);
    expect(validRows("rows")).toBe(false);
    const many = Array.from({ length: MAX_HERD_ROWS + 1 }, (_, i) =>
      row(i, 0, 0),
    );
    expect(validRows(many)).toBe(false);
    expect(validRows(many.slice(1))).toBe(true);
  });

  it("is checked by decodeClient, and a long wait is capped", () => {
    const good = encode({ t: "herd", map: "farm", rows: [row(1, 1, 1)] });
    expect(decodeClient(good)?.t).toBe("herd");
    expect(
      decodeClient('{"t":"herd","map":"farm","rows":[[1,"a",1,0,0,0]]}'),
    ).toBeUndefined();
    expect(decodeClient('{"t":"herd","rows":[]}')).toBeUndefined();
    const ask = decodeClient(
      '{"t":"herdask","map":"farm","ask":{"kind":"wait","id":3,"ms":99999}}',
    );
    expect(ask).toMatchObject({ ask: { ms: MAX_ASK_WAIT_MS } });
    expect(
      decodeClient('{"t":"herdask","map":"farm","ask":{"kind":"zap","id":3}}'),
    ).toBeUndefined();
    expect(
      decodeClient(
        '{"t":"herdask","map":"farm","ask":{"kind":"aside","id":3,"x":1.5,"y":2}}',
      ),
    ).toBeUndefined();
  });
});

describe("blend", () => {
  it("moves between two snapshots, keeps the newer look, and does not blend a jump", () => {
    const a = [row(1, 0, 0, 1)];
    const b = [row(1, 10, 20, 2)];
    const mid = blendRows(a, b, 0.5)[0]!;
    expect(mid.slice(0, 3)).toEqual([1, 5, 10]);
    expect(mid[4]).toBe(2);
    expect(blendRows(a, [row(1, 500, 0)], 0.5)[0]![1]).toBe(500);
    // An animal only in the newer snapshot is taken as it is.
    expect(blendRows(a, [row(7, 3, 3)], 0.5)).toEqual([row(7, 3, 3)]);
  });

  it("samples a little in the past and never ahead of the newest", () => {
    const buf = new HerdBuffer(100);
    expect(buf.sample(0)).toEqual([]);
    buf.observe([row(1, 0, 0)], 1000);
    expect(buf.sample(1000)[0]![1]).toBe(0);
    buf.observe([row(1, 10, 0)], 1200);
    expect(buf.sample(1200)[0]![1]).toBe(5); // 100 ms back: halfway
    expect(buf.sample(1300)[0]![1]).toBe(10);
    expect(buf.sample(9000)[0]![1]).toBe(10);
    expect(buf.sample(1000)[0]![1]).toBe(0);
  });
});

class Quiet implements RoomWorld {
  day() {
    return 1;
  }
  snapshot() {
    return "x";
  }
  apply() {
    return undefined;
  }
}

const at = (map: string) => ({ t: "pos", x: 8, y: 8, map, ts: 1 }) as const;
const rows = (n: number) => [row(1, n, n)];

function trio() {
  const r = new Room(new Quiet());
  const a = r.join("Ann")!; // p2
  const b = r.join("Bo")!; // p3
  for (const id of ["p1", a, b]) {
    r.receive(id, at("farm"));
    r.drain(id);
  }
  return { r, a, b };
}

describe("Room herd relay", () => {
  it("takes rows only from the runner and sends them to the others on the map", () => {
    const { r, a, b } = trio();
    // p1 (host) runs the farm: a guest's rows are refused.
    r.receive(a, { t: "herd", map: "farm", rows: rows(1) });
    expect(r.herdRow("farm", 1)).toBeUndefined();
    expect(r.drain("p1")).toEqual([]);
    r.receive("p1", { t: "herd", map: "farm", rows: rows(2) });
    expect(r.herdRow("farm", 1)).toEqual(row(1, 2, 2));
    expect(r.drain(a)).toEqual([{ t: "herd", map: "farm", rows: rows(2) }]);
    expect(r.drain(b).map((m) => m.t)).toEqual(["herd"]);
    expect(r.drain("p1")).toEqual([]);
  });

  it("sends rows to the players on that map only, and takes them only from one standing on it", () => {
    const { r, a, b } = trio();
    r.receive(b, at("coop"));
    r.receive("p1", { t: "herd", map: "farm", rows: rows(3) });
    expect(r.drain(b)).toEqual([]);
    expect(r.drain(a).map((m) => m.t)).toEqual(["herd"]);
    // The host names a map it is not on: refused.
    r.receive("p1", { t: "herd", map: "coop", rows: rows(4) });
    expect(r.herdRow("coop", 1)).toBeUndefined();
  });

  it("hands over when the runner leaves the map, changes map, or disconnects", () => {
    const { r, a, b } = trio();
    expect(r.herdRunner("farm")).toBe("p1");
    r.receive("p1", at("barn"));
    expect(r.herdRunner("farm")).toBe(a);
    r.receive(a, { t: "herd", map: "farm", rows: rows(5) });
    expect(r.drain(b).map((m) => m.t)).toEqual(["herd"]);
    r.disconnect(a);
    expect(r.herdRunner("farm")).toBe(b);
    r.receive(a, { t: "herd", map: "farm", rows: rows(6) });
    expect(r.herdRow("farm", 1)).toEqual(row(1, 5, 5));
    r.receive(b, { t: "herd", map: "farm", rows: rows(7) });
    expect(r.herdRow("farm", 1)).toEqual(row(1, 7, 7));
  });

  it("lets a replaced runner hand its rows over once, and forgets a map nobody stands on", () => {
    const { r, a } = trio();
    r.receive("p1", at("barn"));
    r.receive("p1", at("farm")); // the host is back: it runs the farm again
    r.drain("p1");
    r.receive(a, { t: "herd", map: "farm", rows: rows(8) });
    expect(r.herdRow("farm", 1)).toBeUndefined();
    r.receive(a, { t: "herd", map: "farm", rows: rows(8), hand: true });
    expect(r.herdRow("farm", 1)).toEqual(row(1, 8, 8));
    expect(r.drain("p1").map((m) => m.t)).toEqual(["herd"]);
    for (const id of ["p1", a, "p3"]) r.receive(id, at("house"));
    r.tick(100);
    expect(r.herdRow("farm", 1)).toBeUndefined();
  });

  it("sends an ask to the runner only, from a player on the map", () => {
    const { r, a, b } = trio();
    const ask = { kind: "aside", id: 4, x: 3, y: 3 } as const;
    r.receive(a, { t: "herdask", map: "farm", ask });
    expect(r.drain("p1")).toEqual([
      { t: "herdask", map: "farm", from: a, ask },
    ]);
    expect(r.drain(b)).toEqual([]);
    expect(r.drain(a)).toEqual([]);
    // The runner asking itself, and a player not on the map, are ignored.
    r.receive("p1", { t: "herdask", map: "farm", ask });
    r.receive(b, at("coop"));
    r.receive(b, { t: "herdask", map: "farm", ask });
    expect(r.drain("p1")).toEqual([]);
  });
});

describe("stroke distance", () => {
  const FARM = farmTypeById("standard").map;
  it("refuses a stroke from far from the animal's latest row, and takes one near it", () => {
    const g = newGame("standard", "separate");
    const an: Animal = {
      id: 1,
      species: "chicken",
      name: "Hen",
      coat: 0,
      age: 10,
      friendship: 0,
      mood: 128,
      fed: false,
      petted: false,
      outside: true,
      fresh: false,
      grazed: false,
      lay: 0,
    };
    g.animals.animals.push(an);
    // eslint-disable-next-line prefer-const
    let room!: Room;
    const world = new GameRoomWorld(g, {
      where: (id) => room.position(id),
      herdAt: (m, id) => {
        const r = room.herdRow(m, id);
        return r && { x: r[1], y: r[2] };
      },
    });
    room = new Room(world);
    const bo = room.join("Bo")!;
    const stand = (x: number, y: number) =>
      room.receive(bo, { t: "pos", x, y, map: FARM, ts: 0 });
    const stroke = () => {
      room.drain(bo);
      room.receive(bo, {
        t: "intent",
        seq: 1,
        intent: { kind: "animal-stroke", id: 1, map: FARM },
      });
      const rej = room.drain(bo).find((m) => m.t === "rejected");
      return rej?.t === "rejected" ? rej.reason : undefined;
    };
    // No rows known: the map check only.
    stand(400, 400);
    expect(stroke()).toBeUndefined();
    an.petted = false;
    room.receive("p1", { t: "pos", x: 100, y: 100, map: FARM, ts: 0 });
    room.receive("p1", {
      t: "herd",
      map: FARM,
      rows: [[1, 100, 100, 0, 0, 0]],
    });
    expect(stroke()).toBe("Too far away.");
    stand(100 + 60, 100);
    expect(stroke()).toBeUndefined();
  });
});
