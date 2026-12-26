import meadowSpring from "../../art/ground/ground-meadow-spring.json";
import {
  glimpseKey,
  glimpseKeys,
  glimpseSheets,
  hasGlimpseArt,
  snowCoversGround,
} from "../core/artseason";
import { DRIFT_HSV, hsvToRgb, snowDrifts } from "../core/drifts";
import {
  FLOOR_ALPHA,
  woodPixels,
  WOODS_FLOOR,
  woodsFloor,
  type FloorTree,
} from "../core/woodsfloor";
import { pickVariant, placeGround, type PlacedPiece } from "../core/dualgrid";
import { pathEdge, WEAR_BARE, WEAR_FLECK, type Pebble } from "../core/pathedge";
import { pondShapes, type PondShape } from "../core/pondshape";
import {
  type Coast,
  type DrawLayer,
  paintPondEdges,
  partOn,
} from "./pond-edge";
import {
  addSurf,
  drawShore,
  paintShore,
  SURF_FRAMES,
  type ShorePicture,
  type SurfChunk,
} from "./surf-edge";
import {
  paintSandDetail,
  paintStoneDetail,
  paintTrodden,
} from "./ground-detail";
import { isDeck, troddenCells } from "../core/grounddetail";
import { shoreOf } from "../core/shore";
import { frozenCells, isIceLayer } from "../core/lakeice";
import { type LakeIce, paintLakeIce } from "./lake-ice";
import {
  type DrawFull,
  paintEarthEdges,
  type TileBox,
  type TuftOn,
} from "./earth-edge";
import { TRACK_RIM, trackPixel, trackRim } from "../core/wintertrack";
import { EARTH, GRASS, type GroundKind, OTHER } from "../core/groundshape";
import {
  BARE,
  NO_ROAD,
  onRoad,
  ROAD,
  type RoadCell,
  roadTone,
  SNOW_RIM,
  snowRoad,
} from "../core/wildroad";
import {
  ICE_BODY,
  ICE_CRACK,
  ICE_RIM,
  ICE_SPECK,
  pondIce,
} from "../core/pondice";
import { hasGroundArt, isFarmMap, isWildGround } from "../core/farmtypes";
import {
  earthKindOf,
  EARTH_SHEETS,
  earthSheetsOf,
  hasMeadows,
  hasWildWoods,
  hasWoodsArt,
  waterLookAt,
  woodMasses,
  woodWeightsOf,
} from "../core/groundkind";
import { maps } from "../content/maps";
import {
  type Margin,
  marginCells,
  marginSource,
  marginWoodTrees,
  PATH_END_ROWS,
  roadExits,
  pickWoodTrees,
  WOOD_KIND_WEIGHTS,
  WOOD_MARGIN,
  woodKind,
  type WoodTree,
} from "../core/edgewoods";
import { inHedgeGap } from "../core/boundaries";
import { LAKE_ODDS, LAKE_SPACING, lilyPads, padsFloat } from "../core/lilypads";
import {
  glintSpots,
  MEADOW_SWAY,
  perchSpots,
  seedOf,
  swayChunks,
  swayFeet,
} from "../core/ambient";
import {
  GRASS_DECOR_STAMPS,
  grassZones,
  ZONE_NONE,
  ZONE_SHADE,
} from "../core/grasstones";
import {
  MEADOW_FLOWERS,
  MEADOW_TUFTS,
  meadowDecor,
  meadowDensity,
  meadowPatches,
  meadowTufts,
  tuftLift,
  meadowZones,
  softenSunlit,
  ZONE_MEADOW,
  type MeadowMap,
} from "../core/meadows";
import { hashBytes } from "../core/mapcache";
import {
  grownArtKey,
  treeArtOf,
  youngArtKey,
  type TreeArt,
} from "../core/treeart";
import { clumpGroups } from "../core/treeclumps";
import { leafLitter, LITTER_STAMPS } from "../core/litter";
import type { TiledObject, TreeKind } from "../core/map";
import {
  type AmbientSources,
  ensureAmbientTextures,
  setAmbientSources,
  addPerchPicture,
  resetPerchPictures,
} from "./ambient";
import { artAnchor } from "./art-sheets";
import { DEPTH, sortDepth } from "./depth";
import { footShadowKey, SHADOW_DROP, trunkBase } from "./footshadow";
import { setShadowGround } from "./shadows";
import { SHADOW_TINTS, type GroundClass } from "../core/shadow";
import {
  mapCanvas,
  TILE,
  stampPlaceholder,
  type MapArtEnv,
  type MapArtPass,
} from "./mapart";
import { paintHedges } from "./art-hedge";
import { paintRockMargin } from "./rock-margin";
import { TILES_KEY } from "./placeholder-textures";
import {
  setSoilLayer,
  SOIL_SHEETS,
  SoilLayer,
  type GrassToner,
} from "./soil-layer";

/** Tell the shadows what ground lies where (note 125 K8): grass, dirt or path, else the map's own. */
function setGroundForShadows(env: MapArtEnv): void {
  const class_ = (x: number, y: number): GroundClass => {
    const id = env.tile(x, y);
    if (id === TILE.grass || id === TILE.flowers) return "grass";
    if (id === TILE.earth) return "dirt";
    if (id === TILE.path) return "path";
    return "other";
  };
  let grassy = false;
  for (let y = 0; y < env.height && !grassy; y++)
    for (let x = 0; x < env.width && !grassy; x++)
      grassy = class_(x, y) === "grass";
  const snow = snowCoversGround(env.season) && env.mapId !== "hearthwell";
  setShadowGround(class_, env.ts, snow, grassy ? "grass" : "dirt");
}

/**
 * The land under the sky: grass, flowers, paths, water, bare earth and the trees drawn
 * in the map (note 99). It paints only outdoor maps: the woods (note 119 step 4) and the
 * grass, path and bare ground from the dual grid sheets (note 119 step 6, note 147 E1),
 * on a farm with the live tilled soil layer over them (`soil-layer.ts`, step 6 part B).
 * What the sheets do not give is stamped as the old one picture tiles.
 */
export const terrainPass: MapArtPass = {
  paint(base) {
    const env = base;
    // A new map: the live soil layer is the old map's until this map's ground makes one.
    if (env.index === 0) {
      bakes.set(env.scene, bakeOf(env));
      setSoilLayer(env.scene, undefined);
      setAmbientSources(env.scene, undefined);
      resetPerchPictures(env.scene);
      margins.delete(env.scene);
      floors.delete(env.scene);
      waters.delete(env.scene);
      earths.delete(env.scene);
    }
    if (!env.outdoors) return;
    // A frozen lake is painted with the ground under it.
    if (isIceLayer(env.layer) && hasIceArt(env)) return;
    const woods =
      paintWoods(env) ||
      paintHedges(env, TILE.tree, (m) => margins.set(env.scene, m));
    const bake = bakes.get(env.scene);
    if (env.layer.name === "ground" && bake?.ground) {
      drawWhole(env.ctx, bake.ground);
      paintGround(env, true);
      return;
    }
    const ground = paintGround(env, false);
    stampPlaceholder(env, TILES_KEY, [
      ...(ground
        ? []
        : [TILE.grass, TILE.flowers, TILE.path, TILE.water, TILE.earth]),
      ...(woods ? [] : [TILE.tree]),
    ]);
    // The woods floor over the finished ground and the wood cells (note 125 step 4).
    if (woods || ground) shadeMapFloor(env);
    if (ground && bake) {
      bake.ground = copyCanvas(env.ctx.canvas);
      trimBakes();
    }
  },
};

const ICE_KEYS = {
  fill: "ground-ice-winter-fill",
  edge: "ground-iceshore-winter-edge",
  mark: "ground-ice-detail-winter-",
} as const;

/** Whether this map's frozen lake is painted (note 147 W1); else its cells are stamped. */
function hasIceArt(env: MapArtEnv): boolean {
  const { textures } = env.scene;
  return (
    env.season === "winter" &&
    isWildGround(env.mapId) &&
    hasGroundArt(env.mapId) &&
    textures.exists(glimpseKey(WATER_SHEETS.water, env.season) + "full") &&
    [ICE_KEYS.fill, ICE_KEYS.edge, ICE_KEYS.mark + "crack-a"].every((k) =>
      textures.exists(k),
    )
  );
}

/** The cells of this map that are ice today, when the ice is painted. */
const frozenOf = (env: MapArtEnv) =>
  hasIceArt(env) ? frozenCells(env.layers, env.width) : undefined;

/**
 * The finished pictures of a map's ground (note 147 E4), kept for the next visit: the ground
 * layer, the strips past the map's edge and the woods floor's strength. Sprites and what
 * moves are made anew every time.
 */
interface Bake {
  ground?: HTMLCanvasElement;
  strips: Map<string, HTMLCanvasElement>;
  floor?: FloorField;
  surf?: readonly SurfChunk[];
}

/** The kept maps by all their pictures are made from, the least recently visited first. */
const kept = new Map<string, Bake>();
/** The bake of the map on each scene. */
const bakes = new WeakMap<Phaser.Scene, Bake>();
/** Room for the kept pictures, in pixels of 4 bytes: the two largest maps and the farm. */
const BAKE_PIXELS = 13_000_000;

/** This map's bake: the kept one, or a new empty one. */
function bakeOf(env: MapArtEnv): Bake {
  const cells = new TextEncoder().encode(JSON.stringify(env.json.layers));
  const key = [
    env.mapId,
    env.season,
    env.houseTier ?? 0,
    env.hallRestored ?? false,
    env.layers.map((l) => l.name).join(","),
    hashBytes(cells),
  ].join("|");
  const bake = kept.get(key) ?? { strips: new Map() };
  kept.delete(key);
  kept.set(key, bake);
  return bake;
}

function trimBakes(): void {
  const size = (b: Bake) =>
    [
      b.ground,
      ...b.strips.values(),
      ...(b.surf ?? []).map((c) => c.frames),
    ].reduce(
      (n, c) => n + (c ? c.width * c.height : 0),
      (b.floor?.steps.length ?? 0) / 4,
    );
  let total = [...kept.values()].reduce((n, b) => n + size(b), 0);
  for (const [key, b] of kept) {
    if (total <= BAKE_PIXELS || kept.size === 1) return;
    total -= size(b);
    kept.delete(key);
  }
}

function copyCanvas(from: HTMLCanvasElement): HTMLCanvasElement {
  const c = document.createElement("canvas");
  c.width = from.width;
  c.height = from.height;
  c.getContext("2d", { willReadFrequently: true })!.drawImage(from, 0, 0);
  return c;
}

/** Draws a kept canvas over the whole of a blank one, whatever its transform. */
function drawWhole(
  ctx: CanvasRenderingContext2D,
  from: HTMLCanvasElement,
): void {
  ctx.save();
  ctx.resetTransform();
  ctx.drawImage(from, 0, 0);
  ctx.restore();
}

/**
 * Snow lies on the grass and the field earth on a farm map; on Hearthwell the roads and
 * the square are earth that snow does not cover (note 127 G7), as Stardew's paths. The wild
 * maps' bare ground (note 147) stays open too: sand and stone in their own winter sheets,
 * roads and trails as trodden snow (`wildEarth`).
 */
function snowCovers(env: MapArtEnv): boolean {
  return (
    snowCoversGround(env.season) &&
    env.mapId !== "hearthwell" &&
    !isWildGround(env.mapId)
  );
}

/**
 * Where no ground detail goes on Hearthwell (note 127 G3) and the wild maps: a lot, a door
 * and the tile below it, a prop, a service post, a stage mark and a festival stall's
 * tiles. A farm blocks nothing here.
 */
function detailBlocked(env: MapArtEnv): (x: number, y: number) => boolean {
  if (isFarmMap(env.mapId)) return () => false;
  const { ts, width } = env;
  const blocked = new Set<number>();
  const block = (x: number, y: number) => {
    if (x >= 0 && y >= 0 && x < width && y < env.height)
      blocked.add(y * width + x);
  };
  for (const layer of env.json.layers) {
    if (layer.type === "tilelayer") {
      if (layer.name.startsWith("objects-"))
        for (let y = 0; y < env.height; y++)
          for (let x = 0; x < width; x++)
            if (env.tile(x, y, layer)) block(x, y);
      continue;
    }
    for (const o of layer.objects ?? []) {
      const kind = o.class ?? o.type;
      const x0 = Math.floor(o.x / ts);
      const y0 = Math.floor(o.y / ts);
      const w = Math.max(1, Math.ceil((o.width ?? 0) / ts));
      const h = Math.max(1, Math.ceil((o.height ?? 0) / ts));
      if (kind === "region" && o.name?.startsWith("lot-")) {
        for (let y = y0; y < y0 + h; y++)
          for (let x = x0; x < x0 + w; x++) block(x, y);
      } else if (kind === "exit") {
        for (let y = y0; y < y0 + h + 1; y++)
          for (let x = x0; x < x0 + w; x++) block(x, y);
      } else if (kind === "prop" || kind === "service" || kind === "mark") {
        for (let y = y0 - 1; y <= y0 + h; y++)
          for (let x = x0 - 1; x <= x0 + w; x++) block(x, y);
      }
    }
  }
  return (x, y) => blocked.has(y * width + x);
}

/**
 * A ground piece's picture. In winter the earth and path pieces and their lips are
 * recoloured to the pale blue track (note 127 G9, `wintertrack.ts`): the fill sheets to
 * the track fill, the lips to the rim tone. Cached by key; other pieces are returned as is.
 */
