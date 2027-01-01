import { describe, expect, it } from "vitest";
import { furnitureFrame } from "../src/core/furnitureart";
import { maps } from "../src/content/maps";
import {
  anchorFromFaced,
  canStand,
  footprintSize,
  footprintTiles,
  Furniture,
  canTurnTo,
  CATALOGUE_ITEM,
  CATALOGUE_PRICE,
  catalogueStock,
  takeCatalogueCopy,
  DAILY_STOCK,
  buyCatalogue,
  catalogueProblem,
  FURNITURE,
  buyFurniture,
  carryFurniture,
  dailyStock,
  inDailyPool,
  isCorePiece,
  furnitureProblem,
  nextTurn,
  furnitureById,
  CORE_KINDS,
  pickUpFurniture,
  placeFurniture,
  putOnTable,
  seatAt,
  takeFromTable,
  toggleHearth,
} from "../src/core/furniture";
import { lightLayer } from "../src/core/lights";
import {
  HOUSE_MAP,
  legacyHouseTile,
  renoArea,
  renoRefundProblem,
} from "../src/core/house";
import { orderRenovation } from "../src/core/house";
import { itemById } from "../src/core/items";
import { deserialize, newGame, serialize } from "../src/core/save";
import { sell } from "../src/core/shop";
import { ShippingBin } from "../src/core/shipping";

const room = maps.get("house");
/** A new game with the cottage bare: Oriel's start set (note 130 F6b) is cleared for tests that place their own. */
const bare = () => {
  const g = newGame();
  g.furniture = new Furniture();
  return g;
};
/** An open floor tile in the start room, away from the door and bed. */
const free = (() => {
  for (let y = 0; y < 44; y++)
    for (let x = 0; x < 74; x++) {
      const g = bare();
      g.inventory.add("oak-chair");
      g.inventory.add("rag-rug");
      if (
        placeFurniture(g, room, "house", x, y, "rag-rug").ok &&
        placeFurniture(g, room, "house", x, y, "oak-chair").ok
      )
        return { x, y };
    }
  throw new Error("no free tile");
})();

describe("furniture data", () => {
  it("has a pool bigger than a day's stock, as items that cannot be sold", () => {
    expect(FURNITURE.length).toBeGreaterThan(DAILY_STOCK);
    expect(new Set(FURNITURE.map((f) => f.id)).size).toBe(FURNITURE.length);
    for (const f of FURNITURE) {
      expect(itemById(f.id)?.keep, f.id).toBe(true);
      if (!f.keepsake) expect(f.price, f.id).toBeGreaterThan(0);
    }
  });

  it("cannot be sold or shipped", () => {
    const g = bare();
    g.inventory.add("oak-chair");
    expect(sell(g.inventory, g, "oak-chair")).toBe(0);
    expect(new ShippingBin().ship(g.inventory, "oak-chair", 1)).toBe(0);
    expect(g.inventory.count("oak-chair")).toBe(1);
  });
});

describe("the five core sets (note 130 F6a)", () => {
  const STYLES = ["human", "brimmer", "elf", "dwarf", "wizard"] as const;
  it("covers the ten core kinds in every style", () => {
    for (const st of STYLES) {
      const kinds = new Set(
        FURNITURE.filter((f) => f.style === st && f.catalogue).map(
          (f) => f.kind,
        ),
      );
      for (const k of CORE_KINDS) expect(kinds.has(k), `${st} ${k}`).toBe(true);
    }
  });

  it("keeps footprints, turns and light valid", () => {
    for (const f of FURNITURE.filter((f) => f.style)) {
      const [w, d] = f.size ?? [1, 1];
      expect(Number.isInteger(w) && Number.isInteger(d), f.id).toBe(true);
      expect(w >= 1 && d >= 1 && w <= 4 && d <= 3, f.id).toBe(true);
      if (f.wall) expect(f.turns ?? 0, f.id).toBe(0);
      if (f.kind === "chair") expect(f.turns, f.id).toBe(4);
      // Square pieces stay one way; only a piece whose footprint changes turns
      // (note 130 ruling 2, amended 2026-12-13). The older round table is one way too.
      if (f.kind === "table" || f.kind === "bed" || f.kind === "rug")
        expect(f.turns ?? 0, f.id).toBe(w === d ? 0 : 2);
      if (f.kind === "lamp" || f.kind === "hearth")
        expect(f.light, f.id).toBeGreaterThan(0);
      if (f.kind === "lamp") expect(f.light, f.id).toBe(f.wall ? 2 : 6);
      if (f.kind === "hearth") expect(f.light, f.id).toBe(4);
      if (f.kind === "window" || f.kind === "painting")
        expect(f.wall, f.id).toBe(true);
      if (f.kind === "rug") expect(f.rug, f.id).toBe(true);
    }
  });

  it("leaves festival pieces, keepsakes and stations unstyled", () => {
    for (const f of FURNITURE)
      if (f.festival || f.keepsake || f.station || f.catalogueBook)
        expect(f.style, f.id).toBeUndefined();
  });
});

