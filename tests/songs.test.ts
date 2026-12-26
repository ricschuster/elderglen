import { describe, expect, it } from "vitest";
import { validateScene, HEART_EVENTS } from "../src/core/heartevents";
import { eventAtTile, placesAt } from "../src/core/eventrun";
import { parseTime } from "../src/core/villagers";
import { deserialize, newGame, serialize } from "../src/core/save";
import {
  BOX_CHARS,
  boxes,
  enterPiece,
  heard,
  PIECES,
  pieceById,
  sceneSeenToday,
  shelvedPieces,
  stagePiece,
  talkPiece,
} from "../src/core/songs";
import { stageLongTable } from "../src/core/summitscene";
import { VILLAGER_IDS } from "../src/core/villager-look";
import { buyLantern, launchLantern } from "../src/core/lanterns";
import {
  finishStory,
  stageSong,
  stageSummit,
  storySceneById,
} from "../src/core/storyscenes";

/** A game at a day and time, with everybody a friend unless told. */
function game(day: number, time: number, hearts = 8) {
  const g = newGame();
  g.day.restore(day, 100, time);
  g.weather = "sunny";
  g.friendship.hearts = () => hearts;
  return g;
}

describe("songs and tales", () => {
  it("has the six songs and five tales, sung and told by real people", () => {
    const titles = (kind: string) =>
      new Set(PIECES.filter((p) => p.kind === kind).map((p) => p.title)).size;
    expect([titles("song"), titles("tale")]).toEqual([6, 5]);
    for (const p of PIECES)
      for (const who of [...p.parts.map((q) => q.who), ...(p.cast ?? [])])
        if (who !== "player") expect(VILLAGER_IDS, p.id).toContain(who);
    expect(JSON.stringify(PIECES)).not.toContain("\u2014");
  });

  it("gives a talk piece once, where and when it belongs", () => {
    const g = game(3, 19 * 60 + 40);
    expect(talkPiece(g, "inn", "walter")?.id).toBe("tale-mule");
    expect(talkPiece(g, "forge", "walter")).toBeUndefined();
    finishStory(g, "tale-mule");
    expect(talkPiece(g, "inn", "walter")).toBeUndefined();
    expect(g.story.played).toEqual([]);
    expect(heard(deserialize(serialize(g))!, pieceById("tale-mule")!)).toBe(
      true,
    );
  });

  it("holds Hester's tale until Walter's is heard", () => {
    const g = game(3, 12 * 60);
    expect(talkPiece(g, "hearthwell", "hester")).toBeUndefined();
    finishStory(g, "tale-mule");
    expect(talkPiece(g, "hearthwell", "hester")?.id).toBe("tale-plate");
  });

  it("wants floor 81 before the Old Diggers' tale", () => {
    const g = game(3, 12 * 60);
    expect(talkPiece(g, "forge", "korvi")).toBeUndefined();
    g.mines.deepest = 81;
    expect(talkPiece(g, "forge", "korvi")?.id).toBe("tale-diggers");
  });

  it("starts the group songs by themselves on their day and hour", () => {
    const at = { x: 80, y: 90 };
    // Spring 5 is a Friday.
    expect(enterPiece(game(5, 20 * 60, 0), "inn", at)?.id).toBe("song-hamond");
    expect(enterPiece(game(4, 20 * 60, 0), "inn", at)).toBeUndefined();
    expect(enterPiece(game(3, 10 * 60, 0), "hearthwell", at)?.id).toBe(
      "song-hats",
    );
    expect(
      enterPiece(game(3, 10 * 60, 0), "hearthwell", { x: 10, y: 10 }),
    ).toBeUndefined();
    // Summer 24, Lamplight Evening.
    expect(enterPiece(game(28 + 24, 21 * 60, 0), "delta", at)?.id).toBe(
      "song-candle",
    );
    expect(enterPiece(game(28 + 23, 21 * 60, 0), "delta", at)).toBeUndefined();
  });

  it("sings after the player's own lantern launch, once that evening and each year", () => {
    const at = { x: 74, y: 52 };
    const evening = 17 * 60 + 30;
    const launch = (day: number) => {
      const g = game(day, evening, 0);
      g.money = 1000;
      return g;
    };
    const g = launch(28 + 24);
    expect(enterPiece(g, "delta", at)).toBeUndefined();
    buyLantern(g);
    expect(enterPiece(g, "delta", at)).toBeUndefined();
    // A scene seen that morning does not hold it back.
    g.sceneDay = g.day.clock.day;
    launchLantern(g);
    expect(enterPiece(g, "farm", at)).toBeUndefined();
    expect(enterPiece(g, "delta", at)?.id).toBe("song-candle");
    finishStory(g, "song-candle");
    expect(enterPiece(g, "delta", at)).toBeUndefined();
    g.day.clock.minutes = 21 * 60;
    expect(enterPiece(g, "delta", at)).toBeUndefined();
    // Next year it is known by heart, and still sung after the launch alone.
    g.day.restore(28 * 4 + 28 + 24, 100, evening);
    expect(enterPiece(g, "delta", at)).toBeUndefined();
    buyLantern(g);
    launchLantern(g);
    expect(enterPiece(g, "delta", at)?.id).toBe("song-candle");
  });

  it("does not sing twice when the song came first by itself", () => {
    const g = game(28 + 24, 21 * 60, 0);
    g.money = 1000;
    finishStory(g, "song-candle");
    buyLantern(g);
    launchLantern(g);
    expect(enterPiece(g, "delta", { x: 74, y: 52 })).toBeUndefined();
  });

  it("keeps a festival's people where they are, but for those in the cast's way", () => {
    const { scene } = stagePiece(pieceById("song-candle")!, {
      player: { x: 74, y: 52 },
      present: [
        { id: "aurelle", x: 68, y: 50 },
        { id: "cordelia", x: 72, y: 43, look: "down" },
        { id: "wren", x: 82, y: 50, look: "right" },
        { id: "rushie", x: 95, y: 49 },
        { id: "toby", x: 95, y: 60, look: "left" },
        { id: "pim", x: 68, y: 51 },
      ],
      open: () => true,
    });
    const placed = scene.flatMap((c) => (c.cmd === "place" ? [c.who] : []));
    expect(placed).toEqual(expect.arrayContaining(["wren", "toby", "rushie"]));
    expect(new Set(placed).size).toBe(placed.length);
    expect(scene).toContainEqual({ cmd: "face", who: "toby", toward: "left" });
  });

  it("stages each piece with everyone on a tile of their own", () => {
    for (const p of PIECES) {
      const room = {
        player: { x: 20, y: 20 },
        present: [
          { id: p.parts[0]!.who, x: 21, y: 20 },
          { id: "cuthbert", x: 23, y: 21 },
        ].filter((v) => v.id !== "player"),
        open: () => true,
      };
      const { lines, scene } = stagePiece(p, room);
      const places = scene.flatMap((c) => (c.cmd === "place" ? [c.mark] : []));
      expect(new Set(places).size, p.id).toBe(places.length);
      stageSong(p, "inn", room);
      expect(storySceneById(p.id)!.scene).toEqual(scene);
      expect(
        validateScene(scene, p.id, () => false, { lines }),
        p.id,
      ).toEqual([]);
    }
  });

  it("breaks a long paragraph at its sentences", () => {
    for (const p of PIECES)
      if (p.kind === "tale")
        for (const { text } of p.parts) {
          const b = boxes(text);
          for (const x of b) expect(x.length).toBeLessThanOrEqual(BOX_CHARS);
          expect(b.join(" ")).toBe(text);
        }
  });

  it("keeps what was heard on the shelf, with gaps for verses not heard", () => {
    const g = game(3, 12 * 60);
    expect(shelvedPieces(g)).toEqual([]);
    finishStory(g, "song-place-2");
    const [row] = shelvedPieces(g);
    expect(row!.title).toBe("The Place That Is Laid");
    expect(row!.text.split(". . .").length).toBe(5);
  });
});

