import { describe, expect, it } from "vitest";
import { canStand, FURNITURE, inDailyPool } from "../src/core/furniture";
import { catalogueStock, pickUpFurniture } from "../src/core/furniture";
import { homeMapOf } from "../src/core/homeplace";
import { itemById } from "../src/core/items";
import { openLetter } from "../src/core/mail";
import { DEFAULT_LOOK, parseFace } from "../src/core/look";
import { giveMirrors, MIRROR, playerLook } from "../src/core/mirror";
import { canTrash } from "../src/core/packmenu";
import { LOCAL_PLAYER, savePlayer, syncPlayer } from "../src/core/players";
import { applyScreenIntent } from "../src/core/screenintents";
import { Room } from "../src/core/room";
import { GameRoomWorld } from "../src/core/roomworld";
import { deserialize, newGame, serialize } from "../src/core/save";
import { giftable } from "../src/core/townfolk";
import type { GameState } from "../src/core/save";

const hung = (g: GameState, map = "house") =>
  [...g.furniture.each(map)].filter((p) => p.id === MIRROR);

/** A save as it was before the mirror: no piece and no flag. */
function oldSave(edit: (g: GameState) => void = () => {}): string {
  const g = newGame("standard");
  for (const p of hung(g)) g.furniture.removeRecord(p);
  g.flags = g.flags?.filter((f) => !f.startsWith("mirror-"));
  edit(g);
  return serialize(g);
}

const face = { hair: "#112233", hairStyle: "bob", eyes: "#445566" };
const send = (g: GameState, by: string, intent: object) =>
  applyScreenIntent(g, by, { kind: "mirror-face", ...intent } as never);

describe("the mirror piece", () => {
  it("hangs on the wall of a new farm, with clear floor below", () => {
    const g = newGame("standard");
    const [m, ...more] = hung(g);
    expect(more).toEqual([]);
    const map = homeMapOf(g, "house")!;
    expect(map.isBackWall(m!.x, m!.y)).toBe(true);
    expect(g.furniture.pieceAt("house", m!.x, m!.y + 1)).toBeUndefined();
    expect(map.serviceAt(m!.x, m!.y + 1)).toBeUndefined();
    expect(g.furniture.stash).toEqual([]);
  });

  it("is never sold, shipped, given away or thrown away", () => {
    const def = FURNITURE.find((f) => f.id === MIRROR)!;
    expect(def.wall).toBe(true);
    expect(def.price).toBe(0);
    expect(inDailyPool(def)).toBe(false);
    expect(catalogueStock().map((f) => f.id)).not.toContain(MIRROR);
    expect(itemById(MIRROR)?.keep).toBe(true);
    expect(canTrash(MIRROR)).toBe(false);
    expect(giftable(MIRROR)).toBe(false);
  });
});

describe("a save from before the mirror", () => {
  it("gets one once, without moving anything", () => {
    const raw = oldSave();
    const before = JSON.parse(raw).furniture.placed;
    const g = deserialize(raw)!;
    expect(hung(g)).toHaveLength(1);
    expect(g.furniture.save().placed.filter((p) => p.id !== MIRROR)).toEqual(
      before,
    );
    expect(hung(deserialize(serialize(g))!)).toHaveLength(1);
  });

  it("is not given again after it was taken up", () => {
    const g = deserialize(oldSave())!;
    const m = hung(g)[0]!;
    expect(pickUpFurniture(g, "house", m.x, m.y).ok).toBe(true);
    const back = deserialize(serialize(g))!;
    expect(hung(back)).toEqual([]);
    expect(back.inventory.count(MIRROR)).toBe(1);
    expect(back.furniture.stash).toEqual([]);
  });

  it("sends it by letter when no wall is free, and it can be taken", () => {
    const g = deserialize(
      oldSave((old) => {
        const map = homeMapOf(old, "house")!;
        for (let y = 0; y < map.height; y++)
          for (let x = 0; x < map.width; x++)
            if (canStand(old, map, "house", x, y, "country-painting"))
              old.furniture.add("house", x, y, "country-painting");
      }),
    )!;
    expect(hung(g)).toEqual([]);
    const letter = g.mail.entry("home-mirror")!;
    expect(letter).toBeDefined();
    openLetter(g, letter.id);
    expect(g.inventory.count(MIRROR)).toBe(1);
    const back = deserialize(serialize(g))!;
    expect(back.mail.save().filter((e) => e.id === "home-mirror")).toHaveLength(
      1,
    );
    expect(back.inventory.count(MIRROR)).toBe(1);
  });
});