describe("placing", () => {
  const stocked = () => {
    const g = bare();
    g.inventory.add("oak-chair", 2);
    g.inventory.add("rag-rug");
    return g;
  };

  it("stands a piece from the pack and takes it up again", () => {
    const g = stocked();
    expect(
      placeFurniture(g, room, "house", free.x, free.y, "oak-chair").ok,
    ).toBe(true);
    expect(g.inventory.count("oak-chair")).toBe(1);
    expect(g.furniture.at("house", free.x, free.y)).toBe("oak-chair");
    expect(pickUpFurniture(g, "house", free.x, free.y).ok).toBe(true);
    expect(g.inventory.count("oak-chair")).toBe(2);
    expect(g.furniture.count).toBe(0);
  });

  it("refuses an occupied tile, a wall, a door and the farm", () => {
    const g = stocked();
    placeFurniture(g, room, "house", free.x, free.y, "oak-chair");
    const again = placeFurniture(g, room, "house", free.x, free.y, "oak-chair");
    expect(again).toEqual({ ok: false, reason: "cannot place here" });
    expect(placeFurniture(g, room, "house", 0, 0, "oak-chair").ok).toBe(false);
    const door = room.exits[0]!;
    expect(
      placeFurniture(g, room, "house", door.x, door.y, "oak-chair").ok,
    ).toBe(false);
    expect(
      placeFurniture(g, room, "farm", free.x, free.y, "oak-chair").ok,
    ).toBe(false);
  });

  it("keeps a piece in the pack if the pack is full on pick up", () => {
    const g = stocked();
    placeFurniture(g, room, "house", free.x, free.y, "rag-rug");
    for (let i = 0; g.inventory.room("rag-rug") > 0; i++)
      g.inventory.add(`wood`, 99);
    expect(pickUpFurniture(g, "house", free.x, free.y)).toEqual({
      ok: false,
      reason: "backpack full",
    });
    expect(g.furniture.at("house", free.x, free.y)).toBe("rag-rug");
  });

  it("lets a rug be walked on and blocks the rest", () => {
    const g = stocked();
    placeFurniture(g, room, "house", free.x, free.y, "oak-chair");
    expect(g.furniture.blocks("house", free.x, free.y)).toBe(true);
    pickUpFurniture(g, "house", free.x, free.y);
    placeFurniture(g, room, "house", free.x, free.y, "rag-rug");
    expect(g.furniture.blocks("house", free.x, free.y)).toBe(false);
  });
});

describe("the carpenter", () => {
  it("shows the same pick all day and a different one on other days", () => {
    expect(dailyStock(5)).toEqual(dailyStock(5));
    expect(dailyStock(5)).toHaveLength(DAILY_STOCK);
    const seen = new Set<string>();
    for (let d = 1; d <= 30; d++) for (const f of dailyStock(d)) seen.add(f.id);
    expect(seen.size).toBe(FURNITURE.filter(inDailyPool).length);
    const differs = [2, 3, 4, 5].some(
      (d) =>
        dailyStock(d)
          .map((f) => f.id)
          .join() !==
        dailyStock(1)
          .map((f) => f.id)
          .join(),
    );
    expect(differs).toBe(true);
  });

  it("sells today's stock for coin, and nothing else", () => {
    const g = bare();
    const pick = dailyStock(g.day.clock.day)[0]!;
    const other = FURNITURE.find(
      (f) => !dailyStock(g.day.clock.day).includes(f),
    )!;
    g.money = pick.price - 1;
    expect(furnitureProblem(g, pick.id)).toMatch(/more/);
    expect(buyFurniture(g, pick.id)).toBe(false);
    g.money = pick.price + 3;
    expect(buyFurniture(g, pick.id)).toBe(true);
    expect(g.money).toBe(3);
    expect(g.inventory.count(pick.id)).toBe(1);
    g.money = 99999;
    expect(buyFurniture(g, other.id)).toBe(false);
  });
});

