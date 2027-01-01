import lamplighter from "../content/lamplighter.json";
import { newRun } from "./lamplighter";
import { newCartSave } from "./cartgame";
import { PANTS, SHIRTS, type TailorKind } from "./clothes";
import { homeDresser } from "./dresser";
import { HATS, isWearItem, wearId, wearParts } from "./hats";
import { buyWear, takeOffItem } from "./wear";
import { fillCan } from "./canwater";
import { cropById } from "./crops";
import { BACKPACK_SIZES } from "./inventory";
import { heartCap, HEART, isCandidate } from "./friendship";
import { LEVEL_XP, MAX_LEVEL, type Skill } from "./skills";
import type { GameState } from "./save";
import { applyStatePatch } from "./statepatch";
import { cancelOrder, MAX_TIER, type Upgradable } from "./upgrades";

/**
 * More edits for the dev-only debug menu (`42_debug_menu.md`, note 146 G30):
 * tools, pack, farm chores, friendship and bundles. Only states a player could
 * reach. Nothing here is a game feature.
 */

/** Items whose name or id holds every word typed. A search looks in all groups; with no words the group filters. */
export function debugSearch<
  T extends { id: string; name: string; group?: string },
>(items: readonly T[], query: string, group?: string): T[] {
  const words = query.toLowerCase().split(/\s+/).filter(Boolean);
  if (words.length)
    return items.filter((i) => {
      const text = `${i.name} ${i.id}`.toLowerCase();
      return words.every((w) => text.includes(w));
    });
  return group === undefined
    ? [...items]
    : items.filter((i) => (i.group ?? "Other") === group);
}

/** Set a tool's grade. A tool at the smith comes back; a new can comes full, as from her. */
export function setToolTier(
  g: GameState,
  tool: Upgradable,
  tier: number,
): void {
  cancelOrder(g, tool);
  g.toolTiers[tool] = Math.min(Math.max(tier, 0), MAX_TIER);
  if (tool === "can") fillCan(g);
}

/** The next backpack size, free. False at the biggest. A pack never shrinks. */
export function growPack(g: GameState): boolean {
  const next = BACKPACK_SIZES.find((n) => n > g.inventory.size);
  return next !== undefined && g.inventory.grow(next);
}

/** Make every crop on the farm ripe. Returns how many grew. */
export function ripenCrops(g: GameState): number {
  let n = 0;
  for (const { plot } of g.farm.each()) {
    const def = plot.crop && cropById(plot.crop.id);
    if (!plot.crop || !def || plot.crop.daysGrown >= def.growDays) continue;
    plot.crop.daysGrown = def.growDays;
    n += 1;
  }
  return n;
}

/** Take away the farm's weeds, twigs and rocks. Returns how many. */
export function clearFarmLitter(g: GameState): number {
  let n = 0;
  for (const store of [g.weeds, g.twigs, g.rocks])
    for (const at of store.save()) if (store.remove(at.x, at.y)) n += 1;
  return n;
}

/** Set a villager's friendship to whole hearts, up or down. Above 8 a candidate also gets the bouquet. */
export function setHearts(g: GameState, id: string, hearts: number): void {
  const f = g.friendship;
  f.meet(id);
  if (isCandidate(id) && hearts > heartCap(id, false)) {
    f.award(id, heartCap(id, false) * HEART - f.points(id));
    f.giveBouquet(id);
  }
  f.award(id, Math.max(0, hearts) * HEART - f.points(id));
}

/** Give the XP to the next level, so level-ups and professions come as in play. */
export function raiseSkill(g: GameState, skill: Skill): void {
  const level = g.skills.level(skill);
  if (level >= MAX_LEVEL) return;
  g.skills.gain(skill, LEVEL_XP[level]! - g.skills.xpOf(skill));
}

/** Fill a hall bundle through the hand-in, with no reward. Returns why not, or undefined. */
export function finishBundle(g: GameState, id: string): string | undefined {
  return applyStatePatch(g, { hallBundles: [id] }).problems[0];
}

/** The lantern box (note 157): the standard run set to start at a stretch (from 0). */
export function setLanternStretch(g: GameState, stretch: number): void {
  g.lanternBox.easy = false;
  g.lanternBox.standard = {
    ...newRun(lamplighter.rules, false),
    lamps: stretch,
  };
}

/** The twelve lamps count as lit: Korvi's letter comes the next morning (not a clean run). */
export function grantLanternWin(g: GameState): void {
  g.lanternBox.won = true;
}

/** The Runaway Cart (note 171): the standard run set to start at a ride (from 0). */
export function setCartRide(g: GameState, ride: number): void {
  g.cartBox.easy = false;
  g.cartBox.standard = { ...newCartSave(false), ride };
}

/** The goat counts as arrived: Korvi's letter comes the next morning (not the pie one). */
export function grantCartWin(g: GameState): void {
  g.cartBox.won = true;
}

/** Every hat, shirt and pair of trousers, as the debug menu lists them. */
export const DEBUG_WEAR = (
  [
    ["hat", "Hats", HATS],
    ["shirt", "Shirts", SHIRTS],
    ["pants", "Trousers and skirts", PANTS],
  ] as const
).flatMap(([kind, group, list]) =>
  list.map(({ id, name, color }) => ({ id, name, color, kind, group })),
);

/** Put a hat or piece of clothing in the pack. False for an unknown one or a full pack. */
export function giveWearNow(
  g: GameState,
  kind: TailorKind,
  id: string,
): boolean {
  const item = wearId(kind, id);
  return isWearItem(item) && buyWear(g, item);
}

/** Put a hat or piece of clothing on. What was worn goes to the pack: false when that is full, or for an unknown one. */
export function wearNow(g: GameState, kind: TailorKind, id: string): boolean {
  const item = wearId(kind, id);
  if (!isWearItem(item)) return false;
  const was = g.wardrobe.wornItem(kind);
  if (was === item) return true;
  if (was && !g.inventory.add(was, 1)) return false;
  g.wardrobe.setWorn(kind, item);
  return true;
}

/** Give all of one kind: into the dresser at home, else as many as the pack takes. Returns how many. */
export function giveAllWear(g: GameState, kind: TailorKind): number {
  const dresser = homeDresser(g, g.players.localId);
  let n = 0;
  for (const e of DEBUG_WEAR) {
    if (e.kind !== kind) continue;
    const item = wearId(kind, e.id);
    if (dresser) {
      (dresser.holds ??= []).push(item);
      g.wardrobe.note(item);
    } else if (!buyWear(g, item)) break;
    n += 1;
  }
  return n;
}

/** Take a piece off into the pack. False when nothing is on or the pack is full. */
export function takeOffWear(g: GameState, kind: TailorKind): boolean {
  return takeOffItem(g, kind) === undefined;
}

/** Forget a kind altogether: worn, in the pack, in the dressers, and the record of having had it. */
export function clearWear(g: GameState, kind: TailorKind): void {
  g.wardrobe.clear(kind);
  const gone = (id: string | undefined) =>
    id !== undefined && wearParts(id)?.kind === kind;
  for (let i = 0; i < g.inventory.size; i++)
    if (gone(g.inventory.slot(i)?.id)) g.inventory.swapOne(i, undefined);
  for (const p of g.furniture.holders()) {
    const left = p.holds!.filter((id) => !gone(id));
    if (left.length > 0) p.holds = left;
    else delete p.holds;
  }
}