describe("a look for each player", () => {
  const mk = () => {
    const g = newGame("standard", "separate");
    g.players.add("p2", 0);
    return g;
  };

  it("changes only the sender's hair and eyes", () => {
    const g = mk();
    expect(send(g, "p2", face)).toBeUndefined();
    expect(playerLook(g, "p2")).toMatchObject(face);
    expect(g.look.hair).toBe(DEFAULT_LOOK.hair);
    expect(send(g, LOCAL_PLAYER, { ...face, hair: "#ff0000" })).toBeUndefined();
    expect(g.look.hair).toBe("#ff0000");
    expect(playerLook(g, "p2").hair).toBe(face.hair);
  });

  it("leaves a guest who never chose as they were when the host changes", () => {
    const g = mk();
    send(g, LOCAL_PLAYER, face);
    expect(playerLook(g, "p2").hair).toBe(DEFAULT_LOOK.hair);
    expect(playerLook(g, "p2").hairStyle).toBe(DEFAULT_LOOK.hairStyle);
  });

  it("refuses bad data and unknown players", () => {
    const g = mk();
    for (const bad of [
      { ...face, hair: "red" },
      { ...face, eyes: 5 },
      { ...face, hairStyle: "horns" },
      { hair: face.hair, eyes: face.eyes },
    ])
      expect(send(g, "p2", bad)).toBe("bad mirror-face");
    expect(send(g, "p9", face)).toBeDefined();
    expect(g.players.get("p2").face).toBeUndefined();
    expect(parseFace(null)).toBeUndefined();
  });

  it("keeps each through a save and a sync to a guest's copy", () => {
    const g = mk();
    send(g, "p2", face);
    expect(playerLook(deserialize(serialize(g))!, "p2")).toMatchObject(face);
    const copy = mk();
    syncPlayer(copy.players, savePlayer(g.players.get("p2")));
    expect(playerLook(copy, "p2")).toMatchObject(face);
    syncPlayer(copy.players, {
      ...savePlayer(g.players.get("p2")),
      face: { hair: "x" },
    });
    expect(playerLook(copy, "p2")).toMatchObject(face);
  });

  it("travels through the host's room: a cabin mirror, then a guest's change", () => {
    const g = newGame("standard", "separate");
    const room = new Room(new GameRoomWorld(g));
    const id = room.join("Ann")!;
    expect(hung(g, `house@${id}`)).toHaveLength(1);
    room.drain(id);
    const intent = { kind: "mirror-face", ...face };
    room.receive(id, { t: "intent", seq: 1, intent });
    expect(room.drain(id).map((m) => m.t)).toContain("applied");
    expect(playerLook(g, id)).toMatchObject(face);
    expect(g.look.hair).toBe(DEFAULT_LOOK.hair);
    room.receive(id, {
      t: "intent",
      seq: 2,
      intent: { ...intent, hairStyle: "horns" },
    });
    expect(room.drain(id).map((m) => m.t)).toContain("rejected");
    expect(playerLook(g, id)).toMatchObject(face);
  });

  it("gives a guest's cabin its own mirror, once", () => {
    const g = mk();
    g.cabins = {
      origin: "multiplayer-start",
      nextId: 2,
      cabins: [
        {
          id: "c1",
          x: 0,
          y: 0,
          ownerKey: "p2",
          free: true,
          style: "log",
          tier: 0,
          renos: [],
        },
      ],
    } as never;
    giveMirrors(g);
    giveMirrors(g);
    expect(hung(g, "house@p2")).toHaveLength(1);
    expect(hung(g)).toHaveLength(1);
  });
});
