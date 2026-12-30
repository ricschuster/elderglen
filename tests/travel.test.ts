import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import { DAYS_PER_SEASON } from "../src/core/calendar";
import { craft, known, recipeById } from "../src/core/crafting";
import { festivalShutLine } from "../src/core/festivals";
import { resolveAction, resolveUse } from "../src/core/interact";
import { allItems, itemById } from "../src/core/items";
import { LOCAL_PLAYER } from "../src/core/players";
import { Room } from "../src/core/room";
import { GameRoomWorld } from "../src/core/roomworld";
import { deserialize, newGame, type GameState } from "../src/core/save";
import { applyServerMsg } from "../src/net/guestapply";
import { applyFarmIntent } from "../src/core/roomintents";
import {
  ALREADY_THERE,
  BEACH,
  MINE_SIDE,
  NOT_AT_FESTIVAL,
  useTravel,
  type TravelFrom,
} from "../src/core/travel";

const BEACH_CHARM = "warp-totem-beach";
const CHARMS = [BEACH_CHARM, "mountain-charm", "home-charm"];
const MINE: TravelFrom = { map: "mine-3", x: 5, y: 5 };
/** Summer 24: the Lamplight Evening on the Beach. */
const LAMPLIGHT = DAYS_PER_SEASON + 24;

const holding = (id: string, n = 1): GameState => {
  const g = newGame();
  g.inventory.add(id, n);
  return g;
};
const use = (g: GameState, item: string, from = MINE) =>
  useTravel(g, item, from, LOCAL_PLAYER);

describe("travel charms (note 156)", () => {
  it("lands on open ground", () => {
    for (const p of [BEACH, MINE_SIDE]) {
      expect(maps.get(p.map).isBlocked(p.at.x, p.at.y)).toBe(false);
      expect(maps.get(p.map).exitAt(p.at.x, p.at.y)).toBeUndefined();
    }
  });

  it("takes each item to its place, using up the charms and not the pin", () => {
    for (const [item, map, left] of [
      [BEACH_CHARM, "delta", 1],
      ["mountain-charm", "mountain", 1],
      ["home-charm", "farm", 1],
      ["homeward-pin", "farm", 2],
    ] as const) {
      const g = holding(item, 2);
      const r = use(g, item);
      expect("trip" in r && r.trip.map).toBe(map);
      expect(g.inventory.count(item)).toBe(left);
    }
  });

  it("goes home to the farm house door, on a woodland farm too", () => {
    const g = newGame("woodland");
    g.inventory.add("home-charm", 1);
    const r = use(g, "home-charm");
    expect("trip" in r && r.trip).toEqual({
      map: "farm-woodland",
      entry: "from_house",
      at: { x: 6, y: 6 },
    });
  });

  it("keeps the charm when already there", () => {
    for (const [item, from] of [
      [BEACH_CHARM, { map: "delta", x: 80, y: 30 }],
      ["mountain-charm", { map: "mountain", x: 66, y: 13 }],
      ["home-charm", { map: "house", x: 3, y: 3 }],
      ["home-charm", { map: "farm", x: 63, y: 13 }],
    ] as const) {
      const g = holding(item);
      expect(use(g, item, from)).toEqual({ problem: ALREADY_THERE });
      expect(g.inventory.count(item)).toBe(1);
    }
    const far = holding(BEACH_CHARM);
    expect(use(far, BEACH_CHARM, { map: "delta", x: 13, y: 3 })).toHaveProperty(
      "trip",
    );
  });

  it("keeps the charm while the place is set up for a festival, then goes", () => {
    const g = holding(BEACH_CHARM);
    g.day.clock.day = LAMPLIGHT;
    g.day.clock.minutes = 9 * 60;
    expect(use(g, BEACH_CHARM)).toEqual({
      problem: festivalShutLine(LAMPLIGHT),
    });
    expect(g.inventory.count(BEACH_CHARM)).toBe(1);
    g.day.clock.minutes = 18 * 60;
    expect(use(g, BEACH_CHARM)).toHaveProperty("trip");
  });

  it("refuses from a festival", () => {
    const g = holding("home-charm");
    expect(use(g, "home-charm", { map: "green", x: 5, y: 5 })).toEqual({
      problem: NOT_AT_FESTIVAL,
    });
    expect(g.inventory.count("home-charm")).toBe(1);
  });

  it("is what Use does, and Action on open ground", () => {
    const g = holding("home-charm");
    const map = maps.get("farm");
    const ctx = {
      mapId: "farm",
      map,
      facing: "down" as const,
      rot: 0,
      rockAt: () => false,
      litBombAt: () => false,
      personAt: () => false,
      ladderAt: () => false,
    };
    const held = { kind: "item" as const, id: "home-charm", count: 1 };
    const aim = { x: 40, y: 30 };
    const travel = { kind: "travel", item: "home-charm" };
    expect(resolveUse(g, LOCAL_PLAYER, ctx, held, aim)).toEqual(travel);
    expect(resolveAction(g, LOCAL_PLAYER, ctx, held, aim)).toEqual(travel);
  });

  it("takes a guest's charm on the host and on every copy", () => {
    const g = newGame("standard", "separate");
    const world = new GameRoomWorld(g, { random: () => 0.5 });
    const room = new Room(world);
    const ann = room.join("Ann")!;
    room.drain(ann);
    g.players.get(ann)!.inventory.add("mountain-charm", 1);
    const copy = deserialize(world.snapshot())!;
    const intent = { kind: "travel-use", item: "mountain-charm", ...MINE };
    room.receive(ann, { t: "intent", seq: 1, intent });
    for (const m of room.drain(ann)) applyServerMsg(copy, m);
    for (const s of [g, copy])
      expect(s.players.get(ann)!.inventory.count("mountain-charm")).toBe(0);
  });

  it("refuses a charm that is not held", () => {
    const g = holding("mountain-charm");
    const intent = { kind: "travel-use", item: "mountain-charm", ...MINE };
    expect(applyFarmIntent(g, LOCAL_PLAYER, intent, () => 0)).toBeUndefined();
    expect(g.inventory.count("mountain-charm")).toBe(0);
    expect(applyFarmIntent(g, LOCAL_PLAYER, intent, () => 0)).toBe(
      "You do not have that.",
    );
  });

  it("cannot be sold, and is learned by foraging level", () => {
    for (const id of CHARMS) {
      expect(itemById(id)).toMatchObject({ sellPrice: 0, keep: true });
      expect(allItems().filter((i) => i.id === id)).toHaveLength(1);
    }
    expect(
      CHARMS.map((id) => recipeById(id)!.sources).map((s) => s[0]),
    ).toEqual(
      [6, 7, 8].map((level) => ({ kind: "level", skill: "foraging", level })),
    );
    const g = newGame();
    expect(known(g, recipeById(BEACH_CHARM)!)).toBe(false);
    g.skills.gain("foraging", 1_000_000);
    g.inventory.add("hardwood", 1);
    g.inventory.add("cockleshell", 3);
    g.inventory.add("fiber", 10);
    expect(craft(g, BEACH_CHARM)).toBeUndefined();
    expect(g.inventory.count(BEACH_CHARM)).toBe(1);
  });
});
