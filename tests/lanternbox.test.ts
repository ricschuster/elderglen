import { DAYS_PER_SEASON, SEASONS } from "../src/core/calendar";
import { feastGive, feastRecipient } from "../src/core/feastexchange";
import { giftable } from "../src/core/townfolk";
import { describe, expect, it } from "vitest";
import content from "../src/content/lamplighter.json";
import { maps } from "../src/content/maps";
import { checkAchievements } from "../src/core/achievements";
import { grantLanternWin, setLanternStretch } from "../src/core/debugedit";
import {
  carpenterStock,
  catalogueStock,
  furnitureById,
} from "../src/core/furniture";
import { resolveAction, type ActionContext } from "../src/core/interact";
import { LOCAL_PLAYER } from "../src/core/players";
import { STEP, newRun, takeMoth } from "../src/core/lamplighter";
import {
  LANTERN_BOX,
  keepLanternBox,
  lanternBoard,
  loadLanternBox,
  newLanternBox,
} from "../src/core/lanternbox";
import {
  BOX_PACE,
  LanternGame,
  type LanternEvent,
} from "../src/core/lanterngame";
import { deliverAll, openLetter } from "../src/core/mail";
import { guestMayOpen } from "../src/core/menupages";
import { dropOnTrash } from "../src/core/packmenu";
import {
  loadPlayerInto,
  savePlayer,
  Players,
  syncPlayer,
} from "../src/core/players";
import { applyFarmIntent } from "../src/core/roomintents";
import { deserialize, newGame, serialize } from "../src/core/save";
import { sell } from "../src/core/shop";
import { Inventory } from "../src/core/inventory";

/** Ticks a game with no button until it reaches a phase. */
function until(game: LanternGame, phase: LanternGame["phase"]) {
  const seen: LanternEvent[] = [];
  for (let i = 0; i < 60 * 120 && game.phase !== phase; i++)
    seen.push(...game.tick(1 / 60, false, false));
  expect(game.phase).toBe(phase);
  return seen;
}

describe("a game at the box", () => {
  it("runs at Normal, a little slower on the easier setting", () => {
    expect(BOX_PACE).toBe(1.12);
    const easy = LanternGame.lamps(newRun(content.rules, true));
    expect(easy.speed).toBeCloseTo(1.12 * content.rules.easyPace);
  });

  it("takes a life for a fall and starts the stretch again, to the last", () => {
    const run = newRun(content.rules, false);
    const game = LanternGame.lamps(run);
    until(game, "play");
    const events = until(game, "out");
    expect(events).toEqual(expect.arrayContaining(["out", "save"]));
    expect(run.lives).toBe(2);
    until(game, "ready");
    expect(game.hero.x).toBe(2);
    until(game, "play");
    until(game, "out");
    until(game, "play");
    until(game, "out");
    expect(until(game, "over")).toContain("over");
    expect(run.lives).toBe(0);
  });

  it("lights a lamp and wins at the twelfth", () => {
    const run = newRun(content.rules, false);
    const game = LanternGame.lamps(run);
    for (let lamp = 1; lamp <= 12; lamp++) {
      until(game, "ready");
      game.skipToLamp();
      expect(game.tick(0.05, false, false)).toContain("lamp");
      expect(run.lamps).toBe(lamp);
      if (lamp < 12) until(game, "ready");
    }
    expect(until(game, "won")).toContain("won");
  });

  it("jumps on a press and keeps an endless score", () => {
    const game = LanternGame.endlessRoad(3);
    until(game, "play");
    expect(game.tick(STEP * 4, true, true)).toContain("jump");
    until(game, "over");
    expect(game.score).toBeGreaterThan(0);
  });
});

