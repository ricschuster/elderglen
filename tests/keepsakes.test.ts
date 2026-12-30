import { describe, expect, it } from "vitest";
import icons from "../art/placed/keepsakes-16x16.json";
import { maps } from "../src/content/maps";
import { isClear } from "../src/core/actions";
import { BUNDLES, Hall, rewardText } from "../src/core/bundles";
import { farmDecorAt, pickUpFarmDecor } from "../src/core/farmdecor";
import {
  carpenterStock,
  catalogueStock,
  furnitureById,
} from "../src/core/furniture";
import { resolveUse, type UseContext } from "../src/core/interact";
import { Inventory } from "../src/core/inventory";
import { itemById } from "../src/core/items";
import {
  KEEPSAKES,
  keepsakeById,
  keepsakeLoop,
  keepsakeStillKey,
} from "../src/core/keepsakes";
import { openLetter } from "../src/core/mail";
import { START } from "../src/core/maps";
import { dropOnTrash } from "../src/core/packmenu";
import { placeableById } from "../src/core/placeables";
import { deserialize, newGame, serialize } from "../src/core/save";
import { ShippingBin } from "../src/core/shipping";
import { sell } from "../src/core/shop";
import { giftable } from "../src/core/townfolk";
import { fillBundle } from "./hall-helpers";

const bundle = (id: string) => BUNDLES.find((b) => b.id === id)!;

describe("hall keepsakes", () => {
  it("are eleven, one to each of their bundles, standing on the farm or in the house", () => {
    expect(KEEPSAKES).toHaveLength(11);
    expect(
      BUNDLES.filter((b) => b.reward.keepsake)
        .map((b) => `${b.id} ${b.reward.keepsake}`)
        .sort(),
    ).toEqual(KEEPSAKES.map((k) => `${k.bundle} ${k.id}`).sort());
    for (const k of KEEPSAKES)
      expect(
        !!furnitureById(k.id) || !!placeableById(k.id),
        `${k.id} can be placed`,
      ).toBe(true);
  });

  it("each have a drawn 16 by 16 pack icon", () => {
    expect(icons.cell).toEqual([16, 16]);
    expect([...icons.names].sort()).toEqual(
      KEEPSAKES.map((k) => `keepsake-icon-${k.id}`).sort(),
    );
  });

  it("come with the machine when the bundle is finished", () => {
    const hall = new Hall();
    const inv = new Inventory();
    const def = bundle("winter-foraging");
    fillBundle(hall, inv, { money: 0 }, def);
    expect(inv.count("seed-maker")).toBe(1);
    expect(inv.count("snowdrop-pot")).toBe(1);
    expect(rewardText(def)).toContain("Snowdrop pot");
  });

  it("are never sold, shipped, given away or thrown away, and are not stocked", () => {
    for (const k of KEEPSAKES) {
      const inv = new Inventory();
      inv.add(k.id);
      expect(itemById(k.id)?.keep, k.id).toBe(true);
      expect(sell(inv, { money: 0 }, k.id, 1), k.id).toBe(0);
      const g = newGame();
      g.inventory.add(k.id);
      expect(new ShippingBin().ship(g.inventory, k.id, 1), k.id).toBe(0);
      expect(giftable(k.id), k.id).toBe(false);
      const at = inv.save().findIndex((s) => s?.id === k.id);
      expect(dropOnTrash(inv, at, true).kind, k.id).toBe("refused");
      expect(inv.count(k.id)).toBe(1);
      expect(carpenterStock(1).some((f) => f.id === k.id)).toBe(false);
      expect(catalogueStock().some((f) => f.id === k.id)).toBe(false);
      expect(placeableById(k.id)?.price).toBeUndefined();
    }
  });

  it("stand on the farm from the Use button and are picked up again", () => {
    const g = newGame();
    const map = maps.get(START.map);
    const ctx = {
      map,
      mapId: START.map,
      facing: "down",
      personAt: () => false,
      rockAt: () => false,
      litBombAt: () => false,
    } as unknown as UseContext;
    const spot = map.tillableTiles().find((t) => isClear(g, map, t.x, t.y))!;
    const by = g.players.localId;
    g.inventory.add("sunday-scarecrow");
    const held = { kind: "item", id: "sunday-scarecrow", count: 1 } as const;
    resolveUse(g, by, ctx, held, spot);
    expect(farmDecorAt(g, spot.x, spot.y)?.id).toBe("sunday-scarecrow");
    expect(pickUpFarmDecor(g, spot.x, spot.y).ok).toBe(true);
    expect(g.inventory.count("sunday-scarecrow")).toBe(1);
  });

  it("follow the season, the night and the storm", () => {
    const tapestry = keepsakeById("valley-tapestry")!;
    expect(keepsakeStillKey(tapestry, "winter")).toBe(
      "keepsake-valley-tapestry-winter",
    );
    const owl = keepsakeById("carved-owl")!;
    const bird = keepsakeById("bird-table")!;
    const day = { night: false, weather: "sunny" } as const;
    const night = { night: true, weather: "sunny" } as const;
    expect(keepsakeLoop(owl, day)).toBeUndefined();
    expect(keepsakeLoop(owl, night)).toBeDefined();
    expect(keepsakeLoop(bird, night)).toBeUndefined();
    expect(keepsakeLoop(bird, day)).toBeDefined();
    const cock = keepsakeById("weathercock")!;
    expect(
      keepsakeLoop(cock, { night: false, weather: "stormy" })!.frames,
    ).toBe(6);
    expect(keepsakeLoop(cock, day)!.frames).toBe(3);
  });

  it("come by letter, once, to a save that finished the bundle before them", () => {
    const g = newGame();
    fillBundle(g.hall, new Inventory(), g, bundle("woodland"));
    const old = JSON.parse(serialize(g)) as Record<string, unknown>;
    delete old.hallKeepsakes;
    const loaded = deserialize(JSON.stringify(old))!;
    const letters = () =>
      loaded.mail.save().filter((e) => e.id.startsWith("keepsake-"));
    expect(letters().map((e) => e.id)).toEqual(["keepsake-carved-owl"]);
    expect(openLetter(loaded, "keepsake-carved-owl").ok).toBe(true);
    expect(loaded.inventory.count("carved-owl")).toBe(1);
    const again = deserialize(serialize(loaded))!;
    expect(again.mail.entry("keepsake-carved-owl")?.state).toBe("taken");
    expect(again.inventory.count("carved-owl")).toBe(1);
  });

  it("send no letter to a save made with them", () => {
    const g = newGame();
    fillBundle(g.hall, g.inventory, g, bundle("woodland"));
    const loaded = deserialize(serialize(g))!;
    expect(loaded.mail.has("keepsake-carved-owl")).toBe(false);
  });
});