describe("house upgrade and save", () => {
  it("does not pull furniture out of a guest's cabin", () => {
    const g = bare();
    g.furniture.add("house@p2", free.x, free.y, "oak-chair");
    carryFurniture(g, maps.get("house", 1), "house");
    expect(g.furniture.pieceAt("house@p2", free.x, free.y)?.id).toBe(
      "oak-chair",
    );
    expect(g.furniture.pieceAt("house", free.x, free.y)).toBeUndefined();
    expect(g.furniture.stash).toEqual([]);
  });

  it("leaves furniture where it is when the house grows", () => {
    const g = bare();
    g.furniture.add("house", free.x, free.y, "oak-chair");
    g.houseTier = 1;
    carryFurniture(g, maps.get("house", 1), "house");
    expect(g.furniture.at("house", free.x, free.y)).toBe("oak-chair");
    expect(g.inventory.count("oak-chair")).toBe(0);
    expect(g.furniture.stash).toEqual([]);
  });

  it("carries pieces from the old tier 1 map, or the pack, or the stash", () => {
    const g = bare();
    const big = maps.get("house", 1);
    g.furniture.add("house-1", free.x, free.y, "oak-chair");
    g.furniture.add("house-1", 0, 0, "bookshelf"); // a wall tile
    carryFurniture(g, big, "house");
    expect([...g.furniture.each("house-1")]).toEqual([]);
    expect(g.furniture.at("house", free.x, free.y)).toBe("oak-chair");
    // The wall tile cannot hold the bookshelf, so it went to the pack.
    expect(g.furniture.at("house", 0, 0)).toBeUndefined();
    expect(g.inventory.count("bookshelf")).toBe(1);
    expect(g.furniture.stash).toEqual([]);
  });

  it("keeps a piece in the stash while the pack is full", () => {
    const g = bare();
    g.furniture.add("house-1", 0, 0, "bookshelf");
    while (g.inventory.room("bookshelf") > 0) g.inventory.add("wood", 99);
    carryFurniture(g, maps.get("house", 1), "house");
    expect(g.furniture.stash).toEqual(["bookshelf"]);
    g.inventory.remove("wood", 99);
    carryFurniture(g, maps.get("house", 1), "house");
    expect(g.furniture.stash).toEqual([]);
    expect(g.inventory.count("bookshelf")).toBe(1);
  });

  it("moves a save from before the merged house map into its frame", () => {
    const g = bare();
    g.furniture.add("house", 3, 3, "armchair");
    g.furniture.add("house-1", 12, 6, "oak-chair");
    g.chests.add("house", 4, 3, "chest");
    const raw = JSON.parse(serialize(g));
    delete raw.houseLayout;
    const back = deserialize(JSON.stringify(raw))!;
    // The old start room sat at the corner; it now sits at (31, 23).
    expect(back.furniture.at("house", 34, 32)).toBe("armchair");
    expect(back.furniture.at("house", 3, 3)).toBeUndefined();
    expect(back.chests.at("house", 35, 32)).toBe("chest");
    // The old tier 1 map moves right by the widening and down by the band.
    carryFurniture(back, maps.get("house", 1), "house");
    expect(back.furniture.at("house", 34, 33)).toBe("oak-chair");
  });

  it("moves a save in the 12 row frame (layout 2) down by the band and right by the widening", () => {
    const g = bare();
    g.furniture.add("house", 12, 5, "armchair");
    g.chests.add("house", 13, 5, "chest");
    const raw = JSON.parse(serialize(g));
    raw.houseLayout = 2;
    const back = deserialize(JSON.stringify(raw))!;
    expect(back.furniture.at("house", 34, 32)).toBe("armchair");
    expect(back.furniture.at("house", 12, 5)).toBeUndefined();
    expect(back.chests.at("house", 35, 32)).toBe("chest");
    // Saving writes the current layout, so loading again does not move it twice.
    const again = deserialize(serialize(back))!;
    expect(again.furniture.at("house", 34, 32)).toBe("armchair");
  });

  it("moves a layout 3 save right by the widening", () => {
    const g = bare();
    g.furniture.add("house", 12, 15, "armchair");
    g.chests.add("house", 13, 15, "chest");
    const raw = JSON.parse(serialize(g));
    raw.houseLayout = 3;
    const back = deserialize(JSON.stringify(raw))!;
    expect(back.furniture.at("house", 34, 32)).toBe("armchair");
    expect(back.chests.at("house", 35, 32)).toBe("chest");
  });

  it("moves a layout 4 save by (20, 11) and the layout 6 rows", () => {
    const g = bare();
    g.furniture.add("house", 12, 15, "armchair");
    g.chests.add("house", 13, 15, "chest");
    const raw = JSON.parse(serialize(g));
    raw.houseLayout = 4;
    const back = deserialize(JSON.stringify(raw))!;
    expect(back.furniture.at("house", 32, 32)).toBe("armchair");
    expect(back.furniture.at("house", 12, 15)).toBeUndefined();
    expect(back.chests.at("house", 33, 32)).toBe("chest");
  });

  it("moves a layout 5 save down by the rows inserted above each tile (layout 6)", () => {
    const g = bare();
    // Layout 5 tiles: start room (34, 26), kitchen (26, 23), upper floor (30, 15), attic (30, 3), south (47, 36).
    const spots: [number, number, string][] = [
      [34, 26, "armchair"],
      [26, 23, "oak-chair"],
      [30, 15, "bookshelf"],
      [30, 3, "oak-bed"],
      [47, 36, "armchair"],
    ];
    for (const [x, y, id] of spots) g.furniture.add("house", x, y, id);
    g.chests.add("house", 35, 26, "chest");
    const raw = JSON.parse(serialize(g));
    raw.houseLayout = 5;
    const back = deserialize(JSON.stringify(raw))!;
    // Rows inserted before layout 5 rows 0, 11, 21 and 32: 2, 4, 6 and 8 rows down.
    expect(back.furniture.at("house", 34, 32)).toBe("armchair");
    expect(back.furniture.at("house", 26, 29)).toBe("oak-chair");
    expect(back.furniture.at("house", 30, 19)).toBe("bookshelf");
    expect(back.furniture.at("house", 30, 5)).toBe("oak-bed");
    expect(back.furniture.at("house", 47, 44)).toBe("armchair");
    expect(back.chests.at("house", 35, 32)).toBe("chest");
    expect(legacyHouseTile("house", 34, 26, 5)).toEqual({
      map: "house",
      x: 34,
      y: 32,
    });
    expect(legacyHouseTile("house", 34, 26, 6)).toEqual({
      map: "house",
      x: 34,
      y: 26,
    });
  });

  it("does not move a save already in the new frame", () => {
    const g = bare();
    g.furniture.add("house", 12, 15, "armchair");
    const back = deserialize(serialize(g))!;
    expect(back.furniture.at("house", 12, 15)).toBe("armchair");
  });

  it("round trips, and old or bad saves load with none", () => {
    const g = bare();
    g.furniture.add("house", free.x, free.y, "armchair");
    g.furniture.stash.push("bookshelf");
    const back = deserialize(serialize(g))!;
    expect(back.furniture.at("house", free.x, free.y)).toBe("armchair");
    expect(back.furniture.stash).toEqual(["bookshelf"]);
    const raw = JSON.parse(serialize(g));
    delete raw.furniture;
    expect(deserialize(JSON.stringify(raw))!.furniture.count).toBe(0);
    raw.furniture = {
      placed: [
        { map: "farm", x: 1, y: 1, id: "armchair" },
        { map: "house", x: 1.5, y: 1, id: "armchair" },
        { map: "house", x: 2, y: 2, id: "nope" },
      ],
      stash: ["nope"],
    };
    const odd = deserialize(JSON.stringify(raw))!;
    expect(odd.furniture.count).toBe(0);
    expect(odd.furniture.stash).toEqual([]);
  });
});