describe("leaving in the middle", () => {
  const playing = () => {
    const run = newRun(content.rules, false);
    run.oil = content.rules.oilForLife - 1;
    const game = LanternGame.lamps(run);
    until(game, "play");
    return { run, game };
  };

  it("counts as the fall in the air", () => {
    const { run, game } = playing();
    game.tick(STEP * 4, true, true);
    expect(game.hero.grounded).toBe(false);
    game.leave();
    expect(run.lives).toBe(2);
    expect(run.lost).toEqual([0]);
  });

  it("is free on the ground, and gives back nothing picked up on the way", () => {
    const { run, game } = playing();
    game.hero.got.push(0);
    game.hero.moths.push(0);
    game.tick(STEP, false, false);
    expect(run).toMatchObject({ lives: 4, oil: 0 });
    game.leave();
    expect(run).toMatchObject({
      lives: 3,
      oil: content.rules.oilForLife - 1,
      taken: [],
      moths: [],
      lost: [],
    });
  });

  it("is no fall when the box is closed from outside", () => {
    const { run, game } = playing();
    game.tick(STEP * 4, true, true);
    game.leave(false);
    expect(run.lives).toBe(3);
  });
});

describe("what the box remembers", () => {
  it("leaves an untouched save as it was, and reads an old one", () => {
    const g = newGame();
    const saved = JSON.parse(serialize(g));
    expect("lanternBox" in saved).toBe(false);
    expect("lanternBox" in saved.players[0]).toBe(false);
    expect(deserialize(serialize(g))!.lanternBox).toEqual(newLanternBox());
  });

  it("saves lamps, lives, oil, moths and best scores", () => {
    const g = newGame();
    const run = newRun(content.rules, false);
    Object.assign(run, { lamps: 4, lives: 2, oil: 7 });
    takeMoth(run, content.rules, 0);
    keepLanternBox(g, { ...newLanternBox(), standard: run, best: 321 });
    const back = deserialize(serialize(g))!.lanternBox;
    expect(back.standard).toEqual(run);
    expect(back.best).toBe(321);
    expect(loadLanternBox("nonsense")).toEqual(newLanternBox());
    expect(loadLanternBox({ standard: { lamps: 99 } }).standard).toBeNull();
  });

  it("never takes back a win or a best score", () => {
    const g = newGame();
    keepLanternBox(g, { ...newLanternBox(), won: true, clean: true, best: 50 });
    keepLanternBox(g, newLanternBox());
    expect(g.lanternBox).toMatchObject({ won: true, clean: true, best: 50 });
  });

  it("puts the player's best on the villagers' board", () => {
    const rows = lanternBoard(100000);
    expect(rows[0]).toMatchObject({ you: true, score: 100000 });
    expect(rows).toHaveLength(content.board.length + 1);
  });

  it("can be set to a stretch for debugging", () => {
    const g = newGame();
    setLanternStretch(g, 11);
    expect(deserialize(serialize(g))!.lanternBox.standard?.lamps).toBe(11);
  });
});

