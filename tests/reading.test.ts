import { describe, expect, it } from "vitest";
import { plant } from "../src/core/actions";
import { actionWords, resolveAction } from "../src/core/interact";
import { LOCAL_PLAYER } from "../src/core/players";
import { defaultSettings, deserializeSettings } from "../src/core/bindings";
import { plotTip, worldTip } from "../src/core/croptip";
import { placeTip } from "../src/core/tipanchor";
import { hallLine, hallNeed, hallWants } from "../src/core/hallwants";
import { itemTip } from "../src/core/itemtip";
import { maps } from "../src/content/maps";
import { promptLine, settled, touchMode } from "../src/core/prompt";
import { newGame, serialize } from "../src/core/save";
import { growingNights, seedFacts } from "../src/core/seedfacts";
import { actWords, act } from "../src/core/tools";

const dry = { tilled: true, wateredToday: false };
const at = (day: number) => ({ day, indoors: false, growth: 1 });
const crop = (id: string, daysGrown = 0, harvests = 0) => ({
  ...dry,
  crop: { id, daysGrown, harvests },
});

describe("seed facts", () => {
  it("counts the nights left across the seasons a crop grows in", () => {
    expect(growingNights({ seasons: ["spring"] }, 1)).toBe(27);
    expect(growingNights({ seasons: ["spring"] }, 28)).toBe(0);
    expect(growingNights({ seasons: ["summer", "fall"] }, 29)).toBe(55);
    expect(growingNights({ seasons: ["spring"] }, 29)).toBe(0);
    expect(growingNights({ seasons: ["spring"] }, 28, true)).toBe(Infinity);
  });

  it("says the days, the price, and when it is too late", () => {
    const early = seedFacts("parsnip-seed", 1)!;
    expect(early.tooLate).toBe(false);
    expect(early.lines.join(" ")).toMatch(/Grows in spring\. Takes 4 days\./);
    const late = seedFacts("parsnip-seed", 26)!;
    expect(late.tooLate).toBe(true);
    expect(late.lines).toContain("Too late to plant this spring.");
    // Out of season is not "too late": the seasons line says it.
    expect(seedFacts("parsnip-seed", 40)!.tooLate).toBe(false);
    expect(seedFacts("wood", 1)).toBeUndefined();
  });

  it("is what a seed's tip says", () => {
    expect(itemTip("parsnip-seed", 0, undefined, 26).text).toContain(
      "Too late",
    );
  });
});

describe("the tip over a plant", () => {
  it("names the crop, the days left and dry soil", () => {
    const tip = plotTip(crop("parsnip", 1), at(1))!;
    expect(tip.name).toBe("Parsnip");
    expect(tip.text).toBe("Ready in 3 days.\nNeeds water today.");
    expect(
      plotTip({ ...crop("parsnip", 3), wateredToday: true }, at(1))!.text,
    ).toBe("Not ripe yet. Ready tomorrow.");
    expect(plotTip(crop("parsnip", 3), at(1))!.text).toBe(
      "Not ripe yet. Water it today to pick it tomorrow.",
    );
    expect(plotTip(crop("parsnip", 4), at(1))!.text).toBe("Ready to pick.");
    expect(plotTip(dry, at(1))).toBeUndefined();
  });

  it("says when the season ends first, but not in the greenhouse", () => {
    expect(plotTip(crop("parsnip", 0), at(27))!.text).toBe(
      "Will not ripen before summer.",
    );
    expect(
      plotTip(crop("parsnip", 0), { ...at(27), indoors: true })!.text,
    ).toContain("Ready in 4 days.");
  });

  it("counts speed fertilizer", () => {
    const plain = plotTip(crop("cauliflower"), at(1))!.text;
    const fast = plotTip(
      { ...crop("cauliflower"), fertilizer: "deluxe-speed-fertilizer" },
      at(1),
    )!.text;
    expect(fast).not.toBe(plain);
  });

  it("is found on the farm, and nothing on bare ground", () => {
    const g = newGame();
    const map = maps.get("farm");
    g.farm.load({ "5,5": crop("parsnip") });
    expect(worldTip(g, map, "farm", 5, 5)?.name).toBe("Parsnip");
    expect(worldTip(g, map, "farm", 6, 5)).toBeUndefined();
  });
});

describe("sowing too late", () => {
  it("says so once a day and still sows", () => {
    const g = newGame();
    g.day.clock.day = 27;
    g.inventory.add("parsnip-seed", 3);
    for (const x of [4, 5, 6]) g.farm.till(x, 5);
    expect(plant(g, 4, 5, "parsnip-seed")).toEqual({
      ok: true,
      note: "Planted too late: parsnip will not ripen before summer.",
    });
    expect(plant(g, 5, 5, "parsnip-seed")).toEqual({ ok: true });
    expect(g.farm.plotAt(4, 5)?.crop?.id).toBe("parsnip");
  });
});

