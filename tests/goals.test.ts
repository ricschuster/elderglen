import { fillBundle } from "./hall-helpers";
import { describe, expect, it } from "vitest";
import { BUNDLES, HALL_ROOMS, type BundleItem } from "../src/core/bundles";
import { enterArea } from "../src/core/areas";
import { DAYS_PER_SEASON } from "../src/core/calendar";
import {
  goodWord,
  prospect,
  whereFrom,
  whereFromSlot,
} from "../src/core/goods";
import {
  FIRST_CHAIN,
  GOALS,
  GOAL_TESTS,
  MAX_OPEN,
  currentGoal,
  dayWords,
  hallGoals,
  openGoals,
  pinGoal,
  recentGoals,
  servedBy,
  storyGoals,
  tickGoals,
} from "../src/core/goals";
import { seeded } from "../src/core/rng";
import { deserialize, newGame, serialize } from "../src/core/save";
import { VISIT_SCENE, scenePlayed } from "../src/core/storyscenes";
import { buildStage, stageList } from "../src/core/stages";
import { VALLEY_AREAS } from "../src/core/valleymap";
import { SHOPS } from "../src/core/villagers";
import { setFlag } from "../src/core/worldflags";

const AREAS = new Set(VALLEY_AREAS.map((a) => a.id));
/** Names a player must find alone (note 148). */
const SECRETS = /secret woods|witch|cove|last seat|legend/i;
const TOUCH = { profile: "touch", bindings: {} } as const;

const slots: BundleItem[] = BUNDLES.flatMap((b) => b.items);
const goods = [...new Set(slots.flatMap((s) => [s.id, ...(s.anyOf ?? [])]))];

describe("goal data", () => {
  it("names only tests, places, shops and goals that exist", () => {
    const ids = new Set(GOALS.map((d) => d.id));
    expect(ids.size).toBe(GOALS.length);
    for (const d of GOALS) {
      expect(d.done.length, d.id).toBeGreaterThan(0);
      for (const [name, arg] of [...d.start, ...d.done]) {
        expect(GOAL_TESTS[name], `${d.id}: ${name}`).toBeDefined();
        if (name === "done") expect(ids.has(String(arg)), d.id).toBe(true);
        if (name === "shop")
          expect(
            SHOPS.some((s) => s.id === arg),
            d.id,
          ).toBe(true);
      }
      if (d.where) expect(AREAS.has(d.where), d.id).toBe(true);
      if (d.shop)
        expect(
          SHOPS.some((s) => s.id === d.shop),
          d.id,
        ).toBe(true);
    }
  });

  it("keeps the words short, plain and free of secrets", () => {
    for (const d of GOALS) {
      expect(d.title.length, d.title).toBeLessThanOrEqual(40);
      expect(d.how.length, d.id).toBeGreaterThan(0);
      const text = JSON.stringify([d.title, d.how]);
      expect(text).not.toMatch(/[\u2013\u2014]/);
      expect(text, d.id).not.toMatch(SECRETS);
    }
  });

  it("leaves no key word unfilled on either device", () => {
    const g = newGame();
    for (const c of [undefined, TOUCH])
      for (const goal of openGoals(g, c as never))
        expect(goal.how.join(" ")).not.toMatch(/[{}]/);
  });
});

describe("whereFrom", () => {
  it.each(goods)("says where %s comes from", (id) => {
    const text = whereFrom(id);
    expect(text).not.toContain("sooner or later");
    expect(text).toMatch(/^[A-Z].*\.$/);
    expect(text).not.toMatch(/[\u2013\u2014{}]|undefined|NaN|Infinity/);
    expect(text).not.toMatch(SECRETS);
    expect(goodWord(id)).not.toMatch(/undefined/);
  });

  it("adds what a quality slot asks", () => {
    const silver = slots.find((s) => s.minQuality === "silver")!;
    expect(whereFromSlot(silver)).toContain("silver quality");
  });

  it("tells both ways for a slot that takes either of two goods", () => {
    const slot = BUNDLES.flatMap((b) => b.items).find(
      (i) => i.name === "Oil or honey",
    )!;
    const text = whereFromSlot(slot);
    expect(text).toContain("For oil: put corn in an oil maker");
    expect(text).toContain("For honey: stand a bee house outside");
  });

  it("reads the crop data", () => {
    expect(whereFrom("parsnip")).toContain("spring");
    expect(whereFrom("parsnip")).toContain("4 days");
    expect(whereFrom("red-cabbage")).toContain("second year");
  });
});