describe("furniture catalogue", () => {
  it("needs house tier 1 and the money, once", () => {
    const g = bare();
    g.money = CATALOGUE_PRICE;
    expect(catalogueProblem(g)).toMatch(/first house upgrade/);
    g.houseTier = 1;
    expect(buyCatalogue(g)).toBe(true);
    expect(g.money).toBe(0);
    expect(buyCatalogue(g)).toBe(false);
    g.money = CATALOGUE_PRICE;
    expect(catalogueProblem(g)).toMatch(/already/);
  });
  it("buying gives the placeable catalogue item", () => {
    const g = bare();
    g.money = CATALOGUE_PRICE;
    g.houseTier = 1;
    expect(buyCatalogue(g)).toBe(true);
    expect(g.inventory.count(CATALOGUE_ITEM)).toBe(1);
    expect(itemById(CATALOGUE_ITEM)?.sellPrice).toBe(0);
    expect(
      placeFurniture(g, room, "house", free.x, free.y, CATALOGUE_ITEM).ok,
    ).toBe(true);
    expect(g.furniture.at("house", free.x, free.y)).toBe(CATALOGUE_ITEM);
  });
  it("the shop never lists catalogue-only pieces or the book", () => {
    const g = bare();
    g.money = 10_000;
    const only = FURNITURE.find((f) => f.catalogue && !isCorePiece(f))!;
    expect(
      dailyStock(1).some(
        (f) => (f.catalogue && !isCorePiece(f)) || f.catalogueBook,
      ),
    ).toBe(false);
    expect(buyFurniture(g, only.id)).toBe(false);
    expect(buyFurniture(g, CATALOGUE_ITEM)).toBe(false);
  });
  it("copies are free, repeatable, and stop when the pack is full", () => {
    const g = bare();
    const only = FURNITURE.find((f) => f.catalogue && !isCorePiece(f))!;
    expect(takeCatalogueCopy(g, only.id, only.style).ok).toBe(true);
    expect(takeCatalogueCopy(g, only.id, only.style).ok).toBe(true);
    expect(g.inventory.count(only.id)).toBe(2);
    expect(g.money).toBe(bare().money);
    expect(takeCatalogueCopy(g, CATALOGUE_ITEM).ok).toBe(false);
    expect(takeCatalogueCopy(g, "wood").ok).toBe(false);
  });
  it("an old save with the flag is given the item once", () => {
    const g = bare();
    g.catalogue = true;
    const raw = JSON.parse(serialize(g));
    const loaded = deserialize(JSON.stringify(raw))!;
    expect(loaded.furniture.stash).toEqual([CATALOGUE_ITEM]);
    expect(deserialize(serialize(loaded))!.furniture.stash).toEqual([
      CATALOGUE_ITEM,
    ]);
    loaded.furniture.stash = [];
    loaded.inventory.add(CATALOGUE_ITEM);
    expect(deserialize(serialize(loaded))!.furniture.stash.length).toBe(0);
  });
  it("saves, and an old save has no catalogue", () => {
    const g = bare();
    g.catalogue = true;
    expect(deserialize(serialize(g))?.catalogue).toBe(true);
    const raw = JSON.parse(serialize(bare()));
    delete raw.catalogue;
    expect(deserialize(JSON.stringify(raw))?.catalogue).toBe(false);
  });
});

