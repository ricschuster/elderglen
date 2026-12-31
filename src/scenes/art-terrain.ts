import { deepTrees, poolClumps, type PoolSite } from "../core/treeshade";
import { OPEN_WOODS_LAYER } from "../core/map";
import { dropCanvas, flush, newCanvas } from "./canvas-work";
import { tileKey } from "../core/tilekey";
import meadowSpring from "../../art/ground/ground-meadow-spring.json";
import {
  glimpseKey,
  glimpseKeys,
  glimpseSheets,
  hasGlimpseArt,
  snowCoversGround,
} from "../core/artseason";
import { askBytes, cellBytes, type AwayJobs } from "../core/awayjobs";
import { WAIT, drop, finish, type Work } from "../core/work";
import { askAway, away, dropAway } from "./away";
import { paintAway } from "./paint-away";
import type { ArtStore } from "../core/paintart";
import { DRIFT_HSV, hsvToRgb } from "../core/drifts";
import { type FloorTree } from "../core/woodsfloor";
import { pickVariant, placeGround, type PlacedPiece } from "../core/dualgrid";
import type { PondShape } from "../core/pondshape";
import {
  type Coast,
  type DrawLayer,
  paintPondEdgesWork,
  partOn,
} from "./pond-edge";
import {
  addSurf,
  drawShore,
  paintShoreWork,
  SURF_FRAMES,
  type ShorePicture,
  type SurfChunk,
} from "./surf-edge";
import {
  paintSandDetail,
  paintStoneDetail,
  paintTroddenWork,
} from "./ground-detail";
import { isDeck, troddenCells } from "../core/grounddetail";
import { shoreOfWork } from "../core/shore";
import { frozenCells, isIceLayer } from "../core/lakeice";
import { type LakeIce, paintLakeIceWork } from "./lake-ice";
import {
  type DrawFull,
  paintEarthEdgesWork,
  type TileBox,
  type TuftOn,
} from "./earth-edge";
import {
  roadCells,
  TRACK_RIM,
  trackPixel,
  trackRimWork,
} from "../core/wintertrack";
import { EARTH, GRASS, OTHER } from "../core/groundshape";
import { BARE, NO_ROAD, onRoad, ROAD, type RoadCell } from "../core/wildroad";
import {
  ICE_BODY,
  ICE_CRACK,
  ICE_RIM,
  ICE_SPECK,
  pondIceWork,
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
  woodLook,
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
  type PlacedDecor,
  ZONE_NONE,
  ZONE_SHADE,
} from "../core/grasstones";
import {
  MEADOW_FLOWERS,
  MEADOW_TUFTS,
  meadowDecorWork,
  meadowDensityWork,
  meadowPatches,
  meadowTuftsWork,
  tuftLift,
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
import { MATURE_STAGE } from "../core/trees";
import { leafLitter, LITTER_STAMPS } from "../core/litter";
import type { TiledObject, TreeKind } from "../core/map";
import {
  type AmbientSources,
  ensureAmbientTextures,
  setAmbientSources,
  addPerchPicture,
  resetPerchPictures,
} from "./ambient";
import { artAnchor } from "./art-anchors";
import { DEPTH, sortDepth } from "./depth";
import { footShadowKey, SHADOW_DROP, trunkBase } from "./footshadow";
import { setShadowGround } from "./shadows";
import { type GroundClass } from "../core/shadow";
import {
  layerEnv,
  mapCanvas,
  textureOf,
  type MapArtOptions,
  TILE,
  stampPlaceholder,
  type MapArtEnv,
  type MapArtPass,
  TILES_KEY,
} from "./mapart";
import { paintHedges } from "./art-hedge";
import { paintRockMargin } from "./rock-margin";
import {
  addShadeTarget,
  keepUnshaded,
  resetTreeShade,
  tintPixel,
  type FloorField,
  type Patch,
} from "./tree-shade";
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
      resetTreeShade(env.scene);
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
    if (paintGround(env)) return;
    stampPlaceholder(env, TILES_KEY, [
      ...[TILE.grass, TILE.flowers, TILE.path, TILE.water, TILE.earth],
      ...(woods ? [] : [TILE.tree]),
    ]);
    // The woods floor over the wood cells (note 125 step 4).
    if (woods) finish(shadeMapFloorWork(env));
  },
};

/**
 * Paints a map's ground a little at a time, before anyone goes there (note 147 W3), and keeps
 * it: `terrainPass` takes it up from where this got to. `options` are those `drawMapArt`
 * will be given for it.
 */
export function* bakeAheadWork(
  scene: Phaser.Scene,
  options: MapArtOptions,
): Work<void> {
  const index = options.layers.findIndex((l) => l.name === "ground");
  if (index < 0 || !options.outdoors) return;
  // What the painters note down by scene must not touch the map on screen.
  const apart = Object.create(scene) as Phaser.Scene;
  const env = layerEnv(apart, options, index, blank(1, 1));
  const plan = groundPlan(env);
  if (!plan) return;
  yield;
  const bake = bakeOf(env, false);
  yield;
  yield* bakeWork(env, plan, bake);
}

/** Goes on with a map's bake, begun here or by an earlier call, until it is whole. */
function* bakeWork(env: MapArtEnv, plan: GroundPlan, bake: Bake): Work<void> {
  if (!bake.done && !bake.work) {
    const { textures } = env.scene;
    take(bake, yield* paintAway(bake, textures, plainOptions(env)), textures);
  }
  bake.work ??= paintBake(env, plan, bake);
  let now: boolean | void = false;
  while (!bake.done) {
    const step: IteratorResult<void | typeof WAIT, void> | undefined =
      bake.work?.next(now);
    if (!step || step.done) {
      bake.done = true;
      bake.work = undefined;
      dropAway(bake);
      trimBakes();
    }
    now = yield step?.done ? undefined : (step?.value ?? undefined);
  }
}

type Picture = HTMLCanvasElement | ImageBitmap;

/** The options an env was made from, fit to be sent to a worker. */
const plainOptions = (env: MapArtEnv): MapArtOptions => ({
  mapId: env.mapId,
  json: env.json,
  layers: env.layers,
  outdoors: env.outdoors,
  floor: env.floor,
  season: env.season,
  houseTier: env.houseTier,
  hallRestored: env.hallRestored,
  bridge: env.bridge,
  shopStates: env.shopStates,
});

/** A bake as a worker sends it: its pictures by name, and nothing with functions in it. */
export interface Painted {
  ground: ImageBitmap;
  strips: [at: string, picture: ImageBitmap][];
  surf?: { x: number; y: number; frames: ImageBitmap }[];
  floor?: FloorField;
  pools?: Patch[];
  stripPools?: [at: string, pools: Patch[]][];
  meadows?: Omit<Meadows, "meadow">;
  stamps?: { p: PlacedDecor; key: string; bloom?: true }[];
  zones?: Uint8Array;
}

/** Puts a worker's painting in a map's bake. */
function take(
  bake: Bake,
  painted: Painted | undefined,
  textures: Phaser.Textures.TextureManager,
): void {
  if (!painted) return;
  bake.ground = painted.ground;
  bake.strips = new Map(painted.strips);
  bake.surf = painted.surf;
  bake.floor = painted.floor;
  bake.pools = painted.pools;
  bake.stripPools = painted.stripPools && new Map(painted.stripPools);
  bake.meadows = painted.meadows;
  bake.zones = painted.zones;
  bake.stamps = painted.stamps?.map(({ p, key, bloom }) => ({
    p,
    st: textures.get(key).getSourceImage() as HTMLCanvasElement,
    bloom,
  }));
  bake.done = true;
  trimBakes();
}

/** In a worker: paints a map's whole bake at once, from the pictures in `store`. */
export function paintWhole(
  store: ArtStore<ImageBitmap>,
  options: MapArtOptions,
): Painted | undefined {
  const scene = { textures: store } as unknown as Phaser.Scene;
  const index = options.layers.findIndex((l) => l.name === "ground");
  const env = layerEnv(scene, options, index, blank(1, 1));
  const plan = groundPlan(env);
  if (!plan) return undefined;
  const bake: Bake = { done: false, strips: new Map() };
  finish(paintBake(env, plan, bake));
  const picture = (c: Picture) =>
    (c as unknown as OffscreenCanvas).transferToImageBitmap();
  return {
    ground: picture(bake.ground!),
    strips: [...bake.strips].map(([at, c]) => [at, picture(c)]),
    surf: bake.surf?.map(({ x, y, frames }) => ({
      x,
      y,
      frames: picture(frames),
    })),
    floor: bake.floor,
    pools: bake.pools,
    stripPools: bake.stripPools && [...bake.stripPools],
    meadows: bake.meadows && {
      patches: bake.meadows.patches,
      density: bake.meadows.density,
    },
    stamps: bake.stamps?.map(({ p, st, bloom }) => ({
      p,
      key: store.keyOf(st as unknown as ImageBitmap)!,
      bloom,
    })),
    zones: bake.zones,
  };
}