describe("first days", () => {
  it("leads from the seeds to bed, one thing at a time", () => {
    const g = newGame();
    tickGoals(g);
    expect(currentGoal(g)?.id).toBe("plant");
    g.farm.till(5, 5);
    g.farm.plant(5, 5, "parsnip", "spring");
    expect(tickGoals(g).map((d) => d.id)).toEqual(["plant"]);
    expect(currentGoal(g)?.id).toBe("water");
    g.farm.water(5, 5);
    expect(tickGoals(g).map((d) => d.id)).toEqual(["water"]);
    expect(currentGoal(g)?.id).toBe("village");
    g.day.clock.minutes = 20 * 60;
    expect(currentGoal(g)?.id).toBe("sleep");
    expect(recentGoals(g)).toHaveLength(2);
  });

  it("ticks the watering off only when every bed has had some", () => {
    const g = newGame();
    for (const x of [5, 6]) {
      g.farm.till(x, 5);
      g.farm.plant(x, 5, "parsnip", "spring");
    }
    tickGoals(g);
    g.farm.water(5, 5);
    expect(tickGoals(g)).toEqual([]);
    g.farm.water(6, 5);
    expect(tickGoals(g).map((d) => d.id)).toEqual(["water"]);
  });

  it("does not call to bed at six with something in hand for the hall", () => {
    const g = newGame();
    g.farm.till(5, 5);
    g.farm.plant(5, 5, "parsnip", "spring");
    g.farm.water(5, 5);
    tickGoals(g);
    g.guide.visit("hall");
    g.inventory.add("dandelion", 1);
    g.day.clock.minutes = 20 * 60;
    expect(currentGoal(g)?.id).not.toBe("sleep");
    g.day.clock.minutes = 21 * 60;
    expect(currentGoal(g)?.id).toBe("sleep");
  });

  it("never opens more than a few at once, and hides the hall until it is seen", () => {
    const g = newGame();
    tickGoals(g);
    expect(hallGoals(g)).toEqual([]);
    g.guide.visit("hall");
    tickGoals(g);
    expect(hallGoals(g).length).toBeGreaterThan(0);
    expect(storyGoals(g).length).toBeLessThanOrEqual(MAX_OPEN);
  });

  it("speaks only of rooms that have opened", () => {
    const g = newGame();
    g.guide.visit("hall");
    tickGoals(g);
    const open = new Set(
      BUNDLES.filter((b) => b.room === HALL_ROOMS[0]!.id).map((b) => b.id),
    );
    for (const goal of hallGoals(g)) expect(open.has(goal.bundle!)).toBe(true);
  });
});