describe("one scene a day before a song starts by itself", () => {
  // Spring 5, a Friday evening at the inn.
  const at = { x: 80, y: 90 };
  const hamond = (g: ReturnType<typeof game>) => enterPiece(g, "inn", at)?.id;

  it.each([
    [
      "a heart event",
      (g: ReturnType<typeof game>) => g.heartEvents.mark("x", 5),
    ],
    [
      "a story scene",
      (g: ReturnType<typeof game>) => finishStory(g, "stage-3-visit"),
    ],
    [
      "another song or tale",
      (g: ReturnType<typeof game>) => finishStory(g, "tale-mule"),
    ],
  ])("waits after %s, and comes the next week", (_, see) => {
    const g = game(5, 20 * 60, 0);
    expect(hamond(g)).toBe("song-hamond");
    see(g);
    expect(hamond(g)).toBeUndefined();
    expect(sceneSeenToday(deserialize(serialize(g))!)).toBe(true);
    g.day.restore(12, 100, 20 * 60);
    expect(hamond(g)).toBe("song-hamond");
  });

  it("lets a heart event due at the same moment go first", () => {
    const e = HEART_EVENTS.find((x) => x.id === "fitch-green-2")!;
    // A tile of the green, within sight of the skipping rhyme.
    let spot = { x: 0, y: 0 };
    for (let x = 72; x <= 88; x++)
      for (let y = 82; y <= 98; y++)
        if (placesAt("hearthwell", x, y).includes(e.place)) spot = { x, y };
    expect(spot.x).toBeGreaterThan(0);
    const g = game(3, parseTime(e.window!.from));
    const due = {
      day: 3,
      weather: g.weather,
      minute: parseTime(e.window!.from),
    };
    expect(eventAtTile(g, "hearthwell", spot.x, spot.y, due)).toBeDefined();
    expect(enterPiece(g, "hearthwell", spot)).toBeUndefined();
  });
});

describe("the summit at the Long Table", () => {
  it("seats everyone apart and ends the summit whichever toast is taken", () => {
    const g = newGame();
    stageSummit();
    const s = storySceneById("summit")!;
    const places = s.scene.flatMap((c) => (c.cmd === "place" ? [c] : []));
    expect(new Set(places.map((c) => c.mark)).size).toBe(places.length);
    for (const c of places)
      if (c.who !== "player") expect(VILLAGER_IDS).toContain(c.who);
    const lines = stageLongTable().lines;
    expect(validateScene(s.scene, "summit", () => false, { lines })).toEqual(
      [],
    );
    g.summit.load({ scenePending: true });
    finishStory(g, "summit");
    expect(g.summit.scenePending).toBe(false);
  });
});
