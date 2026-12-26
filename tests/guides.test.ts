import { describe, expect, it } from "vitest";
import { mapFiles, maps } from "../src/content/maps";
import {
  dueGuide,
  GUIDE_FLAGS,
  GUIDES,
  newGuides,
  TILDA_LATEST,
} from "../src/core/guides";
import { itemById } from "../src/core/items";
import { deliverAll, openLetter } from "../src/core/mail";
import { markTile, pathTiles } from "../src/core/map";
import { adoptPet, petArrivesNow } from "../src/core/pet";
import {
  deserialize,
  newGame,
  serialize,
  type GameState,
} from "../src/core/save";
import {
  asEvent,
  dueStoryScene,
  finishStory,
  STORY_LINES,
  storySceneById,
  validateStory,
} from "../src/core/storyscenes";
import { startGame } from "../src/core/toolbar";
import { SceneRun } from "../src/core/eventrun";
import { propKind } from "../src/scenes/story-props";

const at = (g: GameState, day: number, minutes = 370): GameState => {
  g.day.clock.day = day;
  g.day.clock.minutes = minutes;
  g.weather = "sunny";
  return g;
};
/** A farm begun on the new game screen, its welcome over and its pet home. */
const fresh = (): GameState => {
  const g = newGame();
  g.story.guides = newGuides();
  g.pet.arrived = true;
  return g;
};
const due = (g: GameState, map = "farm"): string | undefined =>
  dueStoryScene(g, map)?.id;

describe("who is called on", () => {
  it("is a farm begun on the new game screen, through a save", () => {
    const g = at(fresh(), 2);
    expect(due(g)).toBe("guide-alder");
    expect(due(g, "farm-woodland")).toBe("guide-alder");
    expect(due(g, "house")).toBeUndefined();
    g.story.guides!.farmDay = 7;
    expect(deserialize(serialize(g))!.story.guides).toEqual({ farmDay: 7 });
  });

  it("is never an old save, nor a farm started with ?new", () => {
    const old = JSON.parse(serialize(fresh()));
    delete old.storyGuides;
    const back = deserialize(JSON.stringify(old))!;
    for (const g of [back, startGame(undefined)]) {
      g.pet.arrived = true;
      g.inventory.add("wood", 60);
      expect(g.story.guides).toBeUndefined();
      for (let day = 1; day <= 28; day++) {
        for (const map of ["farm", "farm-woodland", "mine", "hall"])
          expect(due(at(g, day, 600), map), `${day} ${map}`).toBeUndefined();
        deliverAll(g, day);
      }
      expect(g.mail.has("mine-invitation")).toBe(false);
    }
  });
});

describe("a good morning", () => {
  it("is dry, before eleven, after the first night, with no festival", () => {
    const g = fresh();
    expect(due(at(g, 1))).toBeUndefined();
    expect(due(at(g, 2, 11 * 60))).toBeUndefined();
    for (const w of ["rainy", "stormy"] as const) {
      at(g, 2).weather = w;
      expect(due(g)).toBeUndefined();
    }
    expect(due(at(g, 10))).toBeUndefined(); // the Hat Parade
    expect(due(at(g, 11))).toBe("guide-alder");
  });

  it("is not the pet's, nor the day after, and not while the welcome is owed", () => {
    const g = at(fresh(), 3);
    g.pet.arrived = false;
    expect(petArrivesNow(g)).toBe(true);
    expect(due(g)).toBeUndefined();
    adoptPet(g, "Pip");
    expect(due(g)).toBeUndefined();
    expect(due(at(g, 3, 600), "hall")).toBeUndefined();
    expect(due(at(g, 4))).toBeUndefined();
    expect(due(at(g, 5))).toBeUndefined(); // Old Greencoat is at the door
    expect(due(at(g, 6))).toBe("guide-alder");
    g.story.arrival = true;
    expect(due(g)).toBe("arrival");
  });

  it("has one scene, and a free day follows a farm visit", () => {
    const g = at(fresh(), 4);
    finishStory(g, due(g)!);
    expect(due(g)).toBeUndefined();
    expect(due(at(g, 4, 600), "hall")).toBeUndefined();
    expect(due(at(g, 5))).toBeUndefined();
    expect(due(at(g, 5, 600), "hall")).toBe("guide-cuthbert");
    expect(due(at(g, 6))).toBe("guide-rushie");
    g.sceneDay = 6;
    expect(due(g)).toBeUndefined();
  });

  it("starts only where the scene begins", () => {
    const g = at(fresh(), 2);
    expect(dueStoryScene(g, "farm", false, false)).toBeUndefined();
    expect(dueStoryScene(g, "farm", true)).toBeUndefined();
  });

  it("gives way to a hall scene that waits, and to the bridge", () => {
    const g = at(fresh(), 6);
    g.story.rooms["foragers-shelf"] = 5;
    expect(due(g)).toBeUndefined();
    expect(due(at(g, 6, 600), "hall")).toMatch(/^hall-scene/);
    const h = at(fresh(), 6);
    h.story.played.push("hall-scene-last-seat");
    expect(due(h)).toBeUndefined();
  });
});