describe("the prize", () => {
  const morning = (g: ReturnType<typeof newGame>) =>
    deliverAll(g, g.day.clock.day + 1);

  it("is one letter from Korvi with the box, once", () => {
    const g = newGame();
    morning(g);
    expect(g.mail.has("lantern-box-letter")).toBe(false);
    grantLanternWin(g);
    morning(g);
    const opened = openLetter(g, "lantern-box-letter");
    expect(opened.ok && opened.letter.sender).toBe("Korvi");
    expect(g.inventory.count(LANTERN_BOX)).toBe(1);
    openLetter(g, "lantern-box-letter");
    const loaded = deserialize(serialize(g))!;
    morning(loaded);
    openLetter(loaded, "lantern-box-letter");
    expect(loaded.inventory.count(LANTERN_BOX)).toBe(1);
  });

  it("is never sold, thrown away or stocked", () => {
    const inv = new Inventory();
    inv.add(LANTERN_BOX, 1);
    expect(sell(inv, { money: 0 }, LANTERN_BOX, 1)).toBe(0);
    expect(dropOnTrash(inv, 0, true).kind).toBe("refused");
    expect(catalogueStock().map((f) => f.id)).not.toContain(LANTERN_BOX);
    for (let day = 1; day < 60; day++)
      expect(carpenterStock(day).map((f) => f.id)).not.toContain(LANTERN_BOX);
    expect(furnitureById(LANTERN_BOX)).toMatchObject({
      keepsake: true,
      size: [2, 1],
    });
  });

  it("cannot be given away", () => {
    expect(giftable(LANTERN_BOX)).toBe(false);
    const g = newGame();
    // Lamplight's feast day, at one o'clock.
    g.day.clock.day = SEASONS.indexOf("winter") * DAYS_PER_SEASON + 25;
    g.day.clock.minutes = 13 * 60;
    const who = feastRecipient(g, false);
    g.friendship.meet(who);
    g.inventory.add(LANTERN_BOX, 1);
    expect(feastGive(g, "hearthwell", who, LANTERN_BOX, false)).toBeUndefined();
    expect(g.inventory.count(LANTERN_BOX)).toBe(1);
  });

  it("earns both achievements, the clean one only without a lost life", () => {
    const g = newGame();
    keepLanternBox(g, { ...newLanternBox(), won: true });
    expect(checkAchievements(g).map((a) => a.id)).toEqual(["twelfth-lamp"]);
    keepLanternBox(g, { ...newLanternBox(), clean: true });
    expect(checkAchievements(g).map((a) => a.id)).toEqual(["never-went-out"]);
    // No hat, so no letter from the hat-makers.
    deliverAll(g, 9);
    expect(g.mail.has("hatters-letter")).toBe(false);
  });
});

describe("a guest", () => {
  it("keeps their own box, on the host, apart from the host's", () => {
    const g = newGame();
    g.players.add("p2", 0);
    const box = { ...newLanternBox(), won: true, best: 9 };
    expect(
      applyFarmIntent(g, "p2", { kind: "lantern-box", box }, Math.random),
    ).toBeUndefined();
    expect(g.players.get("p2").lanternBox.best).toBe(9);
    expect(g.lanternBox).toEqual(newLanternBox());
    expect(checkAchievements(g).map((a) => a.id)).toContain("twelfth-lamp");

    const back = deserialize(serialize(g))!;
    expect(back.players.get("p2").lanternBox.won).toBe(true);
    expect(guestMayOpen(LANTERN_BOX)).toBe(true);

    // The guest's copy follows the host's record.
    const copy = new Players(0);
    loadPlayerInto(copy, { id: "p2" });
    syncPlayer(copy, savePlayer(g.players.get("p2")));
    expect(copy.get("p2").lanternBox.best).toBe(9);
  });
});

describe("the box in the world", () => {
  const inn = maps.get("inn");
  const spots = inn.services.filter((s) => s.kind === LANTERN_BOX);

  it("is solid, two tiles wide, against the common room's back wall", () => {
    expect(spots.map((s) => [s.x, s.y])).toEqual([
      [21, 15],
      [22, 15],
    ]);
    for (const s of spots) {
      expect(inn.isBlocked(s.x, s.y)).toBe(true);
      expect(inn.isBlocked(s.x, s.y - 1)).toBe(true);
      expect(inn.isBlocked(s.x, s.y + 1)).toBe(false);
    }
    expect(inn.entry("lantern_box")).toBeDefined();
  });

  it("is opened by Action, in the inn and at home, and stays on the floor", () => {
    const g = newGame();
    const at = (mapId: string, x: number, y: number) =>
      resolveAction(
        g,
        LOCAL_PLAYER,
        {
          map: maps.get(mapId),
          mapId,
          ladderAt: () => false,
        } as unknown as ActionContext,
        { kind: "empty" } as never,
        { x, y },
      );
    for (const s of spots)
      expect(at("inn", s.x, s.y)).toMatchObject({ scene: LANTERN_BOX });
    g.furniture.add("house", 30, 20, LANTERN_BOX);
    for (const x of [30, 31])
      expect(at("house", x, 20)).toMatchObject({ scene: LANTERN_BOX });
    expect(g.furniture.has(LANTERN_BOX)).toBe(true);
  });
});
