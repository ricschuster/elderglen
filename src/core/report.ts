import { ACHIEVEMENTS } from "./achievements";
import { animalReportLines } from "./animals";
import { WAITING_ROOMS_LINE } from "./house";
import { ordersReportLines } from "./orders";
import type { SleepReport } from "./sleep";
import { allItems, itemLabel } from "./items";
import { VILLAGERS } from "./villagers";
import { divorceReportLines } from "./divorce";
import { childReportLines } from "./children";
import { spouseReportLines } from "./spouse";
import { SUMMIT_TEXT } from "./summit";
import { momentLine } from "./spousevoice";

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
    lines.push(
      ACHIEVEMENTS.some((a) => a.name === name && a.hat)
        ? `Achievement: ${name}. The hatter has a new hat on sale.`
        : `Achievement: ${name}.`,
    );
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

/**
 * A news line's picture: what kind and which. `farm` is one of the farm's buildings,
 * `animal` an animal by its name.
 */
export type NewsPicture =
  | `weather:${"sun" | "rain" | "storm" | "snow" | "wind"}`
  | `tab:${"animals" | "collections" | "special" | "map"}`
  | `farm:${"coop" | "barn" | "silo" | "stable" | "house"}`
  | `${"item" | "face" | "mark" | "animal"}:${string}`
  | "coin"
  | "heart";

/** A line of news as a picture and a few words. */
export interface NewsCard {
  picture: NewsPicture;
  /** The words beside the picture. The whole line shows on hover. */
  short: string;
  /** Cards of one group stand side by side. */
  group?: string;
}

type Read = (m: RegExpExecArray) => NewsCard;

const card = (
  picture: NewsPicture,
  short: string,
  group?: string,
): NewsCard => ({ picture, short, ...(group ? { group } : {}) });

const itemNamed = (label: string): string | undefined =>
  allItems().find((i) => i.name.toLowerCase() === label.toLowerCase())?.id;

const itemPicture = (label: string): NewsPicture => {
  const id = itemNamed(label);
  return id ? `item:${id}` : "tab:special";
};

const face = (name: string): NewsPicture => {
  const id = VILLAGERS.find((v) => v.name === name)?.id;
  return id ? `face:${id}` : "heart";
};

const plural = (n: string, one: string, many: string): string =>
  `${n} ${n === "1" ? one : many}`;

