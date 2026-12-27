import fs from "node:fs";
import { describe, expect, it, vi } from "vitest";
import { mapFiles, maps } from "../src/content/maps";
import {
  boardChalk,
  DROPS,
  NOTE_STONE,
  TRAIL_DONE,
  TRAIL_NOTES,
  trailAction,
  trailOf,
} from "../src/core/ending";
import { festivalToday } from "../src/core/festivals";
import { markTile, pathTiles } from "../src/core/map";
import { deserialize, newGame, serialize } from "../src/core/save";
import { buildStage } from "../src/core/stages";
import { applyStatePatch } from "../src/core/statepatch";
import {
  BRIDGE_SCENE,
  dueStoryScene,
  finishStory,
  STORY_LINES,
  storySceneById,
  ARRIVAL_SCENE,
  VISIT_SCENE,
} from "../src/core/storyscenes";
import type { Cmd } from "../src/core/heartevents";
import type { Held } from "../src/core/toolbar";
import { holdsOf } from "../src/core/worldflags";
import { PROP_KINDS } from "../src/scenes/story-props";
import { VILLAGER_IDS } from "../src/core/villager-look";

vi.mock("phaser", () => ({ default: {} }));

type Game = ReturnType<typeof newGame>;
const SEAT = "hall-scene-last-seat";

/** A new game the morning after the Last Seat scene, sunny. */
function mended(): Game {
  const g = newGame();
  g.day.restore(10, g.day.energy.max, 600);
  applyStatePatch(g, { storyPlayed: [SEAT] });
  g.story.lastSeatDay = 9;
  g.weather = "sunny";
  return g;
}
const nextDay = (g: Game): void =>
  g.day.restore(g.day.clock.day + 1, g.day.energy.max, 600);

describe("the bridge scene's day", () => {
  it("waits for a sunny day after the Last Seat scene, at any hour, in the village", () => {
    const g = mended();
    g.story.lastSeatDay = 10;
    expect(dueStoryScene(g, "hearthwell")).toBeUndefined();
    nextDay(g);
    g.weather = "rainy";
    expect(dueStoryScene(g, "hearthwell")).toBeUndefined();
    g.weather = "sunny";
    g.day.restore(g.day.clock.day, 100, 1400);
    expect(dueStoryScene(g, "farm")).toBeUndefined();
    expect(dueStoryScene(g, "hearthwell")?.id).toBe(BRIDGE_SCENE);
  });

  it("does not come before the Last Seat scene", () => {
    const g = newGame();
    g.weather = "sunny";
    applyStatePatch(g, { hallRooms: ["foragers-shelf"] });
    expect(dueStoryScene(g, "hearthwell")).toBeUndefined();
  });

  it("waits out a festival day", () => {
    const g = mended();
    let day = 11;
    while (!festivalToday(day)) day++;
    g.day.restore(day, 100, 600);
    expect(festivalToday(g.day.clock.day)).toBeDefined();
    expect(dueStoryScene(g, "hearthwell")).toBeUndefined();
    nextDay(g);
    expect(dueStoryScene(g, "hearthwell")?.id).toBe(BRIDGE_SCENE);
  });

  it("hands over the letter once, to keep and read again", () => {
    const g = mended();
    finishStory(g, BRIDGE_SCENE);
    finishStory(g, BRIDGE_SCENE);
    expect(g.inventory.count("elf-letter")).toBe(1);
    expect(g.mail.entry("letter-to-the-elves")?.state).toBe("taken");
    expect(g.mail.kept()[0]?.letter?.body).toContain("The road is open.");
    expect(holdsOf(g).has("bridge-whole")).toBe(true);
  });

  it("leaves the letter in the mailbox when the pack is full", () => {
    const g = mended();
    for (let i = 0; g.inventory.add(`wood`, 999) && i < 200; i++);
    finishStory(g, BRIDGE_SCENE);
    expect(g.mail.entry("letter-to-the-elves")?.state).toBe("opened");
  });
});

describe("Aldreth's visit", () => {
  it("comes to the farm from the morning after, and gives the mark", () => {
    const g = mended();
    finishStory(g, BRIDGE_SCENE);
    expect(dueStoryScene(g, "farm")).toBeUndefined();
    nextDay(g);
    expect(dueStoryScene(g, "farm")?.id).toBe(VISIT_SCENE);
    expect(dueStoryScene(g, "farm-woodland")?.id).toBe(VISIT_SCENE);
    finishStory(g, VISIT_SCENE);
    expect(g.inventory.count("carriers-mark")).toBe(1);
    expect(dueStoryScene(g, "farm")).toBeUndefined();
  });

  it("survives a save", () => {
    const g = mended();
    finishStory(g, BRIDGE_SCENE);
    const back = deserialize(serialize(g))!;
    expect(back.story).toEqual(g.story);
    expect(back.mail.kept()).toHaveLength(1);
  });
});

