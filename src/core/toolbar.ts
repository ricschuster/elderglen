import { SLOT_COUNT, type Inventory } from "./inventory";
import type { WalletMode } from "./players";
import { seedId } from "./items";
import { farmTypeById } from "./farmtypes";
import type { PlayerLook } from "./look";
import { maps } from "../content/maps";
import { START_GRASS } from "./grass";
import { grassFree } from "./sleep";
import { newGame, type GameState } from "./save";
import { ensureTools, toolOfId, type Tool } from "./toolitems";

export { TOOLS, findTool, type Tool } from "./toolitems";

/** One row of the toolbar: twelve backpack slots, tools included (note 102). */
export const TOOLBAR_SIZE = SLOT_COUNT;

/** Everything that can be selected: every backpack slot. */
export function toolbarSize(g: GameState): number {
  return g.inventory.size;
}

/** Which row of backpack slots a selection is in. */
export function rowOf(index: number): number {
  return Math.floor(index / SLOT_COUNT);
}

/** The same column one backpack row on (Stardew's Tab) or back (Shift with Tab), wrapping. */
export function stepRow(g: GameState, index: number, step: 1 | -1): number {
  const rows = Math.ceil(g.inventory.size / SLOT_COUNT);
  const row = cycle(rowOf(index), step, rows);
  return Math.min(
    row * SLOT_COUNT + (index % SLOT_COUNT),
    g.inventory.size - 1,
  );
}

/** The slot a number key picks: in the row that is up. */
export function slotInRow(g: GameState, index: number, n: number): number {
  return Math.min(rowOf(index) * SLOT_COUNT + n, g.inventory.size - 1);
}

/** The wheel: one slot on or back, staying in the row that is up. */
export function wheelSlot(g: GameState, index: number, step: 1 | -1): number {
  const first = rowOf(index) * SLOT_COUNT;
  const length = Math.min(SLOT_COUNT, g.inventory.size - first);
  return first + cycle(index - first, step, length);
}

/** What the player is holding. An item is a backpack stack: seeds, produce or forage. */
export type Held =
  | { kind: "tool"; tool: Tool }
  | { kind: "item"; id: string; count: number }
  | { kind: "empty" };

/** True when the hand holds the axe or the pickaxe (they lift machines, casks and pots). */
export function isLiftTool(
  held: Held,
): held is { kind: "tool"; tool: "axe" | "pickaxe" } {
  return (
    held.kind === "tool" && (held.tool === "axe" || held.tool === "pickaxe")
  );
}

/** What sits at a toolbar index. Out of range reads as empty. */
export function heldAt(g: GameState, index: number): Held {
  const stack = g.inventory.slot(index);
  if (!stack) return { kind: "empty" };
  const tool = toolOfId(stack.id);
  return tool ? { kind: "tool", tool } : { kind: "item", ...stack };
}

/** Step the selection by one, wrapping at both ends. */
export function cycle(
  index: number,
  step: 1 | -1,
  size = TOOLBAR_SIZE,
): number {
  return (index + step + size) % size;
}

/** The tools and starting seeds every new player begins with (the host, and each guest on joining). */
export function giveStartKit(inv: Inventory, farmType: string): void {
  ensureTools(inv);
  const seeds = farmTypeById(farmType).startSeeds;
  inv.add(seedId(seeds.crop), seeds.count);
}

/** A new game on a farm type, with its starting seeds in the backpack. */
export function startGame(
  farmType?: string,
  random: () => number = Math.random,
  walletMode?: WalletMode,
  look?: PlayerLook,
): GameState {
  const g = newGame(farmType, walletMode, look);
  giveStartKit(g.inventory, g.farmType);
  const map = maps.get(farmTypeById(g.farmType).map);
  g.grass.scatter(
    START_GRASS,
    random,
    (x, y) => grassFree(g, map, x, y),
    () => map.tillableTiles(),
  );
  return g;
}
