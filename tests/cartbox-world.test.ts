import { describe, expect, it } from "vitest";
import villagers from "../src/content/villagers.json";
import { mapFiles, maps } from "../src/content/maps";
import { markTile, pathTiles, stageNames } from "../src/core/map";
import { checkAchievements } from "../src/core/achievements";
import {
  carpenterStock,
  catalogueStock,
  furnitureById,
} from "../src/core/furniture";
import { CART_BOX, newCartBox } from "../src/core/cartbox";
import { grantCartWin, setCartRide } from "../src/core/debugedit";
import { giftable } from "../src/core/giftable";
import { resolveAction, type ActionContext } from "../src/core/interact";
import { Inventory } from "../src/core/inventory";
import { deliverAll, openLetter } from "../src/core/mail";
import { guestMayOpen } from "../src/core/menupages";
import { dropOnTrash } from "../src/core/packmenu";
import { LOCAL_PLAYER, Players, savePlayer } from "../src/core/players";
import { applyFarmIntent } from "../src/core/roomintents";
import { deserialize, newGame, serialize } from "../src/core/save";
import { sell } from "../src/core/shop";
import { bedPlace, resolvePlace } from "../src/core/villagers";

const inn = maps.get("inn");
const spots = inn.services.filter((s) => s.kind === CART_BOX);
const taken = new Set(["16,15", "17,15"]);

describe("the box's save", () => {
  it("leaves an untouched save as it was, and keeps a run", () => {
    const g = newGame();
    const saved = JSON.parse(serialize(g));
    expect("cartBox" in saved).toBe(false);
    expect("cartBox" in saved.players[0]).toBe(false);
    expect(deserialize(serialize(g))!.cartBox).toEqual(newCartBox());
    setCartRide(g, 3);
    expect(deserialize(serialize(g))!.cartBox.standard?.ride).toBe(3);
  });
});

describe("the prize", () => {
  const morning = (g: ReturnType<typeof newGame>) =>
    deliverAll(g, g.day.clock.day + 1);

  it("is one letter from Korvi with the box, once", () => {
    const g = newGame();
    morning(g);
    expect(g.mail.has("cart-box-letter")).toBe(false);
    grantCartWin(g);
    morning(g);
    expect(g.mail.has("lantern-box-letter")).toBe(false);
    const opened = openLetter(g, "cart-box-letter");
    expect(opened.ok && opened.letter.sender).toBe("Korvi");
    const loaded = deserialize(serialize(g))!;
    morning(loaded);
    openLetter(loaded, "cart-box-letter");
    expect(loaded.inventory.count(CART_BOX)).toBe(1);
  });

  it("is never sold, thrown away, given or stocked", () => {
    const inv = new Inventory();
    inv.add(CART_BOX, 1);
    expect(sell(inv, { money: 0 }, CART_BOX, 1)).toBe(0);
    expect(dropOnTrash(inv, 0, true).kind).toBe("refused");
    expect(giftable(CART_BOX)).toBe(false);
    expect(catalogueStock().map((f) => f.id)).not.toContain(CART_BOX);
    for (let day = 1; day < 60; day++)
      expect(carpenterStock(day).map((f) => f.id)).not.toContain(CART_BOX);
    expect(furnitureById(CART_BOX)).toMatchObject({
      keepsake: true,
      size: [2, 1],
    });
  });

  it("earns both achievements, the pie one only with every pie", () => {
    const g = newGame();
    grantCartWin(g);
    expect(checkAchievements(g).map((a) => a.id)).toEqual(["goat-arrived"]);
    g.cartBox.feast = true;
    expect(checkAchievements(g).map((a) => a.id)).toEqual(["every-last-pie"]);
  });
});

describe("a guest", () => {
  it("keeps their own box, on the host, and gets it back", () => {
    const g = newGame();
    g.players.add("p2", 0);
    const box = { ...newCartBox(), won: true, best: 9 };
    applyFarmIntent(g, "p2", { kind: CART_BOX, box }, Math.random);
    applyFarmIntent(
      g,
      "p2",
      { kind: CART_BOX, box: newCartBox() },
      Math.random,
    );
    expect(g.players.get("p2").cartBox).toMatchObject({ won: true, best: 9 });
    expect(g.cartBox).toEqual(newCartBox());
    const back = deserialize(serialize(g))!;
    expect(back.players.get("p2").cartBox.won).toBe(true);
    const copy = new Players(0);
    copy.add("p2", 0);
    expect(savePlayer(back.players.get("p2")).cartBox?.best).toBe(9);
    expect(guestMayOpen(CART_BOX)).toBe(true);
  });
});

describe("the box in the world", () => {
  it("is solid, left of the hearth, and leaves the way open", () => {
    expect(spots.map((s) => [s.x, s.y])).toEqual([
      [16, 15],
      [17, 15],
    ]);
    const reach = inn.reachable(inn.entry("door")!);
    for (const s of spots) {
      expect(inn.isBlocked(s.x, s.y)).toBe(true);
      expect(inn.isBlocked(s.x, s.y - 1)).toBe(true);
      expect(reach.has(`${s.x},${s.y + 1}`)).toBe(true);
    }
    for (const t of ["14,15", "15,15", "14,14", "15,14"])
      expect(reach.has(t), t).toBe(true);
    expect(inn.entry("cart_box")).toBeDefined();
  });

  it("is on no villager's place, bed, mark or walk", () => {
    const spotNames = Object.keys(villagers.spotMarks);
    for (const id of Object.keys(villagers.places))
      for (const spot of [undefined, ...spotNames]) {
        const p = resolvePlace(spot ? `${id}/${spot}` : id);
        if (p?.map === "inn")
          expect(taken.has(`${p.x},${p.y}`), id).toBe(false);
      }
    for (const v of villagers.villagers) {
      const bed = bedPlace(v as never);
      if (bed?.map === "inn")
        expect(taken.has(`${bed.x},${bed.y}`), v.id).toBe(false);
    }
    // Every heart event mark and walk in the inn, each walk tile by tile.
    const file = mapFiles.inn!;
    const names = stageNames(file);
    for (const n of names.marks) {
      const t = markTile(file, n)!;
      expect(taken.has(`${t.x},${t.y}`), n).toBe(false);
    }
    for (const n of names.paths) {
      const way = pathTiles(file, n)!;
      way.slice(1).forEach((to, i) => {
        let { x, y } = way[i]!;
        while (x !== to.x || y !== to.y) {
          x += Math.sign(to.x - x);
          y += Math.sign(to.y - y);
          expect(taken.has(`${x},${y}`), n).toBe(false);
        }
      });
    }
  });

  it("is opened by Action, in the inn and at home, on both tiles", () => {
    const g = newGame();
    const at = (mapId: string, x: number, y: number) =>
      resolveAction(
        g,
        LOCAL_PLAYER,
        {
          map: maps.get(mapId),
          mapId,
          ladderAt: () => false,
        } as unknown as ActionContext,
        { kind: "empty" } as never,
        { x, y },
      );
    for (const s of spots)
      expect(at("inn", s.x, s.y)).toMatchObject({ scene: CART_BOX });
    g.furniture.add("house", 30, 20, CART_BOX);
    for (const x of [30, 31])
      expect(at("house", x, 20)).toMatchObject({ scene: CART_BOX });
  });
});
