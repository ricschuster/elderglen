import fs from "node:fs";
import { describe, expect, it, vi } from "vitest";
import { mapFiles, maps } from "../src/content/maps";
import { HALL_ROOMS } from "../src/core/bundles";
import { hallRegionStates, hallTileBlocked } from "../src/core/hall-art";
import { markTile, pathTiles } from "../src/core/map";
import { newGame, serialize, deserialize } from "../src/core/save";
import { applyStatePatch } from "../src/core/statepatch";
import type { Cmd } from "../src/core/heartevents";
import {
  DOORSTOP,
  doorstopAt,
  dueStoryScene,
  finishStory,
  lastSeatDue,
  noteRooms,
  STORY_LINES,
  STORY_SCENES,
  storySceneById,
  validateStory,
  newStory,
} from "../src/core/storyscenes";
import { PROP_KINDS } from "../src/scenes/story-props";
import villagers from "../src/content/villagers.json";

vi.mock("phaser", () => ({ default: {} }));

const json = mapFiles["hall"]!;
const hall = maps.get("hall");
const ALL = HALL_ROOMS.map((r) => r.id);

/** A new game with these rooms finished on `day`, as if just handed in. */
function game(rooms: string[], day = 5) {
  const g = newGame();
  g.day.restore(day, g.day.energy.max, 600);
  applyStatePatch(g, { hallRooms: rooms });
  g.story.played = [];
  g.story.rooms = {};
  for (const r of rooms) g.story.rooms[r] = day;
  return g;
}
const sleep = (g: ReturnType<typeof newGame>, minutes = 600) =>
  g.day.restore(g.day.clock.day + 1, g.day.energy.max, minutes);

describe("story scene triggers", () => {
  it("waits for a day after the room's, between 9:00 and 20:00, on the hall", () => {
    const g = game(["foragers-shelf"]);
    expect(dueStoryScene(g, "hall")).toBeUndefined();
    sleep(g, 530);
    expect(dueStoryScene(g, "hall")).toBeUndefined();
    g.day.restore(g.day.clock.day, 100, 1200);
    expect(dueStoryScene(g, "hall")).toBeUndefined();
    g.day.restore(g.day.clock.day, 100, 540);
    expect(dueStoryScene(g, "farm")).toBeUndefined();
    expect(dueStoryScene(g, "hall")?.id).toBe("hall-scene-foragers-shelf");
  });

  it("plays one a day, in the order the rooms were finished", () => {
    const g = game(["foragers-shelf", "larder", "water-room"]);
    g.story.rooms = { "water-room": 3, larder: 4, "foragers-shelf": 5 };
    sleep(g);
    expect(dueStoryScene(g, "hall")?.room).toBe("water-room");
    finishStory(g, "hall-scene-water-room");
    expect(dueStoryScene(g, "hall")).toBeUndefined();
    sleep(g);
    expect(dueStoryScene(g, "hall")?.room).toBe("larder");
  });

  it("notes the day a room is finished, once", () => {
    const g = newGame();
    applyStatePatch(g, { hallRooms: ["foragers-shelf"] });
    g.story = newStory();
    noteRooms(g, 7);
    noteRooms(g, 9);
    expect(g.story.rooms).toEqual({ "foragers-shelf": 7 });
  });

  it("plays the Last Seat at the hand-in, at any hour, when none waits, and it takes the doorstop", () => {
    const g = game(ALL);
    g.story.played = STORY_SCENES.filter((s) => s.room !== "last-seat").map(
      (s) => s.id,
    );
    g.day.restore(g.day.clock.day, 100, 1300);
    expect(lastSeatDue(g)?.id).toBe("hall-scene-last-seat");
    expect(dueStoryScene(g, "hall")?.id).toBe("hall-scene-last-seat");
    expect(doorstopAt(g, "hall", DOORSTOP.x, DOORSTOP.y)).toBe(true);
    finishStory(g, "hall-scene-last-seat");
    expect(doorstopAt(g, "hall", DOORSTOP.x, DOORSTOP.y)).toBe(false);
  });

  it("reaches each scene from its stage in one jump", () => {
    const stages = JSON.parse(
      fs.readFileSync("src/content/stages.json", "utf8"),
    ).stages as { id: string; patch: Parameters<typeof applyStatePatch>[1] }[];
    for (const s of STORY_SCENES.filter((x) => x.room)) {
      const stage = stages.find((x) => x.id === s.id)!;
      const g = newGame();
      expect(applyStatePatch(g, stage.patch).problems, s.id).toEqual([]);
      expect(dueStoryScene(g, "hall")?.id, s.id).toBe(s.id);
    }
  });
});

