import {
  baseKind,
  creatureById,
  creatureTile,
  creatureXp,
  rollDrops,
  type Creature,
  type CreatureDef,
} from "./creatures";
import { DIAMOND, monsterDiamond } from "./gems";
import { itemLabel } from "./items";
import { dropGoods } from "./ground";
import { mapDrops } from "./mapcreatures";
import type { GameState } from "./save";

/** What came of beating a creature (note 106, step 4). */
export interface Defeat {
  name: string;
  /** The new combat level, or undefined when none was gained. */
  levelUp: number | undefined;
  /** Goods that went into the pack, as "2 slime". */
  got: string[];
  /** True when some of the goods stay on the ground for want of a slot. */
  noRoom?: boolean;
  /** True when the kill revealed a mine ladder. */
  ladder: boolean;
}

/**
 * A creature is beaten: its goods, the kill tally, combat XP and a ladder
 * roll. `floor` is the mine floor it fell on, if any. Returns undefined for a
 * kind with no definition (nothing is paid out).
 */
export function defeatCreature(
  state: GameState,
  c: Creature,
  mapId: string,
  floor: number | undefined,
  tileSize: number,
  rng: () => number,
): Defeat | undefined {
  const def = creatureById(c.kind);
  if (!def) return undefined;
  // A rare creature counts toward its base creature's slayer goal (note 22).
  state.combat.noteKill(baseKind(c.kind));
  if (def.rare && !state.combat.rareFound.includes(c.kind))
    state.combat.rareFound.push(c.kind);
  const dangerous =
    floor !== undefined &&
    state.mines.today(floor, state.day.clock.day)?.dangerous === true;
  const levelUp = state.skills.gain("combat", creatureXp(c));
  const got: string[] = [];
  const bonus =
    floor !== undefined
      ? state.mines.killBonus(floor, state.day.clock.day)
      : { extraKill: false, extraDrop: false };
  if (bonus.extraKill) state.combat.noteKill(baseKind(c.kind));
  // Rings that answer a kill (note 37): vampire heals, savage and warrior start a buff.
  const eq = state.equipment;
  const heal = eq.healOnKill();
  if (heal > 0) state.combat.health.heal(heal);
  state.combat.startKillBuffs(eq.killSpeed(), eq.killDamage());
  // A map's spawn table adds drops to every creature beaten there (note 73: Mahogany Seed).
  const extra: CreatureDef = { ...def, drops: mapDrops(mapId) };
  const day = state.day.clock.day;
  const rolls = [
    ...rollDrops(def, rng, dangerous, day),
    ...rollDrops(extra, rng, dangerous, day),
    ...(bonus.extraDrop ? rollDrops(def, rng, dangerous, day) : []),
    // The burglar ring rolls the creature's own drops a second time (note 37).
    ...(eq.dropsTwice() ? rollDrops(def, rng, dangerous, day) : []),
    // A rare Diamond from any monster, once the bottom of the mines is reached (note 83).
    ...(monsterDiamond(state.mines.deepest, rng)
      ? [{ id: DIAMOND.id, count: 1 }]
      : []),
  ];
  const tile = creatureTile(c, tileSize);
  const noRoom = rolls.some((d) => state.inventory.room(d.id) < d.count);
  // Drops lie on the ground where the creature fell.
  for (const d of rolls) {
    dropGoods(state, floor, tile.x, tile.y, d.id, d.count);
    got.push(`${d.count} ${itemLabel(d.id)}`);
  }
  const ladder =
    floor !== undefined
      ? state.mines.creatureBeaten(
          floor,
          state.day.clock.day,
          tile.x,
          tile.y,
          rng,
        )
      : false;
  return {
    name: def.name,
    levelUp,
    got,
    ladder,
    ...(noRoom ? { noRoom } : {}),
  };
}

/** What to do about a full backpack, said wherever goods stay on the ground (note 148, player m22). */
export const MAKE_ROOM = "Send a stack home from the Pack in the Menu.";

/**
 * The line shown after a creature is beaten. With a full backpack the goods stay where they fell, and a player took
 * them for lost (note 148, player m17).
 */
export function defeatMessage(r: Defeat): string {
  const lies = r.noRoom
    ? ` Your backpack is full: it lies on the ground. ${MAKE_ROOM}`
    : "";
  return `${r.name} beaten.${r.levelUp ? ` Combat is now level ${r.levelUp}.` : ""}${r.got.length ? ` Dropped ${r.got.join(", ")}.${lies}` : ""}${r.ladder ? " A ladder is revealed!" : ""}`;
}

/** Take a beaten creature off its floor. A missing floor (a stale or corrupt save) is a no-op. */
export function removeCreature(
  floor: { creatures: Creature[] } | undefined,
  uid: number,
): void {
  if (floor) floor.creatures = floor.creatures.filter((o) => o.uid !== uid);
}