const TRACK_PIECES = new Map<string, HTMLCanvasElement>();
function pieceSource(env: MapArtEnv, key: string): CanvasImageSource {
  const source = env.scene.textures
    .get(key)
    .getSourceImage() as CanvasImageSource;
  if (env.season !== "winter") return source;
  const sheets = glimpseSheets(GROUND_SHEETS, "winter");
  const lip = key.startsWith(sheets.earthLip) || key.startsWith(sheets.pathLip);
  if (!lip && !key.startsWith(sheets.earth) && !key.startsWith(sheets.path))
    return source;
  const hit = TRACK_PIECES.get(key);
  if (hit) return hit;
  const src = source as HTMLCanvasElement;
  const c = document.createElement("canvas");
  c.width = src.width;
  c.height = src.height;
  const cx = c.getContext("2d")!;
  cx.drawImage(source, 0, 0);
  const img = cx.getImageData(0, 0, c.width, c.height);
  for (let y = 0; y < c.height; y++)
    for (let x = 0; x < c.width; x++) {
      const i = (y * c.width + x) * 4;
      if (img.data[i + 3]! === 0) continue;
      const rgb = lip ? TRACK_RIM[0]! : trackPixel(x, y);
      img.data.set([rgb[0], rgb[1], rgb[2], 255], i);
    }
  cx.putImageData(img, 0, 0);
  TRACK_PIECES.set(key, c);
  return c;
}

/** Rims the winter track on a canvas of `w` by `h` pixels (read from its device origin). */
function rimTrack(ctx: CanvasRenderingContext2D, w: number, h: number): void {
  const img = ctx.getImageData(0, 0, w, h);
  trackRim(img.data, w, h);
  ctx.putImageData(img, 0, 0);
}

/** The dual grid sheets the farm ground is drawn from, by the key prefix of their pieces. */
const GROUND_SHEETS = {
  earth: "ground-earth-spring-",
  path: "ground-path-spring-",
  grass: "ground-grass-spring-",
  shade: "ground-grass-shade-spring-",
  earthLip: "ground-earth-lip-spring-",
  pathLip: "ground-path-lip-spring-",
} as const;

type GroundSheet = keyof typeof GROUND_SHEETS;

/** The pond's dual grid sheets (note 119 step 10.4): the water pieces and their lip. */
const WATER_SHEETS = {
  water: "ground-water-spring-",
  waterLip: "ground-water-lip-spring-",
} as const;

/** The drawn lily pads (step 11.5), in `lilyPads`' picture order. */
const LILY_KEYS = ["a", "b", "c", "d", "e"].map((n) => `lily-spring-${n}`);
/** The water sheet's open water variant that carries the old lily stamp. */
const LILY_VARIANT = "full-v3";

/**
 * The lily pads in their clusters on open water, each on its leaf's middle: sprites just
 * over the ground layer, so they can bob (note 119 step 11.7b). Returns them at rest.
 */
function drawLilies(
  env: MapArtEnv,
  isWater: (x: number, y: number) => boolean,
): AmbientSources["pads"] {
  const depth = DEPTH.map + env.index * 0.01 + 0.006;
  // On the wild maps (note 147 E1) only still fresh water has pads, and a lake fewer to
  // its size than a pond.
  const wild = isWildGround(env.mapId);
  const map = wild ? maps.get(env.mapId) : undefined;
  const floats = map
    ? (x: number, y: number) => waterLookAt(map, x, y) === "still"
    : isWater;
  return lilyPads(
    env.width,
    env.height,
    env.ts,
    floats,
    LILY_KEYS.length,
    ...(wild ? [LAKE_ODDS, LAKE_SPACING] : []),
  ).map((pad) => {
    const key = glimpseKey(LILY_KEYS[pad.picture]!, env.season);
    const [ax, ay] = artAnchor(key) ?? [0, 0];
    const image = env.add(
      env.scene.add
        .image(pad.x - ax, pad.y - ay, key)
        .setOrigin(0, 0)
        .setDepth(depth),
    );
    return { image, y: pad.y - ay };
  });
}

/**
 * The water's glint sprites (step 11.7b), hidden until `Ambient` shows them, just under
 * the pads.
 */
function drawGlints(
  env: MapArtEnv,
  isWater: (x: number, y: number) => boolean,
  seed: number,
  pads: AmbientSources["pads"],
): AmbientSources["glints"] {
  ensureAmbientTextures(env.scene);
  const depth = DEPTH.map + env.index * 0.01 + 0.003;
  const middles = pads.map((p) => ({
    x: p.image.x + p.image.width / 2,
    y: p.y + p.image.height / 2,
  }));
  return glintSpots(env.width, env.height, env.ts, isWater, seed, middles).map(
    (glint) => ({
      glint,
      image: env.add(
        env.scene.add
          .image(glint.x, glint.y, "ambient-glint-2")
          .setOrigin(0, 0)
          .setDepth(depth)
          .setVisible(false),
      ),
    }),
  );
}

/** A sheet's piece names (the key without its prefix). */
function sheetPieces(env: MapArtEnv, prefix: string): Set<string> {
  const out = new Set<string>();
  for (const key of env.scene.textures.getTextureKeys())
    if (key.startsWith(prefix)) out.add(key.slice(prefix.length));
  return out;
}

/** The ground sheets of a map in its season: its `earth` is field earth, sand or stone. */
function groundSheetsOf(env: MapArtEnv): Record<GroundSheet, string> {
  const { earth, earthLip } = earthSheetsOf(env.mapId, (prefix) =>
    env.scene.textures.exists(glimpseKey(prefix, env.season) + "full"),
  );
  return glimpseSheets({ ...GROUND_SHEETS, earth, earthLip }, env.season);
}

/**
 * Grass, path and bare ground from the dual grid sheets (notes 116 and 119 step 6): on
 * the `ground` layer of an outdoor map, when the sheets gave every piece family. Bottom to top: a field earth piece on every spot, the path pieces, the water
 * pieces (the pond with its earth bank, step 10.4; the square placeholder when the water
 * sheet is missing), the lip (the earth, path and water bank one step down, from the
 * pre-coloured lip sheets, kept only under the grass shade mask), then the grass.
 * Flowers cells are grass ground. Returns false (and paints nothing) otherwise, so the
 * placeholders are stamped. With `baked` the canvas already holds the finished ground, and
 * only the sprites and the live layers over it are made.
 */
function paintGround(env: MapArtEnv, baked: boolean): boolean {
  if (!hasGlimpseArt(env.season) || !hasGroundArt(env.mapId)) return false;
  // A festival's own ground patch is a few cells over this one: it is stamped.
  if (env.layer.name !== "ground") return false;
  const { width, height, ts } = env;
  let any = false;
  for (let y = 0; y < height && !any; y++)
    for (let x = 0; x < width && !any; x++) {
      const id = env.tile(x, y);
      any = id === TILE.earth || id === TILE.grass || id === TILE.path;
    }
  if (!any) return false;
  setGroundForShadows(env);
  const sheets = groundSheetsOf(env);
  const pieces = Object.fromEntries(
    Object.entries(sheets).map(([k, prefix]) => [k, sheetPieces(env, prefix)]),
  ) as Record<GroundSheet, Set<string>>;
  if (!Object.values(pieces).every((p) => p.has("full"))) return false;

  const isPath = (x: number, y: number) => env.tile(x, y) === TILE.path;
  const isGrass = (x: number, y: number) => {
    const id = env.tile(x, y);
    return id === TILE.grass || id === TILE.flowers;
  };
  // Winter (note 120 ruling 4): snow covers the field earth, so the snow (grass) pieces are
  // laid over it; the paths are not covered but draw as the pale blue track (note 127 G9).
  const snow = snowCovers(env);
  const isGround = (x: number, y: number) => {
    if (!snow) return isGrass(x, y);
    return isGrass(x, y) || env.tile(x, y) === TILE.earth;
  };
  const waterPieces = Object.fromEntries(
    Object.entries(glimpseSheets(WATER_SHEETS, env.season)).map(
      ([k, prefix]) => [k, sheetPieces(env, prefix)],
    ),
  ) as Record<keyof typeof WATER_SHEETS, Set<string>>;
  const isWater = (x: number, y: number) => env.tile(x, y) === TILE.water;
  // With the drawn lily pads (step 11.5) the water's own lily variant is left out, so
  // the pads come only in their clusters.
  const lilies = glimpseKeys(LILY_KEYS, env.season).filter((k) =>
    env.scene.textures.exists(k),
  );
  if (lilies.length === LILY_KEYS.length)
    for (const set of Object.values(waterPieces)) set.delete(LILY_VARIANT);
  const wild = isWildGround(env.mapId);
  // Made when first asked for: a kept map never asks.
  let water: WildWater | undefined;
  if (wild && waterPieces.water.has("full"))
    waters.set(env.scene, () => {
      water ??= wildWater(env, isGround, sheets, pieces, waterPieces);
      return water;
    });
  const bake = bakes.get(env.scene);
  if (!baked)
    paintGroundPixels(env, {
      sheets,
      pieces,
      waterPieces,
      isGrass,
      isGround,
      isPath,
      isWater,
      snow,
      wild,
    });
  const surf = baked ? bake?.surf : waters.get(env.scene)?.().surf;
  if (surf) addSurf(env, surf);
  if (bake) bake.surf = surf;
  const seed = seedOf(env.mapId);
  let pads: AmbientSources["pads"] = [];
  let glints: AmbientSources["glints"] = [];
  if (waterPieces.water.has("full")) {
    if (lilies.length === LILY_KEYS.length && padsFloat(env.season))
      pads = drawLilies(env, isWater);
    // Winter: no glints on the ice shelf, which lies on the water tiles next to land.
    const shelf = (x: number, y: number) => {
      for (let dy = -1; dy <= 1; dy++)
        for (let dx = -1; dx <= 1; dx++)
          if (!isWater(x + dx, y + dy)) return true;
      return false;
    };
    const frozen = frozenOf(env);
    glints = drawGlints(
      env,
      env.season === "winter"
        ? (x, y) => isWater(x, y) && !shelf(x, y) && !frozen?.(x, y)
        : isWater,
      seed,
      pads,
    );
  }
  flowerHeads = [];
  paintMeadowDecor(env, isGrass);
  const farm = isFarmMap(env.mapId);

  // Tilled soil, dry and wet, is drawn live over this ground (part B), when its sheets
  // are there; `drawSoil` then syncs it instead of placing per tile soil pictures.
  const soil = Object.fromEntries(
    Object.entries(glimpseSheets(SOIL_SHEETS, env.season)).map(
      ([k, prefix]) => [k, sheetPieces(env, prefix)],
    ),
  ) as Record<keyof typeof SOIL_SHEETS, Set<string>>;
  if (farm && SoilLayer.ready(soil)) {
    const layer = new SoilLayer(
      env.scene,
      width,
      height,
      ts,
      soil,
      glimpseSheets(SOIL_SHEETS, env.season),
      {
        has: isGrass,
        grass: pieces.grass,
        shade: pieces.shade,
        grassPrefix: sheets.grass,
        shadePrefix: sheets.shade,
        tones: grassToner(env, isGrass),
      },
    );
    env.add(layer.image);
    setSoilLayer(env.scene, layer);
  }
  // What the ambient movement needs (step 11.7b): the pads, glints, meadows and perches.
  const { meadow, patches } = meadowsOf(env, isGrass);
  setAmbientSources(env.scene, {
    seed,
    season: env.season,
    width: width * ts,
    height: height * ts,
    ts,
    pads,
    glints,
    flowers: flowerHeads,
    patches,
    perchOf: (extras) =>
      perchSpots(
        width,
        height,
        ts,
        (x, y) => meadow.grass(x, y) && !meadow.farmland?.(x, y),
        seed,
        undefined,
        extras,
      ),
  });
  return true;
}

/** Whether a piece lies on a cell that is read: it covers the four cells round its spot. */
function coversSeen(
  p: PlacedPiece,
  seen: (x: number, y: number) => boolean,
): boolean {
  return (
    seen(p.x, p.y) ||
    seen(p.x - 1, p.y) ||
    seen(p.x, p.y - 1) ||
    seen(p.x - 1, p.y - 1)
  );
}

/** What `paintGroundPixels` is told by `paintGround`: the sheets and what each cell is. */
interface GroundPlan {
  sheets: Record<GroundSheet, string>;
  pieces: Record<GroundSheet, Set<string>>;
  waterPieces: Record<keyof typeof WATER_SHEETS, Set<string>>;
  isGrass: (x: number, y: number) => boolean;
  isGround: (x: number, y: number) => boolean;
  isPath: (x: number, y: number) => boolean;
  isWater: (x: number, y: number) => boolean;
  snow: boolean;
  wild: boolean;
}