describe("the Last Seat comes last", () => {
  const OTHERS = ALL.slice(0, -1);
  const idOf = (room: string): string => `hall-scene-${room}`;

  it("waits while another room's scene does, one scene a visit with no days between", () => {
    const g = game(ALL);
    expect(lastSeatDue(g)).toBeUndefined();
    const seen: string[] = [];
    for (let visit = 0; visit < ALL.length; visit++) {
      const s = dueStoryScene(g, "hall")!;
      seen.push(s.id);
      finishStory(g, s.id);
      expect(dueStoryScene(g, "hall", true), "same visit").toBeUndefined();
    }
    expect(seen).toEqual(ALL.map(idOf));
    expect(dueStoryScene(g, "hall")).toBeUndefined();
    expect(g.story.lastSeatDay).toBe(g.day.clock.day);
  });

  it("drops the one a day limit as soon as the Last Seat room is open", () => {
    const g = game(OTHERS);
    expect(dueStoryScene(g, "hall")?.id).toBe(idOf(OTHERS[0]!));
    finishStory(g, idOf(OTHERS[0]!));
    expect(dueStoryScene(g, "hall")?.id).toBe(idOf(OTHERS[1]!));
  });

  it("ends with every scene seen, whatever the order of rooms and visits", () => {
    let seed = 7;
    const roll = (n: number): number =>
      (seed = (seed * 48271) % 2147483647) % n;
    for (let run = 0; run < 300; run++) {
      const g = game([], 1);
      const left = [...OTHERS];
      const done: string[] = [];
      const seen: string[] = [];
      for (let step = 0; step < 200 && seen.length < ALL.length; step++) {
        const act = roll(3);
        if (act === 0) {
          const open = left.filter((r) => g.hall.roomOpen(r));
          const room =
            left.length > 0
              ? open[roll(open.length)]!
              : done.includes("last-seat")
                ? undefined
                : "last-seat";
          if (!room) continue;
          if (left.includes(room)) left.splice(left.indexOf(room), 1);
          done.push(room);
          applyStatePatch(g, { hallRooms: [room] });
          // The patch dates the room to yesterday and counts it seen; a hand-in does neither.
          g.story.played = [...seen];
          delete g.story.rooms[room];
          noteRooms(g);
          const now = lastSeatDue(g);
          if (now) {
            seen.push(now.id);
            finishStory(g, now.id);
          }
        } else if (act === 1) {
          sleep(g);
        } else {
          // A fresh visit.
          const s = dueStoryScene(g, "hall");
          if (!s) continue;
          seen.push(s.id);
          finishStory(g, s.id);
        }
      }
      expect([...seen].sort(), `run ${run}`).toEqual(ALL.map(idOf).sort());
      expect(seen.at(-1), `run ${run}`).toBe(idOf("last-seat"));
    }
  });
});

describe("story state in saves", () => {
  it("keeps what was seen", () => {
    const g = game(["foragers-shelf"]);
    finishStory(g, "hall-scene-foragers-shelf");
    const back = deserialize(serialize(g))!;
    expect(back.story).toEqual(g.story);
  });

  it("counts an old save's finished rooms as seen, but not the Last Seat", () => {
    const g = game(ALL);
    const raw = JSON.parse(serialize(g));
    delete raw.storyScenesPlayed;
    delete raw.storyRooms;
    delete raw.storyDay;
    const back = deserialize(JSON.stringify(raw))!;
    expect(back.story.played).toHaveLength(5);
    expect(back.story.played).not.toContain("hall-scene-last-seat");
    expect(dueStoryScene(back, "hall")?.id).toBe("hall-scene-last-seat");
  });
});