describe("footprints and turns (note 130 F1)", () => {
  const def = (id: string) => FURNITURE.find((f) => f.id === id)!;
  /** A run of open floor tiles wide enough for the biggest rug, found by trying the placement. */
  const spot = (() => {
    for (let y = 2; y < 44; y++)
      for (let x = 2; x < 70; x++) {
        const g = bare();
        g.inventory.add("braided-rug");
        g.inventory.add("round-table");
        if (
          placeFurniture(g, room, "house", x, y, "braided-rug").ok &&
          canStand(g, room, "house", x, y, "round-table")
        )
          return { x, y };
      }
    throw new Error("no room");
  })();
  const { x, y } = spot;
  const pack = (...ids: string[]) => {
    const g = bare();
    for (const id of ids) g.inventory.add(id);
    return g;
  };

  it("lists footprint tiles and swaps them on an odd turn", () => {
    expect(footprintSize(def("rag-rug"), 0)).toEqual([3, 2]);
    expect(footprintSize(def("rag-rug"), 1)).toEqual([2, 3]);
    expect(footprintTiles(5, 5, def("writing-desk"), 0)).toEqual([
      { x: 5, y: 5 },
      { x: 6, y: 5 },
    ]);
    expect(footprintTiles(5, 5, def("writing-desk"), 1)).toEqual([
      { x: 5, y: 5 },
      { x: 5, y: 6 },
    ]);
    expect(footprintSize(def("oak-chair"), 3)).toEqual([1, 1]);
  });

  it("puts the anchor by the facing", () => {
    const f = { x: 10, y: 10 };
    expect(anchorFromFaced(f, "up", 3, 2)).toEqual({ x: 10, y: 9 });
    expect(anchorFromFaced(f, "down", 3, 2)).toEqual({ x: 10, y: 10 });
    expect(anchorFromFaced(f, "right", 3, 2)).toEqual({ x: 10, y: 10 });
    expect(anchorFromFaced(f, "left", 3, 2)).toEqual({ x: 8, y: 10 });
  });

  it("covers every tile, refuses overlap and lifts from any tile", () => {
    const g = pack("round-table", "oak-chair");
    expect(placeFurniture(g, room, "house", x, y, "round-table").ok).toBe(true);
    for (const [dx = 0, dy = 0] of [
      [0, 0],
      [1, 0],
      [0, 1],
      [1, 1],
    ]) {
      expect(g.furniture.at("house", x + dx, y + dy)).toBe("round-table");
      expect(g.furniture.blocks("house", x + dx, y + dy)).toBe(true);
    }
    expect(g.furniture.recordAt("house", x + 1, y + 1)).toMatchObject({ x, y });
    expect(placeFurniture(g, room, "house", x + 1, y + 1, "oak-chair")).toEqual(
      { ok: false, reason: "cannot place here" },
    );
    expect(pickUpFurniture(g, "house", x + 1, y + 1).ok).toBe(true);
    expect(g.furniture.count).toBe(0);
    expect(g.inventory.count("round-table")).toBe(1);
  });

  it("lets a piece stand on a rug and a rug go under a piece", () => {
    const g = pack("rag-rug", "oak-chair", "braided-rug", "round-table");
    expect(placeFurniture(g, room, "house", x, y, "rag-rug").ok).toBe(true);
    expect(placeFurniture(g, room, "house", x + 1, y, "oak-chair").ok).toBe(
      true,
    );
    expect(g.furniture.at("house", x + 1, y)).toBe("oak-chair");
    expect(g.furniture.blocks("house", x, y)).toBe(false);
  });

  it("will not lift a rug with a piece on it", () => {
    const g = pack("rag-rug", "oak-chair");
    placeFurniture(g, room, "house", x, y, "rag-rug");
    placeFurniture(g, room, "house", x + 1, y, "oak-chair");
    expect(pickUpFurniture(g, "house", x, y)).toEqual({
      ok: false,
      reason: "clear the rug first",
    });
    expect(g.furniture.count).toBe(2);
    pickUpFurniture(g, "house", x + 1, y);
    expect(pickUpFurniture(g, "house", x, y).ok).toBe(true);
  });

  it("allows a rug under a piece already standing, and one rug only", () => {
    const g = pack("round-table", "rag-rug", "reed-mat");
    placeFurniture(g, room, "house", x + 1, y + 1, "round-table");
    expect(placeFurniture(g, room, "house", x, y, "rag-rug").ok).toBe(true);
    expect(placeFurniture(g, room, "house", x + 2, y, "reed-mat").ok).toBe(
      false,
    );
  });

  it("refuses a turn the piece cannot take", () => {
    const g = pack("round-table", "oak-chair");
    expect(placeFurniture(g, room, "house", x, y, "round-table", 1).ok).toBe(
      false,
    );
    expect(placeFurniture(g, room, "house", x, y, "oak-chair", 4).ok).toBe(
      false,
    );
    expect(placeFurniture(g, room, "house", x, y, "oak-chair", 3).ok).toBe(
      true,
    );
  });

  it("a square piece placed with a turn in a save loads and draws as turn 0", () => {
    const g = pack("farmhouse-table");
    expect(placeFurniture(g, room, "house", x, y, "farmhouse-table").ok).toBe(
      true,
    );
    const f = new Furniture();
    f.load({
      placed: [{ map: "house", x, y, id: "farmhouse-table", rot: 1 }],
      stash: [],
    });
    expect(f.recordAt("house", x, y)?.rot).toBeUndefined();
    expect(f.stash).toEqual([]);
    expect(canTurnTo(furnitureById("farmhouse-table"), 1)).toBe(false);
    const has = (k: string) => k === "farmhouse-table-0";
    expect(
      furnitureFrame(
        "farmhouse-table",
        f.recordAt("house", x, y)?.rot ?? 0,
        has,
      )?.key,
    ).toBe("farmhouse-table-0");
  });

  it("keeps the turn through a save and sends a piece that no longer fits to the stash", () => {
    const g = pack("writing-desk");
    expect(placeFurniture(g, room, "house", x, y, "writing-desk", 1).ok).toBe(
      true,
    );
    const back = deserialize(serialize(g))!;
    expect(back!.furniture.recordAt("house", x, y + 1)).toMatchObject({
      id: "writing-desk",
      rot: 1,
    });
    // An older save: 1 by 1 rugs side by side, now 3 by 2 and overlapping.
    const raw = {
      placed: [
        { map: "house", x, y, id: "rag-rug" },
        { map: "house", x: x + 1, y, id: "rag-rug" },
      ],
      stash: [],
    };
    const f = new Furniture();
    f.load(raw);
    expect(f.count).toBe(1);
    expect(f.stash).toEqual(["rag-rug"]);
  });
});

describe("footprint checks beyond the anchor (note 130 F2)", () => {
  it("steps a turn through only the turns the piece can take", () => {
    const chair = furnitureById("oak-chair");
    expect([0, 1, 2, 3, 0].map((r) => nextTurn(chair, r))).toEqual([
      1, 2, 3, 0, 1,
    ]);
    const rug = furnitureById("rag-rug");
    expect(nextTurn(rug, 0)).toBe(1);
    expect(nextTurn(rug, 1)).toBe(0);
    expect(nextTurn(furnitureById("round-table"), 0)).toBe(0);
    expect(nextTurn(undefined, 0)).toBe(0);
  });

  it("a renovation is not taken back while a piece covers its area with a far tile", () => {
    const g = bare();
    g.houseTier = 2;
    g.money = 100000;
    expect(orderRenovation(g, "cubby")).toBe(true);
    const area = renoArea("cubby");
    const tiles = [...area].map(
      (k) => k.split(",").map(Number) as [number, number],
    );
    const at = tiles.find(([x, y]) => !area.has(`${x - 1},${y}`))!;
    // A 2 by 1 piece anchored just outside the area, reaching into it.
    g.furniture.add(HOUSE_MAP, at[0] - 1, at[1], "bookshelf");
    expect(renoRefundProblem(g, "cubby")).toMatch(/Clear your furniture/);
  });
});

