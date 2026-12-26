import { itemById } from "./items";
import { splitQuality } from "./quality";

/** Names that begin with a trade, not with a person: they go small in a sentence. */
const TRADES = new Set([
  "Carrier",
  "Delver",
  "Fisher",
  "Hermit",
  "Innkeeper",
  "Miner",
  "Runner",
  "Smelter",
]);

/** An item's name inside a sentence: small letters, but a person keeps their capital ("Oriel's trunk"). */
export function itemWords(id: string): string {
  const name = itemById(splitQuality(id).base)?.name ?? id;
  const who = /^([A-Z]\w*)'s /.exec(name);
  return who && !TRADES.has(who[1]!)
    ? who[0] + name.slice(who[0].length).toLowerCase()
    : name.toLowerCase();
}