describe("story scene data", () => {
  it("is valid and there is one scene for each room", () => {
    expect(validateStory()).toEqual([]);
    expect(STORY_SCENES.flatMap((s) => (s.room ? [s.room] : []))).toEqual(ALL);
  });

  it("names only marks, paths and prop kinds that exist, and walks only open floor", () => {
    const bad: string[] = [];
    for (const s of STORY_SCENES.filter((x) => x.room)) {
      const done = new Set(s.room === "last-seat" ? ALL : [s.room!]);
      const states = hallRegionStates(done);
      // The great fireplace is a wall tile that one of them steps into.
      const open = (x: number, y: number) =>
        (s.room === "hearth" && x === 27 && y === 3) ||
        (!hall.isBlocked(x, y) && !hallTileBlocked(states, x, y));
      const at = new Map<string, { x: number; y: number }>();
      const mark = (name: string) => {
        const t = markTile(json, name);
        if (!t) bad.push(`${s.id}: no mark ${name}`);
        return t ?? { x: 0, y: 0 };
      };
      const stand = (who: string, t: { x: number; y: number }) => {
        if (!open(t.x, t.y)) bad.push(`${s.id}: ${who} at ${t.x},${t.y}`);
        at.set(who, t);
      };
      const check = (c: Cmd): void => {
        if (c.cmd === "together") c.cmds.forEach(check);
        else if (c.cmd === "place" || c.cmd === "hop")
          stand(c.who, mark(c.cmd === "place" ? c.mark : c.to));
        else if (c.cmd === "walk") {
          const tiles = pathTiles(json, c.path);
          if (!tiles) return void bad.push(`${s.id}: no path ${c.path}`);
          let cur = at.get(c.who)!;
          if (tiles[0]!.x !== cur.x || tiles[0]!.y !== cur.y)
            bad.push(`${s.id}: ${c.path} does not start where ${c.who} is`);
          for (const goal of tiles) {
            if (goal.x !== cur.x && goal.y !== cur.y)
              bad.push(`${s.id}: ${c.path} is not straight`);
            while (cur.x !== goal.x || cur.y !== goal.y) {
              cur = {
                x: cur.x + Math.sign(goal.x - cur.x),
                y: cur.y + Math.sign(goal.y - cur.y),
              };
              stand(c.who, cur);
              if (bad.length > 40) return;
            }
          }
        } else if (c.cmd === "put") {
          if (!PROP_KINDS[c.kind]) bad.push(`${s.id}: no kind ${c.kind}`);
          if (c.at) mark(c.at);
        } else if (c.cmd === "move") {
          if (c.path && !pathTiles(json, c.path))
            bad.push(`${s.id}: no path ${c.path}`);
          if (c.to) mark(c.to);
        } else if (c.cmd === "pan") mark(c.to);
      };
      s.scene.forEach(check);
    }
    expect(bad).toEqual([]);
  });

  it("speaks the words of the texts note", () => {
    const note = fs.readFileSync("docs/design/144_ring1_lore_texts.md", "utf8");
    const section = note.split(/^## 5\./m)[1]!.split(/^## 6\./m)[0]!;
    for (const s of STORY_SCENES.filter((x) => x.room)) {
      const block = section
        .split(/^### /m)
        .find((b) => b.startsWith(`\`${s.id}\``))!;
      const written: [string, string][] = [];
      let open = false;
      for (const line of block.split("\n")) {
        const m = /^\d+\. ([A-Za-z ]+): "(.*)$/.exec(line);
        if (m) {
          written.push([m[1]!, m[2]!]);
          open = true;
        } else if (open && line.startsWith("   ")) {
          written[written.length - 1]![1] += ` ${line.trim()}`;
        } else open = false;
      }
      const spoken: [string, string][] = [];
      for (const c of s.scene)
        if (c.cmd === "say" && c.who !== "")
          spoken.push([c.who, STORY_LINES[c.line]!]);
      const id = (name: string) =>
        villagers.villagers.find((v) =>
          [v.name, (v as { knownAs?: string }).knownAs].includes(name),
        )!.id;
      expect(spoken.map(([who, t]) => [who, `${t}"`])).toEqual(
        written.map(([who, t]) => [id(who), t]),
      );
    }
    const verse = note
      .split("Verse 5, under the end seat")[1]!
      .split("\n")
      .filter((l) => l.startsWith("> "))
      .slice(0, 4)
      .map((l) => l.slice(2))
      .join("\n");
    expect(STORY_LINES["ls." + verseLine()]).toBe(verse);
  });

  it("gives the doorstop its words from note 144", () => {
    const note = fs.readFileSync("docs/design/144_ring1_lore.md", "utf8");
    expect(note).toContain(`Action: "${DOORSTOP.text}"`);
    expect(storySceneById("hall-scene-last-seat")).toBeDefined();
  });
});

/** The number of the one line with no speaker. */
function verseLine(): number {
  const c = storySceneById("hall-scene-last-seat")!.scene.find(
    (c) => c.cmd === "say" && c.who === "",
  ) as Extract<Cmd, { cmd: "say" }>;
  return Number(c.line.split(".")[1]);
}