describe("the hall mark", () => {
  const wantedGood = () => {
    const g = newGame();
    const bundle = g.hall.openBundles[0]!;
    const item = bundle.items.find((i) => !i.anyOf)!;
    return { g, item };
  };

  it("waits until the hall has been seen", () => {
    const { g, item } = wantedGood();
    expect(hallWants(g, item.id)).toBe(false);
    g.guide.visit("hall");
    expect(hallNeed(g, item.id)).toBeGreaterThanOrEqual(item.count);
    expect(hallLine(g, item.id)).toMatch(/hall needs/);
    expect(hallWants(g, "stone-that-nobody-wants")).toBe(false);
  });

  it("minds the lowest quality", () => {
    const g = newGame();
    g.guide.visit("hall");
    const slot = g.hall.openBundles
      .flatMap((b) => b.items)
      .find((i) => i.minQuality !== "normal");
    if (!slot) return;
    const plain = hallNeed(g, slot.id);
    expect(hallNeed(g, `${slot.id}@${slot.minQuality}`)).toBeGreaterThan(plain);
  });
});

describe("the action's words", () => {
  it("name a ripe crop, and the rule then picks it", () => {
    const g = newGame();
    const map = maps.get("farm");
    g.farm.load({ "5,5": crop("parsnip", 4), "6,5": crop("parsnip", 1) });
    expect(actWords(g, map, 5, 5)).toBe("Pick parsnip");
    expect(actWords(g, map, 6, 5)).toBeUndefined();
    expect(g.farm.plotAt(5, 5)?.crop).toBeDefined();
    expect(act(g, map, 5, 5).ok).toBe(true);
    expect(act(g, map, 6, 5).ok).toBe(false);
  });

  it("say the key, or the touch way", () => {
    expect(promptLine("Talk to Hattie", "key", "X")).toBe("X  Talk to Hattie");
    expect(promptLine("Pick parsnip", "tap", "X")).toBe("Tap: Pick parsnip");
    expect(touchMode({ actionButton: true, tapDuration: false })).toBe(
      "button",
    );
    expect(touchMode({ actionButton: false, tapDuration: true })).toBe("hold");
  });

  it("wait before showing, and start again on something new", () => {
    const s = { key: "", since: 0 };
    expect(settled(s, "a", 0, 250)).toBe(false);
    expect(settled(s, "a", 300, 250)).toBe(true);
    expect(settled(s, "b", 310, 250)).toBe(false);
    expect(settled(s, "", 900, 250)).toBe(false);
  });

  it("can be switched off, and are on for an old record", () => {
    expect(defaultSettings().prompts).toBe(true);
    expect(deserializeSettings('{"version":1}').prompts).toBe(true);
    expect(deserializeSettings('{"version":1,"prompts":false}').prompts).toBe(
      false,
    );
  });
});

describe("the action's words and the action", () => {
  // Every tile of the farm and the village: asking changes nothing, and a tile with
  // words does something other than nothing.
  it("never name a tile the rule does nothing on, and ask without changing", () => {
    for (const mapId of ["farm", "green", "hall"]) {
      const g = newGame();
      const map = maps.get(mapId);
      const ctx = {
        mapId,
        map,
        facing: "down" as const,
        rockAt: () => false,
        litBombAt: () => false,
        personAt: () => false,
        ladderAt: () => false,
      };
      const held = { kind: "empty" as const };
      const before = serialize(g);
      const named: { x: number; y: number }[] = [];
      for (let y = 0; y < map.height; y++)
        for (let x = 0; x < map.width; x++)
          if (actionWords(g, LOCAL_PLAYER, ctx, held, { x, y }))
            named.push({ x, y });
      expect(serialize(g)).toBe(before);
      expect(named.length).toBeGreaterThan(0);
      for (const t of named)
        expect(resolveAction(g, LOCAL_PLAYER, ctx, held, t).kind).not.toBe(
          "none",
        );
    }
  });
});

describe("the tip under a finger", () => {
  const bounds = { x: 0, y: 0, w: 800, h: 450 };
  const tip = { w: 236, h: 100 };
  const tile = (y: number) => ({ x: 400, y, w: 40, h: 40 });

  it("stands clear above the finger", () => {
    const at = placeTip(tile(300), tip, bounds, true);
    expect(at.y + tip.h).toBeLessThanOrEqual(260);
  });

  it("goes beside the finger at the top, never under it", () => {
    const at = placeTip(tile(20), tip, bounds, true);
    expect(at.x).toBeGreaterThanOrEqual(440);
    expect(placeTip(tile(20), tip, bounds).y).toBe(66);
  });
});

describe("a tip that keeps what is above in sight", () => {
  const at = { x: 100, y: 232, w: 64, h: 64 };
  const bounds = { x: 0, y: 0, w: 960, h: 540 };
  it("stands under the thing, or beside it for a finger", () => {
    const tip = { w: 200, h: 120 };
    expect(placeTip(at, tip, bounds, false, true).y).toBe(302);
    expect(placeTip(at, tip, bounds, true, true)).toEqual({ x: 228, y: 232 });
  });
  it("goes above when there is no room under", () => {
    expect(
      placeTip(at, { w: 200, h: 260 }, { ...bounds, h: 400 }, false, true).y,
    ).toBeLessThan(at.y);
  });
});