/** All of `paintGround` that lies on the canvas and stays the same from visit to visit. */
function paintGroundPixels(env: MapArtEnv, plan: GroundPlan): void {
  const { width, height, ts } = env;
  const { sheets, pieces, waterPieces, snow, wild } = plan;
  const { isGrass, isGround, isWater } = plan;
  const kind = earthKindOf(env.mapId);
  const own = sheets.earth === glimpseKey(EARTH_SHEETS[kind].earth, env.season);
  // A path over open sand is trodden sand, not a path laid on it (note 147 E4).
  const map = wild ? maps.get(env.mapId) : undefined;
  const isWet = deckWater(map, env);
  const isEarth = (x: number, y: number) => env.tile(x, y) === TILE.earth;
  const sandy = kind === "sand" && own;
  const trodden = sandy
    ? troddenCells(
        width,
        height,
        (x, y) => plan.isPath(x, y) && !isDeck(x, y, plan.isPath, isWet),
        isEarth,
        isGrass,
      )
    : undefined;
  const isTrodden = (x: number, y: number) =>
    x >= 0 && x < width && trodden?.[y * width + x] === 1;
  const roads = wild ? wildEarth(env, plan, isTrodden) : undefined;
  if (roads) earths.set(env.scene, roads);
  const isPath = (x: number, y: number) => !roads && plan.isPath(x, y);
  const allEarth = placeGround(
    width,
    height,
    () => true,
    "earth",
    pieces.earth,
  );
  const path = placeGround(width, height, isPath, "path", pieces.path);
  const grass = placeGround(width, height, isGround, "grass", pieces.grass);
  // A full grass piece hides all of its spot: no earth, lip or shade is drawn under it.
  const hidden = new Set(
    grass
      .filter((p) => p.name.startsWith("full"))
      .map((p) => p.y * (width + 1) + p.x),
  );
  const shows = (p: PlacedPiece) => !hidden.has(p.y * (width + 1) + p.x);
  const earth = allEarth.filter(shows);
  const water = waterPieces.water.has("full")
    ? placeGround(width, height, isWater, "water", waterPieces.water)
    : undefined;
  // The ponds' smoothed outlines (step 12.3), when the water sheet has its edge piece:
  // the tile stepped water and lip pieces are then not drawn for the pond, and the
  // outline is laid over the finished ground below.
  const edgeKey = glimpseSheets(WATER_SHEETS, env.season).water + "edge-bottom";
  const outlined = water !== undefined && waterPieces.water.has("edge-bottom");
  const shapes =
    outlined && !wild ? pondShapes(width, height, ts, isWater) : [];
  const smooth = shapes.length > 0 || (outlined && wild);

  const draw = (
    ctx: CanvasRenderingContext2D,
    placed: readonly PlacedPiece[],
    prefix: string,
    has?: ReadonlySet<string>,
  ) => {
    for (const p of placed) {
      if (has && !has.has(p.name)) continue;
      const source = pieceSource(env, prefix + p.name);
      ctx.drawImage(source, p.x * ts - ts / 2, p.y * ts - ts / 2);
    }
  };
  // The cells some of whose bare ground shows.
  const open4 = (x: number, y: number) =>
    [0, 1].some((dy) =>
      [0, 1].some((dx) => !hidden.has((y + dy) * (width + 1) + x + dx)),
    );
  if (roads) roads.bare(env.ctx, 0, 0, open4);
  else draw(env.ctx, earth, sheets.earth);
  draw(env.ctx, path, sheets.path);
  if (water) {
    if (!smooth)
      draw(env.ctx, water, glimpseSheets(WATER_SHEETS, env.season).water);
  } else stampPlaceholder(env, TILES_KEY, [TILE.water]);

  // The lip (rules `lip`): what lies under the grass shade mask, one step down. RGBA
  // cannot step a ramp, so the export gives the earth and path pre-coloured a step down;
  // they are drawn in the same places on a scratch canvas and cut by the mask.
  const lip = document.createElement("canvas");
  lip.width = width * ts;
  lip.height = height * ts;
  const lctx = lip.getContext("2d")!;
  lctx.imageSmoothingEnabled = false;
  if (roads) roads.lip(lctx, 0, 0, open4);
  else draw(lctx, earth, sheets.earthLip, pieces.earthLip);
  draw(lctx, path, sheets.pathLip, pieces.pathLip);
  if (water && !smooth)
    draw(
      lctx,
      water,
      glimpseSheets(WATER_SHEETS, env.season).waterLip,
      waterPieces.waterLip,
    );
  const mask = document.createElement("canvas");
  mask.width = lip.width;
  mask.height = lip.height;
  const mctx = mask.getContext("2d")!;
  draw(mctx, grass.filter(shows), sheets.shade, pieces.shade);
  lctx.globalCompositeOperation = "destination-in";
  lctx.drawImage(mask, 0, 0);
  env.ctx.drawImage(lip, 0, 0);

  draw(env.ctx, grass, sheets.grass);
  // Note 125 step 2: the field earth's wandering outline where it meets grass (not in
  // winter, where the snow covers both).
  const tufts: Parameters<TuftOn>[] = [];
  if (roads)
    roads.edges(
      env.ctx,
      0,
      0,
      sandy
        ? (side, x, y, tx, ty) => tufts.push([side, x, y, tx, ty])
        : undefined,
    );
  else if (!snow) {
    const lawn = placeGround(width, height, () => true, "grass", pieces.grass);
    const on = (seen: (x: number, y: number) => boolean) => (p: PlacedPiece) =>
      coversSeen(p, seen);
    paintEarthEdges(
      env.ctx,
      width,
      height,
      ts,
      (x, y) => (isGrass(x, y) ? GRASS : isEarth(x, y) ? EARTH : OTHER),
      seedOf(env.mapId + ":earth"),
      {
        earth: (c, seen) => draw(c, allEarth.filter(on(seen)), sheets.earth),
        earthLip: (c, seen) =>
          draw(c, allEarth.filter(on(seen)), sheets.earthLip, pieces.earthLip),
        grass: (c, seen) => draw(c, lawn.filter(on(seen)), sheets.grass),
      },
    );
  }
  if (trodden)
    paintTrodden(
      env.ctx,
      width,
      height,
      ts,
      trodden,
      isEarth,
      commonColours(env, sheets.earth + "full", 3).map(rgbOf),
      seedOf(env.mapId + ":trodden"),
    );
  if (smooth && wild) {
    waters.get(env.scene)?.().paint(env.ctx, 0, 0);
  } else if (smooth) {
    // Open water and unbroken grass over the ponds' neighbourhood, for the outline to
    // pick from; water a tile wider than the pond so the full pieces cover its box.
    const near = (x: number, y: number) => {
      for (let dy = -1; dy <= 1; dy++)
        for (let dx = -1; dx <= 1; dx++)
          if (isWater(x + dx, y + dy)) return true;
      return false;
    };
    const wide = placeGround(width, height, near, "water", waterPieces.water);
    const lawn = placeGround(
      width,
      height,
      (x, y) => isGround(x, y) || isWater(x, y),
      "grass",
      pieces.grass,
    );
    const layer =
      (placed: readonly PlacedPiece[], prefix: string) =>
      (
        c: CanvasRenderingContext2D,
        x0: number,
        y0: number,
        seen: (x: number, y: number) => boolean = () => true,
      ) => {
        for (const p of placed) {
          if (!coversSeen(p, seen)) continue;
          const source = pieceSource(env, prefix + p.name);
          c.drawImage(source, p.x * ts - ts / 2 - x0, p.y * ts - ts / 2 - y0);
        }
      };
    paintPondEdges(
      env.ctx,
      ts,
      shapes,
      isWater,
      texturePixels(env, edgeKey),
      layer(wide, glimpseSheets(WATER_SHEETS, env.season).water),
      layer(lawn, sheets.grass),
    );
  }
  if (smooth && env.season === "winter")
    paintPondIce(
      env.ctx,
      shapes,
      texturePixels(env, edgeKey),
      seedOf(env.mapId),
    );
  grassToner(env, isGrass)?.(env.ctx, 0, 0, width * ts, height * ts);
  if (env.season !== "winter")
    paintPathEdges(env, isWater, path, grass, pieces);
  else if (!wild) rimTrack(env.ctx, width * ts, height * ts);
  const blocked = detailBlocked(env);
  const open = (x: number, y: number) => isGrass(x, y) && !blocked(x, y);
  if (own && kind !== "earth") {
    const objects = layerOf(env, "objects");
    const ground = {
      width,
      height,
      ts,
      mapId: env.mapId,
      winter: env.season === "winter",
      open: (x: number, y: number) =>
        isEarth(x, y) &&
        !blocked(x, y) &&
        !(objects && env.tile(x, y, objects)),
      grass: isGrass,
      shores: (waters.get(env.scene)?.().shores ?? []).map((s) => s.shore),
    };
    const stamps = (family: string) => (name: string) => {
      const key = glimpseKey(`ground-${family}-spring-`, env.season) + name;
      const { textures } = env.scene;
      return textures.exists(key)
        ? (textures.get(key).getSourceImage() as HTMLCanvasElement)
        : undefined;
    };
    if (kind === "sand") {
      const dune = stamps("dune");
      for (const [side, x, y, tx, ty] of tufts) {
        // Three edge cells in four have a tuft.
        const pick = Math.floor(env.rand(tx, ty, 81) * 4);
        const pic = pick < 3 && dune(`edge-${side}${["", "-v2", "-v3"][pick]}`);
        if (pic && !blocked(tx, ty)) env.ctx.drawImage(pic, x, y);
      }
      paintSandDetail(env.ctx, ground, stamps("sand-detail"));
    } else
      paintStoneDetail(
        env.ctx,
        ground,
        stamps("stonefloor-detail"),
        stamps("stonefloor-snow"),
      );
  }
  paintLitter(env, open, plan.isPath);
  paintDrifts(env, open);
}

/** A wild map's roads, trails and other bare ground, on the map grown by its margin. */
interface WildEarth {
  /** The bare ground, and its shaded lip, as if they ran on unbroken. */
  bare: DrawLayer;
  lip: DrawLayer;
  /** The wandering outline against the grass, on a canvas with map pixel (0, 0) at `ox`, `oy`. */
  edges: (
    ctx: CanvasRenderingContext2D,
    ox: number,
    oy: number,
    tuft?: TuftOn,
  ) => void;
  /** The bare ground that runs on past the map's edge, with its outline. */
  strip: PaintWater;
}

/** A layer that can be asked for the pieces of one box of cells. */
type BoxLayer = (...args: [...Parameters<DrawLayer>, box?: TileBox]) => void;

/** Cells across a block of a wild map's outline, painted on its own (note 147 E4). */
const EDGE_BLOCK = 12;

/** The bare ground of the wild map on each scene, for the margin's pass. */
const earths = new WeakMap<Phaser.Scene, WildEarth>();

/**
 * The bare ground of a wild map (note 147 E4). Its `path` cells are a road of the same field
 * earth as Hearthwell's (`wildroad.ts`), its `earth` cells the map's own ground, and both take
 * the one smooth outline against the grass, so a trail runs into a road with no step or seam.
 * In winter the roads are trodden snow, and so, fainter, are the trails of field earth.
 */
function wildEarth(
  env: MapArtEnv,
  plan: GroundPlan,
  isTrodden: (x: number, y: number) => boolean,
): WildEarth {
  const { width, height, ts } = env;
  const { sheets, pieces } = plan;
  const m = marginOf(env) ?? { left: 0, right: 0, top: 0, bottom: 0 };
  const gw = width + m.left + m.right;
  const gh = height + m.top + m.bottom;
  const winter = env.season === "winter";
  const snowy = winter && earthKindOf(env.mapId) === "earth";
  // The woods that close in past the edge stand on grass; open cells run on.
  const objects = layerOf(env, "objects");
  const closed = new Set(
    marginCells(
      width,
      height,
      m,
      (x, y) => {
        const id = env.tile(x, y, objects);
        return id === TILE.tree || id === TILE.wall;
      },
      PATH_END_ROWS,
      runsOnOf(env),
    )
      .filter((c) => c.wood)
      .map((c) => (c.y + m.top) * gw + c.x + m.left),
  );
  const road = new Uint8Array(gw * gh);
  const kinds = new Uint8Array(gw * gh);
  for (let i = 0; i < road.length; i++) {
    const c = marginSource(
      (i % gw) - m.left,
      Math.floor(i / gw) - m.top,
      width,
      height,
    );
    const id = env.tile(c.x, c.y);
    const bare = !closed.has(i) && (id === TILE.earth || id === TILE.path);
    kinds[i] = bare
      ? EARTH
      : plan.isGrass(c.x, c.y) || closed.has(i)
        ? GRASS
        : OTHER;
    if (bare) road[i] = id === TILE.path && !isTrodden(c.x, c.y) ? ROAD : BARE;
  }
  const roadCell = (x: number, y: number) => {
    const gx = x + m.left;
    const gy = y + m.top;
    return gx >= 0 && gy >= 0 && gx < gw && gy < gh
      ? (road[gy * gw + gx] as RoadCell)
      : NO_ROAD;
  };
  const place = (ground: string, set: ReadonlySet<string>) =>
    placeGround(gw, gh, () => true, ground, set).map((p) => ({
      ...p,
      x: p.x - m.left,
      y: p.y - m.top,
    }));
  const layer =
    (
      placed: readonly PlacedPiece[],
      prefix: string,
      has?: ReadonlySet<string>,
    ): BoxLayer =>
    (c, x0, y0, seen = () => true, box) => {
      for (const p of box ? piecesIn(placed, box) : placed) {
        const x = p.x * ts - ts / 2 - x0;
        const y = p.y * ts - ts / 2 - y0;
        if (has && !has.has(p.name)) continue;
        if (!coversSeen(p, seen)) continue;
        c.drawImage(pieceSource(env, prefix + p.name), x, y);
      }
    };
  // `place` gives a piece for every spot, row by row; a box's pieces overhang it by one.
  const piecesIn = (placed: readonly PlacedPiece[], box: TileBox) => {
    const out: PlacedPiece[] = [];
    for (let y = box.y0; y <= box.y1 + 1; y++)
      for (let x = box.x0; x <= box.x1 + 1; x++) {
        const p = placed[(y + m.top) * (gw + 1) + x + m.left];
        if (p) out.push(p);
      }
    return out;
  };
  const whole: TileBox = {
    x0: -m.left,
    y0: -m.top,
    x1: width + m.right - 1,
    y1: height + m.bottom - 1,
  };
  const flat =
    ([r, g, b]: readonly [number, number, number]): BoxLayer =>
    (c, x0, y0, seen = () => true, box = whole) => {
      c.fillStyle = `rgb(${r},${g},${b})`;
      for (let y = box.y0; y <= box.y1; y++)
        for (let x = box.x0; x <= box.x1; x++)
          if (seen(x, y)) c.fillRect(x * ts - x0, y * ts - y0, ts, ts);
    };
  const earthPieces = snowy ? [] : place("earth", pieces.earth);
  const under = layer(earthPieces, sheets.earth);
  const over = roadPicture(env, roadCell, m, snowy);
  const bare: BoxLayer = (c, x0, y0, seen, box) => {
    under(c, x0, y0, seen, box);
    if (over) c.drawImage(over.canvas, over.x - x0, over.y - y0);
  };
  const lip = snowy
    ? flat(SNOW_RIM)
    : layer(earthPieces, sheets.earthLip, pieces.earthLip);
  const lawn = layer(place("grass", pieces.grass), sheets.grass);
  // The outline is worked out on the grown map; its own pixels start at the margin's corner.
  const grown =
    (draw: BoxLayer): DrawFull =>
    (c, seen, box) =>
      draw(
        c,
        -m.left * ts,
        -m.top * ts,
        (x, y) => seen(x + m.left, y + m.top),
        {
          x0: box.x0 - m.left,
          y0: box.y0 - m.top,
          x1: box.x1 - m.left,
          y1: box.y1 - m.top,
        },
      );
  const edges: WildEarth["edges"] = (ctx, ox, oy, tuft) =>
    paintEarthEdges(
      ctx,
      gw,
      gh,
      ts,
      (x, y) => kinds[y * gw + x] as GroundKind,
      seedOf(env.mapId + ":earth"),
      { earth: grown(bare), earthLip: grown(lip), grass: grown(lawn) },
      tuft &&
        ((side, x, y, tx, ty) =>
          tuft(side, x - m.left * ts, y - m.top * ts, tx - m.left, ty - m.top)),
      { ox: ox - m.left * ts, oy: oy - m.top * ts },
      EDGE_BLOCK,
    );
  return {
    bare,
    lip,
    edges,
    strip: (ctx, ox, oy) => {
      const c = document.createElement("canvas");
      c.width = ctx.canvas.width;
      c.height = ctx.canvas.height;
      const cx = c.getContext("2d", { willReadFrequently: true })!;
      bare(cx, -ox, -oy);
      ctx.save();
      ctx.resetTransform();
      for (let i = 0; i < kinds.length; i++) {
        if (kinds[i] !== EARTH) continue;
        const x = ((i % gw) - m.left) * ts + ox;
        const y = (Math.floor(i / gw) - m.top) * ts + oy;
        if (x < 0 || y < 0 || x >= c.width || y >= c.height) continue;
        ctx.drawImage(c, x, y, ts, ts, x, y, ts, ts);
      }
      ctx.restore();
      edges(ctx, ox, oy);
    },
  };
}

