import { describe, expect, it } from "vitest";
import { newGame, serialize, deserialize } from "../src/core/save";
import { sleep } from "../src/core/sleep";
import {
  birthdaysOn,
  giftable,
  meet,
  presentAt,
  spreadPresent,
  villagersOn,
} from "../src/core/townfolk";
import { talkMoment } from "../src/core/villagertalk";
import { shopNote } from "../src/core/shophours";
import { HEART, POINTS } from "../src/core/friendship";
import { FESTIVALS } from "../src/core/festivals";
import { bedPlace, SHOPS, villagerById } from "../src/core/villagers";

const at = (h: number, m = 0) => h * 60 + m;
// Day 1 is Mon spring 1.
const MON = 1;

describe("villagersOn", () => {
  it("puts Odette at her counter mid morning and not on another map", () => {
    const g = newGame();
    const list = villagersOn(g, "general-store", MON, at(10));
    const odette = list.find((p) => p.id === "odette");
    expect(odette).toMatchObject({ x: 4, y: 27 });
    expect(
      villagersOn(g, "healer", MON, at(10)).some((p) => p.id === "odette"),
    ).toBe(false);
  });

  it("moves her to the inn in the evening", () => {
    const g = newGame();
    expect(
      villagersOn(g, "inn", MON, at(19)).some((p) => p.id === "odette"),
    ).toBe(true);
    expect(
      villagersOn(g, "general-store", MON, at(19)).some(
        (p) => p.id === "odette",
      ),
    ).toBe(false);
  });

  it("lists nobody asleep on the streets, and the sleeper lying on her own bed at home", () => {
    const g = newGame();
    expect(
      villagersOn(g, "hearthwell", MON, at(25)).some((p) => p.id === "odette"),
    ).toBe(false);
    const odette = villagersOn(g, "general-store", MON, at(25)).find(
      (p) => p.id === "odette",
    );
    expect(odette?.lying).toBe(true);
    const bed = bedPlace(villagerById("odette")!);
    expect(odette).toMatchObject({ x: bed!.x, y: bed!.y });
  });

  it("finds a person by tile", () => {
    const g = newGame();
    const list = villagersOn(g, "general-store", MON, at(10));
    expect(presentAt(list, 4, 27)?.id).toBe("odette");
    expect(presentAt(list, 0, 0)).toBeUndefined();
  });
});

describe("meet", () => {
  it("the first meeting is a talk that meets them", () => {
    const g = newGame();
    const r = meet(g, "odette", undefined);
    expect(g.friendship.met("odette")).toBe(true);
    expect(g.friendship.points("odette")).toBe(20);
    expect(r.message).toContain("Odette");
    expect(r.message).toBe(talkMoment("odette", "first"));
  });

  it("talks once a day then says there is nothing new", () => {
    const g = newGame();
    meet(g, "odette", undefined);
    const again = meet(g, "odette", undefined);
    expect(g.friendship.points("odette")).toBe(20);
    expect(again.message).toContain(talkMoment("odette", "already"));
  });

  it("gives the held item once met and takes it from the pack", () => {
    const g = newGame();
    g.inventory.add("copper-bar", 2);
    meet(g, "tilda", undefined);
    const r = meet(g, "tilda", "copper-bar");
    expect(r.consumed).toBe("copper-bar");
    expect(g.inventory.count("copper-bar")).toBe(1);
    expect(g.friendship.points("tilda")).toBeGreaterThan(20);
    expect(r.message).toContain(talkMoment("tilda", "love"));
  });

  it("does not give a second gift the same day and keeps the item", () => {
    const g = newGame();
    g.inventory.add("copper-bar", 2);
    meet(g, "tilda", undefined);
    meet(g, "tilda", "copper-bar");
    const r = meet(g, "tilda", "copper-bar");
    expect(r.consumed).toBeUndefined();
    expect(g.inventory.count("copper-bar")).toBe(1);
  });

  it("does not take an item that is not in the pack", () => {
    const g = newGame();
    meet(g, "tilda", undefined);
    const r = meet(g, "tilda", "copper-bar");
    expect(r.consumed).toBeUndefined();
  });

  it("says how full the next heart is after a gift that pleased", () => {
    const g = newGame();
    meet(g, "tilda", undefined);
    g.inventory.add("copper-bar");
    const r = meet(g, "tilda", "copper-bar");
    expect(r.consumed).toBe("copper-bar");
    const next = g.friendship.nextHeart("tilda")!;
    expect(next).toBeGreaterThan(0);
    expect(r.notes[0]).toContain(`The next heart is ${next}% full.`);
    g.friendship.load({ tilda: { points: 99 * HEART, met: true } });
    expect(g.friendship.nextHeart("tilda")).toBeUndefined();
  });

  it("mentions a birthday", () => {
    const g = newGame();
    g.day.clock.day = 2 * 28 + 4; // fall 4, Tilda
    expect(meet(g, "tilda", undefined).notes).toContain(
      "It is Tilda's birthday today.",
    );
    // Said once: the birthday line itself needs no note.
    g.friendship.load({ tilda: { points: 0, met: true } });
    const r = meet(g, "tilda", undefined);
    expect(r.message).toBe(talkMoment("tilda", "birthday"));
    expect(r.notes.join()).not.toContain("birthday");
    expect(birthdaysOn(2 * 28 + 4)).toContain("Tilda");
  });
});