/** All of a map's ground that stays the same from visit to visit, onto canvases of its own. */
function* paintBake(at: MapArtEnv, plan: GroundPlan, bake: Bake): Work<void> {
  const { width, height, ts } = at;
  const scene = Object.create(at.scene) as Phaser.Scene;
  bakes.set(scene, bake);
  const ctx = blank(width * ts, height * ts);
  const env = { ...at, scene, ctx };
  // With time to spare, the workers have all they can do from the start.
  if ((yield) !== true) yield* askAhead(env, plan, bake);
  yield* paintGroundPixels(env, plan);
  yield* shadeMapFloorWork(env);
  bake.ground = ctx.canvas;
  bake.surf = waters.get(scene)?.surf;
  yield* meadowStampsWork(env, plan.isGrass);
  const index = env.layers.findIndex((l) => l.name === "objects");
  if (index < 0) return;
  const woods = layerEnv(scene, env, index, ctx);
  const margin = marginOf(woods);
  if (!margin || !hasWoodsArt(env.mapId) || !hasWoodPictures(woods)) return;
  const floor = yield* floorFieldWork(woods);
  if (floor) yield* paintStripsWork(woods, floor, margin, bake);
}

/** Hands the workers the sums of a bake that only its painting later on will ask for. */
function* askAhead(env: MapArtEnv, plan: GroundPlan, bake: Bake): Work<void> {
  const wild = isWildGround(env.mapId);
  const wet = wild ? wildWet(env) : undefined;
  if (env.season === "winter")
    askAway(bake, "drifts", driftJob(env, openGrass(env, plan.isGrass)));
  yield;
  askAway(bake, "ponds", wet ? wet.job : pondJob(env, plan.isWater));
  yield;
  if (hasZoneArt(env))
    askAway(
      bake,
      "tones",
      toneJob(env, plan.isGrass, yield* meadowsOfWork(env, plan.isGrass)),
    );
  yield;
  yield* floorPartsWork(env, true);
}

/** A blank canvas that is read back often. */
function blank(w: number, h: number): CanvasRenderingContext2D {
  const c = newCanvas(w, h);
  const cx = c.getContext("2d", { willReadFrequently: true })!;
  cx.imageSmoothingEnabled = false;
  return cx;
}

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
  /** The painting still to do, once it was begun, and whether all of it is done. */
  work?: Work<void>;
  done: boolean;
  ground?: Picture;
  strips: Map<string, Picture>;
  floor?: FloorField;
  /** What lies under the floor round the free standing trees, on the ground and the strips. */
  pools?: Patch[];
  stripPools?: Map<string, Patch[]>;
  surf?: readonly SurfChunk[];
  /** The meadows, and their tufts and flowers. */
  meadows?: Omit<Meadows, "meadow"> & { meadow?: MeadowMap };
  stamps?: readonly MeadowStamp[];
  /** The grass tones of a farm, which the live soil layer asks for. */
  zones?: Uint8Array;
}

/** The kept maps by all their pictures are made from, the least recently visited first. */
const kept = new Map<string, Bake>();
/** The bake of the map on each scene. */
const bakes = new WeakMap<Phaser.Scene, Bake>();
/** Room for the kept pictures, in pixels of 4 bytes: Hearthwell and all its neighbours. */
const BAKE_PIXELS = 22_000_000;

/** This map's bake: the kept one, or a new empty one. `here` when the player goes there now. */
function bakeOf(env: MapArtEnv, here = true): Bake {
  const cells = new TextEncoder().encode(JSON.stringify(env.json.layers));
  const key = [
    env.mapId,
    env.season,
    env.houseTier ?? 0,
    env.hallRestored ?? false,
    env.layers.map((l) => l.name).join(","),
    hashBytes(cells),
  ].join("|");
  const bake = kept.get(key) ?? { done: false, strips: new Map() };
  if (here) kept.delete(key);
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
      ((b.floor?.steps.length ?? 0) * 2 + (b.zones?.length ?? 0)) / 4 +
        [b.pools ?? [], ...(b.stripPools?.values() ?? [])]
          .flat()
          .reduce((n, p) => n + p.box.w * p.box.h, 0),
    );
  let total = [...kept.values()].reduce((n, b) => n + size(b), 0);
  for (const [key, b] of kept) {
    if (total <= BAKE_PIXELS || kept.size === 1) return;
    total -= size(b);
    kept.delete(key);
  }
}

function copyCanvas(from: HTMLCanvasElement): HTMLCanvasElement {
  const c = newCanvas(from.width, from.height);
  c.getContext("2d", { willReadFrequently: true })!.drawImage(from, 0, 0);
  return c;
}

/** Draws a kept canvas over the whole of a blank one, whatever its transform. */
function drawWhole(ctx: CanvasRenderingContext2D, from: Picture): void {
  ctx.save();
  ctx.resetTransform();
  ctx.drawImage(from, 0, 0);
  ctx.restore();
}

/**
 * Snow lies on the grass and the field earth on a farm map; on Hearthwell the roads and
 * the square are earth that snow does not cover (note 127 G7), as Stardew's paths. The wild
 * maps' bare ground (note 147) stays open too: sand and stone in their own winter sheets,
 * roads and trails as trodden snow (`wildEarthWork`).
 */
function snowCovers(env: MapArtEnv): boolean {
  return (
    snowCoversGround(env.season) &&
    env.mapId !== "hearthwell" &&
    !isWildGround(env.mapId)
  );
}

/**
 * The cells of a farm's roads in winter (note 147 W3): its paths, and on the Woodland farm,
 * whose roads are field earth, that earth as far as it leads on from a gate. The rest of the
 * field earth lies under the snow (note 120 ruling 4).
 */