/**
 * The roads' pixels over the bare ground of a wild map (with `snowy`, the trails' too), as far
 * as the outline may carry them into the grass beside them. Undefined on a map without any.
 */
function roadPicture(
  env: MapArtEnv,
  cell: (x: number, y: number) => RoadCell,
  m: Margin,
  snowy: boolean,
): { canvas: HTMLCanvasElement; x: number; y: number } | undefined {
  const { width, height, ts } = env;
  const winter = env.season === "winter";
  const prefix = glimpseKey(EARTH_SHEETS.earth.earth, env.season);
  const all = sheetPieces(env, prefix);
  const spots: { x: number; y: number }[] = [];
  let [x0, y0, x1, y1] = [Infinity, Infinity, -Infinity, -Infinity];
  for (let y = -m.top; y < height + m.bottom; y++)
    for (let x = -m.left; x < width + m.right; x++) {
      let near = false;
      for (let dy = -1; dy <= 1 && !near; dy++)
        for (let dx = -1; dx <= 1 && !near; dx++) {
          const kind = cell(x + dx, y + dy);
          near = kind === ROAD || (snowy && kind === BARE);
        }
      if (!near) continue;
      spots.push({ x, y });
      x0 = Math.min(x0, x);
      y0 = Math.min(y0, y);
      x1 = Math.max(x1, x);
      y1 = Math.max(y1, y);
    }
  if (spots.length === 0) return undefined;
  const w = (x1 - x0 + 1) * ts;
  const img = new ImageData(w, (y1 - y0 + 1) * ts);
  const salt = seedOf(env.mapId + ":road");
  const worn = new Map<string, Uint8ClampedArray>();
  const tile = (x: number, y: number) => {
    const name = pickVariant(all, "full", x + 64, y + 64, "earth") ?? "full";
    let d = worn.get(name);
    if (!d) {
      d = texturePixels(env, prefix + name).data;
      for (let i = 0; i < d.length; i += 4)
        d.set(roadTone(d[i]!, d[i + 1]!, d[i + 2]!), i);
      worn.set(name, d);
    }
    return d;
  };
  for (const s of spots) {
    let road = false;
    let bare = false;
    for (let dy = -1; dy <= 1; dy++)
      for (let dx = -1; dx <= 1; dx++) {
        const kind = cell(s.x + dx, s.y + dy);
        road ||= kind === ROAD;
        bare ||= kind === BARE;
      }
    const earth = winter ? undefined : tile(s.x, s.y);
    for (let py = 0; py < ts; py++)
      for (let px = 0; px < ts; px++) {
        const x = s.x * ts + px;
        const y = s.y * ts + py;
        const on = road && (!bare || onRoad(x, y, ts, cell, salt));
        if (!on && !snowy) continue;
        const i = ((y - y0 * ts) * w + x - x0 * ts) * 4;
        if (earth) {
          const j = (py * ts + px) * 4;
          for (let n = 0; n < 3; n++) img.data[i + n] = earth[j + n]!;
        } else img.data.set(snowRoad(x, y, on), i);
        img.data[i + 3] = 255;
      }
  }
  const canvas = document.createElement("canvas");
  canvas.width = w;
  canvas.height = img.height;
  canvas
    .getContext("2d", { willReadFrequently: true })!
    .putImageData(img, 0, 0);
  return { canvas, x: x0 * ts, y: y0 * ts };
}

/** Paints a wild map's water on a canvas whose (0, 0) is map pixel (-`ox`, -`oy`). */
type PaintWater = (
  ctx: CanvasRenderingContext2D,
  ox: number,
  oy: number,
) => void;

/** The wild map's water painter, by scene: the ground's pass makes it, the margin's uses it. */
const waters = new WeakMap<Phaser.Scene, () => WildWater>();

/** A wild map's water: its painter, and what lies at its sea shores. */
interface WildWater {
  paint: PaintWater;
  shores: readonly ShorePicture[];
  surf: readonly SurfChunk[];
}

/**
 * The water a deck may cross: the sea, and on a map with scenery, whose piers, docks and bridges
 * are pictures of their own (note 147 M4), any water.
 */
function deckWater(
  map: ReturnType<typeof maps.get> | undefined,
  env: MapArtEnv,
): (x: number, y: number) => boolean {
  if (map && map.scenery.length > 0)
    return (x, y) => env.tile(x, y) === TILE.water;
  return (x, y) => map !== undefined && waterLookAt(map, x, y) === "sea";
}

/**
 * The water of a wild map (note 147 E1), worked out on the map grown by its margin so a
 * river or the sea runs off the map's edge with no bank across it. A lake and a river get
 * the ponds' outline and, in winter, their ice; the sea and the tiles beside it get open
 * water with no bank, then the shore and its surf (`paintShore`). The river's water and the sea's are
 * one outline, so nothing is drawn between them. A lake frozen today (`lakeice.ts`) keeps
 * its outline, with the painted ice over all of it.
 */
function wildWater(
  env: MapArtEnv,
  isGround: (x: number, y: number) => boolean,
  sheets: Record<GroundSheet, string>,
  pieces: Record<GroundSheet, Set<string>>,
  waterPieces: Record<keyof typeof WATER_SHEETS, Set<string>>,
): WildWater {
  const { width, height, ts } = env;
  const m = marginOf(env) ?? { left: 0, right: 0, top: 0, bottom: 0 };
  const gw = width + m.left + m.right;
  const gh = height + m.top + m.bottom;
  const map = maps.get(env.mapId);
  // Every question about a grown cell is asked of the map cell it continues.
  const cells = <T>(ask: (x: number, y: number) => T): T[] => {
    const out: T[] = [];
    for (let y = 0; y < gh; y++)
      for (let x = 0; x < gw; x++) {
        const c = marginSource(x - m.left, y - m.top, width, height);
        out.push(ask(c.x, c.y));
      }
    return out;
  };
  const near = (flags: readonly boolean[], x: number, y: number) => {
    for (let ny = Math.max(0, y - 1); ny <= Math.min(gh - 1, y + 1); ny++)
      for (let nx = Math.max(0, x - 1); nx <= Math.min(gw - 1, x + 1); nx++)
        if (flags[ny * gw + nx]) return true;
    return false;
  };
  const isPath = (x: number, y: number) => env.tile(x, y) === TILE.path;
  const isSea = (x: number, y: number) => waterLookAt(map, x, y) === "sea";
  // The sea runs on under a pier; its cells are put back as they were.
  const isWet = deckWater(map, env);
  const deck = cells((x, y) => isDeck(x, y, isPath, isWet));
  // Where the pictures are placed they are the planks; else the bare strip is all there is.
  const planked = map.scenery.length > 0;
  const wet = cells((x, y) => env.tile(x, y) === TILE.water).map(
    (v, i) => v || deck[i]!,
  );
  const nearestSea = (x: number, y: number) =>
    [1, 2, 3, 4].some(
      (k) =>
        isSea(x - k, y) ||
        isSea(x + k, y) ||
        isSea(x, y - k) ||
        isSea(x, y + k),
    );
  const sea = cells(
    (x, y) => isSea(x, y) || (isDeck(x, y, isPath, isWet) && nearestSea(x, y)),
  );
  // The bare ground runs into the shore's roads: no grass between those and the water.
  const bare = cells((x, y) => {
    const id = env.tile(x, y);
    return (
      id === TILE.earth ||
      (id === TILE.path && !(planked && isDeck(x, y, isPath, isWet)))
    );
  });
  const lawn = cells(isGround);
  const at = (flags: readonly boolean[]) => (x: number, y: number) =>
    flags[(y + m.top) * gw + x + m.left] === true;
  const nearSea = sea.map((_, i) => near(sea, i % gw, Math.floor(i / gw)));
  const shift = (p: PlacedPiece): PlacedPiece => ({
    ...p,
    x: p.x - m.left,
    y: p.y - m.top,
  });
  const open = placeGround(
    gw,
    gh,
    (x, y) => near(wet, x, y),
    "water",
    waterPieces.water,
  ).map(shift);
  // The grass a bank's rounded corners show, unless bare ground lies beside the water.
  const grass = placeGround(
    gw,
    gh,
    (x, y) => lawn[y * gw + x]! || (wet[y * gw + x]! && !near(bare, x, y)),
    "grass",
    pieces.grass,
  ).map(shift);
  const layer =
    (placed: readonly PlacedPiece[], prefix: string) =>
    (
      c: CanvasRenderingContext2D,
      x0: number,
      y0: number,
      seen: (x: number, y: number) => boolean = () => true,
    ) => {
      for (const p of placed) {
        if (!coversSeen(p, seen)) continue;
        const x = p.x * ts - ts / 2 - x0;
        const y = p.y * ts - ts / 2 - y0;
        if (x <= -ts || y <= -ts || x >= c.canvas.width || y >= c.canvas.height)
          continue;
        c.drawImage(pieceSource(env, prefix + p.name), x, y);
      }
    };
  const shapes = pondShapes(gw, gh, ts, (x, y) => wet[y * gw + x]!).map(
    (s): PondShape => ({
      ...s,
      x0: s.x0 - m.left * ts,
      y0: s.y0 - m.top * ts,
      owns: (x, y) => s.owns(x + m.left, y + m.top),
    }),
  );
  const water = glimpseSheets(WATER_SHEETS, env.season).water;
  const edge = texturePixels(env, water + "edge-bottom");
  const coast = { ox: 0, oy: 0, sea: at(nearSea) };
  const ice = new Map<PondShape, Uint8Array>();
  const shores = seaShores(env, shapes, {
    gw,
    gh,
    shift,
    layer,
    sheets,
    pieces,
    sea: at(sea),
    wet: at(wet),
    grass: at(lawn),
    deck: planked ? () => false : at(deck),
  });
  const decks = deck.flatMap((d, i) =>
    d && !planked
      ? [[(i % gw) - m.left, Math.floor(i / gw) - m.top] as const]
      : [],
  );
  const frozen = frozenOf(env);
  const lakes = new Map<PondShape, LakeIce>();
  if (frozen) {
    const hole = (x: number, y: number) =>
      env.layers.some((l) => isIceLayer(l) && env.tile(x, y, l) === TILE.water);
    const pictures = {
      fill: texturePixels(env, ICE_KEYS.fill),
      edge: texturePixels(env, ICE_KEYS.edge),
      mark: (name: string) =>
        env.scene.textures
          .get(ICE_KEYS.mark + name)
          .getSourceImage() as HTMLCanvasElement,
    };
    for (const shape of shapes) {
      const lake = paintLakeIce(
        shape,
        ts,
        frozen,
        hole,
        pictures,
        env.mapId + ":ice",
      );
      if (lake) lakes.set(shape, lake);
    }
  }
  const unfrozen = shapes.filter((s) => !lakes.has(s));
  const paint: PaintWater = (ctx, ox, oy) => {
    const kept = decks.map(
      ([x, y]) =>
        [ctx.getImageData(x * ts + ox, y * ts + oy, ts, ts), x, y] as const,
    );
    const where = { ...coast, ox, oy };
    paintPondEdges(
      ctx,
      ts,
      shapes,
      at(wet),
      edge,
      layer(open, water),
      layer(grass, sheets.grass),
      where,
    );
    if (env.season === "winter")
      paintPondIce(ctx, unfrozen, edge, seedOf(env.mapId), where, ice);
    for (const l of lakes.values()) ctx.drawImage(l.canvas, l.x + ox, l.y + oy);
    for (const s of shores) drawShore(ctx, s, ox, oy);
    for (const [img, x, y] of kept)
      ctx.putImageData(img, x * ts + ox, y * ts + oy);
  };
  return { paint, shores, surf: shores.flatMap((s) => s.chunks) };
}

