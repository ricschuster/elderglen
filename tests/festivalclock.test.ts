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
    g.wardrobe.add("parade-ribbon");
    g.wardrobe.wear("parade-ribbon");
    enterFestival(g);
    startParade(g);
    expect(joinParade(g, "hearthwell", 80, 75)).toBeUndefined();
    expect(paradeEnd(paradeJoin(g)!)).toBeLessThanOrEqual(PARADE_RUN_END);
  });

  it("runs the clock on for a late player's extra lap, so the march never stops half way", () => {
    const g = game("spring", 10, 13 * 60);
    g.wardrobe.add("parade-ribbon");
    g.wardrobe.wear("parade-ribbon");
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