describe("wall pieces (note 130 F3)", () => {
  const spots = (() => {
    const out: { x: number; y: number }[] = [];
    for (let y = 0; y < room.height; y++)
      for (let x = 0; x < room.width; x++)
        if (room.isBackWall(x, y)) out.push({ x, y });
    return out;
  })();
  const wall = spots[0]!;
  const withPlanter = () => {
    const g = bare();
    g.inventory.add("hanging-planter");
    g.inventory.add("hanging-planter");
    return g;
  };

  it("hangs on a back wall tile and never turns", () => {
    expect(spots.length).toBeGreaterThan(0);
    const g = withPlanter();
    expect(
      placeFurniture(g, room, "house", wall.x, wall.y, "hanging-planter").ok,
    ).toBe(true);
    expect(g.furniture.at("house", wall.x, wall.y)).toBe("hanging-planter");
    expect(
      placeFurniture(
        g,
        room,
        "house",
        spots[1]!.x,
        spots[1]!.y,
        "hanging-planter",
        1,
      ).ok,
    ).toBe(false);
  });

  it("is refused on the floor", () => {
    const g = withPlanter();
    expect(
      placeFurniture(g, room, "house", free.x, free.y, "hanging-planter").ok,
    ).toBe(false);
  });

  it("is refused on a wall tile with no floor below", () => {
    const g = withPlanter();
    const bad = (() => {
      for (let y = 0; y < room.height; y++)
        for (let x = 0; x < room.width; x++)
          if (room.isBlocked(x, y) && !room.isBackWall(x, y)) return { x, y };
      throw new Error("none");
    })();
    expect(
      placeFurniture(g, room, "house", bad.x, bad.y, "hanging-planter").ok,
    ).toBe(false);
  });

  it("is refused where another hangs, but a floor piece fits below", () => {
    const g = withPlanter();
    placeFurniture(g, room, "house", wall.x, wall.y, "hanging-planter");
    expect(canStand(g, room, "house", wall.x, wall.y, "hanging-planter")).toBe(
      false,
    );
    g.inventory.add("wooden-stool");
    expect(
      placeFurniture(g, room, "house", wall.x, wall.y + 1, "wooden-stool").ok,
    ).toBe(true);
  });

  it("is picked up by facing the wall tile, and saves", () => {
    const g = withPlanter();
    placeFurniture(g, room, "house", wall.x, wall.y, "hanging-planter");
    const back = deserialize(serialize(g))!;
    expect(back.furniture.at("house", wall.x, wall.y)).toBe("hanging-planter");
    expect(back.furniture.recordAt("house", wall.x, wall.y)?.rot).toBe(
      undefined,
    );
    expect(back.furniture.blocks("house", wall.x, wall.y)).toBe(false);
    expect(pickUpFurniture(g, "house", wall.x, wall.y).ok).toBe(true);
    expect(g.furniture.at("house", wall.x, wall.y)).toBeUndefined();
  });
});

describe("tables show an item and seats are sat on (note 130 F4)", () => {
  const spot = (() => {
    for (let y = 0; y < 44; y++)
      for (let x = 0; x < 74; x++)
        if (canStand(bare(), room, "house", x, y, "round-table", 0))
          return { x, y };
    throw new Error("no table spot");
  })();
  const withTable = () => {
    const g = bare();
    g.furniture.add("house", spot.x, spot.y, "round-table", 0);
    return g;
  };

  it("puts an item on a 2 by 2 table from a non-anchor tile and takes it back", () => {
    const g = withTable();
    g.inventory.add("parsnip", 2);
    expect(putOnTable(g, "house", spot.x + 1, spot.y + 1, "parsnip").ok).toBe(
      true,
    );
    expect(g.inventory.count("parsnip")).toBe(1);
    expect(g.furniture.pieceAt("house", spot.x, spot.y)?.item).toBe("parsnip");
    expect(putOnTable(g, "house", spot.x, spot.y, "parsnip").ok).toBe(false);
    expect(takeFromTable(g, "house", spot.x + 1, spot.y).ok).toBe(true);
    expect(g.inventory.count("parsnip")).toBe(2);
    expect(g.furniture.pieceAt("house", spot.x, spot.y)?.item).toBeUndefined();
  });

  it("refuses furniture and tools, and lifting a table that shows an item", () => {
    const g = withTable();
    g.inventory.add("oak-chair");
    g.inventory.add("parsnip");
    expect(putOnTable(g, "house", spot.x, spot.y, "oak-chair").ok).toBe(false);
    expect(putOnTable(g, "house", spot.x, spot.y, "axe").ok).toBe(false);
    putOnTable(g, "house", spot.x, spot.y, "parsnip");
    expect(pickUpFurniture(g, "house", spot.x, spot.y).ok).toBe(false);
    expect(g.furniture.has("round-table")).toBe(true);
    takeFromTable(g, "house", spot.x, spot.y);
    expect(pickUpFurniture(g, "house", spot.x, spot.y).ok).toBe(true);
  });

  it("keeps the item through a save, and drops an unknown one", () => {
    const g = withTable();
    g.inventory.add("parsnip");
    putOnTable(g, "house", spot.x, spot.y, "parsnip");
    const back = deserialize(serialize(g))!;
    expect(back.furniture.pieceAt("house", spot.x, spot.y)?.item).toBe(
      "parsnip",
    );
    const f = new Furniture();
    f.load({
      placed: [
        { map: "house", ...spot, id: "round-table", item: "nonsense-item" },
      ],
      stash: [],
    });
    expect(f.pieceAt("house", spot.x, spot.y)?.item).toBeUndefined();
  });

  it("sends the item to the stash with a table that has no room", () => {
    const g = withTable();
    g.inventory.add("parsnip");
    putOnTable(g, "house", spot.x, spot.y, "parsnip");
    const rec = g.furniture.pieceAt("house", spot.x, spot.y)!;
    rec.map = "house-1";
    while (g.inventory.room("parsnip") > 0) g.inventory.add("wood", 99);
    const wall = maps.get("house", 1);
    g.furniture.removeRecord(rec);
    g.furniture.add("house-1", 0, 0, "round-table", 0);
    g.furniture.pieceAt("house-1", 0, 0)!.item = "parsnip";
    carryFurniture(g, wall, "house");
    expect(g.furniture.stash.sort()).toEqual(["parsnip", "round-table"]);
    const back = deserialize(serialize(g))!;
    expect(back.furniture.stash.sort()).toEqual(["parsnip", "round-table"]);
  });

  it("finds the seat tile and its facing from the turn", () => {
    const g = bare();
    g.furniture.add("house", spot.x, spot.y, "oak-chair", 2);
    expect(seatAt(g, "house", spot.x, spot.y)).toEqual({
      x: spot.x,
      y: spot.y,
      facing: "up",
    });
    expect(seatAt(g, "house", spot.x + 1, spot.y)).toBeUndefined();
  });
});

