import { audio } from "../audio/engine";
import {
  inReach,
  pickupRadius,
  type GroundItems,
  type Pile,
} from "../core/ground";
import { itemById } from "../core/items";
import { tileOf } from "../core/movement";
import { PLAYER } from "./farm-consts";
import { iconKey } from "./art";
import { floatText } from "./farm-combat";
import type { FarmScene } from "./FarmScene";

/** Times in ms. Burst, rest and pull together stay well under a second. */
const BURST_MS = 240;
const REST_MS = 120;
const PULL_MS = 180;
const ARC_PX = 14;
/** At most this many icons are seen for one pile. */
const PIECES = 3;

interface Flight {
  pile: Pile;
  phase: "burst" | "rest" | "pull";
  t: number;
  /** Where the current phase starts, in world px (an icon's foot). */
  from: { x: number; y: number };
  images: Phaser.GameObjects.Image[];
}

const same = (a: Pile, b: Pile) => a.x === b.x && a.y === b.y && a.id === b.id;

/** Piles sharing a tile lie a few px apart, so none hides another. */
export function pileNudge(
  piles: readonly Pile[],
  pile: Pile,
): { x: number; y: number } {
  const i = piles.filter((p) => p.x === pile.x && p.y === pile.y).indexOf(pile);
  const spots = [
    { x: 0, y: 0 },
    { x: -5, y: 1 },
    { x: 5, y: 1 },
    { x: 0, y: -5 },
  ];
  return spots[Math.max(0, i) % spots.length]!;
}

/**
 * The pictures of goods bursting out, landing and flying to the farmer (note
 * 146, G19). The goods are in their ground pile the whole time and move to the
 * backpack only when the icon arrives, so leaving, sleeping or saving in between
 * leaves them lying, counted once.
 */
export class GroundDrops {
  private flights: Flight[] = [];
  private ground: GroundItems | undefined;
  private mapId = "";

  constructor(private farm: FarmScene) {}

  /** Forget all pictures; the piles stay where they are. */
  reset(): void {
    for (const f of this.flights) for (const i of f.images) i.destroy();
    this.flights = [];
    this.ground = undefined;
  }

  airborne(pile: Pile): boolean {
    return this.flights.some((f) => same(f.pile, pile));
  }

  /** True when goods have just burst out and are not yet drawn. */
  pending(): boolean {
    return !!this.current()?.bursting;
  }

  update(delta: number): void {
    const farm = this.farm;
    const ground = this.current();
    if (ground !== this.ground || farm.mapId !== this.mapId) {
      this.reset();
      ground?.takeBursts();
      this.ground = ground;
      this.mapId = farm.mapId;
    }
    if (!ground) return;
    let redraw = false;
    for (const b of ground.takeBursts()) {
      const pile = ground.at(b.x, b.y).find((p) => p.id === b.id);
      if (!pile) continue;
      this.end(pile);
      this.start(pile, "burst", this.foot(b.from.x, b.from.y), b.count);
      redraw = true;
    }

    const here = tileOf(farm.pos, PLAYER, farm.map.tileSize);
    const radius = pickupRadius(farm.state.equipment.magnetBonus());
    const wanted = (p: Pile) =>
      inReach(p, here, radius) && farm.state.inventory.room(p.id) > 0;
    // Goods already lying are pulled in the same way once near and with room.
    for (const pile of ground.each())
      if (!this.airborne(pile) && wanted(pile)) {
        this.start(pile, "pull", this.rest(ground, pile), pile.count);
        redraw = true;
      }

    let arrived = 0;
    for (const f of [...this.flights]) {
      f.t += delta;
      const rest = this.rest(ground, f.pile);
      if (f.phase === "burst") {
        const k = Math.min(1, f.t / BURST_MS);
        this.place(f, rest, k, ARC_PX, 1 - k);
        if (k === 1) Object.assign(f, { phase: "rest", t: 0, from: rest });
      } else if (f.phase === "rest") {
        // a small hop as it lands
        const k = Math.min(1, f.t / REST_MS);
        this.place(f, rest, k, 3, 0);
        if (k < 1) continue;
        if (wanted(f.pile)) Object.assign(f, { phase: "pull", t: 0 });
        else {
          this.end(f.pile);
          redraw = true;
        }
      } else {
        const k = Math.min(1, f.t / PULL_MS);
        // follows the farmer, faster as it nears
        const to = { x: farm.pos.x, y: farm.pos.y - 4 };
        this.place(f, to, k * k, 6, 0);
        if (k < 1) continue;
        const { x, y, id } = f.pile;
        const n = ground.take(farm.state.inventory, x, y, id);
        this.end(f.pile);
        redraw = true;
        if (n === 0) continue;
        audio.sfx("item.pickup");
        floatText(
          farm,
          farm.pos.x,
          farm.pos.y - 28 - 10 * arrived++,
          `+${n} ${itemById(id)?.name.toLowerCase() ?? id}`,
          "#ffffff",
        );
      }
    }
    if (redraw) farm.render();
  }

  /** A mine floor has its own ground; elsewhere the farm or an area map outdoors. */
  private current(): GroundItems | undefined {
    const farm = this.farm;
    if (farm.floorState) return farm.floorState.ground;
    return farm.outdoorWorld ? farm.state.ground : undefined;
  }

  private foot(x: number, y: number): { x: number; y: number } {
    const ts = this.farm.map.tileSize;
    return { x: (x + 0.5) * ts, y: (y + 1) * ts };
  }

  private rest(ground: GroundItems, pile: Pile): { x: number; y: number } {
    const at = this.foot(pile.x, pile.y);
    const n = pileNudge(ground.each(), pile);
    return { x: at.x + n.x, y: at.y + n.y };
  }

  private start(
    pile: Pile,
    phase: Flight["phase"],
    from: { x: number; y: number },
    count: number,
  ): void {
    const key = iconKey(pile.id);
    const images = Array.from(
      { length: key ? Math.min(PIECES, count) : 0 },
      () => {
        const image = this.farm.add
          .image(from.x, from.y, key!)
          .setOrigin(0.5, 1)
          .setDepth(900);
        this.farm.uiCamera.ignore(image);
        return image;
      },
    );
    this.flights.push({ pile, phase, t: 0, from, images });
  }

  private end(pile: Pile): void {
    this.flights = this.flights.filter((f) => {
      if (!same(f.pile, pile)) return true;
      for (const i of f.images) i.destroy();
      return false;
    });
  }

  /** Put a flight's icons `k` of the way to `to`, on an arc, fanned out by `spread`. */
  private place(
    f: Flight,
    to: { x: number; y: number },
    k: number,
    arc: number,
    spread: number,
  ): void {
    const lift = 4 * arc * k * (1 - k);
    f.images.forEach((image, i) => {
      const side = i === 0 ? 0 : i === 1 ? -1 : 1;
      image.setPosition(
        f.from.x + (to.x - f.from.x) * k + side * 16 * spread * k,
        f.from.y + (to.y - f.from.y) * k - lift * (1 + 0.3 * i),
      );
    });
  }
}
