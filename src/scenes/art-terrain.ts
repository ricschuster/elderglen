import { placeGround, type PlacedPiece } from "../core/dualgrid";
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
import { setSoilLayer, SOIL_SHEETS, SoilLayer } from "./soil-layer";

/**
 * The land under the sky: grass, flowers, paths, water, bare earth and the trees drawn
 * in the map (note 99). It paints only outdoor maps. For now it stamps the old one
 * picture tiles, except on a farm map in spring: the edge woods (note 119 step 4) and the
 * grass, path and field earth from the dual grid sheets (note 119 step 6), with the
 * live tilled soil layer over them (`soil-layer.ts`, step 6 part B).
 */
export const terrainPass: MapArtPass = {
  paint(env) {
    // A new map: the live soil layer is the old map's until this map's ground makes one.
    if (env.index === 0) setSoilLayer(env.scene, undefined);
    if (!env.outdoors) return;
    const woods = paintWoods(env);
    const ground = paintGround(env);
    stampPlaceholder(env, TILES_KEY, [
      ...(ground
        ? []
        : [TILE.grass, TILE.flowers, TILE.path, TILE.water, TILE.earth]),
      ...(woods ? [] : [TILE.tree]),
    ]);
  },
};

/** The dual grid sheets the farm ground is drawn from, by the key prefix of their pieces. */
const GROUND_SHEETS = {
  earth: "ground-earth-spring-",
  path: "ground-path-spring-",
  grass: "ground-grass-spring-",
  shade: "ground-grass-shade-spring-",
  earthLip: "ground-earth-lip-spring-",
  pathLip: "ground-path-lip-spring-",
} as const;

/** A sheet's piece names (the key without its prefix). */
function sheetPieces(env: MapArtEnv, prefix: string): Set<string> {
  const out = new Set<string>();
  for (const key of env.scene.textures.getTextureKeys())
    if (key.startsWith(prefix)) out.add(key.slice(prefix.length));
  return out;
}

/**
 * Grass, path and field earth from the dual grid sheets (notes 116 and 119 step 6): on
 * the layer that holds them, on a farm map in spring, when the sheets gave every piece
 * family. Bottom to top: a field earth piece on every spot, the path pieces, the lip
 * (the earth and path one step down, from the pre-coloured lip sheets, kept only under
 * the grass shade mask), the water placeholder, then the grass. Flowers cells are grass
 * ground. Returns false (and paints nothing) otherwise, so the placeholders are stamped.
 */
function paintGround(env: MapArtEnv): boolean {
  if (!isFarmMap(env.mapId) || env.season !== "spring") return false;
  const { width, height, ts } = env;
  let any = false;
  for (let y = 0; y < height && !any; y++)
    for (let x = 0; x < width && !any; x++) {
      const id = env.tile(x, y);
      any = id === TILE.earth || id === TILE.grass || id === TILE.path;
    }
  if (!any) return false;
  const pieces = Object.fromEntries(
    Object.entries(GROUND_SHEETS).map(([k, prefix]) => [
      k,
      sheetPieces(env, prefix),
    ]),
  ) as Record<keyof typeof GROUND_SHEETS, Set<string>>;
  if (!Object.values(pieces).every((p) => p.has("full"))) return false;

  const isPath = (x: number, y: number) => env.tile(x, y) === TILE.path;
  const isGrass = (x: number, y: number) => {
    const id = env.tile(x, y);
    return id === TILE.grass || id === TILE.flowers;
  };
  const earth = placeGround(width, height, () => true, "earth", pieces.earth);
  const path = placeGround(width, height, isPath, "path", pieces.path);
  const grass = placeGround(width, height, isGrass, "grass", pieces.grass);

  const textures = env.scene.textures;
  const draw = (
    ctx: CanvasRenderingContext2D,
    placed: readonly PlacedPiece[],
    prefix: string,
    has?: ReadonlySet<string>,
  ) => {
    for (const p of placed) {
      if (has && !has.has(p.name)) continue;
      const source = textures
        .get(prefix + p.name)
        .getSourceImage() as CanvasImageSource;
      ctx.drawImage(source, p.x * ts - ts / 2, p.y * ts - ts / 2);
    }
  };
  draw(env.ctx, earth, GROUND_SHEETS.earth);
  draw(env.ctx, path, GROUND_SHEETS.path);

  // The lip (rules `lip`): what lies under the grass shade mask, one step down. RGBA
  // cannot step a ramp, so the export gives the earth and path pre-coloured a step down;
  // they are drawn in the same places on a scratch canvas and cut by the mask.
  const lip = document.createElement("canvas");
  lip.width = width * ts;
  lip.height = height * ts;
  const lctx = lip.getContext("2d")!;
  lctx.imageSmoothingEnabled = false;
  draw(lctx, earth, GROUND_SHEETS.earthLip, pieces.earthLip);
  draw(lctx, path, GROUND_SHEETS.pathLip, pieces.pathLip);
  const mask = document.createElement("canvas");
  mask.width = lip.width;
  mask.height = lip.height;
  const mctx = mask.getContext("2d")!;
  draw(mctx, grass, GROUND_SHEETS.shade, pieces.shade);
  lctx.globalCompositeOperation = "destination-in";
  lctx.drawImage(mask, 0, 0);
  env.ctx.drawImage(lip, 0, 0);

  stampPlaceholder(env, TILES_KEY, [TILE.water]);
  draw(env.ctx, grass, GROUND_SHEETS.grass);

  // Tilled soil, dry and wet, is drawn live over this ground (part B), when its sheets
  // are there; `drawSoil` then syncs it instead of placing per tile soil pictures.
  const soil = Object.fromEntries(
    Object.entries(SOIL_SHEETS).map(([k, prefix]) => [
      k,
      sheetPieces(env, prefix),
    ]),
  ) as Record<keyof typeof SOIL_SHEETS, Set<string>>;
  if (SoilLayer.ready(soil)) {
    const layer = new SoilLayer(env.scene, width, height, ts, soil, {
      has: isGrass,
      grass: pieces.grass,
      shade: pieces.shade,
      grassPrefix: GROUND_SHEETS.grass,
      shadePrefix: GROUND_SHEETS.shade,
    });
    env.add(layer.image);
    setSoilLayer(env.scene, layer);
  }
  return true;
}

/** The game object data key a wood tree carries: its trunk base row, for the canopy fade. */
export const WOOD_CANOPY_DATA = "woodCanopyAnchorY";
/** The game object data key of a wood tree's foot shadow, which fades with it. */
export const WOOD_SHADOW_DATA = "woodCanopyShadow";
/** Set on a sprite that fades by its own alpha, not with the trees (the cottage). */
export const FADE_ALONE_DATA = "fadeAlone";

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
    const shadow = env.scene.add
      .image(base.x, base.y + SHADOW_DROP, footShadowKey(env.scene, "tree"))
      .setDepth(DEPTH.decal);
    tree.setData(WOOD_SHADOW_DATA, shadow);
    env.add(shadow);
    env.add(tree);
  }
  return true;
}