const tracks = new WeakMap<MapArtEnv["json"], Uint8Array>();
function farmTrack(env: MapArtEnv): (x: number, y: number) => boolean {
  const { json, width, height } = env;
  let cells = tracks.get(json);
  if (!cells) {
    const ground = layerOf(env, "ground");
    const soil = layerOf(env, "soil");
    cells = roadCells(
      width,
      height,
      (x, y) => env.tile(x, y, ground) === TILE.path,
      (x, y) =>
        env.mapId === "farm-woodland" &&
        env.tile(x, y, ground) === TILE.earth &&
        !(soil && env.tile(x, y, soil)),
    );
    tracks.set(json, cells);
  }
  return (x, y) =>
    x >= 0 && y >= 0 && x < width && y < height && cells[y * width + x] === 1;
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
 * A ground piece's picture. In winter the earth pieces and their lips are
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
  const lip = key.startsWith(sheets.earthLip);
  if (!lip && !key.startsWith(sheets.earth)) return source;
  const hit = TRACK_PIECES.get(key);
  if (hit) return hit;
  const src = source as HTMLCanvasElement;
  const c = newCanvas(src.width, src.height);
  const cx = c.getContext("2d", { willReadFrequently: true })!;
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

/**
 * Rims the winter track on a canvas of `w` by `h` pixels (read from its device origin).
 */
function* rimTrackWork(
  ctx: CanvasRenderingContext2D,
  w: number,
  h: number,
): Work<void> {
  const img = ctx.getImageData(0, 0, w, h);
  yield* trackRimWork(img.data, w, h);
  yield;
  ctx.putImageData(img, 0, 0);
}

/** The dual grid sheets the farm ground is drawn from, by the key prefix of their pieces. */
const GROUND_SHEETS = {
  earth: "ground-earth-spring-",
  grass: "ground-grass-spring-",
  shade: "ground-grass-shade-spring-",
  earthLip: "ground-earth-lip-spring-",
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

const sheetsKnown = new Map<string, ReadonlySet<string>>();

/** A sheet's piece names (the key without its prefix). */
function sheetPieces(env: MapArtEnv, prefix: string): Set<string> {
  // The sheets are loaded once: what was found stays.
  const known = sheetsKnown.get(prefix);
  if (known) return new Set(known);
  const out = new Set<string>();
  for (const key of env.scene.textures.getTextureKeys())
    if (key.startsWith(prefix)) out.add(key.slice(prefix.length));
  if (out.size > 0) sheetsKnown.set(prefix, new Set(out));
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
 * the `ground` layer of an outdoor map, when the sheets gave every piece family. Bottom to top: a field earth piece on every spot (the roads are of it too), the water
 * pieces (the pond with its earth bank, step 10.4; the square placeholder when the water
 * sheet is missing), the lip (the earth and water bank one step down, from the
 * pre-coloured lip sheets, kept only under the grass shade mask), then the grass.
 * Flowers cells are grass ground. Undefined otherwise, so the
 * placeholders are stamped.
 */
function groundPlan(env: MapArtEnv): GroundPlan | undefined {
  if (!hasGlimpseArt(env.season) || !hasGroundArt(env.mapId)) return undefined;
  // A festival's own ground patch is a few cells over this one: it is stamped.
  if (env.layer.name !== "ground") return undefined;
  const { width, height } = env;
  let any = false;
  for (let y = 0; y < height && !any; y++)
    for (let x = 0; x < width && !any; x++) {
      const id = env.tile(x, y);
      any = id === TILE.earth || id === TILE.grass || id === TILE.path;
    }
  if (!any) return undefined;
  const sheets = groundSheetsOf(env);
  const pieces = Object.fromEntries(
    Object.entries(sheets).map(([k, prefix]) => [k, sheetPieces(env, prefix)]),
  ) as Record<GroundSheet, Set<string>>;
  if (!Object.values(pieces).every((p) => p.has("full"))) return undefined;

  const isPath = (x: number, y: number) => env.tile(x, y) === TILE.path;
  const isGrass = (x: number, y: number) => {
    const id = env.tile(x, y);
    return id === TILE.grass || id === TILE.flowers;
  };
  // Winter (note 120 ruling 4): snow covers the field earth, so the snow (grass) pieces are
  // laid over it; the paths are not covered but draw as the pale blue track (note 127 G9).
  const snow = snowCovers(env);
  const track = snow ? farmTrack(env) : undefined;
  const isGround = (x: number, y: number) =>
    isGrass(x, y) || (snow && env.tile(x, y) === TILE.earth && !track!(x, y));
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
  return {
    sheets,
    pieces,
    waterPieces,
    isGrass,
    isGround,
    isPath,
    isWater,
    snow,
    wild: isWildGround(env.mapId),
    lilies: lilies.length === LILY_KEYS.length,
  };
}

/**
 * The ground of `groundPlan`, from its bake, and the sprites and live layers over it. False
 * when there is no plan.
 */
function paintGround(env: MapArtEnv): boolean {
  const plan = groundPlan(env);
  const bake = bakes.get(env.scene);
  if (!plan || !bake) return false;
  const { width, height, ts } = env;
  const { sheets, pieces, waterPieces, isGrass, isWater, lilies } = plan;
  setGroundForShadows(env);
  finish(bakeWork(env, plan, bake));
  drawWhole(env.ctx, bake.ground!);
  if (bake.floor && bake.pools) addPools(env, env.ctx, bake.floor, bake.pools);
  if (bake.surf) addSurf(env, bake.surf);
  const seed = seedOf(env.mapId);
  let pads: AmbientSources["pads"] = [];
  let glints: AmbientSources["glints"] = [];
  if (waterPieces.water.has("full")) {
    if (lilies && padsFloat(env.season)) pads = drawLilies(env, isWater);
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
  blooms.clear();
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
        tones: finish(grassTonerWork(env, isGrass)),
      },
    );
    env.add(layer.image);
    setSoilLayer(env.scene, layer);
  }
  // What the ambient movement needs (step 11.7b): the pads, glints, meadows and perches.
  const { meadow, patches } = finish(meadowsOfWork(env, isGrass));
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
  /** Whether the drawn lily pads are there. */
  lilies: boolean;
}

/** All of `paintGround` that lies on the canvas and stays the same from visit to visit. */
function* paintGroundPixels(env: MapArtEnv, plan: GroundPlan): Work<void> {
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
  // Hearthwell's roads are `earth` cells already, on a map with no margin.
  const roads =
    wild || isFarmMap(env.mapId)
      ? yield* wildEarthWork(env, plan, isTrodden)
      : undefined;
  if (roads) earths.set(env.scene, roads);
  const field = (x: number, y: number) =>
    isGrass(x, y) ? GRASS : isEarth(x, y) ? EARTH : OTHER;
  const hearthJob = () => ({
    width,
    height,
    ts,
    kinds: cellBytes(width, height, field),
    seed: seedOf(env.mapId + ":earth"),
  });
  if ((yield) !== true && !roads && !snow)
    askAway(ownerOf(env), "earth", hearthJob);
  const allEarth = placeGround(
    width,
    height,
    () => true,
    "earth",
    pieces.earth,
  );
  yield;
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
  const ponds =
    outlined && !wild && cellBytes(width, height, isWater).includes(1);
  const smooth = ponds || (outlined && wild);

  const draw = function* (
    ctx: CanvasRenderingContext2D,
    placed: readonly PlacedPiece[],
    prefix: string,
    has?: ReadonlySet<string>,
  ): Work<void> {
    let n = 0;
    for (const p of placed) {
      if ((++n & 63) === 0) {
        flush(ctx);
        yield;
      }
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
  if (roads) yield* banded(roads.bare, env.ctx, env, open4);
  else yield* draw(env.ctx, earth, sheets.earth);
  if (water) {
    if (!smooth)
      yield* draw(
        env.ctx,
        water,
        glimpseSheets(WATER_SHEETS, env.season).water,
      );
  } else stampPlaceholder(env, TILES_KEY, [TILE.water]);

  // The lip (rules `lip`): what lies under the grass shade mask, one step down. RGBA
  // cannot step a ramp, so the export gives the earth and path pre-coloured a step down;
  // they are drawn in the same places on a scratch canvas and cut by the mask.
  const lctx = blank(width * ts, height * ts);
  const lip = lctx.canvas;
  if (roads) yield* banded(roads.lip, lctx, env, open4);
  else yield* draw(lctx, earth, sheets.earthLip, pieces.earthLip);
  if (water && !smooth)
    yield* draw(
      lctx,
      water,
      glimpseSheets(WATER_SHEETS, env.season).waterLip,
      waterPieces.waterLip,
    );
  const mctx = blank(lip.width, lip.height);
  yield* draw(mctx, grass.filter(shows), sheets.shade, pieces.shade);
  // Cut a band at a time on a canvas of the band's size: `destination-in` on the whole
  // canvas costs the whole canvas each time (note 150).
  const BAND = 8 * ts;
  const cut = blank(lip.width, BAND);
  for (let y = 0; y < lip.height; y += BAND) {
    yield;
    const w = lip.width;
    const h = Math.min(BAND, lip.height - y);
    cut.globalCompositeOperation = "copy";
    cut.drawImage(lip, 0, y, w, h, 0, 0, w, h);
    cut.globalCompositeOperation = "destination-in";
    cut.drawImage(mctx.canvas, 0, y, w, h, 0, 0, w, h);
    env.ctx.drawImage(cut.canvas, 0, 0, w, h, 0, y, w, h);
    flush(env.ctx);
  }
  for (const c of [lctx, mctx, cut]) dropCanvas(c.canvas);

  yield* draw(env.ctx, grass, sheets.grass);
  // Note 125 step 2: the field earth's wandering outline where it meets grass (not in
  // winter, where the snow covers both).
  // Dune grass on the shore, and in winter dry grass at the rim of the track (note 147 W3).
  const tufts: Parameters<TuftOn>[] = [];
  const plant: TuftOn | undefined =
    sandy || (env.season === "winter" && kind === "earth")
      ? (...at) => tufts.push(at)
      : undefined;
  if (roads) yield* roads.edges(env.ctx, 0, 0, plant);
  else if (!snow) {
    const lawn = placeGround(width, height, () => true, "grass", pieces.grass);
    // `placeGround` gives a piece for every spot here, row by row.
    const some =
      (placed: readonly PlacedPiece[], prefix: string, has?: Set<string>) =>
      (c: CanvasRenderingContext2D, _: unknown, box: TileBox) => {
        const near: PlacedPiece[] = [];
        for (let y = box.y0; y <= box.y1 + 1; y++)
          for (let x = box.x0; x <= box.x1 + 1; x++)
            near.push(placed[y * (width + 1) + x]!);
        finish(draw(c, near, prefix, has));
      };
    yield* paintEarthEdgesWork(
      env.ctx,
      width,
      height,
      ts,
      away(ownerOf(env), "earth", hearthJob),
      {
        earth: some(allEarth, sheets.earth),
        earthLip: some(allEarth, sheets.earthLip, pieces.earthLip),
        grass: some(lawn, sheets.grass),
      },
      plant,
      undefined,
      EDGE_BLOCK,
    );
  }
  if (trodden)
    yield* paintTroddenWork(
      env.ctx,
      width,
      height,
      ts,
      trodden,
      isEarth,
      commonColours(env, sheets.earth + "full", 3).map(rgbOf),
      seedOf(env.mapId + ":trodden"),
    );
  const wet =
    wild && waterPieces.water.has("full")
      ? yield* wildWaterWork(env, isGround, sheets, pieces, waterPieces)
      : undefined;
  if (wet) waters.set(env.scene, wet);
  const shapes = ponds ? yield* pondShapesAway(env, pondJob(env, isWater)) : [];
  if (smooth && wild) {
    yield* wet!.paint(env.ctx, 0, 0);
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
    const layer = (placed: readonly PlacedPiece[], prefix: string) =>
      function* (
        c: CanvasRenderingContext2D,
        x0: number,
        y0: number,
        seen: (x: number, y: number) => boolean = () => true,
      ): Work<void> {
        let n = 0;
        for (const p of placed) {
          if ((++n & 63) === 0) {
            flush(c);
            yield;
          }
          if (!coversSeen(p, seen)) continue;
          const source = pieceSource(env, prefix + p.name);
          c.drawImage(source, p.x * ts - ts / 2 - x0, p.y * ts - ts / 2 - y0);
        }
      };
    yield* paintPondEdgesWork(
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
    yield* paintPondIceWork(
      env.ctx,
      shapes,
      texturePixels(env, edgeKey),
      seedOf(env.mapId),
    );
  const tone = yield* grassTonerWork(env, isGrass);
  for (let y = 0; tone && y < height; y += 4) {
    yield;
    tone(env.ctx, 0, y * ts, width * ts, 4 * ts);
  }
  if (env.season === "winter")
    yield* rimTrackWork(env.ctx, width * ts, height * ts);
  yield;
  const blocked = detailBlocked(env);
  const open = openGrass(env, isGrass);
  const stamps = (family: string) => (name: string) => {
    const key = glimpseKey(`ground-${family}-spring-`, env.season) + name;
    const { textures } = env.scene;
    return textures.exists(key)
      ? (textures.get(key).getSourceImage() as HTMLCanvasElement)
      : undefined;
  };
  const dune = stamps("dune");
  // Three edge cells in four have a tuft on the shore, one in five at a track.
  const share = sandy ? 0.75 : 0.2;
  for (const [side, x, y, tx, ty] of tufts) {
    const at = env.rand(tx, ty, 81) / share;
    const pic =
      at < 1 && dune(`edge-${side}${["", "-v2", "-v3"][Math.floor(at * 3)]}`);
    if (pic && !blocked(tx, ty)) env.ctx.drawImage(pic, x, y);
  }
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
      shores: (wet?.shores ?? []).map((s) => s.shore),
    };
    if (kind === "sand")
      paintSandDetail(env.ctx, ground, stamps("sand-detail"));
    else
      paintStoneDetail(
        env.ctx,
        ground,
        stamps("stonefloor-detail"),
        stamps("stonefloor-snow"),
      );
  }
  yield;
  paintLitter(env, open, plan.isPath);
  yield;
  yield* paintDriftsWork(env, open);
}

/** Draws a layer over the whole map, a band of cells at a time. */
function* banded(
  layer: BoxLayer,
  ctx: CanvasRenderingContext2D,
  env: MapArtEnv,
  seen: (x: number, y: number) => boolean,
): Work<void> {
  const ROWS = 6;
  for (let y = 0; y < env.height; y += ROWS) {
    yield;
    const box = {
      x0: 0,
      y0: y,
      x1: env.width - 1,
      y1: Math.min(env.height, y + ROWS) - 1,
    };
    layer(ctx, 0, 0, seen, box);
    flush(ctx);
  }
}

/** A wild map's roads, trails and other bare ground, on the map grown by its margin. */
interface WildEarth {
  /** The bare ground, and its shaded lip, as if they ran on unbroken. */
  bare: BoxLayer;
  lip: BoxLayer;
  /** The wandering outline against the grass, on a canvas with map pixel (0, 0) at `ox`, `oy`. */
  edges: (
    ctx: CanvasRenderingContext2D,
    ox: number,
    oy: number,
    tuft?: TuftOn,
  ) => Work<void>;
  /** The bare ground that runs on past the map's edge, with its outline. */
  strip: PaintWater;
}

/** A layer that can be asked for the pieces of one box of cells. */
type BoxLayer = (...args: [...Parameters<DrawLayer>, box?: TileBox]) => void;

/** A canvas laid at map pixel (`x`, `y`), or the part of it over a box of cells and one round it. */
function lay(
  c: CanvasRenderingContext2D,
  from: HTMLCanvasElement,
  x: number,
  y: number,
  x0: number,
  y0: number,
  ts: number,
  box?: TileBox,
): void {
  const left = box ? Math.max(x, (box.x0 - 1) * ts) : x;
  const top = box ? Math.max(y, (box.y0 - 1) * ts) : y;
  const right = box ? (box.x1 + 2) * ts : Infinity;
  const bottom = box ? (box.y1 + 2) * ts : Infinity;
  const w = Math.min(x + from.width, right) - left;
  const h = Math.min(y + from.height, bottom) - top;
  if (w <= 0 || h <= 0) return;
  c.drawImage(from, left - x, top - y, w, h, left - x0, top - y0, w, h);
}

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
function* wildEarthWork(
  env: MapArtEnv,
  plan: GroundPlan,
  isTrodden: (x: number, y: number) => boolean,
): Work<WildEarth> {
  const { width, height, ts } = env;
  const { sheets, pieces } = plan;
  const m = marginOf(env) ?? { left: 0, right: 0, top: 0, bottom: 0 };
  const gw = width + m.left + m.right;
  const gh = height + m.top + m.bottom;
  const winter = env.season === "winter";
  const field = earthKindOf(env.mapId) === "earth";
  const snowy = winter && field;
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
  yield;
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
    const bare =
      !closed.has(i) &&
      (id === TILE.earth || id === TILE.path) &&
      !plan.isGround(c.x, c.y);
    kinds[i] = bare
      ? EARTH
      : plan.isGround(c.x, c.y) || closed.has(i)
        ? GRASS
        : OTHER;
    if (bare) road[i] = id === TILE.path && !isTrodden(c.x, c.y) ? ROAD : BARE;
  }
  const earthJob = () => ({
    width: gw,
    height: gh,
    ts,
    kinds: kinds.slice(),
    seed: seedOf(env.mapId + ":earth"),
  });
  if ((yield) !== true) askAway(ownerOf(env), "earth", earthJob);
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
  yield;
  const earthPieces = snowy ? [] : place("earth", pieces.earth);
  const under = layer(earthPieces, sheets.earth);
  // On field earth out of the snow the roads are the ground itself.
  const over =
    field && !winter
      ? undefined
      : yield* roadPictureWork(env, roadCell, m, snowy);
  const overLip = over && !snowy ? roadLip(env, over) : undefined;
  const bare: BoxLayer = (c, x0, y0, seen, box) => {
    under(c, x0, y0, seen, box);
    if (over) lay(c, over.canvas, over.x, over.y, x0, y0, ts, box);
  };
  const underLip = snowy
    ? flat(TRACK_RIM[0]!)
    : layer(earthPieces, sheets.earthLip, pieces.earthLip);
  const lip: BoxLayer = (c, x0, y0, seen, box) => {
    underLip(c, x0, y0, seen, box);
    if (over && overLip) lay(c, overLip, over.x, over.y, x0, y0, ts, box);
  };
  yield;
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
    paintEarthEdgesWork(
      ctx,
      gw,
      gh,
      ts,
      away(ownerOf(env), "earth", earthJob),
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
    strip: function* (ctx, ox, oy) {
      const c = newCanvas(ctx.canvas.width, ctx.canvas.height);
      const cx = c.getContext("2d", { willReadFrequently: true })!;
      // The strip's own cells, a few rows at a time.
      const x0 = Math.floor(-ox / ts);
      const y0 = Math.floor(-oy / ts);
      const x1 = Math.min(whole.x1, x0 + Math.ceil(c.width / ts) - 1);
      const y1 = Math.min(whole.y1, y0 + Math.ceil(c.height / ts) - 1);
      for (let y = Math.max(whole.y0, y0); y <= y1; y += 6) {
        yield;
        const box = {
          x0: Math.max(whole.x0, x0),
          y0: y,
          x1,
          y1: Math.min(y1, y + 5),
        };
        bare(cx, -ox, -oy, undefined, box);
      }
      yield;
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
      yield* edges(ctx, ox, oy);
      if (winter) yield* rimTrackWork(ctx, c.width, c.height);
    },
  };
}

/**
 * The roads' pixels over the bare ground of a wild map (with `snowy`, the trails' too), as far
 * as the outline may carry them into the grass beside them. Undefined on a map without any.
 */
function* roadPictureWork(
  env: MapArtEnv,
  cell: (x: number, y: number) => RoadCell,
  m: Margin,
  snowy: boolean,
): Work<{ canvas: HTMLCanvasElement; x: number; y: number } | undefined> {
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
  const read = new Map<string, Uint8ClampedArray>();
  const tile = (x: number, y: number) => {
    const name = pickVariant(all, "full", x + 64, y + 64, "earth") ?? "full";
    let d = read.get(name);
    if (!d) read.set(name, (d = texturePixels(env, prefix + name).data));
    return d;
  };
  let n = 0;
  for (const s of spots) {
    if ((++n & 31) === 0) yield;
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
        } else img.data.set(trackPixel(x, y), i);
        img.data[i + 3] = 255;
      }
  }
  const canvas = newCanvas(w, img.height);
  canvas
    .getContext("2d", { willReadFrequently: true })!
    .putImageData(img, 0, 0);
  return { canvas, x: x0 * ts, y: y0 * ts };
}

