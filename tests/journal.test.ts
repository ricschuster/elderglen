import { describe, expect, it } from "vitest";
import { COOP_COST } from "../src/core/animals";
import { BUNDLES } from "../src/core/bundles";
import { recipeById } from "../src/core/crafting";
import { GOALS, openGoals, pinGoal, tickGoals } from "../src/core/goals";
import { itemById } from "../src/core/items";
import {
  bundleRewards,
  cancelQuest,
  firstCard,
  fitWords,
  goalCards,
  mailCards,
  MORE_ROW,
  projectCards,
  questCards,
  slotItem,
  WORDS_FIT,
} from "../src/core/journal";
import { MARKS } from "../src/core/marks";
import { newGame } from "../src/core/save";
import { ensureTools, TOOLS } from "../src/core/toolitems";
import { UPGRADE_COST } from "../src/core/upgrades";
import { villagerById } from "../src/core/villagers";

const isItem = (id: string) =>
  itemById(id) !== undefined || TOOLS.some((t) => id === `tool:${t}`);

/** A game with a request taken from the board. */
function withRequest() {
  const g = newGame();
  let day = 2;
  while (g.quests.posted(day).length === 0 && day < 60) day++;
  const offer = g.quests.posted(day)[0]!;
  g.day.clock.day = day;
  g.quests.accept(offer.id, day);
  return { g, offer };
}

describe("the data of the goal cards", () => {
  it("names a picture that exists for every goal", () => {
    for (const d of GOALS) {
      const [kind, ...rest] = d.picture.split(":");
      const id = rest.join(":");
      if (kind === "item") expect(isItem(id), d.id).toBe(true);
      else if (kind === "face") expect(villagerById(id), d.id).toBeDefined();
      else if (kind === "mark") expect(MARKS, d.id).toContain(id);
      else expect(["building", "coin"], d.id).toContain(kind);
      for (const [item] of d.needs ?? [])
        expect(item === "coin" || isItem(item), `${d.id} ${item}`).toBe(true);
    }
  });

  it("asks what the thing really costs", () => {
    const needs = (id: string) => GOALS.find((d) => d.id === id)!.needs;
    expect(needs("coop")).toEqual(Object.entries(COOP_COST));
    expect(needs("tool")![0]).toEqual(["coin", UPGRADE_COST[0]]);
    expect(needs("chest")).toEqual(
      recipeById("chest")!.ingredients.map((i) => [i.item, i.count]),
    );
  });
});

describe("goal cards", () => {
  it("shows what a goal takes, with have and need", () => {
    const g = newGame();
    ensureTools(g.inventory);
    g.inventory.add("parsnip-seed", 15);
    tickGoals(g);
    const card = goalCards(g, openGoals(g)).find((c) => c.id === "plant")!;
    expect(card.picture).toBe("item:parsnip-seed");
    expect(card.place).toEqual({ area: "farm", words: expect.any(String) });
    expect(card.needs.map((n) => [n.item, n.have, n.need])).toEqual([
      ["tool:hoe", 1, 1],
      ["parsnip-seed", 1, 1],
    ]);
    expect(card.act).toBe("keep");
    expect(card.kept).toBeUndefined();
    pinGoal(g, "plant");
    expect(goalCards(g, openGoals(g))[0]!.kept).toBe(true);
  });

  it("ticks the goals just met", () => {
    const g = newGame();
    g.goals.done.plant = 1;
    expect(goalCards(g, []).at(-1)).toMatchObject({ id: "plant", done: true });
  });

  it("counts up where the goal does", () => {
    const g = newGame();
    const meet = { id: "meet", title: "t", line: "t", how: ["a."], score: 1 };
    const [card] = goalCards(g, [meet]);
    expect(card!.progress).toMatchObject({ have: 0, need: 5 });
  });

  it("turns a hall goal into its missing goods, and the rest into one row", () => {
    const g = newGame();
    g.goals.beginner = false;
    g.inventory.add("dandelion");
    const goals = openGoals(g);
    const cards = goalCards(g, goals);
    const hall = cards.find((c) =>
      c.needs.some((n) => n.item === "dandelion"),
    )!;
    expect(hall.title).not.toContain(":");
    expect(hall.needs[0]).toMatchObject({ item: "dandelion", have: 1 });
    expect(hall.needs[0]!.words).toContain("You carry it.");
    expect(hall.rewards.length).toBeGreaterThan(0);
    expect(cards.some((c) => c.id === MORE_ROW)).toBe(
      goals.filter((o) => o.bundle).length > 8,
    );
  });

  it("keeps the words to two lines and the rest at hand", () => {
    expect(fitWords(["One. Two.", "Three."], 9)).toEqual({
      words: "One. Two.",
      more: "Three.",
    });
    expect(fitWords(["A long first sentence stands."], 4)).toEqual({
      words: "A long first sentence stands.",
    });
    for (const d of GOALS)
      for (const l of d.how)
        for (const text of typeof l === "string" ? [l] : [l.desktop, l.touch])
          expect(fitWords([text]).words.length, d.id).toBeLessThanOrEqual(
            WORDS_FIT,
          );
  });
});