/** The sea shores of a wild map's water, painted; none when the sheets are missing. */
function seaShores(
  env: MapArtEnv,
  shapes: readonly PondShape[],
  on: {
    gw: number;
    gh: number;
    shift: (p: PlacedPiece) => PlacedPiece;
    layer: (placed: readonly PlacedPiece[], prefix: string) => DrawLayer;
    sheets: Record<GroundSheet, string>;
    pieces: Record<GroundSheet, Set<string>>;
    sea: (x: number, y: number) => boolean;
    wet: (x: number, y: number) => boolean;
    grass: (x: number, y: number) => boolean;
    deck: (x: number, y: number) => boolean;
  },
): ShorePicture[] {
  const key = (name: string) => glimpseKey(name, env.season);
  const strip = key("ground-shore-spring-");
  const names = [
    "shallows",
    ...Array.from({ length: SURF_FRAMES }, (_, f) => `surf-${f}`),
  ];
  const ready = [
    ...names.map((n) => strip + n),
    ...["sea", "seadeep"].map((n) => key(`ground-${n}-spring-`) + "full"),
    key("ground-sea-detail-spring-") + "swell-a",
  ].every((k) => env.scene.textures.exists(k));
  if (!ready) return [];
  const { gw, gh, shift, layer, sheets, pieces } = on;
  const fill = (prefix: string, cells: ReadonlySet<string>, salt: string) =>
    layer(placeGround(gw, gh, () => true, salt, cells).map(shift), prefix);
  const [shallows, ...surf] = names.map((n) => texturePixels(env, strip + n));
  const seaOf = (name: string) => {
    const prefix = key(`ground-${name}-spring-`);
    return fill(prefix, sheetPieces(env, prefix), "sea");
  };
  return shapes.flatMap((shape) => {
    const shore = shoreOf(shape, env.ts, {
      sea: on.sea,
      river: (x, y) => on.wet(x, y) && !on.sea(x, y),
    });
    if (!shore) return [];
    return paintShore(
      shore,
      env.ts,
      {
        deep: seaOf("seadeep"),
        shallow: seaOf("sea"),
        sand: fill(sheets.earth, pieces.earth, "earth"),
        sandLip: fill(sheets.earthLip, pieces.earthLip, "earth"),
        shallows: shallows!,
        surf,
        swell: (n) =>
          env.scene.textures
            .get(key("ground-sea-detail-spring-") + n)
            .getSourceImage() as HTMLCanvasElement,
      },
      on,
      env.mapId,
    );
  });
}

/** The zone ramp's steps (base, one step down, one step up), one pixel row each. */
const ZONE_KEYS = [
  "ground-zones-spring-base",
  "ground-zones-spring-shade",
  "ground-zones-spring-sunlit",
] as const;
/** The meadow's own tone (step 12.1), a fourth row of the same sheet. */
const MEADOW_TONE_KEY = "ground-zones-spring-meadow";

/** The grass decor stamps' keys, in the rules' order. */
const DECOR_KEYS = GRASS_DECOR_STAMPS.map(
  (f) => "ground-decor-spring-" + f.replace(/\.png$/, ""),
);
/**
 * The meadow flowers' keys (step 12.1), in `MEADOW_FLOWERS` order: the rules' six from
 * the decor sheet, the meadows' own from `ground-meadow-spring`.
 */
const MEADOW_FLOWER_KEYS = MEADOW_FLOWERS.map((f) => {
  const name = f.replace(/\.png$/, "");
  return GRASS_DECOR_STAMPS.includes(f)
    ? "ground-decor-spring-" + name
    : "ground-meadow-spring-" + name;
});
/** The meadow tufts' keys (step 12.1), in `MEADOW_TUFTS` order. */
const MEADOW_TUFT_KEYS = MEADOW_TUFTS.map(
  (f) => "ground-meadow-spring-" + f.replace(/\.png$/, ""),
);

/** A texture's pixels, read through a scratch canvas. */
function texturePixels(env: MapArtEnv, key: string): ImageData {
  const source = env.scene.textures.get(key).getSourceImage() as
    HTMLCanvasElement | HTMLImageElement;
  const c = document.createElement("canvas");
  c.width = source.width;
  c.height = source.height;
  const cx = c.getContext("2d")!;
  cx.drawImage(source, 0, 0);
  return cx.getImageData(0, 0, c.width, c.height);
}

/**
 * Grass tone zones and wildflowers (note 116, note 119 step 10.2), baked into the ground
 * once, after the grass: every pixel `grassZones` marks shade or sunlit that is a colour
 * of the zone ramp moves one step down or up it (the exported `ground-zones-spring`
 * rows, so other colours, the lip, path and water, stay), then the wildflower clumps from
 * `meadowDecor` are drawn over it, final tones (step 11.6: px's clumps thinned to the
 * meadow patches, with the meadows' own; px's sunlit zones thinned by `softenSunlit`).
 * Before those two, the same pixels as `px dualgrid` for the same map id. Skipped piece by piece when the sheets lack it. Returns the zone
 * recolour, so the live soil layer tones the grass fringe it lays over its beds alike.
 */
/** The stone ramp (note 119 step 12.14): a pebble's lit top, body and shaded foot. */
const PEBBLE_TONES = ["#a3967c", "#80715c", "#5c4e40"] as const;

/** The most common opaque colours of a piece's picture, most common first. */
function commonColours(env: MapArtEnv, key: string, n: number): string[] {
  const d = texturePixels(env, key).data;
  const tally = new Map<number, number>();
  for (let i = 0; i < d.length; i += 4) {
    if (d[i + 3] !== 255) continue;
    const c = (d[i]! << 16) | (d[i + 1]! << 8) | d[i + 2]!;
    tally.set(c, (tally.get(c) ?? 0) + 1);
  }
  return [...tally]
    .sort((a, b) => b[1] - a[1])
    .slice(0, n)
    .map(([c]) => "#" + c.toString(16).padStart(6, "0"));
}

/** "#rrggbb" as its three numbers. */
function rgbOf(hex: string): [number, number, number] {
  const n = parseInt(hex.slice(1), 16);
  return [n >> 16, (n >> 8) & 255, n & 255];
}

/**
 * Path edging (note 119 step 12.14): a ragged worn band on the grass beside the path and
 * a sparse scatter of pebbles on and just beside its edge, painted into the ground after
 * the grass tones so they do not recolour it. The path pixels showing and the grass
 * pixels come from the placed pieces on scratch canvases (so the diagonals count), the
 * wear's tones from the path's own pieces, the pebbles from the stone ramp. Water and its
 * neighbouring tiles are left alone. Whole pixels only.
 */
function paintPathEdges(
  env: MapArtEnv,
  isWater: (x: number, y: number) => boolean,
  path: readonly PlacedPiece[],
  grass: readonly PlacedPiece[],
  pieces: Record<GroundSheet, Set<string>>,
): void {
  if (!path.length) return;
  const { width, height, ts } = env;
  const w = width * ts;
  const h = height * ts;
  // Only the path's own spots and their neighbours matter: the wear reaches 3 pixels.
  const near = new Uint8Array((width + 1) * (height + 1));
  for (const p of path)
    for (let y = Math.max(0, p.y - 1); y <= Math.min(height, p.y + 1); y++)
      for (let x = Math.max(0, p.x - 1); x <= Math.min(width, p.x + 1); x++)
        near[y * (width + 1) + x] = 1;
  const alphaOf = (placed: readonly PlacedPiece[], prefix: string) => {
    const m = new Uint8Array(w * h);
    const solid = new Map<string, ImageData>();
    for (const p of placed) {
      if (!near[p.y * (width + 1) + p.x]) continue;
      let d = solid.get(p.name);
      if (!d) solid.set(p.name, (d = texturePixels(env, prefix + p.name)));
      const left = p.x * ts - ts / 2;
      const top = p.y * ts - ts / 2;
      for (let y = Math.max(0, -top); y < Math.min(d.height, h - top); y++)
        for (let x = Math.max(0, -left); x < Math.min(d.width, w - left); x++)
          if (d.data[(y * d.width + x) * 4 + 3])
            m[(top + y) * w + left + x] = 1;
    }
    return m;
  };
  const grassPx = alphaOf(
    grass,
    glimpseSheets(GROUND_SHEETS, env.season).grass,
  );
  const pathPx = alphaOf(path, glimpseSheets(GROUND_SHEETS, env.season).path);
  for (let i = 0; i < pathPx.length; i++) if (grassPx[i]) pathPx[i] = 0;
  const wet = (x: number, y: number) => {
    for (let dy = -1; dy <= 1; dy++)
      for (let dx = -1; dx <= 1; dx++) if (isWater(x + dx, y + dy)) return true;
    return false;
  };
  const edge = pathEdge(width, height, env.mapId, pathPx, grassPx, wet);
  const bulk = commonColours(
    env,
    glimpseSheets(GROUND_SHEETS, env.season).path + "full",
    2,
  );
  const lip = pieces.pathLip.has("full")
    ? commonColours(
        env,
        glimpseSheets(GROUND_SHEETS, env.season).pathLip + "full",
        1,
      )
    : [];
  const tone = [
    bulk[0] ?? "#c77d1c",
    bulk[1] ?? bulk[0] ?? "#995115",
    lip[0] ?? bulk[1] ?? "#995115",
  ];
  const ctx = env.ctx;
  for (const p of edge.wear) {
    ctx.fillStyle =
      tone[p.kind === WEAR_BARE || p.kind === WEAR_FLECK ? p.kind : 2]!;
    ctx.fillRect(p.x, p.y, 1, 1);
  }
  const stone = (b: Pebble) => {
    ctx.fillStyle = PEBBLE_TONES[1];
    ctx.fillRect(b.x, b.y, b.w, b.h);
    ctx.fillStyle = PEBBLE_TONES[0];
    ctx.fillRect(b.x, b.y, 1, 1);
    if (b.h > 1) {
      ctx.fillStyle = PEBBLE_TONES[2];
      ctx.fillRect(b.x, b.y + b.h - 1, b.w, 1);
    }
  };
  for (const b of edge.pebbles) stone(b);
}

function grassToner(
  env: MapArtEnv,
  isGrass: (x: number, y: number) => boolean,
): GrassToner | undefined {
  const { width, height, ts } = env;
  const textures = env.scene.textures;
  let toner: GrassToner | undefined;
  const { meadow, density } = meadowsOf(env, isGrass);
  if (glimpseKeys(ZONE_KEYS, env.season).every((k) => textures.exists(k))) {
    const [base, shade, sunlit] = glimpseKeys(ZONE_KEYS, env.season).map((k) =>
      texturePixels(env, k),
    );
    const tone = textures.exists(glimpseKey(MEADOW_TONE_KEY, env.season))
      ? texturePixels(env, glimpseKey(MEADOW_TONE_KEY, env.season))
      : undefined;
    // A typed open addressing table of base colour to (shade, sunlit, meadow): no Map
    // lookup per pixel (note 128, MC3b). A repeated base colour keeps its last row.
    const lutSize = 1 << Math.max(4, Math.ceil(Math.log2(base!.width * 4)));
    const lutMask = lutSize - 1;
    const lutKeys = new Int32Array(lutSize).fill(-1);
    const lutRows = new Int32Array(lutSize * 3);
    const lutSlot = (rgb: number) => {
      let s = (Math.imul(rgb, 0x9e3779b1) >>> 20) & lutMask;
      while (lutKeys[s] !== -1 && lutKeys[s] !== rgb) s = (s + 1) & lutMask;
      return s;
    };
    for (let i = 0; i < base!.width; i++) {
      const rgb = (d: ImageData) =>
        (d.data[i * 4]! << 16) | (d.data[i * 4 + 1]! << 8) | d.data[i * 4 + 2]!;
      const s = lutSlot(rgb(base!));
      lutKeys[s] = rgb(base!);
      lutRows[s * 3] = rgb(shade!);
      lutRows[s * 3 + 1] = rgb(sunlit!);
      lutRows[s * 3 + 2] = tone ? rgb(tone) : rgb(base!);
    }
    let zones = softenSunlit(
      grassZones(width, height, isGrass, env.mapId),
      width,
      height,
      isGrass,
      env.mapId,
    );
    if (tone) zones = meadowZones(zones, meadow, density, env.mapId);
    const mapW = width * ts;
    const mapH = height * ts;
    const slot = (z: number) =>
      z === ZONE_SHADE ? 0 : z === ZONE_MEADOW ? 2 : 1;
    // Recolour a rectangle of a map sized canvas by the zones under it.
    toner = (c, left, top, w, h) => {
      const x0 = Math.max(0, left);
      const y0 = Math.max(0, top);
      const x1 = Math.min(mapW, left + w);
      const y1 = Math.min(mapH, top + h);
      if (x1 <= x0 || y1 <= y0) return;
      const img = c.getImageData(x0, y0, x1 - x0, y1 - y0);
      const d = img.data;
      for (let y = y0; y < y1; y++)
        for (let x = x0; x < x1; x++) {
          const z = zones[y * mapW + x]!;
          const i = ((y - y0) * (x1 - x0) + (x - x0)) * 4;
          if (z === ZONE_NONE || d[i + 3] !== 255) continue;
          const key = (d[i]! << 16) | (d[i + 1]! << 8) | d[i + 2]!;
          const s = lutSlot(key);
          if (lutKeys[s] === -1) continue;
          const col = lutRows[s * 3 + slot(z)]!;
          d[i] = col >> 16;
          d[i + 1] = (col >> 8) & 255;
          d[i + 2] = col & 255;
        }
      c.putImageData(img, x0, y0);
    };
  }
  return toner;
}

/**
 * The meadows' flowers and tufts (note 119 steps 12.1 and 12.23), drawn into chunks over the
 * ground, not into it: each split into the feet that stay and the heads that sway.
 */
