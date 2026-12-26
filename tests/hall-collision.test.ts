import { describe, expect, it } from "vitest";
import {
  HALL_ROOM_IDS,
  hallBlockedTiles,
  hallRegionStates,
  hallTileBlocked,
} from "../src/core/hall-art";
import { mapFiles } from "../src/content/maps";

// Hall collision per room state (note 136, owner ruling 4): the map's walls plus the blocked tiles of each
// region's current state. The guarantees: everything the player needs stays reachable from the door.
interface Obj {
  name?: string;
  type?: string;
  x: number;
  y: number;
  width?: number;
  height?: number;
}
interface Layer {
  name: string;
  data?: number[];
  objects?: Obj[];
}
const map = mapFiles["hall"] as unknown as {
  width: number;
  height: number;
  layers: Layer[];
};
const W = map.width;
const H = map.height;
const layer = (n: string) => map.layers.find((l) => l.name === n)!;
const wall = layer("collision").data!;
const tile = (o: Obj): [number, number] => [
  Math.floor(o.x / 16),
  Math.floor(o.y / 16),
];
const mk = (rooms: string[]) => hallRegionStates(new Set(rooms));

const combos: [string, string[]][] = [
  ["all ruined", []],
  ["all restored", [...HALL_ROOM_IDS]],
  ...HALL_ROOM_IDS.map((r): [string, string[]] => [`only ${r}`, [r]]),
  ["five of six (shared still ruined)", HALL_ROOM_IDS.slice(1)],
];

function open(states: ReturnType<typeof mk>): boolean[] {
  return Array.from(
    { length: W * H },
    (_, i) => !wall[i] && !hallTileBlocked(states, i % W, Math.floor(i / W)),
  );
}
const nbrs = (i: number) =>
  [
    i % W > 0 ? i - 1 : -1,
    i % W < W - 1 ? i + 1 : -1,
    i >= W ? i - W : -1,
    i < W * (H - 1) ? i + W : -1,
  ].filter((n) => n >= 0);
function flood(ok: boolean[], from: number): Set<number> {
  const seen = new Set([from]);
  const q = [from];
  while (q.length) {
    for (const n of nbrs(q.pop()!))
      if (ok[n] && !seen.has(n)) {
        seen.add(n);
        q.push(n);
      }
  }
  return seen;
}
const deadEnds = (ok: boolean[]) =>
  new Set(
    ok.flatMap((v, i) =>
      v && nbrs(i).filter((n) => ok[n]).length <= 1 ? [i] : [],
    ),
  );

const markers = layer("markers").objects!;
const doorTile = tile(markers.find((o) => o.name === "door")!);
const door = doorTile[1] * W + doorTile[0];
// What the player walks up to: every service point, the plaque, each room's region centre is not needed.
const targets = markers.filter(
  (o) => o.type === "service" || o.name === "plaque",
);
const feast = layer("markers-midwinter-feast-hall").objects!.filter(
  (o) => o.type === "entry",
);
// The feast seats: the Long Table's benches, rows 10 and 13 beside the table (map rows 11 and 12 are the table).
const seats = [10, 13].flatMap((y) =>
  Array.from({ length: 26 }, (_, i) => (y * W + 14 + i) as number),
);

describe("hall collision per room state", () => {
  const wallOk = wall.map((v) => !v);
  const baseDead = deadEnds(wallOk);

  it("blocks furniture when restored and wreckage when ruined", () => {
    expect(hallBlockedTiles(mk([])).length).toBeGreaterThan(20);
    expect(hallBlockedTiles(mk([...HALL_ROOM_IDS])).length).toBeGreaterThan(60);
  });

  it("flips a room's tiles when the room is done", () => {
    for (const r of HALL_ROOM_IDS) {
      const a = JSON.stringify(hallBlockedTiles(mk([])).sort());
      const b = JSON.stringify(hallBlockedTiles(mk([r])).sort());
      expect(b).not.toEqual(a);
    }
  });

  for (const [label, rooms] of combos) {
    describe(label, () => {
      const states = mk(rooms);
      const ok = open(states);
      const reach = flood(ok, door);

      it("keeps the door, the plaque and every service reachable", () => {
        expect(ok[door]).toBe(true);
        for (const o of targets) {
          const [x0, y0] = tile(o);
          const [x1, y1] = tile({
            ...o,
            x: o.x + Math.max((o.width ?? 0) - 1, 0),
            y: o.y + Math.max((o.height ?? 0) - 1, 0),
          });
          const spots = Array.from(
            { length: (x1 - x0 + 1) * (y1 - y0 + 1) },
            (_, k) =>
              (y0 + Math.floor(k / (x1 - x0 + 1))) * W +
              x0 +
              (k % (x1 - x0 + 1)),
          );
          const near = spots.some((i) =>
            [i, ...nbrs(i)].some((n) => reach.has(n)),
          );
          const x = x0;
          const y = y0;
          expect(near, `${o.name} ${o.type} at ${x},${y}`).toBe(true);
        }
      });

      it("keeps the feast seats and the feast starts reachable", () => {
        for (const i of seats)
          expect(reach.has(i), `seat ${i % W},${Math.floor(i / W)}`).toBe(true);
        for (const o of feast) {
          const [x, y] = tile(o);
          expect(reach.has(y * W + x), `start ${x},${y}`).toBe(true);
        }
      });

      it("leaves the main aisle clear and cuts off no floor", () => {
        for (let y = 3; y <= 33; y++)
          for (let x = 25; x <= 28; x++) {
            // The restored Long Table spans the hall on rows 11 and 12; people walk round it.
            if (states.shared === "restored" && (y === 11 || y === 12))
              continue;
            expect(hallTileBlocked(states, x, y), `aisle ${x},${y}`).toBe(
              false,
            );
          }
        const lost = ok.flatMap((v, i) => (v && !reach.has(i) ? [i] : []));
        const base = flood(wallOk, door);
        expect(
          lost
            .filter((i) => base.has(i))
            .map((i) => [i % W, Math.floor(i / W)]),
        ).toEqual([]);
      });

      it("makes no new one tile dead end", () => {
        const fresh = [...deadEnds(ok)].filter((i) => !baseDead.has(i));
        expect(
          JSON.stringify(fresh.map((i) => [i % W, Math.floor(i / W)])),
        ).toBe("[]");
      });
    });
  }
});
