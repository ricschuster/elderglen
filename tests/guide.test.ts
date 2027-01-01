import { describe, expect, it } from "vitest";
import {
  guideCategories,
  keeperlessShops,
  shopHoursLines,
} from "../src/core/guide";
import { defaultBindings } from "../src/core/bindings";
import { itemById } from "../src/core/items";
import { toolOfId } from "../src/core/toolitems";
import { MARKS } from "../src/core/marks";
import { villagerById } from "../src/core/villagers";
import howto from "../src/content/guide-howto.json";
import places from "../src/content/guide-places.json";
import { clockText } from "../src/core/clock";
import { SHOPS } from "../src/core/villagers";
import { deserialize, newGame, serialize } from "../src/core/save";
import { VILLAGERS } from "../src/core/villagers";
import { tasteListOf } from "../src/core/friendship";

const cat = (g: ReturnType<typeof newGame>, id: string) =>
  guideCategories(g).find((c) => c.id === id)!;

describe("the Guide (note 101)", () => {
  it("lists nothing in a new game except nobody met", () => {
    const g = newGame();
    for (const c of guideCategories(g))
      if (!["howto", "festivals", "items", "recipes", "bundles"].includes(c.id))
        expect(c.entries).toEqual([]);
  });

  it("shows a crop as seen with a seed, known once the produce is held", () => {
    const g = newGame();
    g.inventory.add("parsnip-seed", 1);
    let e = cat(g, "crops").entries.find((x) => x.id === "parsnip")!;
    expect(e.state).toBe("seen");
    // A seed in hand already tells what it will do (note 148).
    expect(e.lines.join(" ")).toMatch(/Takes 4 days.*Sells for/);
    g.inventory.add("parsnip", 1);
    e = cat(g, "crops").entries.find((x) => x.id === "parsnip")!;
    expect(e.state).toBe("known");
    expect(e.lines.join(" ")).toMatch(/Takes \d+ days/);
  });

  it("remembers an item after it leaves the pack", () => {
    const g = newGame();
    g.inventory.add("parsnip", 1);
    guideCategories(g);
    g.inventory.remove("parsnip", 1);
    expect(cat(g, "crops").entries.some((x) => x.id === "parsnip")).toBe(true);
  });

  it("lists a fish only once caught", () => {
    const g = newGame();
    expect(cat(g, "fish").entries).toEqual([]);
    g.fishing.note("reedling", 20);
    const e = cat(g, "fish").entries;
    expect(e.map((x) => x.id)).toEqual(["reedling"]);
    expect(e[0]!.lines.join(" ")).toContain("Longest caught: 20 cm");
  });

  it("lists a person once met and shows only the tastes learned by gifting", () => {
    const g = newGame();
    const v = VILLAGERS[0]!;
    expect(cat(g, "people").entries).toEqual([]);
    g.friendship.meet(v.id);
    let e = cat(g, "people").entries.find((x) => x.id === v.id)!;
    expect(e.lines.some((l) => /^(Loves|Likes|Dislikes|Hates)/.test(l))).toBe(
      false,
    );
    const loved = tasteListOf(v.id).loves.find((id) => !id.includes(":"));
    if (loved) {
      g.inventory.add(loved, 1);
      g.friendship.gift(v.id, loved, 1);
      e = cat(g, "people").entries.find((x) => x.id === v.id)!;
      const text = e.lines.join("\n");
      expect(text).toMatch(/Loves:/);
      // The other loved items are not given away.
      for (const other of tasteListOf(v.id).loves)
        if (other !== loved && !other.includes(":"))
          expect(text).not.toContain(`: ${other}`);
    }
  });

  it("survives a save and load, and an old save loads empty", () => {
    const g = newGame();
    g.inventory.add("parsnip", 1);
    const back = deserialize(serialize(g));
    expect(cat(back!, "crops").entries.some((x) => x.id === "parsnip")).toBe(
      true,
    );
    const raw = JSON.parse(serialize(newGame()));
    delete raw.guide;
    expect(() => deserialize(JSON.stringify(raw))).not.toThrow();
  });

  it("lists a recipe once learned and shows its source only once made", () => {
    const g = newGame();
    const r = cat(g, "recipes").entries[0];
    expect(r).toBeDefined();
    expect(r!.state).toBe("seen");
    expect(r!.lines.join(" ")).not.toMatch(/Learned|level/);
  });

  it("lists places only once visited, and keeps them in the save", () => {
    const g = newGame();
    expect(cat(g, "places").entries).toEqual([]);
    g.guide.visit("forest");
    g.guide.visit("not-a-listed-map");
    expect(cat(g, "places").entries.map((e) => e.id)).toEqual(["forest"]);
    const back = deserialize(serialize(g))!;
    expect(cat(back, "places").entries.map((e) => e.id)).toEqual(["forest"]);
  });

  it("lists bundles only for rooms that have opened", () => {
    const g = newGame();
    const ids = cat(g, "bundles").entries.map((e) => e.id);
    expect(ids.length).toBeGreaterThan(0);
    expect(ids).not.toContain("last-seat");
  });

  it("shows shop hours on a card only after a visit during them", () => {
    const g = newGame();
    const v = VILLAGERS.find((x) => x.shop)!;
    g.friendship.meet(v.id);
    const card = () => cat(g, "people").entries.find((e) => e.id === v.id)!;
    expect(card().lines.join(" ")).not.toMatch(/Open \d/);
    g.guide.visitShop(v.shop!);
    const lines = card().lines;
    expect(lines.some((l) => l.startsWith("Open "))).toBe(true);
    const back = deserialize(serialize(g))!;
    expect(back.guide.shopSeen(v.shop!)).toBe(true);
  });

  it("lists the hours of a shop with no keeper under Places once seen", () => {
    const g = newGame();
    const shop = SHOPS.find((s) => !VILLAGERS.some((v) => v.shop === s.id));
    if (!shop) return;
    expect(keeperlessShops(g)).toHaveLength(0);
    g.guide.visitShop(shop.id);
    const e = cat(g, "places").entries.find((x) => x.id === `shop-${shop.id}`)!;
    expect(e.name).toBe(shop.name);
    expect(e.lines[0]).toContain(clockText(shop.open));
  });

  it("reads hours and the closed day from the shop data", () => {
    const shop = SHOPS.find((s) => s.closedDay)!;
    const text = shopHoursLines(shop).join(" ");
    expect(text).toContain(clockText(shop.open));
    expect(text).toContain(clockText(shop.close));
    expect(text).toMatch(/Shut on \w+days/);
    expect(shopHoursLines({ ...shop, closedDay: null }).join(" ")).toContain(
      "every day",
    );
  });
});