function paintMeadowDecor(
  env: MapArtEnv,
  isGrass: (x: number, y: number) => boolean,
): void {
  const textures = env.scene.textures;
  if (!glimpseKeys(DECOR_KEYS, env.season).every((k) => textures.exists(k)))
    return;
  const { meadow, density } = meadowsOf(env, isGrass);
  const source = (k: string) =>
    textures.get(k).getSourceImage() as HTMLCanvasElement;
  // Step 12.1: the meadows' own flowers and tufts when their sheet is there, else the
  // rules' six alone (the meadow clumps then pick among those).
  const full =
    glimpseKeys(MEADOW_FLOWER_KEYS, env.season).every((k) =>
      textures.exists(k),
    ) &&
    glimpseKeys(MEADOW_TUFT_KEYS, env.season).every((k) => textures.exists(k));
  const flowers = glimpseKeys(
    full ? MEADOW_FLOWER_KEYS : DECOR_KEYS,
    env.season,
  ).map(source);
  const tufts = full
    ? glimpseKeys(MEADOW_TUFT_KEYS, env.season).map(source)
    : [];
  const springSizes = meadowSpring.sizes as Record<string, number[]>;
  const stamps = [
    ...meadowTufts(meadow, env.mapId, tufts, density).map((p) => {
      const st = tufts[p.stamp]!;
      // A summer tuft is taller than the spring one: keep its base where spring's is.
      const lift = tuftLift(
        springSizes[MEADOW_TUFT_KEYS[p.stamp]!]![1]!,
        st.height,
      );
      return { p: { ...p, y: p.y - lift }, st };
    }),
    // No wildflowers on the winter snow (note 120 package 3); the tufts stay.
    ...(env.season === "winter"
      ? []
      : meadowDecor(meadow, env.mapId, flowers, density).map((p) => ({
          p,
          st: flowers[p.stamp]!,
        }))),
  ].sort((a, b) => a.p.y + a.st.height - (b.p.y + b.st.height));
  // Step 12.23: not baked into the ground but drawn into chunks, each split into the
  // feet that stay and the heads that sway in a gust (`Ambient`, `MEADOW_SWAY`).
  const { size, pad } = MEADOW_SWAY;
  const depth = DEPTH.map + env.index * 0.01;
  const heads: AmbientSources["flowers"] = [];
  const chunks = swayChunks(
    stamps.map(({ p, st }) => ({
      x: p.x,
      y: p.y,
      width: st.width,
      height: st.height,
    })),
  );
  for (const c of chunks) {
    const layers = [0, 1].map(() => {
      const tex = mapCanvas(env.scene, size + 2 * pad, size + 2 * pad);
      const cx = tex.getContext();
      cx.imageSmoothingEnabled = false;
      return { tex, cx };
    });
    for (const i of c.items) {
      const { p, st } = stamps[i]!;
      const feet = swayFeet(st.height);
      const x = p.x - c.x + pad;
      const y = p.y - c.y + pad;
      // Heads: every row above the feet; feet: the bottom rows.
      const parts: [CanvasRenderingContext2D, number, number][] = [
        [layers[1]!.cx, 0, st.height - feet],
        [layers[0]!.cx, st.height - feet, feet],
      ];
      for (const [cx, sy, sh] of parts) {
        if (sh <= 0) continue;
        cx.save();
        if (p.flip) {
          cx.translate(x + st.width, 0);
          cx.scale(-1, 1);
          cx.drawImage(st, 0, sy, st.width, sh, 0, y + sy, st.width, sh);
        } else cx.drawImage(st, 0, sy, st.width, sh, x, y + sy, st.width, sh);
        cx.restore();
      }
    }
    layers.forEach(({ tex }, k) => {
      tex.refresh();
      const image = env.add(
        env.scene.add
          .image(c.x - pad, c.y - pad, tex.key)
          .setOrigin(0, 0)
          .setDepth(depth + 0.001 * (k + 1)),
      );
      if (k === 1) heads.push({ image, x: c.x - pad, chunk: c });
    });
  }
  flowerHeads = heads;
}

/** The last painted map's meadow flower heads (step 12.23), for the ambient sources. */
let flowerHeads: AmbientSources["flowers"] = [];

/**
 * What the meadows are seeded from (note 119 step 11.6), read from the map: the edge
 * woods and walls of the objects layer, the water, the tree markers and the soil flag.
 */
/** The fall leaf litter stamps' keys (note 120 package 12); a fall only sheet. */
const LITTER_KEYS = LITTER_STAMPS.map((f) => "ground-litter-fall-" + f);

/** Over how many pixels a river's ice shelf thins out toward the sea. */
const ICE_TAPER_PX = 64;

/** How much of its width the ice keeps at a map pixel: none at the sea, all of it well up the river. */
function iceShare(
  sea: (tx: number, ty: number) => boolean,
  ts: number,
): (x: number, y: number) => number {
  const reach = Math.ceil(ICE_TAPER_PX / ts);
  const near = new Map<string, [number, number][]>();
  return (x, y) => {
    const tx = Math.floor(x / ts);
    const ty = Math.floor(y / ts);
    let cells = near.get(`${tx},${ty}`);
    if (!cells) {
      cells = [];
      for (let cy = ty - reach; cy <= ty + reach; cy++)
        for (let cx = tx - reach; cx <= tx + reach; cx++)
          if (sea(cx, cy)) cells.push([cx * ts, cy * ts]);
      near.set(`${tx},${ty}`, cells);
    }
    let best = ICE_TAPER_PX;
    for (const [cx, cy] of cells)
      best = Math.min(
        best,
        Math.hypot(
          Math.max(cx - x, 0, x - (cx + ts - 1)),
          Math.max(cy - y, 0, y - (cy + ts - 1)),
        ),
      );
    return best / ICE_TAPER_PX;
  };
}

/**
 * Winter pond ice (note 120 W5), baked over the water inside each pond's outline, after
 * the edge pieces: the shelf `pondIce` lays, in the winter water ramp's own steps (water
 * 6 body, 7 rim, 5 cracks), read from the left column of the edge piece's ice rows so
 * the shelf joins the band in the piece.
 */
function paintPondIce(
  ctx: CanvasRenderingContext2D,
  shapes: readonly PondShape[],
  edge: ImageData,
  seed: number,
  coast?: Coast,
  made?: Map<PondShape, Uint8Array>,
): void {
  const at = (row: number) => {
    const i = row * edge.width * 4;
    return [edge.data[i]!, edge.data[i + 1]!, edge.data[i + 2]!];
  };
  // Rows 12, 13 and 14 of the edge piece: water 6, water 7 and water 5.
  const colour = {
    [ICE_BODY]: at(12),
    [ICE_RIM]: at(13),
    [ICE_CRACK]: at(14),
    [ICE_SPECK]: at(13),
  };
  const share = coast && iceShare(coast.sea, 16);
  for (const shape of shapes) {
    const { x0, y0, w, h } = shape;
    const ice =
      made?.get(shape) ?? pondIce(shape.inside, w, h, x0, y0, seed, share);
    made?.set(shape, ice);
    const part = partOn(ctx, shape, coast);
    if (!part) continue;
    const { left, top, out } = part;
    for (let k = 0; k < out.width * out.height; k++) {
      const x = (k % out.width) + part.x;
      const y = Math.floor(k / out.width) + part.y;
      const i = y * w + x;
      const c = colour[ice[i] as keyof typeof colour];
      if (!c) continue;
      // The sea does not freeze.
      if (coast?.sea(Math.floor((x0 + x) / 16), Math.floor((y0 + y) / 16)))
        continue;
      out.data[k * 4] = c[0]!;
      out.data[k * 4 + 1] = c[1]!;
      out.data[k * 4 + 2] = c[2]!;
      out.data[k * 4 + 3] = 255;
    }
    ctx.putImageData(out, left, top);
  }
}

/**
 * Fall leaf litter (note 120 package 12), baked into the ground under the trees and
 * objects; it does not sway. From the map's grown trees as authored (its tree markers):
 * a tree felled since keeps its leaves on the ground (they fell before it), and one
 * planted or grown since drops none until the ground is next painted from the map.
 */
function paintLitter(
  env: MapArtEnv,
  isGrass: (x: number, y: number) => boolean,
  isPath: (x: number, y: number) => boolean,
): void {
  if (env.season !== "fall") return;
  const textures = env.scene.textures;
  if (!LITTER_KEYS.every((k) => textures.exists(k))) return;
  const stamps = LITTER_KEYS.map(
    (k) => textures.get(k).getSourceImage() as HTMLCanvasElement,
  );
  const objects = env.json.layers.find((l) => l.name === "objects");
  const prop = (
    o: { properties?: { name: string; value: unknown }[] },
    n: string,
  ) => o.properties?.find((p) => p.name === n)?.value;
  const trees = (
    env.json.layers.find((l) => l.name === "markers")?.objects ?? []
  )
    .filter(
      (o) =>
        (o.class ?? o.type) === "tree" &&
        ((prop(o, "stage") as number | undefined) ?? 5) >= 5,
    )
    .map((o) => ({
      x: Math.floor(o.x / env.ts),
      y: Math.floor(o.y / env.ts),
      art: treeArtOf(prop(o, "kind") as TreeKind | undefined),
    }));
  const soil = env.json.layers.find((l) => l.name === "soil");
  // Off the objects and the farmland (the soil layer is drawn over the farmland).
  const free = (x: number, y: number) =>
    (!objects || env.tile(x, y, objects) === 0) &&
    (!soil || env.tile(x, y, soil) === 0);
  const placed = leafLitter(
    {
      width: env.width,
      height: env.height,
      ground: (x, y) =>
        (isGrass(x, y) || isPath(x, y) || env.tile(x, y) === TILE.earth) &&
        free(x, y),
      path: isPath,
      trees,
    },
    env.season,
    env.mapId,
    stamps,
  );
  const ctx = env.ctx;
  for (const p of placed) {
    const st = stamps[p.stamp]!;
    if (!p.flip) {
      ctx.drawImage(st, p.x, p.y);
      continue;
    }
    ctx.save();
    ctx.translate(p.x + st.width, p.y);
    ctx.scale(-1, 1);
    ctx.drawImage(st, 0, 0);
    ctx.restore();
  }
}

/**
 * Winter snow drifts (note 120 package 32), baked into the ground over the snow base, under
 * the trees and objects: raised white fields with a wavy blue rim (`snowDrifts`). Off the
 * objects and the water (only grass, path and earth tiles). Tilled beds are live farm state, drawn over the drifts.
 */
function paintDrifts(
  env: MapArtEnv,
  isGrass: (x: number, y: number) => boolean,
): void {
  if (env.season !== "winter") return;
  const objects = env.json.layers.find((l) => l.name === "objects");
  const snowTile = (x: number, y: number) =>
    isGrass(x, y) || (snowCovers(env) && env.tile(x, y) === TILE.earth);
  // A wild map's lone trees stand in the drifts, as the farm's own trees do.
  const wood =
    isWildGround(env.mapId) && hasWoodsArt(env.mapId)
      ? woodCells(env)
      : undefined;
  const lone = (x: number, y: number) =>
    wood !== undefined && env.tile(x, y, objects) === TILE.tree && !wood(x, y);
  const codes = snowDrifts(
    {
      width: env.width,
      height: env.height,
      snow: snowTile,
      ground: (x, y) =>
        snowTile(x, y) &&
        (!objects || env.tile(x, y, objects) === 0 || lone(x, y)),
    },
    env.season,
    env.mapId,
  );
  const w = env.width * env.ts;
  const h = env.height * env.ts;
  if (env.ts !== 16) return;
  const img = env.ctx.getImageData(0, 0, w, h);
  for (let i = 0; i < codes.length; i++) {
    const hsv = DRIFT_HSV[codes[i]!];
    if (!hsv) continue;
    const [r, g, b] = hsvToRgb(...hsv);
    img.data[i * 4] = r;
    img.data[i * 4 + 1] = g;
    img.data[i * 4 + 2] = b;
    img.data[i * 4 + 3] = 255;
  }
  env.ctx.putImageData(img, 0, 0);
}

interface Meadows {
  meadow: MeadowMap;
  patches: ReturnType<typeof meadowPatches>;
  density: Float32Array;
}

/** A layer's meadows, asked for by several steps of its pass. */
const meadowsMade = new WeakMap<MapArtEnv, Meadows>();

function meadowsOf(
  env: MapArtEnv,
  isGrass: (x: number, y: number) => boolean,
): Meadows {
  let made = meadowsMade.get(env);
  if (!made) {
    const meadow = meadowMapOf(env, isGrass);
    const patches = hasMeadows(env.mapId)
      ? meadowPatches(meadow, env.mapId)
      : [];
    const density = meadowDensity(meadow, patches, env.mapId);
    meadowsMade.set(env, (made = { meadow, patches, density }));
  }
  return made;
}

function meadowMapOf(
  env: MapArtEnv,
  isGrass: (x: number, y: number) => boolean,
): MeadowMap {
  const layer = (name: string) => env.json.layers.find((l) => l.name === name);
  const objects = layer("objects");
  const soil = layer("soil");
  const trees = (layer("markers")?.objects ?? [])
    .filter((o) => (o.class ?? o.type) === "tree" || standingTreeOf(o))
    .map((o) => ({
      x: Math.floor(o.x / env.ts),
      y: Math.floor(o.y / env.ts),
    }));
  const object = (x: number, y: number) =>
    objects ? env.tile(x, y, objects) : 0;
  const blocked = detailBlocked(env);
  // The sand rim between a lawn and the sea bears no meadow (note 147 E4).
  const map = isWildGround(env.mapId) ? maps.get(env.mapId) : undefined;
  const bySea = (x: number, y: number) => {
    if (!map) return false;
    for (let dy = -1; dy <= 1; dy++)
      for (let dx = -1; dx <= 1; dx++)
        if (waterLookAt(map, x + dx, y + dy) === "sea") return true;
    return false;
  };
  return {
    width: env.width,
    height: env.height,
    grass: (x, y) =>
      isGrass(x, y) && object(x, y) === 0 && !blocked(x, y) && !bySea(x, y),
    edge: (x, y) => {
      const id = object(x, y);
      return id === TILE.tree || id === TILE.wall;
    },
    water: (x, y) => env.tile(x, y) === TILE.water,
    trees,
    farmland: soil ? (x, y) => env.tile(x, y, soil) !== 0 : undefined,
  };
}