describe("what is known already", () => {
  it("skips or changes the visit", () => {
    const g = at(fresh(), 6);
    g.story.played.push("guide-alder");
    expect(due(g)).toBe("guide-rushie");
    g.inventory.add("reed-pole", 1);
    expect(GUIDE_FLAGS["guide:rod"]!(g)).toBe(true);
    expect(finishStory(g, "guide-rushie")).toBeUndefined();
    expect(g.inventory.count("bread")).toBe(2);
    expect(g.inventory.count("reed-pole")).toBe(1);

    const h = at(fresh(), 6);
    h.story.played.push("guide-alder");
    h.fishing.note("reedling", 20);
    h.inventory.add("wood", 30);
    expect(due(h)).toBe("guide-tilda");
    h.animals.coopBuilt = true;
    expect(due(h)).toBeUndefined();
  });

  it("brings Tilda for thirty wood, or by the latest day", () => {
    const g = at(fresh(), 9);
    g.story.played.push("guide-alder", "guide-rushie");
    g.inventory.remove("wood", g.inventory.count("wood"));
    expect(due(g)).toBeUndefined();
    g.inventory.add("wood", 30);
    expect(due(g)).toBe("guide-tilda");
    g.inventory.remove("wood", 30);
    expect(due(at(g, TILDA_LATEST))).toBe("guide-tilda");
  });

  it("keeps Alder's potatoes for days when they can still ripen", () => {
    expect(due(at(fresh(), 20))).toBe("guide-alder");
    expect(due(at(fresh(), 22))).toBe("guide-rushie");
  });

  it("finds Maren in on any day but Friday, and a stranger to the lift", () => {
    const g = fresh();
    expect(due(at(g, 6, 600), "mine")).toBe("guide-maren");
    expect(due(at(g, 5, 600), "mine")).toBeUndefined();
    g.mines.deepest = 5;
    expect(due(at(g, 6, 600), "mine")).toBeUndefined();
  });

  it("sends Maren's invitation the day after the mines open, unless they have been", () => {
    const g = fresh();
    deliverAll(at(g, 5), 5);
    expect(g.mail.has("mine-invitation")).toBe(false);
    deliverAll(at(g, 6), 6);
    expect(g.mail.entry("mine-invitation")?.state).toBe("waiting");
    const h = at(fresh(), 6);
    h.guide.visit("mine");
    deliverAll(h, 6);
    expect(h.mail.has("mine-invitation")).toBe(false);
  });
});

describe("the gift", () => {
  it("is in the pack after the scene, watched or skipped, once", () => {
    const g = at(fresh(), 2);
    const had = g.inventory.count("potato-seed");
    finishStory(g, "guide-alder");
    finishStory(g, "guide-alder");
    expect(g.inventory.count("potato-seed")).toBe(had + 4);
    expect(g.friendship.met("alder")).toBe(true);
  });

  it("waits in the mailbox when the pack is full", () => {
    const g = at(fresh(), 4);
    const things = ["parsnip", "leek", "daffodil", "stone", "wood", "fiber"];
    const all = [...things, "carp", "egg", "milk", "coal", "clay", "potato"];
    for (const id of all) if (itemById(id)) g.inventory.add(id, 1);
    for (let n = 0; g.inventory.room("reed-pole") > 0 && n < 99; n++)
      g.inventory.add("reed-pole", 1);
    // Fill every slot with something else, so the player owns no rod.
    g.inventory.remove("reed-pole", g.inventory.count("reed-pole"));
    for (const c of ["kale", "garlic", "tulip", "melon", "corn", "beet"])
      if (g.inventory.room("reed-pole") > 0) g.inventory.add(c, 1);
    for (const r of ["radish", "wheat", "poppy", "grape", "hops", "pumpkin"])
      if (g.inventory.room("reed-pole") > 0) g.inventory.add(r, 1);
    expect(g.inventory.room("reed-pole")).toBe(0);
    expect(finishStory(g, "guide-rushie")).toContain("in your mailbox");
    expect(g.mail.flagUp).toBe(true);
    const back = deserialize(serialize(g))!;
    expect(openLetter(back, "guide-rushie-gift")).toMatchObject({
      pending: true,
    });
    back.inventory.remove("kale", back.inventory.count("kale"));
    back.inventory.remove("parsnip", back.inventory.count("parsnip"));
    expect(openLetter(back, "guide-rushie-gift")).toMatchObject({
      pending: false,
    });
    expect(back.inventory.count("reed-pole")).toBe(1);
  });
});

