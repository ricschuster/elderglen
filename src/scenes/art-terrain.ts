import { isFarmMap } from "../core/farmtypes";
import { pickWoodTrees, WOOD_KIND_WEIGHTS } from "../core/edgewoods";
import { grownArtKey } from "../core/treeart";
import { artAnchor } from "./art-sheets";
import { DEPTH, sortDepth } from "./depth";
import { footShadowKey, SHADOW_DROP, trunkBase } from "./footshadow";
import {
  TILE,
  stampPlaceholder,
  type MapArtEnv,
  type MapArtPass,
} from "./mapart";
import { TILES_KEY } from "./placeholder-textures";

/**
 * The land under the sky: grass, flowers, paths, water, bare earth and the trees drawn
 * in the map (note 99). It paints only outdoor maps. For now it stamps the old one
 * picture tiles, except the farm's edge woods in spring (note 119 step 4).
 */
export const terrainPass: MapArtPass = {
  paint(env) {
    if (!env.outdoors) return;
    const woods = paintWoods(env);
    stampPlaceholder(env, TILES_KEY, [
      TILE.grass,
      TILE.flowers,
      TILE.path,
      TILE.water,
      TILE.earth,
      ...(woods ? [] : [TILE.tree]),
    ]);
  },
};

/** The game object data key a wood tree carries: its trunk base row, for the canopy fade. */
export const WOOD_CANOPY_DATA = "woodCanopyAnchorY";

/** The grass pieces the woodland floor is made of, darkened. */
const FLOOR_KEYS = [
  "ground-grass-spring-full",
  ...[2, 3, 4, 5, 6, 7, 8].map((v) => `ground-grass-spring-full-v${v}`),
];

/** How dark the woodland floor is: a multiply over the grass (deep green shade). */
const FLOOR_SHADE = "rgb(92, 104, 96)";

/**
 * The farm's edge woods (tile id 6) as big depth sorted tree sprites on a thinned,
 * staggered set of cells (`pickWoodTrees`), over a dark woodland floor. Only on a farm
 * map in spring and only when the sheets gave every key; otherwise it paints nothing,
 * returns false, and the placeholder trees are stamped as before.
 */
function paintWoods(env: MapArtEnv): boolean {
  if (!isFarmMap(env.mapId) || env.season !== "spring") return false;
  const textures = env.scene.textures;
  const keys = WOOD_KIND_WEIGHTS.map(([k]) => grownArtKey(k, env.season));
  if (![...keys, ...FLOOR_KEYS].every((k) => textures.exists(k))) return false;
  const { ctx, ts } = env;
  const isWood = (x: number, y: number) => env.tile(x, y) === TILE.tree;
  // The floor: one grass piece per wood cell, then the whole wood shaded at once.
  let any = false;
  for (let y = 0; y < env.height; y++)
    for (let x = 0; x < env.width; x++) {
      if (!isWood(x, y)) continue;
      any = true;
      const key =
        FLOOR_KEYS[Math.floor(env.rand(x, y, 66) * FLOOR_KEYS.length)]!;
      const source = textures.get(key).getSourceImage() as CanvasImageSource;
      ctx.drawImage(source, x * ts, y * ts, ts, ts);
    }
  if (!any) return true;
  ctx.save();
  ctx.globalCompositeOperation = "multiply";
  ctx.fillStyle = FLOOR_SHADE;
  for (let y = 0; y < env.height; y++)
    for (let x = 0; x < env.width; x++)
      if (isWood(x, y)) ctx.fillRect(x * ts, y * ts, ts, ts);
  ctx.restore();
  for (const t of pickWoodTrees(env.width, env.height, isWood, env.rand)) {
    const key = grownArtKey(t.kind, env.season);
    const footX = (t.x + 0.5) * ts + t.dx;
    const footY = (t.y + 1) * ts + t.dy;
    const anchorY =
      artAnchor(key)?.[1] ?? textures.get(key).source[0]!.height - 1;
    const tree = env.scene.add
      .image(footX, footY, key)
      .setOrigin(0.5, 1)
      .setFlipX(t.flip)
      // The same line the figures and the fade use: 4 px above the foot.
      .setDepth(sortDepth(footY - 4))
      .setData(WOOD_CANOPY_DATA, anchorY);
    const base = trunkBase(tree, key);
    env.add(
      env.scene.add
        .image(base.x, base.y + SHADOW_DROP, footShadowKey(env.scene, "tree"))
        .setDepth(DEPTH.decal),
    );
    env.add(tree);
  }
  return true;
}