/** One edge wood tree as a depth sorted sprite with its foot shadow, fading as the woods. */
function addWoodTree(env: MapArtEnv, t: WoodTree): void {
  const { ts } = env;
  const textures = env.scene.textures;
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
  // A bird may perch on the crown's top edge (note 119 step 12.18).
  addPerchPicture(env.scene, key, {
    kind: "tree",
    footX,
    footY,
    flip: t.flip,
    sortY: footY - 4,
  });
  const base = trunkBase(tree, key);
  const shadow = env.scene.add
    .image(
      base.x,
      base.y + SHADOW_DROP,
      footShadowKey(env.scene, "tree", tree.displayWidth, {
        x: base.x,
        y: base.y + SHADOW_DROP,
      }),
    )
    .setDepth(DEPTH.decal);
  tree.setData(WOOD_SHADOW_DATA, shadow);
  env.add(shadow);
  env.add(tree);
}

/** The margin drawn past each farm's edge, by scene, while its map is on screen. */
const margins = new WeakMap<Phaser.Scene, Margin>();

/**
 * The woods drawn past the map's edge on this scene (note 119 step 11.8b), in cells, or
 * undefined when none were drawn (other maps and seasons, glimpse art off). The camera
 * lets itself past the map edge by this much.
 */
export function woodMarginOf(scene: Phaser.Scene): Margin | undefined {
  return margins.get(scene);
}

/**
 * The farm's woods past the map edge (note 119 step 11.8b), look only: a canvas under the
 * map layers with the woodland floor on the margin's wood cells and the ground continued
 * on its open ones (the paths leaving the map), and trees on the wood cells by
 * `marginWoodTrees`. Side and south trees are sorted sprites as the edge woods (they fade
 * and shake the same); the trees over the cliff sit under the map layers with their
 * trunks behind the band, so only their canopies show above it. Collision and the map are unchanged: nobody walks there.
 */
function paintMargin(env: MapArtEnv, floor: FloorField, m: Margin): void {
  const { ts, width, height, scene } = env;
  const textures = scene.textures;
  const solid = (x: number, y: number) => {
    const id = env.tile(x, y);
    return id === TILE.tree || id === TILE.wall;
  };
  const runsOn = runsOnOf(env);
  const cells = marginCells(width, height, m, solid, PATH_END_ROWS, runsOn);
  const openCells = new Set(
    cells.filter((c) => !c.wood).map((c) => `${c.x},${c.y}`),
  );
  const floorKey = (x: number, y: number) =>
    glimpseKey(
      FLOOR_KEYS[Math.floor(env.rand(x, y, 66) * FLOOR_KEYS.length)]!,
      env.season,
    );
  // The paths leaving the map, as the farm's own ground draws them: dual grid pieces over
  // the open cells, so a path's sides and its end in the woods are rounded and ragged, not
  // cut square (step 12.21). The open cells are the grass, unshaded, under them.
  const pathSet = sheetPieces(
    env,
    glimpseSheets(GROUND_SHEETS, env.season).path,
  );
  const paths: PlacedPiece[] = [];
  const wild = isWildGround(env.mapId);
  if (pathSet.has("full") && !wild) {
    const gw = width + m.left + m.right;
    const gh = height + m.top + m.bottom;
    const openAt = new Map(cells.map((c) => [`${c.x},${c.y}`, !c.wood]));
    const isPathAt = (gx: number, gy: number) => {
      const x = gx - m.left;
      const y = gy - m.top;
      if (x >= 0 && y >= 0 && x < width && y < height)
        return env.under(x, y) === TILE.path;
      if (!openAt.get(`${x},${y}`)) return false;
      const src = marginSource(x, y, width, height);
      return env.under(src.x, src.y) === TILE.path;
    };
    for (const p of placeGround(gw, gh, isPathAt, "path", pathSet))
      paths.push({ ...p, x: p.x - m.left, y: p.y - m.top });
  }
  const pathPrefix = glimpseSheets(GROUND_SHEETS, env.season).path;
  const bake = bakes.get(scene);
  // Four strips round the map, each a tile over its edge, and no canvas under the map
  // itself: a big wild map's would be the largest texture of all (note 147 E1).
  const strip = (x0: number, y0: number, x1: number, y1: number) => {
    const w = (x1 - x0) * ts;
    const h = (y1 - y0) * ts;
    const texture = mapCanvas(scene, w, h);
    const ctx = texture.getContext();
    ctx.imageSmoothingEnabled = false;
    const name = `${env.layer.name}:${x0},${y0}`;
    const old = bake?.strips.get(name);
    if (old) drawWhole(ctx, old);
    else {
      paintStrip(ctx, x0, y0, x1, y1);
      bake?.strips.set(name, copyCanvas(ctx.canvas));
    }
    texture.refresh();
    env.add(
      scene.add
        .image(x0 * ts, y0 * ts, texture)
        .setOrigin(0)
        .setDepth(DEPTH.map - 1),
    );
  };
  const paintStrip = (
    ctx: CanvasRenderingContext2D,
    x0: number,
    y0: number,
    x1: number,
    y1: number,
  ) => {
    const w = (x1 - x0) * ts;
    const h = (y1 - y0) * ts;
    ctx.translate(-x0 * ts, -y0 * ts);
    for (const c of cells) {
      if (c.x < x0 || c.y < y0 || c.x >= x1 || c.y >= y1) continue;
      // A wild map's lawn may run on over a wide edge, where one piece repeated would show.
      const key =
        c.wood || wild
          ? floorKey(c.x, c.y)
          : glimpseKey(FLOOR_KEYS[0]!, env.season);
      const source = textures.get(key).getSourceImage() as CanvasImageSource;
      ctx.drawImage(source, c.x * ts, c.y * ts, ts, ts);
    }
    for (const p of paths)
      if (p.x >= x0 && p.y >= y0 && p.x <= x1 && p.y <= y1)
        ctx.drawImage(
          pieceSource(env, pathPrefix + p.name),
          p.x * ts - ts / 2,
          p.y * ts - ts / 2,
        );
    if (paths.length > 0 && env.season === "winter") rimTrack(ctx, w, h);
    earths.get(scene)?.strip(ctx, -x0 * ts, -y0 * ts);
    // A wild map's river or sea runs on past the edge.
    waters
      .get(scene)?.()
      .paint(ctx, -x0 * ts, -y0 * ts);
    // The woods floor on the margin's own pixels (the map's are shaded on the map canvas).
    shadeWoodsFloor(
      ctx,
      floor,
      (x0 + m.left) * ts,
      (y0 + m.top) * ts,
      env.season,
      ts,
      (cx, cy) => {
        if (cx >= 0 && cy >= 0 && cx < width && cy < height) return true;
        // The paths and the water leaving the map stay out of the floor, as on the map.
        const src = marginSource(cx, cy, width, height);
        if (runsOn(src.x, src.y)) return true;
        const under = env.under(src.x, src.y);
        if (wild && (under === TILE.path || under === TILE.earth))
          return openCells.has(`${cx},${cy}`);
        if (snowCoversGround(env.season)) return false;
        if (!openCells.has(`${cx},${cy}`)) return false;
        return env.under(src.x, src.y) === TILE.path;
      },
      w,
      h,
    );
  };
  strip(-m.left, -1, 1, height + 1);
  strip(width - 1, -1, width + m.right, height + 1);
  strip(-m.left, -m.top, width + m.right, 1);
  strip(-m.left, height - 1, width + m.right, height + m.bottom);
  trimBakes();
  for (const t of marginWoodTrees(
    width,
    height,
    m,
    solid,
    env.rand,
    4,
    PATH_END_ROWS,
    runsOn,
    woodWeightsOf(env.mapId),
  )) {
    if (openGap(env, t.x, t.y)) continue;
    if (t.y >= 0) {
      addWoodTree(env, t);
      continue;
    }
    // Over the cliff: moved down by the margin's depth so the trunks stand behind the
    // band (under the map layers, whose woodland floor hides them) and only the canopies
    // rise over its top edge, as the band's own woods peek over the lip. No fade (the
    // player is never up there).
    const key = grownArtKey(t.kind, env.season);
    env.add(
      scene.add
        .image((t.x + 0.5) * ts + t.dx, (t.y + 1 + m.top) * ts + t.dy, key)
        .setOrigin(0.5, 1)
        .setFlipX(t.flip)
        .setDepth(DEPTH.map - 0.5 + (t.y + m.top) * 0.01),
    );
  }
  margins.set(scene, m);
}

/** The game object data key a wood tree carries: its trunk base row, for the canopy fade. */
export const WOOD_CANOPY_DATA = "woodCanopyAnchorY";
/** The game object data key of a wood tree's foot shadow, which fades with it. */
export const WOOD_SHADOW_DATA = "woodCanopyShadow";
/** Set on a sprite that fades by its own alpha, not with the trees (the cottage). */
export const FADE_ALONE_DATA = "fadeAlone";
/** Set on a sprite that fades alone: the pictures that take its alpha with it (the cottage's overlays). */
export const FADE_FOLLOW_DATA = "fadeFollow";

/** The grass pieces the woodland floor is made of, darkened. */
export const FLOOR_KEYS = [
  "ground-grass-spring-full",
  ...[2, 3, 4, 5, 6, 7, 8].map((v) => `ground-grass-spring-full-v${v}`),
];
// How dark the woodland floor is: a multiply over the grass, by season (`core/floorshade`).

/** Whether a cell lies in a hedge gap of the standard farm (step 12.8): no tree stands. */
function openGap(env: MapArtEnv, x: number, y: number): boolean {
  return env.mapId === "farm" && inHedgeGap(x, y, env.width);
}

const layerOf = (env: MapArtEnv, name: string) =>
  env.json.layers.find((l) => l.name === name);

/**
 * The woods' cells of the `objects` layer: on a farm every tree cell, on a wild map the
 * masses of them (`woodMasses`; the rest are lone bushes).
 */
function woodCells(env: MapArtEnv): (x: number, y: number) => boolean {
  const objects = hasWildWoods(env.mapId) ? layerOf(env, "objects") : undefined;
  const isTree = (x: number, y: number) =>
    env.tile(x, y, objects) === TILE.tree;
  if (!objects) return isTree;
  const mass = woodMasses(env.width, env.height, isTree);
  return (x, y) =>
    x >= 0 &&
    y >= 0 &&
    x < env.width &&
    y < env.height &&
    mass[y * env.width + x] === 1;
}

/**
 * The margin drawn past the map's edge: every farm's, and a wild map's when woods stand
 * on its border. The Quarry and the cove are closed in by rock and get none.
 */
function marginOf(env: MapArtEnv): Margin | undefined {
  // The village's rivers and roads end at its edge (note 147 W2), so nothing is drawn past it.
  if (env.mapId === "hearthwell") return undefined;
  if (!isWildGround(env.mapId)) return WOOD_MARGIN;
  if (!hasWoodsArt(env.mapId)) return undefined;
  const { width, height } = env;
  const objects = layerOf(env, "objects");
  if (!objects) return undefined;
  const tree = (x: number, y: number) => env.tile(x, y, objects) === TILE.tree;
  for (let x = 0; x < width; x++)
    if (tree(x, 0) || tree(x, height - 1)) return WOOD_MARGIN;
  for (let y = 0; y < height; y++)
    if (tree(0, y) || tree(width - 1, y)) return WOOD_MARGIN;
  return undefined;
}

/**
 * Whether a border cell of a wild map runs on through the margin to its end: water, and the
 * opening a road leaves by (`roadExits`).
 */
function runsOnOf(env: MapArtEnv): (x: number, y: number) => boolean {
  const ground = hasWildWoods(env.mapId) ? layerOf(env, "ground") : undefined;
  if (!ground) return () => false;
  const objects = layerOf(env, "objects");
  const exits = roadExits(
    env.width,
    env.height,
    (x, y) => {
      const id = env.tile(x, y, objects);
      return id === TILE.tree || id === TILE.wall;
    },
    (x, y) => {
      const id = env.tile(x, y, ground);
      return id === TILE.path || id === TILE.earth;
    },
  );
  return (x, y) =>
    env.tile(x, y, ground) === TILE.water || exits.has(`${x},${y}`);
}

/**
 * A lone tree cell of a wild map (note 147 E1): a bush or a young tree by the cell's hash,
 * depth sorted with its foot shadow. Look only: the cell blocks as before.
 */
function addLoneTree(env: MapArtEnv, x: number, y: number): void {
  const { ts, scene } = env;
  const key = loneTreeKey(env, x, y);
  const footX = (x + 0.5) * ts + Math.round(env.rand(x, y, 72) * 4 - 2);
  const footY = (y + 1) * ts - 1;
  const image = scene.add
    .image(footX, footY, key)
    .setOrigin(0.5, 1)
    .setFlipX(env.rand(x, y, 73) < 0.5)
    .setDepth(sortDepth(footY - 4));
  const base = trunkBase(image, key);
  const at = { x: base.x, y: base.y + SHADOW_DROP };
  env.add(
    scene.add
      .image(at.x, at.y, footShadowKey(scene, "stump", undefined, at))
      .setDepth(DEPTH.decal),
  );
  env.add(image);
}

/** Three in four lone trees are bushes, the rest saplings. */
function loneTreeKey(env: MapArtEnv, x: number, y: number): string {
  const look = env.rand(x, y, 71) < 0.75 ? "bush" : "sapling";
  const kind = woodKind(x, y, env.rand, woodWeightsOf(env.mapId));
  return youngArtKey(kind, look, env.season);
}

