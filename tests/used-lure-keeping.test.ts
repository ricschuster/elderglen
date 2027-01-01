import { describe, expect, it } from "vitest";
import { placeChest, putIn, takeOut } from "../src/core/chests";
import { START } from "../src/core/maps";
import { maps } from "../src/content/maps";
import { syncPlayer, savePlayer } from "../src/core/players";
import { encode } from "../src/core/protocol";
import { deserialize, newGame, serialize } from "../src/core/save";
import { clearTiles } from "./helpers/clear";

const USED = "glint-lure#7";
const farm = maps.get(START.map);

describe("a used lure keeps its casts", () => {
  it("goes into a chest, through a save, and back", () => {
    const g = newGame();
    const tile = clearTiles(farm)[0]!;
    g.inventory.add("chest", 1);
    g.inventory.add(USED, 1);
    expect(placeChest(g, farm, START.map, tile.x, tile.y, "chest").ok).toBe(
      true,
    );
    const c = g.chests.get(START.map, tile.x, tile.y)!;
    expect(putIn(g, c, USED, 1)).toBe(1);
    expect(g.inventory.count(USED)).toBe(0);
    const back = deserialize(serialize(g))!;
    const kept = back.chests.get(START.map, tile.x, tile.y)!;
    expect(kept.items.count(USED)).toBe(1);
    expect(takeOut(back, kept, USED, 1)).toBe(1);
    expect(back.inventory.count(USED)).toBe(1);
    expect(back.inventory.count("glint-lure")).toBe(0);
  });

  it("can be dropped and picked up, through a save", () => {
    const g = newGame();
    g.ground.drop(3, 4, USED, 1);
    const back = deserialize(serialize(g))!;
    expect(back.ground.take(back.inventory, 3, 4, USED)).toBe(1);
    expect(back.inventory.count(USED)).toBe(1);
    expect(back.ground.at(3, 4)).toEqual([]);
  });

  it("goes unchanged through the shared game's player message", () => {
    const host = newGame("standard", "separate");
    const guest = newGame("standard", "separate");
    host.players.add("p2", 0).inventory.add(USED, 1);
    guest.players.add("p2", 0);
    const wire = encode({
      t: "player",
      id: "p2",
      rec: savePlayer(host.players.get("p2")),
    });
    const msg = JSON.parse(wire) as { rec: unknown };
    expect(syncPlayer(guest.players, msg.rec)).toBe(true);
    const inv = guest.players.get("p2").inventory;
    expect(inv.save()).toEqual(host.players.get("p2").inventory.save());
    expect(inv.count(USED)).toBe(1);
  });
});