describe("ripe crops", () => {
  const sown = (n: number) => {
    const g = newGame();
    for (let x = 5; x < 5 + n; x++) {
      g.farm.till(x, 5);
      g.farm.plant(x, 5, "parsnip", "spring");
    }
    return g;
  };
  const ripen = (g: ReturnType<typeof newGame>, x: number) =>
    (g.farm.plotAt(x, 5)!.crop!.daysGrown = 4);

  it("are to be picked, never watered", () => {
    const g = sown(5);
    expect(prospect(g, "parsnip", 5).todo).toBe("keep the parsnip watered");
    for (let x = 5; x < 10; x++) ripen(g, x);
    expect(prospect(g, "parsnip", 5).todo).toBe("pick the ripe parsnip");
    g.guide.visit("hall");
    tickGoals(g);
    for (const goal of openGoals(g)) expect(goal.line).not.toMatch(/water/i);
  });

  it("are to be picked when only some of them are ripe", () => {
    const g = sown(2);
    ripen(g, 5);
    expect(prospect(g, "parsnip", 5).todo).toBe("pick the ripe parsnip");
  });

  it("are not thirsty", () => {
    const g = sown(2);
    ripen(g, 5);
    expect(g.farm.isThirsty(5, 5)).toBe(false);
    expect(g.farm.isThirsty(6, 5)).toBe(true);
    g.farm.water(6, 5);
    expect(g.farm.isThirsty(6, 5)).toBe(false);
  });
});

describe("saves", () => {
  it("round trips the goals", () => {
    const g = newGame();
    tickGoals(g);
    g.guide.visit("hall");
    tickGoals(g);
    pinGoal(g, "plant");
    const back = deserialize(serialize(g))!;
    expect(back.goals).toEqual(g.goals);
    expect(currentGoal(back)?.id).toBe("plant");
    pinGoal(back, "plant");
    expect(back.goals.pinned).toBeUndefined();
  });

  it("loads a save from before goals, without the first days", () => {
    const { state } = buildStage(stageList()[3]!.id, seeded(1))!;
    const raw = JSON.parse(serialize(state)) as { goals?: unknown };
    delete raw.goals;
    const g = deserialize(JSON.stringify(raw))!;
    expect(g.day.clock.day).toBeGreaterThan(1);
    expect(g.goals.beginner).toBe(false);
    const first = new Set(
      GOALS.filter((d) => d.chain === FIRST_CHAIN).map((d) => d.id),
    );
    expect(openGoals(g).some((o) => first.has(o.id))).toBe(false);
    expect(tickGoals(g)).toEqual([]);
    expect(recentGoals(g)).toEqual([]);
    expect(currentGoal(g)).toBeDefined();
  });

  it("shrugs off a broken field", () => {
    const raw = JSON.parse(serialize(newGame())) as { goals?: unknown };
    raw.goals = { done: { nonsense: 3, plant: "x" }, pinned: 7 };
    const g = deserialize(JSON.stringify(raw))!;
    expect(g.goals.done).toEqual({});
    expect(g.goals.pinned).toBeUndefined();
  });
});

describe("the season", () => {
  const onDay = (day: number) => {
    const g = newGame();
    g.day.clock.day = day;
    g.guide.visit("hall");
    tickGoals(g);
    return g;
  };

  it("knows the last day to plant", () => {
    // Cauliflower takes 12 days: the 16th is the last day that ripens in spring.
    expect(prospect(onDay(3), "cauliflower")).toMatchObject({
      state: "now",
      until: 16,
    });
    const late = prospect(onDay(17), "cauliflower");
    expect(late.state).toBe("wait");
    expect(late.from).toBe(4 * DAYS_PER_SEASON + 1);
  });

  it("waits for the second year where the shop does", () => {
    const summer = prospect(onDay(DAYS_PER_SEASON + 2), "red-cabbage");
    expect(summer).toMatchObject({
      state: "wait",
      from: 5 * DAYS_PER_SEASON + 1,
    });
  });

  it("warns when the season is nearly over, and not before", () => {
    const warned = (day: number) =>
      hallGoals(onDay(day))
        .filter((o) => o.warning)
        .map((o) => o.bundle);
    expect(warned(3)).toEqual([]);
    expect(warned(26)).toContain("spring-foraging");
    const top = currentGoal(onDay(26))!;
    expect(top.score).toBeLessThan(900);
  });

  it("writes days as a player reads them", () => {
    expect(dayWords(16, 3)).toBe("the 16th");
    expect(dayWords(22, 3)).toBe("the 22nd");
    expect(dayWords(DAYS_PER_SEASON + 2, 3)).toBe("Summer 2");
  });
});

