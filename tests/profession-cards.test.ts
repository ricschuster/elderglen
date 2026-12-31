import { describe, expect, it } from "vitest";
import { incubateDays, SHEPHERD_DAYS_SOONER } from "../src/core/animals";
import {
  BULWARK_HEALTH,
  HEAVY_HAND_BONUS,
  LUCKY_STRIKE_CHANCE,
  NIMBLE_GRACE,
  QUICKSTEP_FACTOR,
  STEADY_HEALTH,
} from "../src/core/combat";
import { PROSPECTOR_CHANCE } from "../src/core/mining";
import * as P from "../src/core/professions";
import type { Skills } from "../src/core/skills";
import type { GameState } from "../src/core/save";
import { CARDS } from "../src/scenes/profession-badge";

const all = { has: () => true } as unknown as Skills;
const percent = (share: number): number => Math.round(share * 100);
const oneIn = (chance: number): string => `1 in ${Math.round(1 / chance)}`;
const game = (has: boolean): GameState =>
  ({ skills: { has: () => has } }) as unknown as GameState;

/** What each card's number should read, from the rules. */
const NUMBERS: Record<string, string> = {
  tiller: `+${percent(P.TILLER_BONUS)}%`,
  rancher: `+${percent(P.RANCHER_BONUS)}%`,
  agriculturist: `${percent(1 - 1 / P.AGRICULTURIST_SPEED)}% faster`,
  artisan: `+${percent(P.ARTISAN_BONUS)}%`,
  coopmaster: "1/2 time",
  shepherd: `-${SHEPHERD_DAYS_SOONER} day`,
  forester: `+${percent(P.FORESTER_WOOD - 1)}%`,
  gatherer: `${percent(P.GATHERER_CHANCE)}%`,
  lumberjack: `${percent(P.LUMBERJACK_HARDWOOD_CHANCE)}%`,
  tapmaster: `+${percent(P.TAPPER_BONUS)}%`,
  botanist: "always",
  tracker: `+${P.TRACKER_EXTRA_FORAGE} a day`,
  prospector: `${percent(PROSPECTOR_CHANCE)}%`,
  rockhound: `x${P.bonusGeodeChance({ has: (id: string) => id === "rockhound" } as unknown as Skills, 0.1) / 0.1 + 1}`,
  barwright: `+${percent(P.BARWRIGHT_BONUS)}%`,
  coalseeker: `x${P.coalFactor(all)}`,
  geodehunter: `x${P.bonusGeodeChance(all, 0.1) / 0.1 + 1}`,
  gemcutter: `+${percent(P.GEMCUTTER_BONUS)}%`,
  steady: `+${STEADY_HEALTH}`,
  nimble: `${NIMBLE_GRACE} s`,
  bulwark: `+${BULWARK_HEALTH}`,
  heavyhand: `+${percent(HEAVY_HAND_BONUS)}%`,
  quickstep: `1/${Math.round(1 / (1 - QUICKSTEP_FACTOR))} sooner`,
  luckystrike: oneIn(LUCKY_STRIKE_CHANCE),
  fisher: `+${percent(P.FISHER_BONUS)}%`,
  trapper: `+${percent(P.TRAPPER_BONUS)}%`,
  angler: `+${percent(P.ANGLER_BONUS)}%`,
  pirate: oneIn(P.PIRATE_BARE_TREASURE),
  mariner: "no junk",
  luremaster: "no bait",
};

describe("profession cards", () => {
  it("shows the numbers the rules use, for every profession", () => {
    expect(Object.keys(NUMBERS).sort()).toEqual(
      P.PROFESSIONS.map((p) => p.id).sort(),
    );
    for (const p of P.PROFESSIONS)
      expect(CARDS[p.id]?.number, p.id).toBe(NUMBERS[p.id]);
    expect(incubateDays(game(true))).toBe(
      Math.ceil(incubateDays(game(false)) / 2),
    );
  });
});
