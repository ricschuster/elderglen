import { animalReportLines } from "./animals";
import { WAITING_ROOMS_LINE } from "./house";
import { ordersReportLines } from "./orders";
import type { SleepReport } from "./sleep";
import { itemLabel } from "./items";
import { divorceReportLines } from "./divorce";
import { childReportLines } from "./children";
import { spouseReportLines } from "./spouse";
import { SUMMIT_TEXT } from "./summit";

const windyLine = (r: SleepReport): string =>
  r.season === "spring"
    ? "A windy day. Petals are in the air."
    : r.season === "fall"
      ? "A windy day. Leaves are blowing about."
      : "A windy day.";

/** The words for the morning after: what happened overnight, one per line. */
export function reportLines(r: SleepReport): string[] {
  const lines: string[] = [];
  if (r.defeat) {
    lines.push("You were knocked out and carried out of the mine.");
    lines.push(
      r.moneyLost > 0
        ? `The people who carried you kept ${r.moneyLost}g for their help.`
        : "The people who carried you asked for nothing.",
    );
    for (const l of r.defeat.lost)
      lines.push(`Lost for good: ${l.count} ${itemLabel(l.id)}.`);
    if (r.defeat.posted)
      lines.push(
        "The trainer keeps them at her counter. You can buy one back.",
      );
  } else if (r.passedOut) {
    const why =
      r.reason === "energy"
        ? "You kept working with no energy left, and passed out. When the energy bar is empty, eat something or go to bed."
        : "You stayed up too late and passed out.";
    lines.push(why);
    lines.push(
      r.moneyLost > 0
        ? `Someone helped you home and kept ${r.moneyLost}g for their help.`
        : "Someone helped you home. It cost you nothing.",
    );
  } else {
    lines.push("You slept well.");
  }
  if (r.withered > 0) {
    lines.push(
      r.withered === 1
        ? "1 crop withered when the season ended."
        : `${r.withered} crops withered when the season ended.`,
    );
  }
  lines.push(...ordersReportLines(r.orders));
  lines.push(...r.requestsLapsed);
  for (const name of r.stuckTrees)
    lines.push(
      `Your ${name.toLowerCase()} tree cannot grow. Clear the ground around it.`,
    );
  if (r.quarryBridge)
    lines.push(
      "The bridge east of the stonekeeper's yard is mended. The Quarry is open.",
    );
  if (r.ferryMended)
    lines.push("The ferry on the delta is repaired. The Lake cove is open.");
  if (r.cartsRunning)
    lines.push(
      "The carts are running. Find one at the town square, the hall, your farm or the mine mouth.",
    );
  if (r.guestsBonus.length > 0)
    lines.push(
      "The Guests' Board is done. The people you have met think the better of you.",
    );
  lines.push(...spouseReportLines(r.spouse));
  lines.push(...divorceReportLines(r.divorce));
  if (r.childReply) lines.push(r.childReply);
  lines.push(...childReportLines(r.child));
  if (r.houseFinished) {
    lines.push("The carpenter has finished. Your new rooms are ready.");
    if (r.houseTier === 2) lines.push(WAITING_ROOMS_LINE);
  }
  lines.push(
    ...animalReportLines(
      r.animals,
      r.coopFinished,
      r.barnFinished,
      r.siloFinished,
      r.stableFinished,
    ),
  );
  if (r.pondsFinished)
    lines.push(
      r.pondsFinished === 1
        ? "The carpenter has finished your fish pond. It is ready for fish."
        : "The carpenter has finished your fish ponds. They are ready for fish.",
    );
  if (r.pondNews?.ready)
    lines.push(
      r.pondNews.ready === 1
        ? "Your fish pond has something to take."
        : "Your fish ponds have something to take.",
    );
  if (r.pondNews?.quests)
    lines.push(
      r.pondNews.quests === 1
        ? "A fish in your pond is asking for something."
        : "Fish in your ponds are asking for something.",
    );
  if (r.horseWasOut)
    lines.push("Your horse spent the night outside and is back in the stable.");
  if (r.furnaceGifted) lines.push("The smith left a furnace by your house.");
  for (const name of r.achievements)
    lines.push(`Achievement: ${name}. The hatter has a new hat on sale.`);
  if (r.completionGain > 0)
    lines.push(`Collections: ${r.completion} percent complete.`);
  if (r.summitCall) lines.push(SUMMIT_TEXT.callLine);
  if (r.newMail > 0) lines.push("There is mail.");
  if (r.toolReady)
    lines.push(
      `Your ${r.toolReady === "can" ? "watering can" : r.toolReady} is ready at the smithy in Hearthwell.`,
    );
  lines.push(
    r.weather === "stormy"
      ? "A thunderstorm rolls over the valley. The rain watered your crops."
      : r.weather === "rainy"
        ? "It is raining. The rain watered your crops."
        : r.weather === "snowy"
          ? "Snow is falling."
          : r.weather === "windy"
            ? windyLine(r)
            : "The sun is out.",
  );
  return lines;
}

/** What a news line can be marked with: a picture the game already has. */
export type NewsIcon =
  | { weather: "sun" | "rain" | "storm" | "snow" | "wind" }
  | { tab: "animals" | "collections" | "special" | "map" }
  | { item: string }
  | "coin"
  | "heart";

const NEWS_ICONS: [RegExp, NewsIcon][] = [
  [/^A thunderstorm rolls/, { weather: "storm" }],
  [/^It is raining/, { weather: "rain" }],
  [/^Snow is falling/, { weather: "snow" }],
  [/^The sun is out/, { weather: "sun" }],
  [/^A windy day/, { weather: "wind" }],
  [/^Achievement:|^Collections:/, { tab: "collections" }],
  [/^Order filled|\border\b|\brequest\b/i, { tab: "special" }],
  [/furnace/, { item: "furnace" }],
  [/kept \d+g|cost you nothing|asked for nothing/, "coin"],
  [
    /\b(coop|barn|silo|stable|horse|hay|animals?|hatched|grown up)\b/,
    { tab: "animals" },
  ],
  [/bridge|ferry|carts are running/i, { tab: "map" }],
  [/this morning\.$|two ledgers|\b(wed|wedding|married|engaged)\b/i, "heart"],
];

/**
 * The picture for a line of the morning report, or none. It reads the words, as
 * a guest's report arrives as words only.
 */
export function newsIcon(line: string): NewsIcon | undefined {
  const tool = /^Your (.+) is ready at the smithy/.exec(line)?.[1];
  if (tool) return { item: `tool:${tool === "watering can" ? "can" : tool}` };
  return NEWS_ICONS.find(([re]) => re.test(line))?.[1];
}

/** A heading for the season notice, shown on a new season's first day. */
export function seasonNotice(r: SleepReport): string | undefined {
  return r.newSeason ? `A new season begins: ${r.newSeason}` : undefined;
}