describe("furniture light (note 130 F5)", () => {
  const spot = (() => {
    for (let y = 2; y < 44; y++)
      for (let x = 2; x < 70; x++)
        if (canStand(bare(), room, "house", x, y, "stone-hearth-screen", 0))
          return { x, y };
    throw new Error("no spot");
  })();

  it("glows a lamp from its footprint middle, only when dark", () => {
    const g = bare();
    g.furniture.add("house", spot.x, spot.y, "oak-chair", 0);
    expect(lightLayer(g, "house", undefined, true)).toEqual([]);
    g.furniture.add("house", spot.x + 2, spot.y, "oil-lamp", 0);
    expect(lightLayer(g, "house", undefined, false)).toEqual([]);
    expect(lightLayer(g, "house", undefined, true)).toEqual([
      { x: spot.x + 2, y: spot.y, radius: 6, onlyAtNight: true },
    ]);
  });

  it("lights a 2 by 1 hearth only when lit, toggled from its right tile, and keeps it in saves", () => {
    const g = bare();
    g.furniture.add("house", spot.x, spot.y, "stone-hearth-screen", 0);
    expect(lightLayer(g, "house", undefined, true)).toEqual([]);
    expect(toggleHearth(g, "house", spot.x + 1, spot.y).ok).toBe(true);
    expect(lightLayer(g, "house", undefined, false)).toEqual([
      { x: spot.x + 1, y: spot.y, radius: 4, onlyAtNight: false },
    ]);
    const back = deserialize(serialize(g))!;
    expect(back.furniture.pieceAt("house", spot.x, spot.y)?.lit).toBe(true);
    expect(toggleHearth(g, "house", spot.x, spot.y).ok).toBe(true);
    expect(lightLayer(g, "house", undefined, false)).toEqual([]);
    expect(toggleHearth(g, "house", spot.x + 9, spot.y).ok).toBe(false);
  });

  it("puts a lifted hearth out", () => {
    const g = bare();
    g.furniture.add("house", spot.x, spot.y, "stone-hearth-screen", 0);
    toggleHearth(g, "house", spot.x, spot.y);
    expect(pickUpFurniture(g, "house", spot.x + 1, spot.y).ok).toBe(true);
    expect(
      placeFurniture(g, room, "house", spot.x, spot.y, "stone-hearth-screen")
        .ok,
    ).toBe(true);
    expect(g.furniture.pieceAt("house", spot.x, spot.y)?.lit).toBeUndefined();
  });

  it("glows a wall piece with a light", () => {
    const def = {
      id: "test-wall-lamp",
      name: "t",
      price: 1,
      color: "#fff",
      wall: true,
      kind: "lamp",
      light: 2,
    };
    FURNITURE.push(def);
    try {
      const g = bare();
      g.furniture.add("house", 5, 5, def.id, 0);
      expect(lightLayer(g, "house", undefined, true)).toEqual([
        { x: 5, y: 5, radius: 2, onlyAtNight: true },
      ]);
    } finally {
      FURNITURE.pop();
    }
  });
});

describe("per-people catalogues and the start set (note 130 F6b)", () => {
  it("gives each style only its own pieces, Brimmer also the unstyled", () => {
    for (const style of [
      "human",
      "brimmer",
      "elf",
      "dwarf",
      "wizard",
    ] as const) {
      const stock = catalogueStock(style);
      expect(stock.length, style).toBeGreaterThanOrEqual(11);
      for (const f of stock)
        expect(
          f.style === style || (style === "brimmer" && !f.style),
          f.id,
        ).toBe(true);
      expect(
        stock.some((f) => f.style === style),
        style,
      ).toBe(true);
      expect(
        stock.every((f) => !f.keepsake && !f.festival && !f.catalogueBook),
      ).toBe(true);
    }
    expect(catalogueStock("elf").some((f) => !f.style)).toBe(false);
    expect(catalogueStock("brimmer").some((f) => !f.style)).toBe(true);
  });

  it("sells a catalogue once per style", () => {
    const g = newGame();
    g.houseTier = 1;
    g.money = 1_000_000;
    expect(buyCatalogue(g, "elf")).toBe(true);
    expect(g.inventory.count("elf-catalogue")).toBe(1);
    expect(catalogueProblem(g, "elf")).toMatch(/already/);
    expect(g.catalogue).toBe(false);
    expect(takeCatalogueCopy(g, "oak-chair", "elf").ok).toBe(false);
    expect(buyCatalogue(g)).toBe(true);
    expect(g.catalogue).toBe(true);
  });

  it("draws the daily pick from core pieces too, never festival, keepsake or token", () => {
    const seen = new Set<string>();
    for (let d = 1; d <= 400; d++)
      for (const f of dailyStock(d)) seen.add(f.id);
    const ids = [...seen].map((id) => furnitureById(id)!);
    expect(ids.some((f) => f.style && f.catalogue)).toBe(true);
    for (const f of ids) {
      expect(
        f.festival || f.keepsake || f.station || f.catalogueBook,
        f.id,
      ).toBeFalsy();
      if (f.catalogue)
        expect(CORE_KINDS as readonly string[]).toContain(f.kind);
    }
  });

  // The window is built into the house since 2026-12-17 (note 135), so eight pieces with the trunk (note 148).
  it("starts a new game with the start pieces, the dresser and the mirror placed and none sellable", () => {
    const g = newGame();
    const want = [
      "oak-bed",
      "cottage-hearth",
      "farmhouse-table",
      "rush-chair",
      "wool-rug",
      "pottery-plant",
      "oriel-keepsake",
      "oriel-trunk",
      "home-mirror",
      "pine-wardrobe",
    ];
    for (const id of want)
      expect(g.furniture.has(id) || g.furniture.stash.includes(id), id).toBe(
        true,
      );
    expect(g.furniture.stash).toEqual([]);
    expect(g.furniture.count).toBe(10);
    expect(g.furniture.has("cottage-window")).toBe(false);
    expect(itemById("oriel-keepsake")?.keep).toBe(true);
    g.inventory.add("oriel-keepsake");
    expect(sell(g.inventory, g, "oriel-keepsake")).toBe(0);
  });
});