/** A road picture's shaded lip, where the ground beside the road is sand or stone. */
function roadLip(
  env: MapArtEnv,
  over: { canvas: HTMLCanvasElement },
): HTMLCanvasElement {
  const c = copyCanvas(over.canvas);
  const cx = c.getContext("2d")!;
  cx.globalCompositeOperation = "source-in";
  const [r, g, b] =
    env.season === "winter"
      ? TRACK_RIM[0]!
      : rgbOf(
          commonColours(
            env,
            glimpseKey(EARTH_SHEETS.earth.earthLip, env.season) + "full",
            1,
          )[0]!,
        );
  cx.fillStyle = `rgb(${r},${g},${b})`;
  cx.fillRect(0, 0, c.width, c.height);
  return c;
}

/** Paints a wild map's water on a canvas whose (0, 0) is map pixel (-`ox`, -`oy`). */
type PaintWater = (
  ctx: CanvasRenderingContext2D,
  ox: number,
  oy: number,
) => Work<void>;

/** The wild map's water painter, by scene: the ground's work makes it, the margin's uses it. */
const waters = new WeakMap<Phaser.Scene, WildWater>();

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

/** Which cells of a wild map, grown by its margin, are water, those under a deck too. */
function wildWet(env: MapArtEnv) {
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
  const isPath = (x: number, y: number) => env.tile(x, y) === TILE.path;
  // The sea runs on under a pier; its cells are put back as they were.
  const isWet = deckWater(map, env);
  const deck = cells((x, y) => isDeck(x, y, isPath, isWet));
  const wet = cells((x, y) => env.tile(x, y) === TILE.water).map(
    (v, i) => v || deck[i]!,
  );
  const job = () => ({
    width: gw,
    height: gh,
    ts,
    wet: Uint8Array.from(wet, Number),
  });
  return { m, gw, gh, map, cells, isPath, isWet, deck, wet, job };
}