/**
 * The edge woods (tile id 6) as big depth sorted tree sprites on a thinned, staggered set
 * of cells (`pickWoodTrees`), over a dark woodland floor, on a farm or a wild map
 * (`hasWoodsArt`); a wild map's lone tree cells as bushes and young trees. Only when the
 * sheets gave every key; otherwise it paints nothing, returns false, and the placeholder
 * trees are stamped as before.
 */
function paintWoods(env: MapArtEnv): boolean {
  if (!hasWoodsArt(env.mapId) || !hasGlimpseArt(env.season)) return false;
  const wild = hasWildWoods(env.mapId);
  if (wild && env.layer.name !== "objects") return false;
  const textures = env.scene.textures;
  const weights = woodWeightsOf(env.mapId) ?? WOOD_KIND_WEIGHTS;
  const keys = weights.flatMap(([k]) => [
    grownArtKey(k, env.season),
    ...(wild
      ? [
          youngArtKey(k, "bush", env.season),
          youngArtKey(k, "sapling", env.season),
        ]
      : []),
  ]);
  if (
    ![...keys, ...glimpseKeys(FLOOR_KEYS, env.season)].every((k) =>
      textures.exists(k),
    )
  )
    return false;
  const { ctx, ts } = env;
  const isWood = woodCells(env);
  // The floor: one grass piece per wood cell, shaded with the field by `woodsFloor`.
  let any = false;
  for (let y = 0; y < env.height; y++)
    for (let x = 0; x < env.width; x++) {
      if (!isWood(x, y)) {
        if (wild && env.tile(x, y) === TILE.tree) addLoneTree(env, x, y);
        continue;
      }
      any = true;
      const key = glimpseKey(
        FLOOR_KEYS[Math.floor(env.rand(x, y, 66) * FLOOR_KEYS.length)]!,
        env.season,
      );
      const source = textures.get(key).getSourceImage() as CanvasImageSource;
      ctx.drawImage(source, x * ts, y * ts, ts, ts);
    }
  if (!marginOf(env)) {
    const rock = paintRockMargin(env);
    if (rock) margins.set(env.scene, rock);
  }
  if (!any) return true;
  for (const t of pickWoodTrees(
    env.width,
    env.height,
    isWood,
    env.rand,
    4,
    weights,
  ))
    if (!openGap(env, t.x, t.y)) addWoodTree(env, t);
  const floor = floorFieldOf(env);
  const margin = marginOf(env);
  if (floor && margin) paintMargin(env, floor, margin);
  return true;
}

/**
 * The woods floor's strength (note 125 step 4, K6) over the map and its margin, in pixels
 * of the margin canvas: the map starts at (`ox`, `oy`).
 */
interface FloorField {
  /** The strength in `WOODS_FLOOR.steps` steps, and which cells hold any. */
  steps: Uint8Array;
  cells: Uint8Array;
  w: number;
  h: number;
  ox: number;
  oy: number;
}

/** The woods floor of the map on screen, by scene: made once, read by every layer's pass. */
const floors = new WeakMap<Phaser.Scene, FloorField>();

/**
 * The woods floor of this farm map (made on the first layer that asks), or undefined when
 * the map has no edge woods or their art is missing. The trees are read from the
 * `objects` layer, so the ground layer's pass and the woods' pass get the same floor.
 */
function floorFieldOf(env: MapArtEnv): FloorField | undefined {
  const bake = bakes.get(env.scene);
  const made = floors.get(env.scene) ?? bake?.floor;
  if (made) return made;
  if (!hasWoodsArt(env.mapId) || !hasGlimpseArt(env.season)) return undefined;
  const objects = layerOf(env, "objects");
  if (!objects) return undefined;
  const isWood = hasWildWoods(env.mapId)
    ? woodCells(env)
    : (x: number, y: number) => env.tile(x, y, objects) === TILE.tree;
  const weights = woodWeightsOf(env.mapId) ?? WOOD_KIND_WEIGHTS;
  const keys = weights.map(([k]) => grownArtKey(k, env.season));
  if (!keys.every((k) => env.scene.textures.exists(k))) return undefined;
  const mapTrees = pickWoodTrees(
    env.width,
    env.height,
    isWood,
    env.rand,
    4,
    weights,
  ).filter((t) => !openGap(env, t.x, t.y));
  if (mapTrees.length === 0) return undefined;
  const floor = woodsFloorField(env, isWood, mapTrees);
  floors.set(env.scene, floor);
  if (bake) bake.floor = floor;
  return floor;
}

/** Lay the woods floor on this layer's map canvas (the ground, or the wood cells' floor). */
function shadeMapFloor(env: MapArtEnv): void {
  const floor = floorFieldOf(env);
  if (!floor) return;
  const { ctx, ts } = env;
  const ground = layerOf(env, "ground");
  // The canvas covers only the layer's used cells; its translate says where it starts.
  const t = ctx.getTransform();
  shadeWoodsFloor(
    ctx,
    floor,
    floor.ox - t.e,
    floor.oy - t.f,
    env.season,
    ts,
    (x, y) => {
      // Off the ground layer only a layer's own cells hold a picture yet.
      if (env.layer !== ground && env.tile(x, y) === 0) return true;
      const id = ground ? env.tile(x, y, ground) : env.under(x, y);
      // Water, the winter track and the field earth unless snow covers it, stay out.
      if (id === TILE.water) return true;
      if (id === TILE.path) return true;
      return !snowCovers(env) && id === TILE.earth;
    },
    ctx.canvas.width,
    ctx.canvas.height,
  );
}

function woodsFloorField(
  env: MapArtEnv,
  isWood: (x: number, y: number) => boolean,
  mapTrees: WoodTree[],
): FloorField {
  const m = WOOD_MARGIN;
  const { ts, width, height } = env;
  const objects = hasWildWoods(env.mapId) ? layerOf(env, "objects") : undefined;
  const solid = (x: number, y: number) => {
    const id = env.tile(x, y, objects);
    return id === TILE.tree || id === TILE.wall;
  };
  const woodAt = new Set(
    marginCells(width, height, m, solid, PATH_END_ROWS, runsOnOf(env))
      .filter((c) => c.wood)
      .map((c) => `${c.x},${c.y}`),
  );
  const gw = width + m.left + m.right;
  const gh = height + m.top + m.bottom;
  const mask = woodPixels(gw, gh, ts, (gx, gy) => {
    const x = gx - m.left;
    const y = gy - m.top;
    if (x >= 0 && y >= 0 && x < width && y < height) return isWood(x, y);
    return woodAt.has(`${x},${y}`);
  });
  // The margin's trees as `paintMargin` places them; the ones over the cliff stand on
  // no visible floor.
  const margin = marginWoodTrees(
    width,
    height,
    m,
    solid,
    env.rand,
    4,
    PATH_END_ROWS,
    runsOnOf(env),
    woodWeightsOf(env.mapId),
  ).filter((t) => t.y >= 0 && !openGap(env, t.x, t.y));
  const ox = m.left * ts;
  const oy = m.top * ts;
  const trees = [...mapTrees, ...margin].map((t) =>
    floorTreeOf(env, t, ox, oy),
  );
  const clumps = fieldClumps(env, ox, oy);
  const seed = seedOf(env.mapId + ":woods");
  const field = woodsFloor(gw * ts, gh * ts, mask, trees, seed, clumps);
  const steps = new Uint8Array(field.length);
  const cells = new Uint8Array(gw * gh);
  for (let i = 0, y = 0; y < gh * ts; y++)
    for (let x = 0; x < gw * ts; x++, i++) {
      if (field[i] === 0) continue;
      steps[i] = Math.round(field[i]! * WOODS_FLOOR.steps);
      cells[Math.floor(y / ts) * gw + Math.floor(x / ts)] = 1;
    }
  return { steps, cells, w: gw * ts, h: gh * ts, ox, oy };
}

/** The drawn tree of a `tree-*` scenery marker (the village's trees), if it is one. */
function standingTreeOf(o: TiledObject): TreeArt | undefined {
  if ((o.class ?? o.type) !== "scenery") return undefined;
  const name = o.properties?.find((q) => q.name === "art")?.value;
  return (["oak", "birch", "pine", "yew"] as const).find(
    (art) => name === `tree-${art}`,
  );
}

/**
 * The farm's free standing trees (the `markers` layer's `tree` objects) as clumps of floor
 * trees (note 125 step 6 T3): each clump stands on one shared pool. A tree drawn with
 * no art yet (a kind without a sheet) is left out.
 */
function fieldClumps(env: MapArtEnv, ox: number, oy: number): FloorTree[][] {
  const wild = hasWildWoods(env.mapId);
  const markers = env.json.layers.find((l) => l.name === "markers");
  const placed: { x: number; y: number; tree: FloorTree }[] = [];
  for (const o of markers?.objects ?? []) {
    const standing = standingTreeOf(o);
    if (o.type !== "tree" && !standing) continue;
    const kind = o.properties?.find((q) => q.name === "kind")?.value;
    // A wild map marks seedlings and saplings too: they cast no pool.
    const stage = o.properties?.find((q) => q.name === "stage")?.value;
    if (wild && typeof stage === "number" && stage < 5) continue;
    const art = standing ?? treeArtOf(kind as TreeKind | undefined);
    if (!env.scene.textures.exists(grownArtKey(art, env.season))) continue;
    const tx = Math.floor(o.x / env.ts);
    const ty = Math.floor(o.y / env.ts);
    placed.push({
      x: tx,
      y: ty,
      tree: floorTreeOf(
        env,
        { x: tx, y: ty, kind: art, flip: false, dx: 0, dy: 0 },
        ox,
        oy,
      ),
    });
  }
  return clumpGroups(placed).map((g) => g.map((i) => placed[i]!.tree));
}

/** A wood tree's trunk base and crown width for the floor, as `trunkBase` finds it. */
function floorTreeOf(
  env: MapArtEnv,
  t: WoodTree,
  ox: number,
  oy: number,
): FloorTree {
  const { ts } = env;
  const key = grownArtKey(t.kind, env.season);
  const src = env.scene.textures.get(key).source[0]!;
  const footX = (t.x + 0.5) * ts + t.dx;
  const footY = (t.y + 1) * ts + t.dy;
  const anchor = artAnchor(key);
  let x = footX;
  let y = footY - 1;
  if (anchor) {
    const ax = t.flip ? src.width - 1 - anchor[0] : anchor[0];
    x = footX - src.width / 2 + ax + 0.5;
    y = footY - src.height + anchor[1] + 0.5;
  }
  return { x: x + ox, y: y + oy, crown: src.width };
}

/**
 * Lay the woods floor on a canvas whose (0, 0) is the field's (`left`, `top`): each pixel
 * is multiplied toward the K8 tint of the ground it shows (teal on green grass, the dirt's red
 * brown on earth and path, the violet blue on snow) by the floor's strength. `skip` (in
 * map cells) leaves water or another canvas's pixels alone. `left` and `top` lie on the
 * cell grid; only the cells the floor darkens are read and written.
 */
function shadeWoodsFloor(
  ctx: CanvasRenderingContext2D,
  floor: FloorField,
  left: number,
  top: number,
  season: MapArtEnv["season"],
  ts: number,
  skip: (cx: number, cy: number) => boolean,
  w: number,
  h: number,
): void {
  const snow = snowCoversGround(season);
  const gw = floor.w / ts;
  const gh = floor.h / ts;
  const cols = Math.ceil(w / ts);
  // The floor's first cell on the canvas, and the map's first cell in the floor.
  const [fx, fy] = [left / ts, top / ts];
  const [mx, my] = [floor.ox / ts, floor.oy / ts];
  const dark = (cx: number, cy: number) =>
    cx >= 0 &&
    cx < gw &&
    floor.cells[cy * gw + cx] === 1 &&
    !skip(cx - mx, cy - my);
  for (let row = 0; row < Math.ceil(h / ts); row++) {
    const cy = fy + row;
    if (cy < 0 || cy >= gh) continue;
    for (let col = 0; col < cols; col++) {
      if (!dark(fx + col, cy)) continue;
      const from = col;
      while (col < cols && dark(fx + col, cy)) col++;
      const x0 = from * ts;
      const y0 = row * ts;
      const rw = Math.min(col * ts, w) - x0;
      const rh = Math.min(y0 + ts, h) - y0;
      const img = ctx.getImageData(x0, y0, rw, rh);
      const d = img.data;
      for (let y = 0, i = 0; y < rh; y++) {
        let f = (y0 + y + top) * floor.w + x0 + left;
        for (let x = 0; x < rw; x++, i += 4) {
          const s = floor.steps[f++]!;
          if (s === 0 || d[i + 3] !== 255) continue;
          const kind = snow ? "snow" : d[i + 1]! >= d[i]! ? "grass" : "dirt";
          const to = FLOOR_LUT[kind];
          const at = (s - 1) * 768;
          d[i] = to[at + d[i]!]!;
          d[i + 1] = to[at + 256 + d[i + 1]!]!;
          d[i + 2] = to[at + 512 + d[i + 2]!]!;
        }
      }
      ctx.putImageData(img, x0, y0);
    }
  }
}

/**
 * The floor's tint worked out once: for each kind of ground, each step of strength, each
 * channel and each value of it. A multiply by the tint at the floor's strength: the grass
 * keeps its own grain and saturation, darkening toward the tint's hue.
 */
const FLOOR_LUT = (() => {
  const table = (kind: "grass" | "dirt" | "snow") => {
    const out = new Uint8Array(WOODS_FLOOR.steps * 768);
    for (let s = 1; s <= WOODS_FLOOR.steps; s++) {
      const a = Math.fround(s / WOODS_FLOOR.steps) * FLOOR_ALPHA[kind];
      const rgb = SHADOW_TINTS[kind].rgb;
      for (let c = 0; c < 3; c++)
        for (let v = 0; v < 256; v++)
          out[(s - 1) * 768 + c * 256 + v] = Math.round(
            v * (1 - a + (a * rgb[c]!) / 255),
          );
    }
    return out;
  };
  return { grass: table("grass"), dirt: table("dirt"), snow: table("snow") };
})();