describe("the scenes", () => {
  const scenes = GUIDES.map((v) => storySceneById(v.id)!);

  it("walk over open ground on every map they play on", () => {
    for (const s of scenes)
      for (const id of s.map === "farm" ? ["farm", "farm-woodland"] : [s.map]) {
        const map = maps.get(id);
        const json = mapFiles[id]!;
        const open = (x: number, y: number, what: string): void => {
          expect(map.isBlocked(x, y), `${id} ${what} ${x},${y}`).toBe(false);
          expect(map.isWater(x, y), `${id} ${what} ${x},${y}`).toBe(false);
          expect(
            map.trees.some((t) => t.x === x && t.y === y),
            `${id} ${what}: a tree at ${x},${y}`,
          ).toBe(false);
        };
        for (const c of s.scene) {
          if (c.cmd === "place") {
            const t = markTile(json, c.mark)!;
            open(t.x, t.y, c.mark);
          }
          if (c.cmd === "pan") expect(markTile(json, c.to)).toBeDefined();
          if (c.cmd === "put") {
            expect(markTile(json, c.at!), c.at).toBeDefined();
            expect(propKind(c.kind), c.kind).toBeDefined();
          }
          if (c.cmd !== "walk") continue;
          const p = pathTiles(json, c.path)!;
          p.slice(1).forEach((b, i) => {
            const a = p[i]!;
            const n = Math.max(Math.abs(b.x - a.x), Math.abs(b.y - a.y));
            for (let k = 0; k <= n; k++)
              open(
                a.x + Math.sign(b.x - a.x) * k,
                a.y + Math.sign(b.y - a.y) * k,
                c.path,
              );
          });
        }
      }
  });

  it("are four to six short lines each, whichever way they go", () => {
    expect(validateStory()).toEqual([]);
    for (const s of scenes)
      for (const flag of [true, false]) {
        const run = SceneRun.of(asEvent(s), false, {
          flag: () => flag,
          hearts: () => 0,
        });
        let said = 0;
        for (let c = run.current(); c; c = run.current()) {
          if (c.cmd === "say") said += 1;
          run.advance();
        }
        expect(said, s.id).toBeGreaterThanOrEqual(4);
        expect(said, s.id).toBeLessThanOrEqual(6);
      }
    for (const [k, v] of Object.entries(STORY_LINES))
      if (k.startsWith("gv.")) {
        expect(v.length, k).toBeLessThanOrEqual(150);
        expect(v, k).not.toMatch(/\b(bridge|elf|elves|press)\b/i);
        if (k.endsWith(".touch"))
          expect(STORY_LINES[k.slice(0, -6)], k).toBeDefined();
      }
  });
});

/** A spring of dry days but for `wet`: which visit falls on which day. */
function spring(play: (g: GameState, day: number) => string[]): string[] {
  const g = fresh();
  g.pet.arrived = false;
  const out: string[] = [];
  for (let day = 1; day <= 28; day++) {
    at(g, day);
    if ([6, 13, 14, 22].includes(day)) g.weather = "rainy";
    // As in the game: the pet is asked about first, then the scene on the farm.
    if (petArrivesNow(g)) {
      adoptPet(g, "");
      out.push(`${day} pet`);
    }
    for (const map of ["farm", ...play(g, day)]) {
      if (map !== "farm") g.day.clock.minutes = 14 * 60;
      const s = dueGuide(g, map, g.story.day === day);
      if (!s) continue;
      finishStory(g, s);
      out.push(`${day} ${s.slice(6)}`);
    }
  }
  return out;
}

describe("a simulated spring", () => {
  it("for a player who does everything early", () => {
    const days = spring((g, day) => {
      if (day === 2) g.inventory.add("wood", 40);
      if (day >= 5) return ["hall", "mine"];
      return ["hall"];
    });
    expect(days).toMatchInlineSnapshot(`
      [
        "1 cuthbert",
        "2 alder",
        "3 pet",
        "6 maren",
        "7 rushie",
        "9 tilda",
      ]
    `);
  });

  it("for a player who does everything late", () => {
    const days = spring((g, day) => {
      g.inventory.remove("wood", g.inventory.count("wood"));
      if (day < 15) return [];
      return day < 20 ? ["hall"] : ["mine"];
    });
    expect(days).toMatchInlineSnapshot(`
      [
        "2 alder",
        "3 pet",
        "7 rushie",
        "12 tilda",
        "15 cuthbert",
        "20 maren",
      ]
    `);
  });
});
