import type Phaser from "phaser";
import type { Season } from "../core/calendar";
import { layerScenery, layersAtTier, type TiledMapJson } from "../core/map";
import {
  SCENERY_PIECES,
  isSceneryName,
  sceneryIn,
  sceneryKey,
  type SceneryName,
} from "../core/scenery";
import {
  litScenery,
  outByNight,
  sceneryPlace,
  type SceneryMark,
} from "../core/scenerymark";
import { footOrigin } from "./ambient";
import {
  FADE_ALONE_DATA,
  WOOD_CANOPY_DATA,
  WOOD_SHADOW_DATA,
} from "./art-terrain";
import { DEPTH, sortDepth } from "./depth";
import type { MapLayerArt } from "./mapart";
import { SHADOW_DROP, footShadowKey } from "./footshadow";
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

/** How long a layer that wakes takes to fade in, in ms. */
export const WAKE_MS = 1200;

/**
 * Draws the marker layers whose condition holds now and did not when the map was drawn, fading
 * in over what stood there. `drawn` is what the map has already.
 */
export function wakeScenery(
  scene: Phaser.Scene,
  json: TiledMapJson,
  tier: number,
  holds: ReadonlySet<string>,
  season: Season,
  drawn: readonly MapLayerArt[],
): MapLayerArt[] {
  const known = new Set(drawn.map((d) => d.layer));
  const layers = json.layers.filter((l) => !known.has(l));
  const woken = drawScenery(scene, { ...json, layers }, tier, holds, season);
  for (const { objects } of woken)
    for (const o of objects)
      if ("alpha" in o)
        scene.tweens.add({
          targets: o,
          alpha: { from: 0, to: o.alpha },
          duration: WAKE_MS,
          ease: "Sine.easeInOut",
        });
  return woken;
}

/** On a lantern's picture, or a lit window's: shows it lit or unlit. */
export const LANTERN_DATA = "sceneryLantern";

/** Shows the lanterns among a map's drawn objects lit or unlit (notes 129 and 147). */
export function lightScenery(
  painted: readonly MapLayerArt[],
  on: boolean,
): void {
  for (const { objects } of painted)
    for (const o of objects) {
      const light = o.getData(LANTERN_DATA) as
        ((on: boolean) => void) | undefined;
      light?.(on);
    }
}

/** On a bush that can bear berries (note 152): its marker's tile, and how to show it full or bare. */
export const BERRY_DATA = "sceneryBerries";
export interface BerryPicture {
  x: number;
  y: number;
  show: (full: boolean) => void;
}

/** One piece of scenery at a tile, moving if it has frames: its shadow, then its picture. */
export function drawPiece(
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
  if (piece.texture) {
    // One of the finished trees: the woods' own foot shadow, and it shakes and fades as they do.
    const shadow = scene.add
      .image(
        x,
        y - 1 + SHADOW_DROP,
        footShadowKey(scene, "tree", piece.shadow, { x, y }),
      )
      .setDepth(DEPTH.decal);
    objects.unshift(shadow);
    image.setData(WOOD_SHADOW_DATA, shadow);
  } else if (piece.shadow > 0) {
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
      .setData(FADE_ALONE_DATA, piece.texture === undefined);
  const berries = `${name}-berries`;
  if (isSceneryName(berries)) {
    const fullKey = sceneryKey(berries, from);
    if (scene.textures.exists(fullKey))
      image.setData(BERRY_DATA, {
        x: mark.x,
        y: mark.y,
        show: (full) => image.setTexture(full ? fullKey : key),
      } satisfies BerryPicture);
  }
  const lit = litScenery(name);
  const hasLit = lit && scene.textures.exists(sceneryKey(lit, from));
  // The piece shown now, itself or its lit picture, and its own frames: any piece may move.
  let shown = name;
  // Pieces of a kind do not all move in step.
  let frame = mark.x * 3 + mark.y;
  const framesOf = (n: SceneryName) => SCENERY_PIECES[n].frames ?? 1;
  const show = () => {
    const next = sceneryKey(shown, from, frame % framesOf(shown));
    if (scene.textures.exists(next)) image.setTexture(next);
  };
  if (hasLit)
    image.setData(LANTERN_DATA, (on: boolean) => {
      shown = on ? lit : name;
      show();
    });
  else if (outByNight(name))
    image
      .setVisible(false)
      .setData(LANTERN_DATA, (on: boolean) => image.setVisible(on));
  if (framesOf(name) > 1 || (hasLit && framesOf(lit) > 1)) {
    show();
    const timer = scene.time.addEvent({
      delay: FRAME_MS,
      loop: true,
      callback: () => {
        frame++;
        if (framesOf(shown) > 1) show();
      },
    });
    image.once("destroy", () => timer.remove());
  }
  return objects;
}