describe("hearts and shop notes", () => {
  it("says a new heart once, apart from the spoken words", () => {
    const g = newGame();
    g.day.clock.minutes = at(10);
    g.friendship.load({ tilda: { points: 3 * HEART - 5, met: true } });
    const r = meet(g, "tilda", undefined);
    expect(r.notes).toEqual(["You are closer to Tilda now: 3 hearts."]);
    expect(r.message).not.toMatch(/heart/);
    expect(meet(g, "tilda", undefined).notes).toEqual([]);
  });

  it("notes a closed shop and says nothing when open", () => {
    const g = newGame();
    expect(shopNote(g, "odette", MON, at(10))).toBe("");
    expect(shopNote(g, "dorrie", MON, at(10))).toBe("");
    expect(shopNote(g, "odette", MON, at(7))).toBe(
      "The general store is closed. It opens at 9:00 am.",
    );
  });

  it("says the next day the shop opens", () => {
    const g = newGame();
    const FRI = 5;
    expect(shopNote(g, "bramwell", FRI, at(10))).toBe(
      "The smithy is closed today. It opens tomorrow at 9:00 am.",
    );
    // After hours the day before the closed day: the day after that.
    expect(shopNote(g, "odette", 2, at(22))).toBe(
      "The general store is closed for the day. It opens on Thursday at 9:00 am.",
    );
    expect(shopNote(g, "odette", 2, at(18))).toBe(
      "The general store counter is closed, but the door is open. It opens on Thursday at 9:00 am.",
    );
    expect(shopNote(g, "tilda", 1, at(22))).toBe(
      "The sawmill is closed for the day. It opens on Wednesday at 9:00 am.",
    );
  });

  it("counts a festival day", () => {
    const g = newGame();
    const f = FESTIVALS.find((x) => x.id === "hat-parade")!;
    const day = f.day; // spring
    const during = shopNote(g, "dilly", day, f.opens + 10);
    expect(during).toMatch(
      /^The forest farmstead is closed for the Hat Parade\. It opens /,
    );
    // The evening before, the shop is not promised for hours the festival shuts it.
    const eve = shopNote(g, "dilly", day - 1, at(23));
    const shop = SHOPS.find((s) => s.id === "farmstead")!;
    if (f.opens <= shop.open && f.closes >= shop.close)
      expect(eve).not.toContain("tomorrow");
    else expect(eve).toContain("tomorrow");
  });
});

