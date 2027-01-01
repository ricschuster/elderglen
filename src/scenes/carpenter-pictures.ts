import type Phaser from "phaser";
import { coopVisibleTier, barnVisibleTier } from "../core/animals";
import { dateOf } from "../core/calendar";
import {
  COTTAGE_ART,
  cottageBaseKey,
  cottageOverlayKey,
  cottageOverlays,
} from "../core/cottage";
import {
  barnLookKey,
  cabinLookKey,
  coopLookKey,
  siloLookKey,
  stableLookKey,
  type BarnTier,
  type CabinKind,
  type CoopTier,
} from "../core/farmbuildinglooks";
import { greenhouseLookKey } from "../core/greenhouse";
import type { GameState } from "../core/save";
import { artAnchor } from "./art-anchors";
import { buildingIcon, type IconPart } from "./building-icon";

/**
 * The pictures of the carpenter's building rows (note 60): each building's own in-game art in the
 * season, or in spring where the season has none. Undefined leaves the row its plain icon.
 */

const COOP: readonly CoopTier[] = ["coop", "big", "deluxe"];
const BARN: readonly BarnTier[] = ["barn", "big", "deluxe"];

export function carpenterPictures(
  scene: Phaser.Scene,
  g: GameState,
  /** The longest side of the made pictures; a row icon's when absent. */
  side?: number,
) {
  const now = dateOf(g.day.clock.day).season;
  const inSeason = (
    parts: (season: string) => IconPart[],
  ): string | undefined =>
    buildingIcon(scene, parts(now), side) ??
    buildingIcon(scene, parts("spring"), side);
  const one = (key: (season: string) => string): string | undefined =>
    inSeason((s) => [{ key: key(s), x: 0, y: 0 }]);
  const clamp = (tier: number) =>
    Math.max(0, Math.min(3, tier)) as 0 | 1 | 2 | 3;
  return {
    /** The coop at a tier (1 is the first). */
    coop: (tier: number) =>
      one((s) => coopLookKey(COOP[coopVisibleTier(tier)] ?? "coop", false, s)),
    barn: (tier: number) =>
      one((s) => barnLookKey(BARN[barnVisibleTier(tier)] ?? "barn", false, s)),
    stable: () => one(stableLookKey),
    silo: () => one(siloLookKey),
    greenhouse: () => one((s) => greenhouseLookKey(true, s)),
    cabin: (style: CabinKind, tier: number) =>
      one((s) => cabinLookKey(style, clamp(tier), s)),
    /** The pond's water, rim and reeds, at their places over the pond (`pond-draw.ts`). */
    pond: () =>
      inSeason((s) => [
        { key: `fish-pond-water-river-${s}`, x: 0, y: -20 },
        { key: `fish-pond-rim-${s}`, x: 0, y: -20 },
        { key: `fish-pond-reeds-${s}`, x: 0, y: -24 },
      ]),
    /** The farm house at a tier: the cottage base and the tier's overlays (`art-structures.ts`). */
    house: (tier: number) =>
      inSeason((s) => {
        const key = cottageBaseKey(s, tier);
        if (!scene.textures.exists(key)) return [{ key, x: 0, y: 0 }];
        const { width, height } = scene.textures.getFrame(key);
        const [ax, ay] = artAnchor(key) ?? [Math.floor(width / 2), height - 1];
        // The picture's top left in the base's sheet cell.
        const left = ax - COTTAGE_ART.doorX;
        const top = ay + 1 - COTTAGE_ART.height;
        return [
          { key, x: 0, y: 0 },
          ...cottageOverlays(tier).map((o) => {
            const k = cottageOverlayKey(o.name, s);
            const [ox, oy] = artAnchor(k) ?? [0, 0];
            return { key: k, x: left + o.x - ox, y: top + o.y - oy };
          }),
        ];
      }),
  };
}
