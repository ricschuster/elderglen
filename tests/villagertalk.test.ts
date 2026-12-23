import { describe, expect, it } from "vitest";
import { newGame } from "../src/core/save";
import talkData from "../src/content/villager-talk.json";
import { HEART } from "../src/core/friendship";
import { BRIDGE_SCENE } from "../src/core/storyscenes";
import { meet } from "../src/core/townfolk";
import { shownName, VILLAGERS } from "../src/core/villagers";
import {
  dailyTalk,
  giftNotice,
  talkOf,
  type VillagerTalk,
} from "../src/core/villagertalk";

const PEOPLE = talkData.people as Record<string, VillagerTalk>;
const ONE = [
  "hall",
  "bridge",
  "already",
  "birthday",
  "love",
  "like",
  "neutral",
  "dislike",
  "hate",
] as const;

const linesOf = (t: VillagerTalk): string[] => [
  t.first,
  ...t.from0,
  ...t.from4,
  ...t.from8,
  ...Object.values(t.seasons),
  ...t.rain,
  ...(t.hint.line ? [t.hint.line] : []),
  ...ONE.map((k) => t[k]),
];

/** A game where this person is known, at a heart level. */
const known = (id: string, hearts: number) => {
  const g = newGame();
  g.friendship.load({ [id]: { points: hearts * HEART, met: true } });
  return g;
};

describe("everyday talk data", () => {
  it("has all 30 villagers and nobody else", () => {
    expect(Object.keys(PEOPLE).sort()).toEqual(
      VILLAGERS.map((v) => v.id).sort(),
    );
  });

  it.each(VILLAGERS.map((v) => v.id))("%s has every field", (id) => {
    const t = PEOPLE[id]!;
    for (const tier of [t.from0, t.from4, t.from8])
      expect(tier.length).toBeGreaterThanOrEqual(4);
    expect(Object.keys(t.seasons).sort()).toEqual([
      "fall",
      "spring",
      "summer",
      "winter",
    ]);
    expect(t.rain.length).toBeGreaterThanOrEqual(2);
    for (const l of linesOf(t)) expect(l.trim().length).toBeGreaterThan(1);
  });

  it("gives an introduction that says the shown name", () => {
    for (const v of VILLAGERS)
      expect(PEOPLE[v.id]!.first).toContain(shownName(v));
  });

  it("fits the talk box, starts with a letter, and has no dash or token", () => {
    for (const [id, t] of Object.entries(PEOPLE))
      for (const l of linesOf(t)) {
        expect(l.length, `${id}: ${l}`).toBeLessThanOrEqual(
          l === t.first ? 200 : 155,
        );
        expect(l, id).toMatch(/^[A-Z]/);
        expect(l, id).not.toMatch(/[\u2013\u2014{}]/);
      }
  });

  it("has no line twice", () => {
    const all = Object.values(PEOPLE).flatMap(linesOf);
    expect(all.filter((l, i) => all.indexOf(l) !== i)).toEqual([]);
  });

  it("never names a person with the wrong pronoun straight after", () => {
    // Note 20. Only the plain case is checked: a sentence that starts with a name, then one with a pronoun.
    const men =
      "Podge|Fitch|Alder|Bramwell|Dunmar|Rufus|Cuthbert|Barnaby|Walter|Toby|Marl";
    const women =
      "Hattie|Pim|Odette|Dorrie|Aurelle|Tilda|Wren|Cordelia|Linnet|Thistle|Hester|Dilly|Korvi|Maren|Rushie|Thalwen|Lane";
    const wrong = new RegExp(
      `(?:^|[.!?] )(?:(?:${men})\\b[^.!?]*[.!?] She|(?:${women})\\b[^.!?]*[.!?] He)\\b`,
    );
    for (const l of Object.values(PEOPLE).flatMap(linesOf))
      expect(l).not.toMatch(wrong);
  });

  it("names only hall rooms that exist", () => {
    const rooms = newGame().hall.rooms.map((r) => r.id);
    for (const t of Object.values(PEOPLE))
      if (t.hint.room) expect(rooms).toContain(t.hint.room);
  });
});

describe("the line of the day", () => {
  it("is the same for the same state, and never the same two days running", () => {
    for (const { id } of VILLAGERS)
      for (const hearts of [0, 4, 8]) {
        const g = known(id, hearts);
        let last = "";
        for (let day = 1; day <= 112; day++) {
          g.weather = day % 5 === 0 || day % 7 === 0 ? "rainy" : "sunny";
          const l = dailyTalk(g, id, day);
          expect(dailyTalk(g, id, day)).toBe(l);
          expect(l, `${id} day ${day}`).not.toBe(last);
          last = l;
        }
      }
  });

  const year = (g: ReturnType<typeof newGame>, id: string) =>
    new Set(Array.from({ length: 112 }, (_, i) => dailyTalk(g, id, i + 1)));

  it("keeps the later tiers for friends", () => {
    for (const { id } of VILLAGERS) {
      const t = talkOf(id);
      const at0 = year(known(id, 3), id);
      const at4 = year(known(id, 4), id);
      const at8 = year(known(id, 8), id);
      expect([...t.from4, ...t.from8].some((l) => at0.has(l))).toBe(false);
      expect(t.from8.some((l) => at4.has(l))).toBe(false);
      expect(
        t.from0.every((l) => at0.has(l)),
        id,
      ).toBe(true);
      expect(
        t.from4.every((l) => at4.has(l)),
        id,
      ).toBe(true);
      expect(
        t.from8.every((l) => at8.has(l)),
        id,
      ).toBe(true);
    }
  });

  it("holds the hall and bridge lines until they are true", () => {
    for (const { id } of VILLAGERS) {
      const t = talkOf(id);
      const g = known(id, 4);
      const before = year(g, id);
      expect(before.has(t.hall) || before.has(t.bridge)).toBe(false);
      if (t.hint.room && !g.hall.roomOpen(t.hint.room))
        expect(before.has(t.hint.line!)).toBe(false);
      g.story.played.push(BRIDGE_SCENE);
      expect(year(g, id).has(t.bridge), id).toBe(true);
    }
  });

  it("says it rains when it rains", () => {
    const g = known("alder", 0);
    g.weather = "rainy";
    for (let day = 1; day < 9; day++)
      expect(talkOf("alder").rain).toContain(dailyTalk(g, "alder", day));
  });
});

describe("a gift that is not taken", () => {
  it("says why, after the talk or instead of 'already'", () => {
    const g = newGame();
    g.inventory.add("jam", 5);
    meet(g, "odette", undefined);
    expect(meet(g, "odette", "jam").consumed).toBe("jam");
    const again = meet(g, "odette", "jam");
    expect(again.consumed).toBeUndefined();
    expect(again.message).toContain(giftNotice("odette", "today"));
    expect(meet(g, "odette", undefined).message).toContain(
      talkOf("odette").already,
    );
    g.day.clock.day = 2;
    expect(meet(g, "odette", "jam").consumed).toBe("jam");
    g.day.clock.day = 3;
    const third = meet(g, "odette", "jam").message;
    expect(third).toContain(giftNotice("odette", "week"));
    expect(third).toContain(dailyTalk(g, "odette", 3));
  });
});