describe("morning rollover", () => {
  it("pays the weekly gift bonus when a new week starts", () => {
    const g = newGame();
    g.friendship.meet("tilda");
    g.day.clock.day = 7; // the last day of week 0
    g.friendship.gift("tilda", "copper-bar", 5);
    g.friendship.gift("tilda", "iron-bar", 6);
    const before = g.friendship.points("tilda");
    sleep(g, [], () => 0.99);
    expect(g.day.clock.day).toBe(8);
    expect(g.friendship.points("tilda")).toBe(before + POINTS.weeklyBonus);
  });

  it("loads an old save with no friendship field", () => {
    const g = newGame();
    const raw = JSON.parse(serialize(g));
    delete raw.friendship;
    const back = deserialize(JSON.stringify(raw));
    expect(back).toBeDefined();
    expect(back!.friendship.points("odette")).toBe(0);
    sleep(back!, [], () => 0.99);
  });
});

describe("villagersOn on a festival day (note 82)", () => {
  const PARADE_DAY = 10; // Spring 10
  const hmap = "hearthwell";
  it("stands everyone at their festival spot at 12:00", () => {
    const g = newGame();
    const list = villagersOn(g, hmap, PARADE_DAY, at(12));
    expect(list.length).toBeGreaterThanOrEqual(20);
    expect(list.every((p) => !p.marching)).toBe(true);
  });
  it("walks marchers during the march, in line order along the out lane", () => {
    const g = newGame();
    const list = villagersOn(g, hmap, PARADE_DAY, 14 * 60 + 5);
    const marching = list.filter((p) => p.marching);
    expect(marching.length).toBeGreaterThan(3);
    const head = list.find((p) => p.id === "cuthbert")!;
    const tail = list.find((p) => p.id === "fitch")!;
    expect(head.x).toBeLessThanOrEqual(tail.x);
  });
  it("gives the normal route on a plain day", () => {
    const g = newGame();
    expect(villagersOn(g, hmap, 3, 14 * 60 + 5).some((p) => p.marching)).toBe(
      false,
    );
  });
});

describe("spreadPresent", () => {
  const at = (id: string, x: number, y: number, marching = false) => ({
    id,
    name: id,
    x,
    y,
    placeholder: true,
    ...(marching ? { marching: true } : {}),
  });

  it("leaves a lone villager and gives a crowd one tile each", () => {
    const crowd = ["a", "b", "c", "d", "e", "f"].map((id) => at(id, 5, 5));
    const out = spreadPresent(crowd, () => true);
    expect(out[0]).toMatchObject({ x: 5, y: 5 });
    expect(new Set(out.map((p) => `${p.x},${p.y}`)).size).toBe(6);
    for (const p of out.slice(1))
      expect(Math.max(Math.abs(p.x - 5), Math.abs(p.y - 5))).toBe(1);
  });

  it("never lands on a blocked tile or another person's tile", () => {
    const list = [at("a", 5, 5), at("b", 5, 5), at("c", 6, 5)];
    const out = spreadPresent(list, (x, y) => !(x === 4 && y === 5));
    expect(out[1]).not.toMatchObject({ x: 4, y: 5 });
    expect(new Set(out.map((p) => `${p.x},${p.y}`)).size).toBe(3);
  });

  it("is stable and keeps marchers where they are", () => {
    const list = [at("a", 2, 2), at("b", 2, 2), at("m", 2, 2, true)];
    expect(spreadPresent(list, () => true)).toEqual(
      spreadPresent(list, () => true),
    );
    expect(spreadPresent(list, () => true)[2]).toMatchObject({ x: 2, y: 2 });
  });
});

describe("what is handed over (note 148, player 30)", () => {
  it("never takes a rod, a tool or a weapon out of the hand", () => {
    for (const id of [
      "hazel-rod",
      "reed-pole",
      "tool:hoe",
      "rolling-pin",
      "homeward-pin",
    ])
      expect(giftable(id), id).toBe(false);
    expect(giftable("parsnip")).toBe(true);
    const g = newGame();
    g.inventory.add("hazel-rod", 1);
    meet(g, "odette", "hazel-rod");
    const r = meet(g, "odette", "hazel-rod");
    expect(r.consumed).toBeUndefined();
    expect(g.inventory.count("hazel-rod")).toBe(1);
  });
});
