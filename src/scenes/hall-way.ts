import type Phaser from "phaser";
import { roomsWanting, roomUntouched } from "../core/hallwants";
import { planUse } from "../core/pathing";
import { tileOf, type Vec } from "../core/movement";
import { PLAYER } from "./farm-consts";

import type { FarmScene } from "./FarmScene";

/**
 * In the village hall with something to hand in (note 148): an arrow bobs under the scroll of each room that takes it,
 * and until that room has had its first gift a trail of small lights leads there. A new player with a dandelion stood
 * four times at the Water room, which is closed, and did not see the way round it.
 */

const GOLD = 0xffd860;
const INK = 0x3a2430;
const STEP_MS = 160;
const FIND_MS = 400;

let found: { at: number; scrolls: Vec[]; trail: Vec[] } | undefined;

function look(farm: FarmScene): { scrolls: Vec[]; trail: Vec[] } {
  const g = farm.state;
  const rooms = roomsWanting(g);
  const scrolls = farm.map.services.filter(
    (s) => s.kind === "hall" && rooms.includes(s.id),
  );
  const first = scrolls.find((s) => roomUntouched(g, s.id));
  const { width, height } = farm.map;
  const grid = {
    width,
    height,
    blocked: (x: number, y: number) => farm.tileBlocked(x, y),
  };
  const from = tileOf(farm.pos, PLAYER, farm.map.tileSize);
  return {
    scrolls,
    trail: (first && planUse(grid, from, first)?.path) ?? [],
  };
}

/** Small lights from tile to tile, one of them brighter and running on. */
export function drawTrail(
  g: Phaser.GameObjects.Graphics,
  tiles: readonly Vec[],
  ts: number,
  now: number,
  size = 2,
): void {
  const lit = Math.floor(now / STEP_MS) % 6;
  tiles.forEach(({ x, y }, i) => {
    const px = x * ts + ts / 2 - 1;
    const py = y * ts + ts / 2 - 1;
    g.fillStyle(INK, size > 2 ? 0.9 : 0.6);
    g.fillRect(px - 1, py - 1, size + 2, size + 2);
    // On open ground a pale light was lost: there each is whole, and the running one white.
    const on = i % 6 === lit;
    g.fillStyle(size > 2 && on ? 0xffffff : GOLD, size > 2 || on ? 1 : 0.55);
    g.fillRect(px, py, size, size);
  });
}

export function drawHallWay(
  farm: FarmScene,
  g: Phaser.GameObjects.Graphics,
): void {
  const now = farm.time.now;
  const ts = farm.map.tileSize;
  g.clear();
  if (!found || now - found.at > FIND_MS || now < found.at)
    found = { at: now, ...look(farm) };
  drawTrail(g, found.trail, ts, now);
  const bob = Math.floor(now / 250) % 2;
  for (const { x, y } of found.scrolls) {
    const px = x * ts + ts / 2;
    // The scroll hangs over the tile below its service, so the arrow stands under that.
    const py = (y + 2) * ts + 1 + bob;
    const rows = [1, 3, 5, 7];
    g.fillStyle(INK, 0.9);
    rows.forEach((w, i) =>
      g.fillRect(px - (w + 1) / 2 - 0.5, py + i - 1, w + 2, 3),
    );
    g.fillStyle(GOLD, 1);
    rows.forEach((w, i) => g.fillRect(px - w / 2, py + i, w, 1));
  }
}
