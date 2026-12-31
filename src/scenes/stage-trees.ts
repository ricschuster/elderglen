import type Phaser from "phaser";
import { hasGlimpseArt } from "../core/artseason";
import { worldOfMap } from "../core/areas";
import type { Season } from "../core/calendar";
import { isFarmMap, isWildGround } from "../core/farmtypes";
import type { GameState } from "../core/save";
import {
  behindCanopy,
  canopyRect,
  standingTreeKey,
  youngLookOf,
  type CanopyRect,
} from "../core/treeart";
import { Trees } from "../core/trees";
import { maps } from "../content/maps";
import { WOOD_CANOPY_DATA } from "./art-terrain";
import { DEPTH, tileDepth } from "./depth";
import { SHADOW_DROP, footShadowKey, trunkBase } from "./footshadow";
import type { MapLayerArt } from "./mapart";
import { standAsWoods } from "./wood-stand";
import { artAnchor } from "./art-anchors";

/** How much of a tree shows while it hides one of the cast, and half a person's width in pixels. */
const HIDES_ALPHA = 0.45;
const HALF_WIDTH = 5;

/** The living trees of a map: its own world's, else as its markers place them. */
export const livingTrees = (state: GameState, mapId: string): Trees =>
  worldOfMap(state, mapId)?.w.trees ?? new Trees(maps.get(mapId).trees);

/**
 * The standing trees of the farm or a wild map on a scene's stage (note 147 R4), as the player left them:
 * felled, planted and grown, from the map's own world, else as its markers place them. The
 * painted ground lays their shadows, so without them the shadows lay there alone.
 */
export function drawStageTrees(
  scene: Phaser.Scene,
  state: GameState,
  mapId: string,
  season: Season,
  ts: number,
): Phaser.GameObjects.Image[] {
  if (!(isWildGround(mapId) || isFarmMap(mapId)) || !hasGlimpseArt(season))
    return [];
  const trees = livingTrees(state, mapId);
  const out: Phaser.GameObjects.Image[] = [];
  for (const t of trees.each()) {
    const key = standingTreeKey(t, season);
    if (!key || !scene.textures.exists(key)) continue;
    const image = scene.add
      .image(
        (t.x + (t.large ? 1 : 0.5)) * ts,
        (t.y + (t.large ? 2 : 1)) * ts,
        key,
      )
      .setOrigin(0.5, 1)
      .setDepth(tileDepth(t.large ? t.y + 1 : t.y, ts));
    standAsWoods(image, maps.get(mapId), t.x, t.y, t.planted);
    const grown = !t.stump && !youngLookOf(t.stage);
    if (grown || t.stump || t.stage >= 3) {
      const base = trunkBase(image, key);
      const at = { x: base.x, y: base.y + SHADOW_DROP };
      out.push(
        scene.add
          .image(
            at.x,
            at.y,
            footShadowKey(
              scene,
              grown ? "tree" : "stump",
              t.stump ? undefined : image.displayWidth,
              at,
            ),
          )
          .setDepth(DEPTH.decal),
      );
    }
    if (grown)
      image.setData(WOOD_CANOPY_DATA, artAnchor(key)?.[1] ?? image.height - 1);
    out.push(image);
  }
  return out;
}

/** The trees of a stage that can hide its people: they thin out while they do. */
export class StageCanopies {
  private readonly trees: {
    image: Phaser.GameObjects.Image;
    rect: CanopyRect;
  }[] = [];

  constructor(
    painted: readonly MapLayerArt[],
    standing: readonly Phaser.GameObjects.Image[],
  ) {
    for (const o of [...painted.flatMap((l) => l.objects), ...standing]) {
      const anchorY = o.getData(WOOD_CANOPY_DATA) as number | undefined;
      if (anchorY === undefined) continue;
      const image = o as Phaser.GameObjects.Image;
      const { width, height } = image;
      const left = image.x + width * (0.5 - image.originX);
      const foot = image.y + height * (1 - image.originY);
      this.trees.push({
        image,
        rect: canopyRect(left, foot, width, height, height - anchorY),
      });
    }
  }

  /** Thin out whatever hides somebody whose feet are at one of these points. */
  update(feet: readonly { x: number; y: number }[]): void {
    for (const { image, rect } of this.trees)
      image.setAlpha(
        feet.some((f) => behindCanopy(rect, f.x, f.y, HALF_WIDTH))
          ? HIDES_ALPHA
          : 1,
      );
  }
}