describe("festival pieces and keepsake lamps take their sizes (note 154)", () => {
  const empty = bare();
  const findSpot = (id: string) => {
    for (let y = 2; y < 44; y++)
      for (let x = 2; x < 70; x++)
        if (canStand(empty, room, "house", x, y, id, 0)) return { x, y };
    throw new Error(`no spot for ${id}`);
  };
  /** A floor tile with a wall or other blocked tile to its right. */
  const byWall = (() => {
    for (let y = 2; y < 44; y++)
      for (let x = 2; x < 70; x++)
        if (
          canStand(empty, room, "house", x, y, "wooden-stool") &&
          room.isBlocked(x + 1, y)
        )
          return { x, y };
    throw new Error("no spot by a wall");
  })();
  const wallRun = (() => {
    for (let y = 0; y < room.height; y++)
      for (let x = 0; x < room.width; x++)
        if (canStand(empty, room, "house", x, y, "pine-garland"))
          return { x, y };
    throw new Error("no 2 wide wall");
  })();

  it("hangs a 2 wide wall piece and takes it up from either tile", () => {
    for (const id of ["pine-garland", "lantern-string"]) {
      const g = bare();
      g.inventory.add(id);
      expect(
        placeFurniture(g, room, "house", wallRun.x, wallRun.y, id).ok,
      ).toBe(true);
      expect(g.furniture.wallAt("house", wallRun.x + 1, wallRun.y)?.id).toBe(
        id,
      );
      expect(g.furniture.blocks("house", wallRun.x, wallRun.y)).toBe(false);
      const back = deserialize(serialize(g))!;
      expect(back.furniture.wallAt("house", wallRun.x, wallRun.y)?.id).toBe(id);
      expect(pickUpFurniture(g, "house", wallRun.x + 1, wallRun.y).ok).toBe(
        true,
      );
      expect(g.inventory.count(id)).toBe(1);
    }
  });

  it("sends an old save's misfits to the stash and loses none", () => {
    const g = bare();
    const pair = findSpot("harvest-bench");
    // As saved before note 154: every piece 1x1 and on the floor.
    const placed = [
      { map: "house", ...findSpot("wooden-stool"), id: "winter-wreath" },
      { map: "house", ...byWall, id: "harvest-bench" },
    ];
    const raw = JSON.parse(serialize(g));
    raw.furniture = { placed, stash: [] };
    const back = deserialize(JSON.stringify(raw))!;
    expect(back.furniture.count).toBe(0);
    expect(back.furniture.stash.sort()).toEqual([
      "harvest-bench",
      "winter-wreath",
    ]);
    // Two old 1x1 benches side by side now overlap: one stays, one waits.
    raw.furniture.placed = [
      { map: "house", ...pair, id: "harvest-bench" },
      { map: "house", x: pair.x + 1, y: pair.y, id: "sleigh-bench" },
    ];
    const two = deserialize(JSON.stringify(raw))!;
    expect(two.furniture.pieceAt("house", pair.x + 1, pair.y)?.id).toBe(
      "harvest-bench",
    );
    expect(two.furniture.count).toBe(1);
    expect(two.furniture.stash).toEqual(["sleigh-bench"]);
  });

  it("seats the benches, hay bale and fireside chair", () => {
    for (const id of [
      "harvest-bench",
      "sleigh-bench",
      "hay-bale-seat",
      "fireside-chair",
    ]) {
      const g = bare();
      const at = findSpot(id);
      g.furniture.add("house", at.x, at.y, id);
      expect(seatAt(g, "house", at.x, at.y)?.facing, id).toBe("down");
    }
  });

  it("lights the market fireplace by hand and the lamps at night", () => {
    const g = bare();
    const at = findSpot("market-fireplace");
    g.furniture.add("house", at.x, at.y, "market-fireplace");
    expect(lightLayer(g, "house", undefined, true)).toEqual([]);
    expect(toggleHearth(g, "house", at.x + 1, at.y).ok).toBe(true);
    expect(lightLayer(g, "house", undefined, false)[0]?.radius).toBe(4);
    for (const [id, radius] of [
      ["gourd-lamp", 3],
      ["snow-lamp", 4],
      ["frost-glass-candle", 3],
      ["lantern-string", 3],
      ["steadfast-lamp", 3],
      ["green-glass-lantern", 3],
    ] as const) {
      const h = bare();
      h.furniture.add("house", at.x, at.y, id);
      expect(lightLayer(h, "house", undefined, true)[0]?.radius, id).toBe(
        radius,
      );
      expect(lightLayer(h, "house", undefined, false), id).toEqual([]);
    }
  });
});