const NEWS: [RegExp, Read][] = [
  [/^A thunderstorm rolls/, () => card("weather:storm", "Storm")],
  [/^It is raining\./, () => card("weather:rain", "Rain")],
  [/^Snow is falling/, () => card("weather:snow", "Snow")],
  [/^The sun is out/, () => card("weather:sun", "Sunny")],
  [/^A windy day/, () => card("weather:wind", "Windy")],
  [/^You slept well/, () => card("mark:mood-good", "Slept well")],
  [
    /^You were knocked out/,
    () => card("mark:mood-low", "Knocked out", "night"),
  ],
  [
    /no energy left, and passed out/,
    () => card("mark:mood-low", "Passed out, no energy", "night"),
  ],
  [
    /stayed up too late/,
    () => card("mark:mood-low", "Passed out, too late", "night"),
  ],
  [
    /kept (\d+)g for their help/,
    (m) => card("coin", `Help cost ${m[1]}g`, "night"),
  ],
  [
    /cost you nothing|asked for nothing/,
    () => card("coin", "No charge", "night"),
  ],
  [
    /^Lost for good: (\d+) (.+)\.$/,
    (m) =>
      card(itemPicture(m[2]!), `${m[1]} ${m[2]!.toLowerCase()} lost`, "lost"),
  ],
  [
    /^The trainer keeps them/,
    () => card("face:maren", "Trainer has them", "lost"),
  ],
  [
    /^(\d+) crops? withered/,
    (m) => card("mark:withered", `${plural(m[1]!, "crop", "crops")} withered`),
  ],
  [
    /^Order filled: (.+?)\. (\d+)g paid\./,
    (m) => card("coin", `${m[1]} +${m[2]}g`, "order"),
  ],
  [
    /^The (.+) order ran out of time/,
    (m) => card("mark:clock", `${m[1]} ran out`, "late"),
  ],
  [
    /^The request "(?:Hand in|Gather) (\d+) (.+)" ran out of time/,
    (m) => card(itemPicture(m[2]!), `${m[2]} request over`, "late"),
  ],
  [
    /^Your (.+) tree cannot grow/,
    (m) =>
      card(
        itemPicture(m[1]!),
        `${m[1]![0]!.toUpperCase()}${m[1]!.slice(1)} tree: no room`,
        "trees",
      ),
  ],
  [/Quarry is open/, () => card("tab:map", "Quarry open", "open")],
  [/Lake cove is open/, () => card("tab:map", "Lake cove open", "open")],
  [/^The carts are running/, () => card("tab:map", "Carts running", "open")],
  [/^The Guests' Board is done/, () => card("heart", "Guests' Board done")],
  [
    /^The two ledgers are two again\. (.+?) has gone/,
    (m) => card(face(m[1]!), `${m[1]} moved home`),
  ],
  [/new rooms are ready/, () => card("farm:house", "Rooms ready", "built")],
  [/spare room will be bare/, () => card("farm:house", "Spare room", "built")],
  [
    /finished your (coop|barn|silo|stable)\./,
    (m) =>
      card(
        `farm:${m[1] as "coop" | "barn" | "silo" | "stable"}`,
        `${m[1]![0]!.toUpperCase()}${m[1]!.slice(1)} ready`,
        "built",
      ),
  ],
  [
    /^(.+) has grown up/,
    (m) => card(`animal:${m[1]}`, `${m[1]} grew up`, "young"),
  ],
  [
    /^(.+) hatched in the coop/,
    (m) => card(`animal:${m[1]}`, `${m[1]} hatched`, "young"),
  ],
  [
    /incubator is ready/,
    () => card("item:egg", "Egg waits, coop full", "young"),
  ],
  [
    /^There is something waiting in the (barn|coop)/,
    (m) =>
      card(
        `farm:${m[1] as "barn" | "coop"}`,
        `${m[1] === "barn" ? "Barn" : "Coop"}: 1 to collect`,
        "waiting",
      ),
  ],
  [
    /^There are (\d+) things waiting in the (barn|coop)/,
    (m) =>
      card(
        `farm:${m[2] as "barn" | "coop"}`,
        `${m[2] === "barn" ? "Barn" : "Coop"}: ${m[1]} to collect`,
        "waiting",
      ),
  ],
  [
    /went without hay/,
    (m) => {
      const n = /^\d+/.exec(m.input)?.[0] ?? "1";
      return card(
        "mark:hungry",
        `${plural(n, "animal", "animals")} unfed`,
        "animals",
      );
    },
  ],
  [
    /slept outside\. They/,
    () => card("tab:animals", "Animals slept out", "animals"),
  ],
  [
    /^(.+) found no hay for (\d+|one)/,
    (m) =>
      card("mark:hungry", `No hay for ${m[2] === "one" ? 1 : m[2]}`, "animals"),
  ],
  [
    /^(.+?) (watered|fed) .*this morning\.$/,
    (m) => {
      const w = /watered (\d+)/.exec(m.input)?.[1];
      const f = /fed (an|\d+)/.exec(m.input)?.[1];
      const bits = [
        w ? `${w} watered` : "",
        f ? `${f === "an" ? 1 : f} fed` : "",
      ];
      return card(face(m[1]!), bits.filter(Boolean).join(", "), "spouse");
    },
  ],
  [/finished your fish pond/, () => card("mark:fish", "Pond ready", "pond")],
  [
    /fish ponds? ha(?:s|ve) something/,
    () => card("mark:fish", "Collect from pond", "pond"),
  ],
  [/asking for something/, () => card("mark:fish", "Pond fish asking", "pond")],
  [/^Your horse spent the night/, () => card("farm:stable", "Horse is back")],
  [/left a furnace/, () => card("item:furnace", "Furnace by house")],
  [
    /^Achievement: (.+?)\.(?: The hatter|$)/,
    (m) => card("tab:collections", `Earned: ${m[1]}`, "achievements"),
  ],
  [
    /^Collections: (\d+) percent/,
    (m) => card("tab:collections", `Collections ${m[1]}% done`, "achievements"),
  ],
  [/^There is mail/, () => card("mark:letter", "New mail")],
  [
    /^Your (.+) is ready at the smithy/,
    (m) =>
      card(
        `item:tool:${m[1] === "watering can" ? "can" : m[1]}`,
        `${m[1]![0]!.toUpperCase()}${m[1]!.slice(1)} ready`,
      ),
  ],
  [
    /^You married (.+) this morning/,
    (m) => card("heart", `Married ${m[1]}`, "wed"),
  ],
  [
    /^Wedding tomorrow with (.+)\./,
    (m) => card(face(m[1]!), "Wedding tomorrow", "wed"),
  ],
  [
    /^(?:You are engaged|Engaged) to (.+?)\. The wedding is (?:tomorrow|in (\d+) days)/,
    (m) =>
      card(
        face(m[1]!),
        m[2] ? `Wedding in ${m[2]} days` : "Wedding tomorrow",
        "wed",
      ),
  ],
  [
    /^The wedding with (.+) is put off/,
    (m) => card(face(m[1]!), "Put off a day", "wed"),
  ],
  [
    /filed for divorce|divorce from/,
    () => card("mark:letter", "Divorce", "wed"),
  ],
  [
    /nursery! (.+?) has come to stay/,
    (m) => card("heart", `${m[1]} arrived`, "young"),
  ],
  [
    /^Your children stay with you/,
    () => card("heart", "Children stay here", "wed"),
  ],
  [/^The steward walked over/, () => card("tab:map", "Steward at gate")],
  // What the spouse answered at night, quoted: `Name: "..."`.
  [/^([^:."]+): "/, (m) => card(face(m[1]!), `${m[1]} replied`)],
];

/** The spouse's gift is told in their own voice, so it is matched whole, not by its words. */
function spouseGift(line: string): NewsCard | undefined {
  const giver = VILLAGERS.find(
    (v) => line === momentLine(v.id, "perk", v.name),
  );
  return giver && card("item:elderfruit", `Gift from ${giver.name}`);
}

/**
 * The picture and short words for a line of the morning report. It reads the words, as a guest's
 * report arrives as words only. A line it does not know keeps its words.
 */
export function newsCard(line: string): NewsCard {
  for (const [re, read] of NEWS) {
    const m = re.exec(line);
    if (m) return read(m);
  }
  return spouseGift(line) ?? card("mark:letter-open", line);
}

/** The cards in rows: those of one group together, where the first of them stood. */
export function newsRows(
  lines: readonly string[],
): (NewsCard & { words: string })[][] {
  const rows: (NewsCard & { words: string })[][] = [];
  const groups = new Map<string, (NewsCard & { words: string })[]>();
  for (const words of lines) {
    const c = { ...newsCard(words), words };
    let row = c.group ? groups.get(c.group) : undefined;
    if (!row) {
      rows.push((row = []));
      if (c.group) groups.set(c.group, row);
    }
    row.push(c);
  }
  return rows;
}

/** A heading for the season notice, shown on a new season's first day. */
export function seasonNotice(r: SleepReport): string | undefined {
  return r.newSeason ? `A new season begins: ${r.newSeason}` : undefined;
}