describe("Aldreth's note trail", () => {
  const hand = (id: string): Held => ({ kind: "item", id, count: 1 });
  const EMPTY: Held = { kind: "empty" };
  const offer = [hand("carp"), hand("melon-jam"), hand("parsnip")];

  it("runs from the stone in the woods to the candle on the board", () => {
    const g = newGame();
    expect(boardChalk(g)).toBe("");
    const spot = NOTE_STONE;
    expect(trailAction(g, spot.map, spot.x, spot.y, EMPTY)).toEqual({
      kind: "note",
      id: "trail-note-1",
    });
    // Ten of one crop, over two qualities.
    g.inventory.add("parsnip", 6);
    g.inventory.add("parsnip-silver", 4);
    g.inventory.add("carp", 1);
    g.inventory.add("melon-jam", 1);
    DROPS.forEach((d, i) => {
      const act = (h: Held) => trailAction(g, d.map, d.x, d.y, h);
      expect(act(EMPTY)).toEqual({ kind: "line", text: d.hint });
      expect(act(hand("wood"))).toEqual({ kind: "line", text: d.hint });
      expect(act(offer[i]!)).toEqual({ kind: "line", text: d.left });
      expect(act(EMPTY)).toEqual({ kind: "line", text: d.waiting });
      nextDay(g);
      expect(act(EMPTY)).toEqual({ kind: "note", id: `trail-note-${i + 2}` });
      expect(act(EMPTY)).toBeUndefined();
      expect(g.inventory.count(d.gift.id)).toBe(d.gift.count);
    });
    expect(g.inventory.count("parsnip")).toBe(0);
    expect(g.inventory.count("parsnip-silver")).toBe(0);
    expect(trailOf(g).step).toBe(TRAIL_DONE);
    expect(boardChalk(g)).toContain("A candle, in chalk.");
    expect(g.mail.kept().map((e) => e.id)).toEqual([
      "trail-note-4",
      "trail-note-3",
      "trail-note-2",
      "trail-note-1",
    ]);
    expect(deserialize(serialize(g))!.story.trail).toEqual(g.story.trail);
  });

  it("has its spots on tiles that can be reached and faced", () => {
    for (const s of [NOTE_STONE, ...DROPS]) {
      const map = maps.getWith(s.map, new Set(), 0);
      const beside = [
        [0, 1],
        [0, -1],
        [1, 0],
        [-1, 0],
      ].some(([dx, dy]) => !map.isBlocked(s.x + dx!, s.y + dy!));
      expect(beside, `${s.map} ${s.x},${s.y}`).toBe(true);
    }
  });

  it("jumps to any step with a stage patch", () => {
    const g = newGame();
    expect(applyStatePatch(g, { trail: 5 }).problems).toEqual([]);
    expect(trailOf(g).step).toBe(5);
  });
});

describe("the ending's scenes", () => {
  const each = (cmds: Cmd[], f: (c: Cmd) => void): void =>
    cmds.forEach((c) => (c.cmd === "together" ? each(c.cmds, f) : void f(c)));

  it("names only marks, paths and prop kinds their map has", () => {
    for (const [id, map] of [
      [BRIDGE_SCENE, "hearthwell"],
      [VISIT_SCENE, "farm"],
      [VISIT_SCENE, "farm-woodland"],
      [ARRIVAL_SCENE, "farm"],
      [ARRIVAL_SCENE, "farm-woodland"],
    ] as const) {
      const json = mapFiles[map]!;
      const onMap = (at: { x: number; y: number } | undefined) => {
        expect(at).toBeDefined();
        expect(at!.x).toBeLessThan(json.width);
        expect(at!.y).toBeLessThan(json.height);
      };
      each(storySceneById(id)!.scene, (c) => {
        if (c.cmd === "place") onMap(markTile(json, c.mark));
        if (c.cmd === "walk" || (c.cmd === "move" && c.path))
          expect(pathTiles(json, c.path!), c.path).toBeDefined();
        if (c.cmd === "put") expect(PROP_KINDS[c.kind], c.kind).toBeDefined();
        if (c.cmd === "put" && !c.xy)
          expect(markTile(json, c.at ?? c.prop), c.at).toBeDefined();
      });
    }
  });

  it("gives every villager but Lane a signature hat", () => {
    const hats = Object.keys(storySceneById(BRIDGE_SCENE)!.hats!);
    const all = VILLAGER_IDS.filter((v) => v !== "aldreth");
    expect(hats.sort()).toEqual(all.sort());
  });

  it("speaks the words of the texts note", () => {
    const note = fs.readFileSync("docs/design/144_ring1_lore_texts.md", "utf8");
    const flat = (s: string): string =>
      s.replace(/\n>? ?/g, " ").replace(/\s+/g, " ");
    const words = flat(note);
    const spoken = [...Object.entries(STORY_LINES)].filter(([k]) =>
      /^(br|vi)\./.test(k),
    );
    for (const [key, text] of spoken) {
      if (key === "br.road") continue;
      expect(words, key).toContain(flat(text));
    }
    for (const n of TRAIL_NOTES)
      for (const para of n.body.split("\n\n"))
        expect(words, n.id).toContain(para);
  });
});

describe("the ending's stages", () => {
  it.each([
    ["bridge-scene", "hearthwell", BRIDGE_SCENE],
    ["stage-3-visit", "farm", VISIT_SCENE],
  ])("%s starts its scene", (stage, map, id) => {
    const r = buildStage(stage)!;
    expect(r.problems).toEqual([]);
    expect(dueStoryScene(r.state, map)?.id).toBe(id);
  });

  it("has one hand-in left before the ending", () => {
    const r = buildStage("ending-one-left")!;
    expect(r.problems).toEqual([]);
    expect(r.state.hall.roomComplete("last-seat")).toBe(false);
    expect(r.state.hall.complete("hearth-fire")).toBe(true);
    expect(dueStoryScene(r.state, "hall")).toBeUndefined();
  });

  it.each(["trail-fish", "trail-jar", "trail-crop", "trail-done"])(
    "%s builds",
    (stage) => expect(buildStage(stage)!.problems).toEqual([]),
  );
});
