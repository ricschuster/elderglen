import { hash01 } from "./ambient";
import type { Season } from "./calendar";

/**
 * Fireflies over the Lake cove and in the Secret Woods (note 147, ruling 9, M5 and M6): small warm lights that drift over the
 * banks and the water's edge on warm, dry nights. Look only and pure: no Phaser here, no rule reads it.
 */
export const FIREFLIES = {
  /** How many a map has. */
  counts: { cove: 60, "secret-woods": 45 } as Readonly<Record<string, number>>,
  /** Maps where they fly over the whole floor and not by the water alone. */
  everywhere: ["secret-woods"] as readonly string[],
  seasons: ["spring", "summer", "fall"] as readonly Season[],
  /** The night must be this deep (`nightDepth`, 0 to 1) before the first one glows. */
  depth: 0.35,
  /** How far one strays from its spot, in tiles, and how high over the ground it flies. */
  reach: 1.4,
  height: 0.8,
} as const;

/** How many fireflies are out over a map tonight. */
export function fireflyCount(
  mapId: string,
  season: Season,
  raining: boolean,
): number {
  if (raining || !FIREFLIES.seasons.includes(season)) return 0;
  return FIREFLIES.counts[mapId] ?? 0;
}

/** How strongly they glow at a depth of night: 0 by day, 1 once it is dark. */
export function fireflyGlow(depth: number): number {
  const from = FIREFLIES.depth;
  return Math.min(1, Math.max(0, (depth - from) / 0.25));
}

export interface Firefly {
  /** Its spot, in tiles. */
  x: number;
  y: number;
  index: number;
}

/** The same spots every night: seeded choices among a map's banks, at least two tiles apart. */
export function fireflies(
  width: number,
  height: number,
  isBank: (x: number, y: number) => boolean,
  count: number,
  seed = 7,
): Firefly[] {
  const spots: { x: number; y: number; k: number }[] = [];
  for (let y = 0; y < height; y++)
    for (let x = 0; x < width; x++)
      if (isBank(x, y)) spots.push({ x, y, k: hash01(seed, x, y, 51) });
  spots.sort((a, b) => a.k - b.k);
  const out: Firefly[] = [];
  for (const { x, y } of spots) {
    if (out.length >= count) break;
    if (out.some((f) => Math.hypot(f.x - x, f.y - y) < 2)) continue;
    out.push({ x, y, index: out.length });
  }
  return out;
}

/** Where a firefly is at `t` ms, in whole map pixels, and how bright, 0 to 1. */
export function fireflyAt(
  f: Firefly,
  ts: number,
  t: number,
  seed = 7,
): { x: number; y: number; light: number } {
  const h = (k: number) => hash01(seed, f.index, k, 52);
  const turn = (k: number, ms: number) =>
    (Math.PI * 2 * t) / (ms * (0.8 + h(k) * 0.6)) + h(k + 1) * Math.PI * 2;
  const reach = FIREFLIES.reach * ts;
  const dx = 0.7 * Math.sin(turn(1, 9000)) + 0.3 * Math.sin(turn(3, 3700));
  const dy = 0.7 * Math.sin(turn(5, 7600)) + 0.3 * Math.sin(turn(7, 3100));
  // A slow swell with a dark rest between, each in its own time.
  const swell = Math.sin(turn(9, 3400));
  return {
    x: Math.round((f.x + 0.5) * ts + dx * reach),
    y: Math.round((f.y + 0.5 - FIREFLIES.height) * ts + dy * reach * 0.6),
    light: Math.min(1, Math.max(0, swell * 1.3 + 0.35)),
  };
}