const pondJob =
  (env: MapArtEnv, isWater: (x: number, y: number) => boolean) => () => ({
    width: env.width,
    height: env.height,
    ts: env.ts,
    wet: cellBytes(env.width, env.height, isWater),
  });

/** `pondShapes`, from a worker when there is time. */
function* pondShapesAway(
  env: MapArtEnv,
  job: () => AwayJobs["ponds"],
): Work<PondShape[]> {
  const ponds = yield* away(ownerOf(env), "ponds", job);
  const { width } = job();
  return ponds.map(({ own, ...shape }) => ({
    ...shape,
    owns: askBytes(own, width),
  }));
}

/** Whose work a painter's is for the workers: the map's bake. */
const ownerOf = (env: MapArtEnv): object => bakes.get(env.scene) ?? env;

/**
 * The water of a wild map (note 147 E1), worked out on the map grown by its margin so a
 * river or the sea runs off the map's edge with no bank across it. A lake and a river get
 * the ponds' outline and, in winter, their ice; the sea and the tiles beside it get open
 * water with no bank, then the shore and its surf (`paintShore`). The river's water and the sea's are
 * one outline, so nothing is drawn between them. A lake frozen today (`lakeice.ts`) keeps
 * its outline, with the painted ice over all of it.
 */
function* wildWaterWork(
  env: MapArtEnv,
  isGround: (x: number, y: number) => boolean,
  sheets: Record<GroundSheet, string>,
  pieces: Record<GroundSheet, Set<string>>,
  waterPieces: Record<keyof typeof WATER_SHEETS, Set<string>>,
): Work<WildWater> {
  const { ts } = env;
  const { m, gw, gh, map, cells, isPath, isWet, deck, wet, job } = wildWet(env);
  const near = (flags: readonly boolean[], x: number, y: number) => {
    for (let ny = Math.max(0, y - 1); ny <= Math.min(gh - 1, y + 1); ny++)
      for (let nx = Math.max(0, x - 1); nx <= Math.min(gw - 1, x + 1); nx++)
        if (flags[ny * gw + nx]) return true;
    return false;
  };
  const isSea = (x: number, y: number) => waterLookAt(map, x, y) === "sea";
  // Where the pictures are placed they are the planks; else the bare strip is all there is.
  const planked = map.scenery.length > 0;
  const nearestSea = (x: number, y: number) =>
    [1, 2, 3, 4].some(
      (k) =>
        isSea(x - k, y) ||
        isSea(x + k, y) ||
        isSea(x, y - k) ||
        isSea(x, y + k),
    );
  yield;
  const sea = cells(
    (x, y) => isSea(x, y) || (isDeck(x, y, isPath, isWet) && nearestSea(x, y)),
  );
  // The bare ground runs into the shore's roads: no grass between those and the water.
  yield;
  const bare = cells((x, y) => {
    const id = env.tile(x, y);
    return (
      id === TILE.earth ||
      (id === TILE.path && !(planked && isDeck(x, y, isPath, isWet)))
    );
  });
  yield;
  const lawn = cells(isGround);
  const at = (flags: readonly boolean[]) => (x: number, y: number) =>
    flags[(y + m.top) * gw + x + m.left] === true;
  yield;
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
  yield;
  // The grass a bank's rounded corners show, unless bare ground lies beside the water.
  const grass = placeGround(
    gw,
    gh,
    (x, y) => lawn[y * gw + x]! || (wet[y * gw + x]! && !near(bare, x, y)),
    "grass",
    pieces.grass,
  ).map(shift);
  const layer = (placed: readonly PlacedPiece[], prefix: string) =>
    function* (
      c: CanvasRenderingContext2D,
      x0: number,
      y0: number,
      seen: (x: number, y: number) => boolean = () => true,
    ): Work<void> {
      let n = 0;
      for (const p of placed) {
        if ((++n & 1023) === 0) yield;
        if (!coversSeen(p, seen)) continue;
        const x = p.x * ts - ts / 2 - x0;
        const y = p.y * ts - ts / 2 - y0;
        if (x <= -ts || y <= -ts || x >= c.canvas.width || y >= c.canvas.height)
          continue;
        c.drawImage(pieceSource(env, prefix + p.name), x, y);
      }
    };
  const shapes = (yield* pondShapesAway(env, job)).map((s): PondShape => ({
    ...s,
    x0: s.x0 - m.left * ts,
    y0: s.y0 - m.top * ts,
    owns: (x, y) => s.owns(x + m.left, y + m.top),
  }));
  const water = glimpseSheets(WATER_SHEETS, env.season).water;
  const edge = texturePixels(env, water + "edge-bottom");
  const coast = { ox: 0, oy: 0, sea: at(nearSea) };
  const ice = new Map<PondShape, Uint8Array>();
  const shores = yield* seaShoresWork(env, shapes, {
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
      const lake = yield* paintLakeIceWork(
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
  const paint: PaintWater = function* (ctx, ox, oy) {
    const kept = decks.map(
      ([x, y]) =>
        [ctx.getImageData(x * ts + ox, y * ts + oy, ts, ts), x, y] as const,
    );
    const where = { ...coast, ox, oy };
    yield* paintPondEdgesWork(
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
      yield* paintPondIceWork(
        ctx,
        unfrozen,
        edge,
        seedOf(env.mapId),
        where,
        ice,
      );
    for (const l of lakes.values()) ctx.drawImage(l.canvas, l.x + ox, l.y + oy);
    for (const s of shores) drawShore(ctx, s, ox, oy);
    for (const [img, x, y] of kept)
      ctx.putImageData(img, x * ts + ox, y * ts + oy);
  };
  return { paint, shores, surf: shores.flatMap((s) => s.chunks) };
}

/** The sea shores of a wild map's water, painted; none when the sheets are missing. */
function* seaShoresWork(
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
): Work<ShorePicture[]> {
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
  const out: ShorePicture[] = [];
  for (const shape of shapes) {
    const shore = yield* shoreOfWork(shape, env.ts, {
      sea: on.sea,
      river: (x, y) => on.wet(x, y) && !on.sea(x, y),
    });
    if (!shore) continue;
    const picture = yield* paintShoreWork(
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
    out.push(picture);
  }
  return out;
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
  const c = newCanvas(source.width, source.height);
  const cx = c.getContext("2d", { willReadFrequently: true })!;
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

const hasZoneArt = (env: MapArtEnv): boolean =>
  glimpseKeys(ZONE_KEYS, env.season).every((k) => env.scene.textures.exists(k));

const toneJob =
  (
    env: MapArtEnv,
    isGrass: (x: number, y: number) => boolean,
    { meadow, density }: Meadows,
  ) =>
  () => {
    const { width, height, mapId } = env;
    const toned = env.scene.textures.exists(
      glimpseKey(MEADOW_TONE_KEY, env.season),
    );
    return {
      width,
      height,
      mapId,
      grass: cellBytes(width, height, isGrass),
      meadow: toned
        ? { grass: cellBytes(width, height, meadow.grass), density }
        : undefined,
    };
  };

/** "#rrggbb" as its three numbers. */
function rgbOf(hex: string): [number, number, number] {
  const n = parseInt(hex.slice(1), 16);
  return [n >> 16, (n >> 8) & 255, n & 255];
}

function* grassTonerWork(
  env: MapArtEnv,
  isGrass: (x: number, y: number) => boolean,
): Work<GrassToner | undefined> {
  const { width, height, ts } = env;
  const textures = env.scene.textures;
  let toner: GrassToner | undefined;
  const made = yield* meadowsOfWork(env, isGrass);
  if (hasZoneArt(env)) {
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
    const bake = bakes.get(env.scene);
    const zones =
      bake?.zones ??
      (yield* away(ownerOf(env), "tones", toneJob(env, isGrass, made)));
    if (bake && isFarmMap(env.mapId)) bake.zones = zones;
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
      drop(d);
    };
  }
  return toner;
}

/**
 * The meadows' flowers and tufts (note 119 steps 12.1 and 12.23), drawn into chunks over the
 * ground, not into it: each split into the feet that stay and the heads that sway.
 */
/** One tuft or flower of a meadow, and its picture. */
interface MeadowStamp {
  p: PlacedDecor;
  st: HTMLCanvasElement;
  /** A flower, not a tuft of grass. */
  bloom?: true;
}

/** Where a map's tufts and flowers stand, in the order they are drawn; kept with its bake. */
function* meadowStampsWork(
  env: MapArtEnv,
  isGrass: (x: number, y: number) => boolean,
): Work<readonly MeadowStamp[]> {
  const bake = bakes.get(env.scene);
  if (bake?.stamps) return bake.stamps;
  const textures = env.scene.textures;
  if (!glimpseKeys(DECOR_KEYS, env.season).every((k) => textures.exists(k)))
    return [];
  const { meadow, density } = yield* meadowsOfWork(env, isGrass);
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
    ...(yield* meadowTuftsWork(meadow, env.mapId, tufts, density)).map((p) => {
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
      : (yield* meadowDecorWork(meadow, env.mapId, flowers, density)).map(
          (p) => ({
            p,
            st: flowers[p.stamp]!,
            bloom: true as const,
          }),
        )),
  ].sort((a, b) => a.p.y + a.st.height - (b.p.y + b.st.height));
  if (bake) bake.stamps = stamps;
  return stamps;
}

function paintMeadowDecor(
  env: MapArtEnv,
  isGrass: (x: number, y: number) => boolean,
): void {
  const stamps = finish(meadowStampsWork(env, isGrass));
  if (stamps.length === 0) return;
  for (const { p, st, bloom } of stamps) {
    if (!bloom) continue;
    for (let y = p.y >> 4; y <= (p.y + st.height - 1) >> 4; y++)
      for (let x = p.x >> 4; x <= (p.x + st.width - 1) >> 4; x++)
        blooms.add(tileKey(x, y));
  }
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

/** The tiles of the last painted map with a meadow flower on them: painted ground, nothing to pick. */
const blooms = new Set<string>();
export const paintedFlowerAt = (x: number, y: number): boolean =>
  blooms.has(tileKey(x, y));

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
function* paintPondIceWork(
  ctx: CanvasRenderingContext2D,
  shapes: readonly PondShape[],
  edge: ImageData,
  seed: number,
  coast?: Coast,
  made?: Map<PondShape, Uint8Array>,
): Work<void> {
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
      made?.get(shape) ??
      (yield* pondIceWork(shape.inside, w, h, x0, y0, seed, share));
    made?.set(shape, ice);
    const part = partOn(ctx, shape, coast);
    if (!part) continue;
    const { left, top, out } = part;
    for (let k = 0; k < out.width * out.height; k++) {
      if ((k & 0xffff) === 0) yield;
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

/** The grass with no detail blocked on it. */
function openGrass(
  env: MapArtEnv,
  isGrass: (x: number, y: number) => boolean,
): (x: number, y: number) => boolean {
  const blocked = detailBlocked(env);
  return (x, y) => isGrass(x, y) && !blocked(x, y);
}

/** Where snow lies, and where a drift may be drawn. */
const driftJob =
  (env: MapArtEnv, isGrass: (x: number, y: number) => boolean) => () => {
    const objects = env.json.layers.find((l) => l.name === "objects");
    const track = snowCovers(env) ? farmTrack(env) : undefined;
    const snowTile = (x: number, y: number) =>
      isGrass(x, y) ||
      (track !== undefined && env.tile(x, y) === TILE.earth && !track(x, y));
    // A wild map's lone trees stand in the drifts, as the farm's own trees do.
    const wood =
      isWildGround(env.mapId) && hasWoodsArt(env.mapId)
        ? woodCells(env)
        : undefined;
    const lone = (x: number, y: number) =>
      wood !== undefined &&
      env.tile(x, y, objects) === TILE.tree &&
      !wood(x, y);
    const { width, height, season, mapId } = env;
    const ground = (x: number, y: number) =>
      snowTile(x, y) &&
      (!objects || env.tile(x, y, objects) === 0 || lone(x, y));
    return {
      width,
      height,
      season,
      mapId,
      snow: cellBytes(width, height, snowTile),
      ground: cellBytes(width, height, ground),
    };
  };

/**
 * Winter snow drifts (note 120 package 32), baked into the ground over the snow base, under
 * the trees and objects: raised white fields, softly shaded at the foot (`snowDrifts`). Off the
 * objects and the water (only grass, path and earth tiles). Tilled beds are live farm state, drawn over the drifts.
 */
function* paintDriftsWork(
  env: MapArtEnv,
  isGrass: (x: number, y: number) => boolean,
): Work<void> {
  if (env.season !== "winter") return;
  const codes = yield* away(ownerOf(env), "drifts", driftJob(env, isGrass));
  const w = env.width * env.ts;
  const h = env.height * env.ts;
  if (env.ts !== 16) return;
  const img = env.ctx.getImageData(0, 0, w, h);
  for (let i = 0; i < codes.length; i++) {
    if ((i & 0x1ffff) === 0) yield;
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

function* meadowsOfWork(
  env: MapArtEnv,
  isGrass: (x: number, y: number) => boolean,
): Work<Meadows> {
  const bake = bakes.get(env.scene);
  const kept = bake?.meadows;
  // One from a worker comes without its map, which cannot be sent.
  if (kept)
    return { ...kept, meadow: (kept.meadow ??= meadowMapOf(env, isGrass)) };
  let made = meadowsMade.get(env);
  if (!made) {
    const meadow = meadowMapOf(env, isGrass);
    const patches = hasMeadows(env.mapId)
      ? meadowPatches(meadow, env.mapId)
      : [];
    const density = yield* meadowDensityWork(meadow, patches, env.mapId);
    meadowsMade.set(env, (made = { meadow, patches, density }));
    if (bake) bake.meadows = made;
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
  // The opened woods (note 165) are a wood's floor still: no meadow there or round its trees.
  const open = layer(OPEN_WOODS_LAYER);
  const opened = (x: number, y: number) =>
    open !== undefined && env.tile(x, y, open) === 1;
  const trees = (layer("markers")?.objects ?? [])
    .filter((o) => (o.class ?? o.type) === "tree" || standingTreeOf(o))
    .map((o) => ({
      x: Math.floor(o.x / env.ts),
      y: Math.floor(o.y / env.ts),
    }))
    .filter((t) => !opened(t.x, t.y));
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
      isGrass(x, y) &&
      object(x, y) === 0 &&
      !opened(x, y) &&
      !blocked(x, y) &&
      !bySea(x, y),
    edge: (x, y) => {
      const id = object(x, y);
      return id === TILE.tree || id === TILE.wall || opened(x, y);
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
 * Four strips round the map, each a tile over its edge, and no canvas under the map itself:
 * a big wild map's would be the largest texture of all (note 147 E1). In cells: x0, y0, x1, y1.
 */
const marginStrips = (width: number, height: number, m: Margin) =>
  [
    [-m.left, -1, 1, height + 1],
    [width - 1, -1, width + m.right, height + 1],
    [-m.left, -m.top, width + m.right, 1],
    [-m.left, height - 1, width + m.right, height + m.bottom],
  ] as const;

/** The ground past the map's edge, a canvas for each of `marginStrips`, kept with the bake. */
function* paintStripsWork(
  env: MapArtEnv,
  floor: FloorField,
  m: Margin,
  bake: Bake,
): Work<void> {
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
  const wild = isWildGround(env.mapId);
  for (const [x0, y0, x1, y1] of marginStrips(width, height, m)) {
    yield;
    const w = (x1 - x0) * ts;
    const h = (y1 - y0) * ts;
    const ctx = blank(w, h);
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
    // The roads leaving the map, with their outline.
    const earth = earths.get(scene);
    if (earth) yield* earth.strip(ctx, -x0 * ts, -y0 * ts);
    // A wild map's river or sea runs on past the edge.
    const water = waters.get(scene);
    if (water) yield* water.paint(ctx, -x0 * ts, -y0 * ts);
    // The woods floor on the margin's own pixels (the map's are shaded on the map canvas).
    const skip = (cx: number, cy: number) => {
      if (cx >= 0 && cy >= 0 && cx < width && cy < height) return true;
      // The paths and the water leaving the map stay out of the floor, as on the map.
      const src = marginSource(cx, cy, width, height);
      if (runsOn(src.x, src.y)) return true;
      const under = env.under(src.x, src.y);
      return (
        (under === TILE.path || under === TILE.earth) &&
        openCells.has(`${cx},${cy}`)
      );
    };
    const [left, top] = [(x0 + m.left) * ts, (y0 + m.top) * ts];
    (bake.stripPools ??= new Map()).set(
      `${x0},${y0}`,
      keepUnshaded(ctx, floor, left, top, ts, skip, w, h),
    );
    yield* shadeWoodsFloorWork(
      ctx,
      floor,
      left,
      top,
      env.season,
      ts,
      skip,
      w,
      h,
    );
    bake.strips.set(`${x0},${y0}`, ctx.canvas);
  }
}

/**
 * The farm's woods past the map edge (note 119 step 11.8b), look only: a canvas under the
 * map layers with the woodland floor on the margin's wood cells and the ground continued
 * on its open ones (the paths leaving the map), and trees on the wood cells by
 * `marginWoodTrees`. Side and south trees are sorted sprites as the edge woods (they fade
 * and shake the same); the trees over the cliff sit under the map layers with their
 * trunks behind the band, so only their canopies show above it. Collision and the map are unchanged: nobody walks there.
 */
function paintMargin(env: MapArtEnv, m: Margin, bake: Bake): void {
  const { ts, width, height, scene } = env;
  const solid = (x: number, y: number) => {
    const id = env.tile(x, y);
    return id === TILE.tree || id === TILE.wall;
  };
  const runsOn = runsOnOf(env);
  for (const [x0, y0, x1, y1] of marginStrips(width, height, m)) {
    const w = (x1 - x0) * ts;
    const h = (y1 - y0) * ts;
    const texture = mapCanvas(scene, w, h);
    const ctx = texture.getContext();
    ctx.imageSmoothingEnabled = false;
    drawWhole(ctx, bake.strips.get(`${x0},${y0}`)!);
    texture.refresh();
    const pools = bake.stripPools?.get(`${x0},${y0}`);
    if (bake.floor && pools)
      addShadeTarget(scene, {
        texture,
        floor: bake.floor,
        left: (x0 + m.left) * ts,
        top: (y0 + m.top) * ts,
        snow: snowCoversGround(env.season),
        patches: pools,
      });
    env.add(
      scene.add
        .image(x0 * ts, y0 * ts, texture)
        .setOrigin(0)
        .setDepth(DEPTH.map - 1),
    );
  }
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
  const was = wasWoodCells(env);
  return (x, y) => isTree(x, y) && was(x, y);
}

/**
 * A wild map's woods as they were before their inner cells were opened (note 165): what the
 * drawn trees are picked on, so the wall left standing is drawn as before.
 */
function wasWoodCells(env: MapArtEnv): (x: number, y: number) => boolean {
  const objects = layerOf(env, "objects");
  const open = layerOf(env, OPEN_WOODS_LAYER);
  const isTree = (x: number, y: number) =>
    env.tile(x, y, objects) === TILE.tree ||
    (open !== undefined && env.tile(x, y, open) === 1);
  const mass = woodMasses(env.width, env.height, isTree);
  return (x, y) =>
    x >= 0 &&
    y >= 0 &&
    x < env.width &&
    y < env.height &&
    mass[y * env.width + x] === 1;
}

/** The trees drawn on the standing woods cells. */
function woodTreesOf(
  env: MapArtEnv,
  isWood: (x: number, y: number) => boolean,
  weights: typeof WOOD_KIND_WEIGHTS,
): WoodTree[] {
  const on = hasWildWoods(env.mapId) ? wasWoodCells(env) : isWood;
  return pickWoodTrees(env.width, env.height, on, env.rand, 4, weights).filter(
    (t) => isWood(t.x, t.y),
  );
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
 * Whether a border cell of a map runs on through the margin to its end: water, and the
 * opening a road leaves by (`roadExits`).
 */
function runsOnOf(env: MapArtEnv): (x: number, y: number) => boolean {
  const ground = layerOf(env, "ground");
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
  env.add(image.setData(LONE_TREE_DATA, true));
}

/** The game object data key a lone tree of a wild map carries, so it rustles (note 163). */
export const LONE_TREE_DATA = "loneTree";

/** Three in four lone trees are bushes, the rest saplings. */
function loneTreeKey(env: MapArtEnv, x: number, y: number): string {
  const look = env.rand(x, y, 71) < 0.75 ? "bush" : "sapling";
  const kind = woodKind(x, y, env.rand, woodWeightsOf(env.mapId));
  return youngArtKey(kind, look, env.season);
}

/** Whether the sheets gave every picture this map's woods need. */
function hasWoodPictures(env: MapArtEnv): boolean {
  const wild = hasWildWoods(env.mapId);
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
  return [...keys, ...glimpseKeys(FLOOR_KEYS, env.season)].every((k) =>
    textures.exists(k),
  );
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
  if (!hasWoodPictures(env)) return false;
  const textures = env.scene.textures;
  const weights = woodWeightsOf(env.mapId) ?? WOOD_KIND_WEIGHTS;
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
  for (const t of woodTreesOf(env, isWood, weights))
    if (!openGap(env, t.x, t.y)) addWoodTree(env, t);
  const margin = marginOf(env);
  const bake = bakes.get(env.scene);
  if (margin && bake && bake.strips.size > 0) paintMargin(env, margin, bake);
  return true;
}

/** The woods floor of the map on screen, by scene: made once, read by every layer's pass. */
const floors = new WeakMap<Phaser.Scene, FloorField>();

/**
 * The woods floor of this farm map (made on the first layer that asks), or undefined when
 * the map has no edge woods or their art is missing. The trees are read from the
 * `objects` layer, so the ground layer's pass and the woods' pass get the same floor.
 */
function* floorFieldWork(env: MapArtEnv): Work<FloorField | undefined> {
  return yield* floorPartsWork(env, false);
}

/** `floorFieldWork`, or with `ask` only the asking of the workers for it. */
function* floorPartsWork(
  env: MapArtEnv,
  ask: boolean,
): Work<FloorField | undefined> {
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
  const mapTrees = woodTreesOf(env, isWood, weights).filter(
    (t) => !openGap(env, t.x, t.y),
  );
  if (mapTrees.length === 0) return undefined;
  const floor = yield* woodsFloorFieldWork(env, isWood, mapTrees, ask);
  if (!floor) return undefined;
  floors.set(env.scene, floor);
  if (bake) bake.floor = floor;
  return floor;
}

/** Lay the woods floor on this layer's map canvas (the ground, or the wood cells' floor). */
function* shadeMapFloorWork(env: MapArtEnv): Work<void> {
  const floor = yield* floorFieldWork(env);
  if (!floor) return;
  const { ctx, ts } = env;
  const ground = layerOf(env, "ground");
  const track = snowCovers(env) ? farmTrack(env) : undefined;
  // The canvas covers only the layer's used cells; its translate says where it starts.
  const t = ctx.getTransform();
  const skip = (x: number, y: number) => {
    // Off the ground layer only a layer's own cells hold a picture yet.
    if (env.layer !== ground && env.tile(x, y) === 0) return true;
    const id = ground ? env.tile(x, y, ground) : env.under(x, y);
    // Water, the winter track and the field earth unless snow covers it, stay out.
    if (id === TILE.water) return true;
    if (id === TILE.path) return true;
    return id === TILE.earth && (!track || track(x, y));
  };
  const [left, top] = [floor.ox - t.e, floor.oy - t.f];
  const { width: w, height: h } = ctx.canvas;
  // The bake's canvas keeps them for later; a layer on screen uses them at once.
  const pools = keepUnshaded(ctx, floor, left, top, ts, skip, w, h);
  yield* shadeWoodsFloorWork(ctx, floor, left, top, env.season, ts, skip, w, h);
  const bake = bakes.get(env.scene);
  if (textureOf(ctx.canvas)) addPools(env, ctx, floor, pools);
  else if (bake) bake.pools = pools;
}

/** Names a layer's canvas on screen as one whose tree shade follows the trees (note 164). */
function addPools(
  env: MapArtEnv,
  ctx: CanvasRenderingContext2D,
  floor: FloorField,
  patches: Patch[],
): void {
  const texture = textureOf(ctx.canvas);
  if (!texture) return;
  const t = ctx.getTransform();
  addShadeTarget(env.scene, {
    texture,
    floor,
    left: floor.ox - t.e,
    top: floor.oy - t.f,
    snow: snowCoversGround(env.season),
    patches,
  });
}

function* woodsFloorFieldWork(
  env: MapArtEnv,
  isWood: (x: number, y: number) => boolean,
  mapTrees: WoodTree[],
  ask: boolean,
): Work<FloorField | undefined> {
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
  yield;
  const wood = cellBytes(gw, gh, (gx, gy) => {
    const x = gx - m.left;
    const y = gy - m.top;
    if (x >= 0 && y >= 0 && x < width && y < height) return isWood(x, y);
    return woodAt.has(`${x},${y}`);
  });
  yield;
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
  yield;
  const ox = m.left * ts;
  const oy = m.top * ts;
  const trees = [...mapTrees, ...margin].map((t) =>
    floorTreeOf(env, t, ox, oy),
  );
  yield;
  const sites = fieldClumps(env, ox, oy);
  const painted = sites.map((c) => c.painted);
  const clumps = poolClumps(sites, painted);
  const deep = deepTrees(sites, painted);
  const seed = seedOf(env.mapId + ":woods");
  const job = () => ({
    width: gw,
    height: gh,
    ts,
    wood,
    trees,
    seed,
    clumps,
    deep,
  });
  if (ask) {
    askAway(ownerOf(env), "floor", job);
    return undefined;
  }
  const { steps, under, cells } = yield* away(ownerOf(env), "floor", job);
  const size = { w: gw * ts, h: gh * ts, ox, oy };
  return { steps, under, cells, ...size, sites, painted, seed };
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
 * Every spot a pool of shade may lie under a free standing tree (note 125 step 6 T3, note
 * 164): the `markers` layer's `tree` objects and the scenery's trees. `painted` says which
 * the map is painted with: a wild map marks seedlings and saplings too, which cast none
 * until they are full grown (the farm's young trees do cast theirs). A tree drawn with no art yet (a kind without a sheet) is left
 * out. A tree added to the game later casts a pool only if it is listed here.
 */
function fieldClumps(
  env: MapArtEnv,
  ox: number,
  oy: number,
): (PoolSite & { painted: boolean })[] {
  const wild = hasWildWoods(env.mapId);
  const markers = env.json.layers.find((l) => l.name === "markers");
  const sites: (PoolSite & { painted: boolean })[] = [];
  const open = layerOf(env, OPEN_WOODS_LAYER);
  for (const o of markers?.objects ?? []) {
    const standing = standingTreeOf(o);
    if (o.type !== "tree" && !standing) continue;
    const kind = o.properties?.find((q) => q.name === "kind")?.value;
    const stage = o.properties?.find((q) => q.name === "stage")?.value;
    const art = standing ?? treeArtOf(kind as TreeKind | undefined);
    if (!env.scene.textures.exists(grownArtKey(art, env.season))) continue;
    const x = Math.floor(o.x / env.ts);
    const y = Math.floor(o.y / env.ts);
    const deep = open !== undefined && env.tile(x, y, open) === 1;
    const look = deep ? woodLook(x, y) : { flip: false, dx: 0, dy: 0 };
    const at = { x, y, kind: art, ...look };
    const placedAt = typeof stage === "number" ? stage : MATURE_STAGE;
    const from = wild ? MATURE_STAGE : Math.min(placedAt, MATURE_STAGE);
    sites.push({
      x,
      y,
      tree: floorTreeOf(env, at, ox, oy),
      fixed: standing !== undefined,
      from,
      painted: placedAt >= from,
      deep,
    });
  }
  return sites;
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
function* shadeWoodsFloorWork(
  ctx: CanvasRenderingContext2D,
  floor: FloorField,
  left: number,
  top: number,
  season: MapArtEnv["season"],
  ts: number,
  skip: (cx: number, cy: number) => boolean,
  w: number,
  h: number,
): Work<void> {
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
    if ((row & 3) === 0) yield;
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
          if (s !== 0 && d[i + 3] === 255) tintPixel(d, d, i, s, snow);
        }
      }
      ctx.putImageData(img, x0, y0);
    }
  }
}