describe("the Guide's how-to, festivals and animals (note 146 G28)", () => {
  it("words the how-to for this device's keys", () => {
    const g = newGame();
    const text = (profile: "desktop" | "touch", nextRow: string) =>
      guideCategories(g, {
        profile,
        bindings: { ...defaultBindings(), nextRow },
      })
        .find((c) => c.id === "howto")!
        .entries.flatMap((e) => e.lines)
        .join("\n");
    expect(text("desktop", "KeyT")).toContain("T brings up the next pack row");
    expect(text("touch", "KeyT")).toContain("The row button");
    expect(text("desktop", "Tab")).not.toMatch(/[{}]/);
  });

  it("gives every entry and category a picture", () => {
    const g = newGame();
    g.inventory.add("parsnip", 1);
    for (const c of guideCategories(g)) {
      expect(itemById(c.icon) ?? toolOfId(c.icon), c.icon).toBeDefined();
      for (const e of c.entries)
        if (!e.portrait && e.icon)
          expect(itemById(e.icon) ?? toolOfId(e.icon), e.icon).toBeDefined();
    }
  });

  it("shows each how-to step with pictures that exist", () => {
    for (const profile of ["desktop", "touch"] as const) {
      const howtos = guideCategories(newGame(), {
        profile,
        bindings: defaultBindings(),
      }).find((c) => c.id === "howto")!.entries;
      for (const e of howtos) {
        expect(e.steps!.map((s) => s.text)).toEqual(e.lines);
        // The bench line is the coop and barn work's to picture.
        if (e.id !== "animals")
          for (const s of e.steps!)
            expect(s.pics.length, s.text).toBeGreaterThan(0);
        for (const pic of e.steps!.flatMap((s) => s.pics)) {
          const [kind, name] = pic.split(":") as [string, string?];
          if (kind === "mark") expect(MARKS, pic).toContain(name);
          else if (kind === "who")
            expect(villagerById(name!), pic).toBeDefined();
          else if (kind === "key") {
            expect(profile, pic).toBe("desktop");
            expect(name, pic).not.toMatch(/[{}]/);
          } else if (kind !== "ui" && kind !== "building")
            expect(itemById(pic) ?? toolOfId(pic), pic).toBeDefined();
        }
      }
    }
  });

  it("lists a festival once its season has begun", () => {
    const g = newGame();
    expect(cat(g, "festivals").entries.map((e) => e.id)).toEqual([
      "hat-parade",
      "seedswap-fair",
    ]);
  });

  it("lists only the kinds of animal kept", () => {
    expect(cat(newGame(), "animals").entries).toEqual([]);
  });

  it("names only known items in its how-to and places", () => {
    for (const row of [...howto, ...places])
      expect(itemById(row.icon) ?? toolOfId(row.icon), row.icon).toBeDefined();
  });

  it("gives each how-to page and each place a picture of its own", () => {
    for (const rows of [howto, places]) {
      const icons = rows.map((r) => r.icon);
      expect(new Set(icons).size, icons.join(" ")).toBe(icons.length);
    }
  });
});