describe("there is always a next goal", () => {
  it.each(stageList().map((s) => s.id))("at the stage %s", (id) => {
    const { state } = buildStage(id, seeded(1))!;
    tickGoals(state);
    const goal = currentGoal(state);
    if (scenePlayed(state, VISIT_SCENE)) return;
    expect(goal).toBeDefined();
    if (goal!.where) expect(AREAS.has(goal!.where)).toBe(true);
  });
});

describe("a shut shop", () => {
  it("is not the goal on the day it stays shut", () => {
    const g = newGame();
    for (const id of ["plant", "water", "village", "hall"])
      g.goals.done[id] = 1;
    g.guide.visit("hearthwell");
    const shut = (day: number) => {
      g.day.clock.day = day;
      return storyGoals(g).findIndex((o) => o.id === "store");
    };
    // The general store is shut on Wednesdays, day 3.
    expect(shut(2)).toBe(0);
    expect(shut(3)).toBeGreaterThan(0);
    expect(shut(4)).toBe(0);
  });
});

describe("say hello to five people (note 148)", () => {
  it("counts a keeper who served the player once, talked to later or not", () => {
    const g = newGame();
    const met = (n: number) => GOAL_TESTS.met!(g, n);
    setFlag(g, servedBy("alder"));
    expect(met(1)).toBe(true);
    g.friendship.talk("alder", 1);
    expect(met(2)).toBe(false);
    g.friendship.talk("dorrie", 1);
    expect(met(2)).toBe(true);
    expect(met(3)).toBe(false);
  });
});

describe("goals away from the farm (note 148, player 29)", () => {
  it("say the same as at home: the jar stands and the seeds are in", () => {
    const g = newGame();
    g.machines.add({ x: 5, y: 5, id: "preserves-jar" });
    g.farm.till(6, 6);
    g.farm.plant(6, 6, "parsnip", "spring");
    const told = () => [
      prospect(g, "pickles").todo,
      GOAL_TESTS.planted!(g, undefined),
    ];
    const home = told();
    expect(home).toEqual(["make pickles", true]);
    enterArea(g, "delta");
    expect(g.away?.mapId).toBe("delta");
    expect(told()).toEqual(home);
  });
});

describe("a crop the hall wants (note 148, player n7)", () => {
  const crops = (g: ReturnType<typeof newGame>) =>
    hallGoals(g).find((x) => x.bundle === "spring-crops")!;

  it("sends to the store while there is no seed, and to the farm with one", () => {
    const g = newGame();
    g.day.clock.day = 2;
    fillBundle(
      g.hall,
      g.inventory,
      g,
      g.hall.bundles.find((b) => b.id === "spring-foraging")!,
    );
    // Its reward is seed: the hall's thanks are not in the pack here.
    g.inventory.remove("parsnip-seed", g.inventory.count("parsnip-seed"));
    g.guide.visit("hall");
    tickGoals(g);
    const { line, shop } = crops(g);
    expect(line).toMatch(/^Spring Crops: buy .+ seeds?( by the .+)?$/);
    expect(shop).toBe("store");
    for (const id of ["parsnip", "cauliflower", "potato", "green-bean"])
      g.inventory.add(`${id}-seed`, 9);
    const sown = crops(g);
    expect(sown.line).toMatch(/^Spring Crops: plant /);
    expect(sown.shop).toBeUndefined();
    expect(sown.where).toBe("farm");
  });

  it("never puts a rare find before a thing that can be planned (player n10)", () => {
    for (let day = 2; day <= DAYS_PER_SEASON; day++) {
      const g = newGame();
      g.day.clock.day = day;
      g.guide.visit("hall");
      tickGoals(g);
      const rare = hallGoals(g).find((x) => x.line.includes("look out for"));
      if (rare) expect(rare.score, `day ${day}`).toBeLessThan(300);
    }
  });
});
