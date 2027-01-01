import { describe, expect, it } from "vitest";
import { DAYS_PER_SEASON, SEASONS } from "../src/core/calendar";
import {
  PARADE_LATE_END,
  PARADE_RUN_END,
  inPlaceClockHeld,
  inPlaceHere,
  inPlaceOn,
  paradeRunning,
  startParade,
  DUSK_DRAWN,
  drawnMinutes,
} from "../src/core/festivalclock";
import { enterFestival, FESTIVALS } from "../src/core/festivals";
import { PARADE_START } from "../src/core/festivalroutes";
import { paradeEnd, joinParade, paradeJoin } from "../src/core/parade";
import { newGame } from "../src/core/save";

const dayOf = (season: string, d: number) =>
  SEASONS.indexOf(season as (typeof SEASONS)[number]) * DAYS_PER_SEASON + d;

function game(season: string, d: number, minutes: number) {
  const g = newGame();
  g.day.clock.day = dayOf(season, d);
  g.day.clock.minutes = minutes;
  return g;
}

describe("the clock at a festival held in place (note 111, owner 2026-11-29)", () => {
  it("stands still once the player is in, until the festival ends", () => {
    const g = game("spring", 21, 12 * 60 + 20);
    expect(inPlaceClockHeld(g, "forest")).toBe(false);
    expect(enterFestival(g)).toBeDefined();
    expect(inPlaceOn(g, "forest")).toBe(true);
    expect(inPlaceClockHeld(g, "forest")).toBe(true);
    // Only on the festival's own map.
    expect(inPlaceClockHeld(g, "farm")).toBe(false);
    g.day.clock.minutes = 22 * 60;
    expect(inPlaceClockHeld(g, "forest")).toBe(false);
  });

  it("holds for every festival held in place, and never for the Night Market or the festival maps", () => {
    for (const f of FESTIVALS) {
      const g = game(f.season, f.day, f.opens + 10);
      if (f.evening || f.map) {
        expect(inPlaceHere(g, f.place.map)).toBe(false);
        continue;
      }
      enterFestival(g);
      expect(inPlaceClockHeld(g, f.place.map)).toBe(true);
    }
    const market = game("winter", 16, 18 * 60);
    expect(inPlaceOn(market, "hearthwell")).toBe(false);
  });

  it("the Hat Parade march starts when Cuthbert is talked to and the clock runs for it", () => {
    const g = game("spring", 10, 12 * 60 + 30);
    enterFestival(g);
    expect(inPlaceClockHeld(g, "hearthwell")).toBe(true);
    expect(paradeRunning(g)).toBe(false);
    const r = startParade(g);
    expect(r.ok).toBe(true);
    expect(g.day.clock.minutes).toBe(PARADE_START);
    expect(paradeRunning(g)).toBe(true);
    expect(inPlaceClockHeld(g, "hearthwell")).toBe(false);
    // The march cannot be started twice.
    expect(startParade(g).ok).toBe(false);
    // Once it is over the clock stands still again, before the festival ends.
    g.day.clock.minutes = PARADE_RUN_END;
    expect(paradeRunning(g)).toBe(false);
    expect(inPlaceClockHeld(g, "hearthwell")).toBe(true);
    expect(startParade(g).line).toMatch(/over/);
  });

  it("a hatted player on the square falls in at the start and is done before the clock holds again", () => {
    const g = game("spring", 10, 13 * 60);
    g.wardrobe.note("hat:parade-ribbon");
    g.wardrobe.setWorn("hat", "hat:parade-ribbon");
    enterFestival(g);
    startParade(g);
    expect(joinParade(g, "hearthwell", 80, 75)).toBeUndefined();
    expect(paradeEnd(paradeJoin(g)!)).toBeLessThanOrEqual(PARADE_RUN_END);
  });

  it("runs the clock on for a late player's extra lap, so the march never stops half way", () => {
    const g = game("spring", 10, 13 * 60);
    g.wardrobe.note("hat:parade-ribbon");
    g.wardrobe.setWorn("hat", "hat:parade-ribbon");
    enterFestival(g);
    startParade(g);
    g.day.clock.minutes = PARADE_START + 10;
    expect(joinParade(g, "hearthwell", 80, 75)).toBeUndefined();
    g.day.clock.minutes = Math.ceil(paradeEnd(paradeJoin(g)!));
    expect(g.day.clock.minutes).toBeGreaterThan(PARADE_RUN_END);
    expect(inPlaceClockHeld(g, "hearthwell")).toBe(false);
    g.day.clock.minutes = PARADE_LATE_END;
    expect(inPlaceClockHeld(g, "hearthwell")).toBe(true);
  });

  it("only the parade festival can be started", () => {
    const g = game("spring", 21, 13 * 60);
    expect(startParade(g).ok).toBe(false);
  });
});

describe("Lamplight Evening's light (note 82, note 147 R4)", () => {
  const at = (minutes: number) => {
    const g = newGame();
    g.day.clock.day =
      SEASONS.indexOf("summer") * DAYS_PER_SEASON +
      FESTIVALS.find((f) => f.id === "lamplight-evening")!.day;
    g.day.clock.minutes = minutes;
    return g;
  };

  it("is late dusk on the Beach's map from the moment the player is in, and the clock stays", () => {
    const g = at(17 * 60 + 30);
    expect(drawnMinutes(g, "delta")).toBe(17 * 60 + 30);
    enterFestival(g);
    expect(drawnMinutes(g, "delta")).toBe(DUSK_DRAWN);
    expect(g.day.clock.minutes).toBe(17 * 60 + 30);
    expect(drawnMinutes(g, "farm")).toBe(17 * 60 + 30);
  });

  it("never draws the evening lighter than the clock has it, nor any other day", () => {
    const g = at(21 * 60 + 30);
    enterFestival(g);
    expect(drawnMinutes(g, "delta")).toBe(21 * 60 + 30);
    g.day.clock.day += 1;
    g.day.clock.minutes = 18 * 60;
    expect(drawnMinutes(g, "delta")).toBe(18 * 60);
  });
});
