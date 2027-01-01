// Two ways a host's change did not show on a guest: the host's timer held off by slow frames, and the guest's
// flat fields still reading the player list from before the last night.
import { afterEach, describe, expect, it, vi } from "vitest";
import { LOCAL_PLAYER, savePlayer } from "../src/core/players";
import type { ServerMsg } from "../src/core/protocol";
import { GameRoomWorld } from "../src/core/roomworld";
import { newGame, serialize } from "../src/core/save";
import type { GuestClient } from "../src/net/client";
import type { PipeEvents, SocketPipe } from "../src/net/pipe";
import { RoomHost } from "../src/net/roomhost";
import { GuestSession } from "../src/net/session";

afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

describe("a host whose timer never fires", () => {
  it("still sends a guest's changed record, from the frames, and stops when closed", async () => {
    vi.useFakeTimers({ toFake: ["setInterval", "clearInterval"] });
    let now = performance.now();
    vi.spyOn(performance, "now").mockImplementation(() => now);
    const frames: (() => void)[] = [];
    vi.stubGlobal("requestAnimationFrame", (f: () => void) => frames.push(f));
    const frame = () => {
      now += 70;
      for (const f of frames.splice(0)) f();
    };

    let events!: PipeEvents;
    const sent: ServerMsg[] = [];
    const pipe: SocketPipe = {
      async listen(_port, ev) {
        events = ev;
        return { port: 1 };
      },
      send: (_c, text) => void sent.push(JSON.parse(text) as ServerMsg),
      close() {},
      async stop() {},
    };
    const g = newGame("standard", "separate");
    const host = await RoomHost.start({ world: new GameRoomWorld(g), pipe });
    events.onMessage(1, JSON.stringify({ t: "join", name: "Ada" }));
    g.players.get("p2").wardrobe.note("hat:clay-cap");
    for (let i = 0; i < 10; i++) frame();
    const rec = sent.find((m) => m.t === "player");
    expect(rec?.t === "player" && rec.rec.wardrobe?.ever).toEqual([
      "hat:clay-cap",
    ]);

    await host.close();
    const n = sent.length;
    for (let i = 0; i < 10; i++) frame();
    expect(sent.length).toBe(n);
    expect(frames).toEqual([]);
    vi.restoreAllMocks();
  });
});

describe("a guest's farm copy after a night", () => {
  it("shows the records the host sends afterwards, and keeps the host's things apart", () => {
    const h = newGame("standard", "separate");
    const rec = h.players.add("p2", 500);
    const client = { id: "p2", farm: serialize(h) } as unknown as GuestClient;
    const g = new GuestSession(client).loadFarm()!;
    client.onMessage!({ t: "farm", day: 2, farm: serialize(h) });

    rec.money = 300;
    rec.canWater = 3;
    client.onMessage!({ t: "player", id: "p2", rec: savePlayer(rec) });
    expect([g.money, g.canWater]).toEqual([300, 3]);

    g.players.localId = LOCAL_PLAYER;
    expect(g.wardrobe).toBe(g.players.get(LOCAL_PLAYER).wardrobe);
  });
});
