import type { Inventory } from "./inventory";
import type { GameState } from "./save";

/** One stack of goods lying on a tile. */
export interface Pile {
  x: number;
  y: number;
  id: string;
  count: number;
}

/**
 * How near the player must be to pull goods in, in tiles (Chebyshev). The base
 * is ours, a placeholder: the saved Stardew pages give only that rings add 1 or
 * 2 tiles of magnetism. Magnet rings add to it through `bonus` (`equipment.ts`).
 */
export const BASE_PICKUP_RADIUS = 1;

export function pickupRadius(bonus = 0): number {
  return BASE_PICKUP_RADIUS + bonus;
}

/** True when a pile is near enough to the player's tile to be pulled in. */
export function inReach(
  pile: { x: number; y: number },
  at: { x: number; y: number },
  radius: number,
): boolean {
  return Math.max(Math.abs(pile.x - at.x), Math.abs(pile.y - at.y)) <= radius;
}

/**
 * Goods that have just burst out of something, for the picture of them flying
 * (note 146, G19). The goods already lie in their pile: this is never saved and
 * losing it loses nothing.
 */
export interface Burst extends Pile {
  from: { x: number; y: number };
}

const BURSTS_KEPT = 40;

/**
 * Goods on the ground that did not fit the backpack. They stay until picked up
 * and are saved with the game, so nothing a tree drops is ever lost
 * (`docs/design/43_wood_source.md`).
 */
export class GroundItems {
  private piles: Pile[] = [];
  private bursts: Burst[] = [];

  save(): Pile[] {
    return this.piles.map((p) => ({ ...p }));
  }

  load(saved: Pile[]): void {
    this.piles = saved.map((p) => ({ ...p }));
    this.bursts = [];
  }

  /** The bursts not yet drawn; asking empties the list. */
  takeBursts(): Burst[] {
    return this.bursts.splice(0);
  }

  get bursting(): boolean {
    return this.bursts.length > 0;
  }

  each(): readonly Pile[] {
    return this.piles;
  }

  at(x: number, y: number): Pile[] {
    return this.piles.filter((p) => p.x === x && p.y === y);
  }

  get count(): number {
    return this.piles.length;
  }

  /**
   * Leave goods on a tile, joining a pile of the same item there. With `from`,
   * the goods are seen to burst out of that tile.
   */
  drop(
    x: number,
    y: number,
    id: string,
    count: number,
    from?: { x: number; y: number },
  ): void {
    if (count <= 0) return;
    if (from) {
      this.bursts.push({ x, y, id, count, from: { x: from.x, y: from.y } });
      if (this.bursts.length > BURSTS_KEPT) this.bursts.shift();
    }
    const pile = this.piles.find((p) => p.x === x && p.y === y && p.id === id);
    if (pile) pile.count += count;
    else this.piles.push({ x, y, id, count });
  }

  /**
   * Put one pile into the backpack, as far as it has room; what does not fit
   * stays. Returns how many moved.
   */
  take(inv: Inventory, x: number, y: number, id: string): number {
    const i = this.piles.findIndex(
      (p) => p.x === x && p.y === y && p.id === id,
    );
    const pile = this.piles[i];
    if (!pile) return 0;
    const n = Math.min(pile.count, inv.room(pile.id));
    if (n <= 0 || !inv.add(pile.id, n)) return 0;
    pile.count -= n;
    if (pile.count <= 0) this.piles.splice(i, 1);
    return n;
  }

  /**
   * Pull in every pile within `radius` tiles of the player's tile, as far as
   * the backpack has room. Returns true if anything moved.
   */
  collect(
    inv: Inventory,
    at: { x: number; y: number },
    radius: number,
  ): boolean {
    let moved = false;
    for (const pile of [...this.piles]) {
      if (!inReach(pile, at, radius)) continue;
      if (this.take(inv, pile.x, pile.y, pile.id) > 0) moved = true;
    }
    return moved;
  }
}

/**
 * The ground goods lie on where the player is: the state's (the farm's, or the
 * area's while in one), or the mine floor's own, so a pile left in the mines
 * never turns up on the farm at the same coordinates.
 */
export function groundOf(g: GameState, floor: number | undefined): GroundItems {
  return floor === undefined
    ? g.ground
    : g.mines.visit(floor, g.day.clock.day).ground;
}

/**
 * Leave goods lying on the ground at a tile, for the player to walk over and
 * pull in (`docs/design/43_wood_source.md`, "Drops lie on the ground"). Goods
 * from rocks, trees, creatures and digs never go straight to the pack, so a
 * full pack never refuses them.
 */
export function dropGoods(
  g: GameState,
  floor: number | undefined,
  x: number,
  y: number,
  id: string,
  count: number,
): void {
  groundOf(g, floor).drop(x, y, id, count, { x, y });
}
