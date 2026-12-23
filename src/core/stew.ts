// The Remembrance stew and the beach ring (notes 113 and 144): Rosmarin half remembers a dish, four holders
// give a part each, the player cooks it and brings it to her, and she then sells the fairy ring that goes
// from the farm to the beach. Progress is world flags, so one farm has one quest and one ring. Free of
// Phaser and the DOM.
import { farmTypeById } from "./farmtypes";
import type { GameState } from "./save";
import { hasFlag, setFlag } from "./worldflags";

export const STEW_ITEM = "remembrance-stew";
export const HERMIT = "rosmarin";
export const STEW_ASKED = "stew-asked";
/** The flag the dish's recipe is known by (`dishes.json`). */
export const STEW_RECIPE = "stew-recipe";
export const STEW_DONE = "stew-done";
export const BEACH_RING = "beach-ring";

/** What each holder remembers. Hester and Walter hold one share between them. */
const SHARES: Record<string, { share: string; line: string }> = {
  hattie: {
    share: "base",
    line: "A dish from the old days? Cheese and potato at the bottom. That's what we put in. I don't know who I mean by 'we'. It's how my mother said it.",
  },
  odette: {
    share: "honey",
    line: "Honey. From bees that lived in somebody's pear trees. It's in the oldest ledger, only they never paid us and we never paid them. Shocking books.",
  },
  hester: {
    share: "spice",
    line: "Spice berry, dried, a pinch. Walter will tell you a handful. It came by road in somebody's pocket. A pinch.",
  },
  walter: {
    share: "spice",
    line: "Spice berry, dried. A handful. Hester will tell you a pinch, and it came by road in somebody's pocket, so who is counting.",
  },
  cordelia: {
    share: "flower",
    line: "A flower laid on top, pressed flat. Not to eat. It goes on the bowl nobody has claimed, so they'll know it was meant for them.",
  },
};
const SHARE_NAMES = ["base", "honey", "spice", "flower"];
const shareFlag = (share: string) => `stew-share-${share}`;

export const ASK_LINE =
  "There was a dish. Four people brought it, or four kinds of people. I had it written on a leaf, and the goat ate it. The cat. One of them was sorry afterwards. The inn might know, and the store, and the old couple, and whoever makes the hats.";
export const ALL_HEARD_LINE =
  "(You have all four parts: cheese, potato, honey, dried spice berry and a pressed flower. You can cook the Remembrance stew.)";
export const THANKS_LINE =
  "Oh. Valley, wood and road, all in the one pot. And the pot was dwarf work, so that's the four. It was how they said yes to each other. There. Now, where was I? You wanted to learn about toadstools. Come to my counter.";

export const sharesHeard = (g: GameState): number =>
  SHARE_NAMES.filter((s) => hasFlag(g, shareFlag(s))).length;

/**
 * What talking to a villager adds to the quest, or undefined when it adds nothing. `held` is the item in
 * the player's hand: Rosmarin takes the stew from it. The caller says the line in place of the usual one.
 */
export function stewTalk(
  g: GameState,
  id: string,
  held?: string,
): string | undefined {
  if (hasFlag(g, STEW_DONE)) return undefined;
  if (id === HERMIT) {
    if (!hasFlag(g, STEW_ASKED)) {
      setFlag(g, STEW_ASKED);
      return ASK_LINE;
    }
    if (held !== STEW_ITEM || !g.inventory.remove(STEW_ITEM, 1))
      return undefined;
    setFlag(g, STEW_DONE);
    return THANKS_LINE;
  }
  const s = SHARES[id];
  if (!s || !hasFlag(g, STEW_ASKED) || hasFlag(g, shareFlag(s.share)))
    return undefined;
  setFlag(g, shareFlag(s.share));
  if (sharesHeard(g) < SHARE_NAMES.length) return s.line;
  setFlag(g, STEW_RECIPE);
  return `${s.line} ${ALL_HEARD_LINE}`;
}

/** The beach ring's price (note 113, placeholders). */
export const RING_GOLD = 400_000;
export const RING_GOODS: readonly { item: string; count: number }[] = [
  { item: "hearthsilver-bar", count: 5 },
  { item: "cockleshell", count: 10 },
  { item: "spiral-shell", count: 10 },
];

/** True while Rosmarin's counter has the ring to sell: the dish brought and the ring not yet sown. */
export const ringOffered = (g: GameState): boolean =>
  hasFlag(g, STEW_DONE) && !hasFlag(g, BEACH_RING);

/** Why the ring cannot be bought, or undefined. */
export function ringProblem(g: GameState): string | undefined {
  if (!ringOffered(g)) return "She has no ring to sell you.";
  if (g.money < RING_GOLD) return `You need ${RING_GOLD - g.money}g more.`;
  if (RING_GOODS.some((r) => g.inventory.count(r.item) < r.count))
    return "You do not have all the goods.";
  return undefined;
}

/** Pay for the ring; it grows on the farm at once. */
export function buyRing(g: GameState): boolean {
  if (ringProblem(g) !== undefined) return false;
  g.money -= RING_GOLD;
  for (const r of RING_GOODS) g.inventory.remove(r.item, r.count);
  setFlag(g, BEACH_RING);
  return true;
}

/** The middle of the ring on each farm map (3 by 3 open ground). */
const RING_TILES: Record<string, { x: number; y: number }> = {
  farm: { x: 69, y: 14 },
  "farm-woodland": { x: 8, y: 11 },
};
/** Where the ring goes: the entry on the delta, by the beach elf's house. */
export const RING_TARGET = { map: "delta", entry: "from_elf" } as const;

/** The ring's middle tile on this farm, or undefined when the map is not the farm or no ring grows. */
export function ringTile(
  g: GameState,
  mapId: string,
): { x: number; y: number } | undefined {
  const farm = farmTypeById(g.farmType).map;
  if (!hasFlag(g, BEACH_RING) || (mapId !== "farm" && mapId !== farm))
    return undefined;
  return RING_TILES[farm];
}

/** True when Action on this tile steps into the ring. */
export const ringAt = (
  g: GameState,
  mapId: string,
  x: number,
  y: number,
): boolean => {
  const t = ringTile(g, mapId);
  return !!t && t.x === x && t.y === y;
};
