import { describe, expect, it } from "vitest";
import { newsCard, reportLines } from "../src/core/report";
import { childDivorceLine, childReportLines } from "../src/core/children";
import { engagedReportLine } from "../src/core/courtship";
import { allItems } from "../src/core/items";
import { ORDERS } from "../src/core/orders";
import { marriageReportLines } from "../src/core/playermarriage";
import type { SleepReport } from "../src/core/sleep";
import { momentLine } from "../src/core/spousevoice";
import { VILLAGERS } from "../src/core/villagers";
import { ACHIEVEMENTS } from "../src/core/achievements";
import spouse from "../src/content/spouse.json";

const base: SleepReport = {
  passedOut: false,
  moneyLost: 0,
  weather: "sunny",
  withered: 0,
  houseFinished: false,
  coopFinished: false,
  barnFinished: false,
  stableFinished: false,
  horseWasOut: false,
  siloFinished: false,
  animals: {
    eggs: 0,
    barn: 0,
    unfed: 0,
    outside: 0,
    grown: [],
    hatched: [],
    hatchWaiting: false,
  },
  furnaceGifted: false,
  toolReady: undefined,
  achievements: [],
  summitCall: false,
  shrineCall: false,
  completion: 0,
  completionGain: 0,
  newMail: 0,
  caveOffer: false,
  shipped: { lines: [], total: 0, byPlayer: {} },
  orders: { done: [], lapsed: [] },
  requestsLapsed: [],
  stuckTrees: [],
  quarryBridge: false,
  ferryMended: false,
  cartsRunning: false,
  guestsBonus: [],
};

/** A night where everything happens at once, `many` of each thing that is counted. */
const busy = (many: number): SleepReport => ({
  ...base,
  withered: many,
  houseFinished: true,
  houseTier: 2,
  coopFinished: true,
  barnFinished: true,
  siloFinished: true,
  stableFinished: true,
  horseWasOut: true,
  animals: {
    eggs: many,
    barn: many,
    unfed: many,
    outside: many,
    grown: ["Clover"],
    hatched: ["Peep"],
    hatchWaiting: true,
  },
  pondsFinished: many,
  pondNews: { ready: many, quests: many },
  furnaceGifted: true,
  achievements: ACHIEVEMENTS.map((a) => a.name),
  summitCall: true,
  completion: 24,
  completionGain: 1,
  newMail: 1,
  orders: {
    done: ORDERS.map((o) => ({
      title: o.title,
      gold: 500,
      first: true,
      reward: "a thing",
    })),
    lapsed: ORDERS.map((o) => o.title),
  },
  requestsLapsed: allItems().flatMap((i) => [
    `The request "Hand in ${many} ${i.name}" ran out of time.`,
    `The request "Gather ${many} ${i.name}" ran out of time.`,
  ]),
  stuckTrees: ["Apple"],
  quarryBridge: true,
  ferryMended: true,
  cartsRunning: true,
  guestsBonus: ["alder"],
});

const spouses = Object.keys(spouse.spouses);

function everyLine(): string[] {
  const nights: SleepReport[] = [busy(1), busy(3), base];
  for (const weather of ["sunny", "rainy", "stormy", "snowy", "windy"] as const)
    for (const season of ["spring", "summer", "fall"] as const)
      nights.push({ ...base, weather, season });
  for (const toolReady of ["can", "hoe", "axe", "pickaxe", "rod"] as const)
    nights.push({ ...base, toolReady: toolReady as never });
  for (const reason of ["energy", "time"] as const)
    for (const moneyLost of [0, 40])
      nights.push({
        ...base,
        passedOut: true,
        reason: reason as never,
        moneyLost,
      });
  for (const moneyLost of [0, 40])
    nights.push({
      ...base,
      moneyLost,
      defeat: {
        lost: allItems().map((i) => ({ id: i.id, count: 2 })),
        posted: true,
      } as never,
    });
  for (const id of spouses) {
    const name = VILLAGERS.find((v) => v.id === id)!.name;
    nights.push({
      ...base,
      spouse: { id, name, watered: 3, fed: 1, short: 2, gift: true },
      childReply: `${name}: "${momentLine(id, "yes", name)}"`,
      divorce: { name, children: 2 } as never,
      child: { name: "Pip" },
    });
  }
  const lines = nights.flatMap(reportLines);
  lines.push(
    ...childReportLines({ name: "Teasel" }),
    childDivorceLine("Alder"),
  );
  for (const days of [1, 3])
    lines.push(
      engagedReportLine(
        { stage: "engaged", spouse: "alder", weddingDay: 10 + days },
        10,
      )!,
    );
  for (const why of ["festival", "rain", undefined] as const)
    lines.push(
      engagedReportLine(
        {
          stage: "engaged",
          spouse: "alder",
          weddingDay: 11,
          putOffDay: 10,
          putOffWhy: why,
        },
        10,
      )!,
    );
  for (const weddingDay of [11, 13])
    lines.push(
      ...marriageReportLines(
        {
          bonds: [{ proposer: "a", other: "b", stage: "engaged", weddingDay }],
        } as never,
        "a",
        10,
        () => "Robin",
        [
          { filer: "b", told: "a" },
          { filer: "a", told: "b" },
        ] as never,
        [{ proposer: "a", other: "b" }] as never,
      ),
    );
  return [...new Set(lines)];
}

describe("morning report cards", () => {
  it("has a picture and short words for every line core can write", () => {
    const lines = everyLine();
    const plain = lines.filter(
      (l) => newsCard(l).picture === "mark:letter-open",
    );
    expect(plain).toEqual([]);
    expect(lines.length).toBeGreaterThan(100);
  });
});
