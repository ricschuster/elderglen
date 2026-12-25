import type Phaser from "phaser";
import type { Season } from "../core/calendar";
import { layerScenery, layersAtTier, type TiledMapJson } from "../core/map";
import {
  SCENERY_PIECES,
  isSceneryName,
  sceneryIn,
  sceneryKey,
} from "../core/scenery";
import { sceneryPlace, type SceneryMark } from "../core/scenerymark";
import { footOrigin } from "./ambient";
import {
  FADE_ALONE_DATA,
  WOOD_CANOPY_DATA,
  WOOD_SHADOW_DATA,
} from "./art-terrain";
import { DEPTH, sortDepth } from "./depth";
import type { MapLayerArt } from "./mapart";
import { ensureShadowOval, tintAt } from "./shadows";

/** How long one frame of a moving piece shows, in ms. */
const FRAME_MS = 160;

/**
 * The fixed scenery of a map (note 147 E2): every `scenery` marker of the layers that show at
 * this tier, as a depth sorted picture with its ground shadow. One entry a marker layer, like
 * the painted tile layers, so a conditional layer's pieces show and hide with it.
 */
export function drawScenery(
  scene: Phaser.Scene,
  json: TiledMapJson,
  tier: number,
  holds: ReadonlySet<string>,
  season: Season,
): MapLayerArt[] {
  const out: MapLayerArt[] = [];
  for (const layer of layersAtTier(json, tier, holds)) {
    const marks = layerScenery(layer, tier, json.tilewidth);
    if (marks.length === 0) continue;
    const objects = marks.flatMap((m) => drawPiece(scene, m, season));
    out.push({
      layer,
      objects,
      setVisible(visible) {
        for (const o of objects) o.setVisible(visible);
      },
    });
  }
  return out;
}

function drawPiece(
  scene: Phaser.Scene,
  mark: SceneryMark,
  season: Season,
): Phaser.GameObjects.Image[] {
  if (!isSceneryName(mark.art)) return [];
  const name = sceneryIn(mark.art, season);
  if (!name) return [];
  // A season whose sheet is missing shows the spring picture.
  const from = [season, "spring" as const].find((s) =>
    scene.textures.exists(sceneryKey(name, s)),
  );
  if (!from) return [];
  const piece = SCENERY_PIECES[name];
  const { x, y } = sceneryPlace(mark, name);
  const key = sceneryKey(name, from);
  const image = footOrigin(scene.add.image(x, y, key), key)
    .setFlipX(mark.flip === true)
    // Flat pieces lie under the figures and their shadows; the rest sort as the trees do.
    .setDepth(piece.flat ? DEPTH.decal + 0.2 : sortDepth(y - 4));
  const objects = [image];
  if (piece.shadow > 0) {
    const tall = piece.seeThrough ? 24 : piece.shadow >= 40 ? 8 : 5;
    const height = Math.min(Math.max(Math.round(piece.shadow * 0.3), 3), tall);
    const shadow = scene.add
      .image(
        Math.round(x - piece.shadow / 2),
        Math.round(y - height / 2),
        ensureShadowOval(scene, piece.shadow, height, tintAt(x, y)),
      )
      .setOrigin(0, 0)
      .setDepth(DEPTH.decal + 0.5);
    objects.unshift(shadow);
    image.setData(WOOD_SHADOW_DATA, shadow);
  }
  if (piece.seeThrough)
    image
      .setData(WOOD_CANOPY_DATA, image.originY * image.height)
      .setData(FADE_ALONE_DATA, true);
  const frames = piece.frames ?? 1;
  if (frames > 1) {
    let frame = 0;
    const timer = scene.time.addEvent({
      delay: FRAME_MS,
      loop: true,
      callback: () => {
        frame = (frame + 1) % frames;
        const next = sceneryKey(name, from, frame);
        if (scene.textures.exists(next)) image.setTexture(next);
      },
    });
    image.once("destroy", () => timer.remove());
  }
  return objects;
}