describe("project cards", () => {
  it("shows every good of an open room's bundles", () => {
    const g = newGame();
    const cards = projectCards(g);
    expect(cards.length).toBeGreaterThan(0);
    const b = BUNDLES.find((x) => x.id === cards[0]!.id)!;
    expect(cards[0]!.needs).toHaveLength(b.items.length);
    expect(cards[0]!.progress).toMatchObject({ have: 0, need: b.required });
    expect(cards[0]!.place!.words).toContain("north of Hearthwell");
    expect(firstCard("projects", cards)).toBe(b.id);
  });

  it("has a picture for every slot and reward of every bundle", () => {
    for (const b of BUNDLES) {
      for (const i of b.items)
        expect(itemById(slotItem(i)), `${b.id} ${i.id}`).toBeDefined();
      expect(bundleRewards(b.reward).length, b.id).toBeGreaterThan(0);
    }
  });
});

describe("quest cards", () => {
  it("is empty without requests", () => {
    expect(questCards(newGame())).toEqual([]);
  });

  it("shows an accepted request with its progress, pay and days", () => {
    const { g, offer } = withRequest();
    const [card] = questCards(g);
    expect(card).toMatchObject({
      picture: `item:${offer.want.item}`,
      progress: { have: 0, need: offer.want.count },
      rewards: [{ picture: "coin:", count: offer.reward.gold }],
      days: { left: 2, total: 2 },
      act: "cancel",
    });
    expect(card!.needs[0]!.need).toBe(offer.want.count);
  });

  it("gives one up for free", () => {
    const { g, offer } = withRequest();
    const gold = g.money;
    expect(cancelQuest(g, offer.id)).toBe(true);
    expect(questCards(g)).toEqual([]);
    expect(cancelQuest(g, offer.id)).toBe(false);
    expect(g.money).toBe(gold);
  });
});

describe("mail cards", () => {
  it("shows a delivered letter, its words only once it is read", () => {
    const g = newGame();
    expect(mailCards(g)).toEqual([]);
    g.mail.queue("a-test-letter", 1, {
      id: "a-test-letter",
      title: "Hello",
      sender: "Hattie",
      body: "Hi",
      trigger: { kind: "year", year: 0 },
      attachment: { gold: 50 },
    });
    g.mail.deliver(1);
    const [card] = mailCards(g);
    expect(card).toMatchObject({
      title: "Hello",
      picture: "face:hattie",
      letter: { unread: true, body: false },
      rewards: [],
    });
    expect(card!.words).toContain("mailbox");
    g.mail.entry("a-test-letter")!.state = "taken";
    expect(mailCards(g)[0]).toMatchObject({
      words: "Hi",
      rewards: [{ picture: "coin:", count: 50 }],
    });
  });
});
