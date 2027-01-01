import { roomBuilding } from "../core/animal-room";
import { BOX_CABINETS, boxCabinet, type BoxCabinet } from "./box-art";
import { INK, TEXT } from "./ui-kit";
import {
  keepsakeById,
  keepsakeFrameKey,
  keepsakeLoop,
  keepsakeStillKey,
  type KeepsakeDef,
} from "../core/keepsakes";
import { rockCrackKey } from "./rock-cracks";
import { pileNudge } from "./drops";
import type { Pile } from "../core/ground";
import { hasGlimpseArt } from "../core/artseason";
import { INSCRIPTIONS } from "../core/lore";
import {
  BARN_FOOTPRINT,
  siloSite,
  SILO_FOOTPRINT,
  STABLE_FOOTPRINT,
  siteOf,
  barnSite,
  buildingOpen,
  COOP_FOOTPRINT,
  coopSite,
  coopVisibleTier,
  barnVisibleTier,
  hasHeater,
  heaterSpot,
  waitingGoods,
} from "../core/animals";
import {
  cabinLookKey,
  barnLookKey,
  coopLookKey,
  siloLookKey,
  siteLookKey,
  stableLookKey,
  type BarnTier,
  type CoopTier,
} from "../core/farmbuildinglooks";
import {
  farmFixtures,
  heaterPiece,
  INCUBATOR_PIECE,
  farmPlan,
  farmLantern,
  farmWindows,
  troughRun,
  FARM_PREFIX,
} from "../core/farm-interior";
import { fertilizerById } from "../core/fertilizer";
import Phaser from "phaser";
import {
  roomsOf,
  windowBuiltins,
  pieceKey,
  windowPatchRect,
} from "../core/interior-rooms";
import { OVER, type Box, type PlacedPiece } from "../core/room-pieces";
import { nextBackpack } from "../core/upgrades";
import { cutOnto, pictureOf, placedPieces } from "./room-pieces-draw";
import { areaOf } from "../core/areas";
import { stageOf as fruitStageOf } from "../core/fruittrees";
import { teaStageOf } from "../core/teabush";
import {
  fruitOnKey,
  fruitSpots,
  fruitSway,
  fruitTreeGrownKey,
  fruitTreeYoungKey,
  teaBushKey,
} from "../core/fruittreeart";
import { potLook, potsOf } from "../core/gardenpot";
import { festivalDayToday, isFestivalMap } from "../core/festivals";
import { cropById } from "../core/crops";
import { DEPTH, sortDepth, tileDepth } from "./depth";
import { pitPropKey } from "./pit-prop";
import {
  HALL_ART_MAP,
  HALL_REGIONS,
  hallRegionKey,
  hallRegionRoom,
  hallWash,
  regionRect,
  SHARED_REGION,
} from "../core/hall-art";
import { DOORSTOP, doorstopThere } from "../core/storyscenes";
import { paintHall } from "./hall-draw";
import {
  FLAME_LOOP,
  RING_KEY,
  WICKS,
  flameKey,
  hasShrineArt,
  standKey,
  stoneKey,
} from "./shrine-draw";
import { propTexture } from "./story-props";
import { propShadow } from "./shadows";
import { objectShadowWidth } from "../core/shadow";
import { standsAs } from "../core/placeables";
import { isFarmMap, isWildGround } from "../core/farmtypes";
import { LOCAL_PLAYER } from "../core/players";
import {
  cabinDoorTile,
  cabinMailboxTile,
  cabinRect,
  type Cabin,
  type CabinStyle,
} from "../core/cabins";
import { tapReady } from "../core/tapper";
import { logCleared } from "../core/logs";
import { dateOf, type Season } from "../core/calendar";
import {
  MATURE_STAGE,
  SEED_STAGE,
  type Tree,
  YOUNG_STAGE,
} from "../core/trees";
import { syncTreeShade } from "./tree-shade";
import { standAsWoods } from "./wood-stand";
import { felledStumpKey, grownTreeKey, youngTreeKey } from "../core/treeart";
import {
  clutterOffset,
  logLookKey,
  stoneLookKey,
  twigLookKey,
  mailboxLookKey,
  stumpLookKey,
  weedLookKey,
  grassLookKey,
} from "../core/clutterlook";
import { tileKey } from "../core/tilekey";
import {
  footShadowKey,
  SHADOW_DROP,
  trunkBase,
  type ShadowSize,
} from "./footshadow";
import { artAnchor } from "./art-anchors";
import { CAMP_CHEST, chestLidKey, drawChest } from "./chest-lids";
import { clearLoops, playLoop, startLoop } from "./machine-loops";
import { caskWorking, machineWorking } from "../core/machineloop";
import { soilLayerOf } from "./soil-layer";
import { barsReady } from "../core/furnace";
import { jobDone } from "../core/machines";
import { CASK, caskDone } from "../core/cask";
import { CHEST_COLOURS } from "../core/chestdefs";
import { isLitNow, lightMapKey } from "../core/lights";
import { LIGHTNING_ROD } from "../core/lightning";
import { decorTiles } from "../core/farmdecor";
import { footprintSize, furnitureById, isHearth } from "../core/furniture";
import { furnitureFrame } from "../core/furnitureart";
import { houseWindowAt, shownHouseWindows } from "../core/house-windows";
import { CAVE_MAP, caveDehydratorDone } from "../core/cave";
import {
  GREENHOUSE_FADE_ROW,
  GREENHOUSE_FOOTPRINT,
  greenhouseLookKey,
  greenhouseRepaired,
  greenhouseSite,
} from "../core/greenhouse";
import { HOUSE_MAP, isHouseMap } from "../core/house";
import {
  fertKey,
  fruitOnTreeKey,
  fruitTreeKey,
  sprinklerKey,
  furnitureKey,
  furnitureIsBlock,
  ensureFurnitureBox,
  chestKey,
  chestOpenKey,
  farmDecorKey,
  lightStillKey,
  lightKey,
  lightUnlitKey,
  GARDEN_POT_KEY,
  POT_KEY,
  POT_READY_KEY,
  machineKey,
  MACHINE_READY_KEY,
  forageKey,
  iconKey,
  LADDER_KEY,
  ROCK_KEYS,
  SPOT_KEY,
  soilKey,
  cropArtKey,
  treeKey,
  LOG_KEY,
  TWIG_KEY,
  GRASS_KEY,
  WEED_KEY,
} from "./art";
import { growthPicture } from "../core/cropstage";
import { drawFeastLantern, drawFestivalProps } from "./farm-festival";
import { LEVER_KIND } from "../core/danger";
import { afterLastSeat } from "../core/yeartwo";
import { drawPonds, pondParts } from "./pond-draw";
import { thingRect, type Thing } from "../core/placeview";
import type { FarmScene } from "./FarmScene";
import type { TouchMotion } from "./touch";

// Drawing methods of the farm scene, moved out of FarmScene.ts (note 106, step 5).
// Each takes the scene as its first argument.

/**
 * A soft ground shadow under a standing picture (note 125 step 3, K4): a little narrower than
 * the picture, where it meets the ground, so it never floats. Returns the picture.
 */
function standing(
  farm: FarmScene,
  image: Phaser.GameObjects.Image,
  foot = Math.min(Math.max(Math.round(image.width * 0.7), 8), 24),
): Phaser.GameObjects.Image {
  // The foot's middle: the sheet's anchor where it has one, else the bottom middle.
  const anchor = artAnchor(image.texture.key);
  const cx = anchor
    ? image.x - image.displayWidth / 2 + anchor[0] + 0.5
    : image.x;
  const fy = anchor ? image.y - image.displayHeight + anchor[1] : image.y - 1;
  const shadow = propShadow(farm, cx, fy, foot);
  farm.uiCamera.ignore(shadow);
  farm.sprites.push(shadow);
  return image;
}

/** A standing keepsake's own ground shadows (note 155), and its loop if it moves now. */
function standKeepsake(
  farm: FarmScene,
  image: Phaser.GameObjects.Image,
  def: KeepsakeDef,
  tile: { x: number; y: number },
): void {
  const left = image.x - image.displayWidth / 2;
  for (const [x = 0, width = 8] of def.shadow) {
    const shadow = propShadow(farm, left + x, image.y - 1, width);
    farm.uiCamera.ignore(shadow);
    farm.sprites.push(shadow);
  }
  const loop = keepsakeLoop(def, {
    night: farm.lampsOn(),
    weather: farm.state.weather,
  });
  if (loop)
    playLoop(farm, image, def.id, loop, tile, (n) => keepsakeFrameKey(def, n));
}

/** A lit hearth with no lit picture: a small flame placeholder low on the footprint, above the box (note 130 F5). */
function drawHearthFlame(
  farm: FarmScene,
  p: { x: number; y: number },
  w: number,
  d: number,
): void {
  const ts = farm.map.tileSize;
  if (!farm.textures.exists("hearth-flame")) {
    const t = farm.textures.createCanvas("hearth-flame", 6, 6);
    const c = t?.getContext();
    if (t && c) {
      c.fillStyle = "#ff8a1e";
      c.fillRect(0, 0, 6, 6);
      c.fillStyle = "#ffe060";
      c.fillRect(2, 2, 3, 4);
      t.refresh();
    }
  }
  const flame = farm.add
    .image((p.x + w / 2) * ts, (p.y + d) * ts - 3, "hearth-flame")
    .setOrigin(0.5, 1)
    .setDepth(tileDepth(p.y + d - 1, ts) + 0.1);
  farm.uiCamera.ignore(flame);
  farm.sprites.push(flame);
}

/** A table that shows an item: its icon centred on the top, just above the table (note 130 F4). */
function drawTableItem(
  farm: FarmScene,
  p: { x: number; y: number; item?: string },
  w: number,
  d: number,
): void {
  const ts = farm.map.tileSize;
  const shown = p.item && iconKey(p.item);
  if (!shown) return;
  const icon = farm.add
    .image((p.x + w / 2) * ts, (p.y + d / 2) * ts - 2, shown)
    .setOrigin(0.5, 0.5)
    .setDepth(tileDepth(p.y + d - 1, ts) + 0.1);
  farm.uiCamera.ignore(icon);
  farm.sprites.push(icon);
}

/** The machines are person height (16 by 32, IR15b): their ready mark sits near the top. */
const TALL_MACHINE_LIFT = 16;

/** The ready mark over a standing machine, lifted to its top. */
function readyMark(
  put: (x: number, y: number, key: string) => Phaser.GameObjects.Image,
  x: number,
  y: number,
): void {
  put(x, y, MACHINE_READY_KEY).y -= TALL_MACHINE_LIFT;
}

/** Draw plots, crops and forage on the tiles. */
const WINDOW_PATCH_KEY = "window-patch";

/** A soft warm-pale patch, bright under the window and fading down and to the sides, stretched over the floor. */
function makeWindowPatch(farm: FarmScene): void {
  const t = farm.textures.createCanvas(WINDOW_PATCH_KEY, 32, 32);
  const c = t?.getContext();
  if (!t || !c) return;
  const img = c.createImageData(32, 32);
  for (let y = 0; y < 32; y++)
    for (let x = 0; x < 32; x++) {
      const fy = 1 - y / 32;
      const fx = Math.min(x + 0.5, 32 - x - 0.5) / 16;
      const a = fy * fy * Math.min(1, fx * 2.5);
      const i = (y * 32 + x) * 4;
      img.data[i] = 255;
      img.data[i + 1] = 238;
      img.data[i + 2] = 190;
      img.data[i + 3] = Math.round(255 * 0.6 * a);
    }
  c.putImageData(img, 0, 0);
  t.refresh();
}

/** The lit picture of a rooms map's lamp, if a sheet has one. */
function litKeyOf(
  farm: FarmScene,
  prefix: string,
  name: string,
): string | undefined {
  // The set's own lit picture first (as the plain one, `art-interiors.ts`), else the furniture
  // sheet's (a piece named by another set's full key, V6l, by its bare name there).
  return [
    `${pieceKey(prefix, name)}-lit`,
    `${name.replace(/^int-[a-z]+-/, "")}-lit`,
  ].find((k) => farm.textures.exists(k));
}

/**
 * What the light changes on a whole-shell picture, under the dug soil and everyone (note 142 N7b): `<shell>-day`
 * shows with the day (the sun on the greenhouse floor, the cave's way out), `<shell>-night` after dark.
 */
function drawShellLight(
  farm: FarmScene,
  shell: string,
  keep: <T extends Phaser.GameObjects.Image>(image: T) => T,
): void {
  for (const [part, list] of [
    ["day", farm.windowPatches],
    ["night", farm.windowNights],
  ] as const) {
    const key = `${shell}-${part}`;
    if (!farm.textures.exists(key)) continue;
    const image = farm.add
      .image(0, 0, key)
      .setOrigin(0, 0)
      .setDepth(DEPTH.map + 0.5);
    list.push(keep(image).setAlpha(0).setVisible(false));
  }
}

/**
 * The light of a rooms map: a day patch below each built-in window and a night picture over its glass
 * (note 136 W3), and the lit picture over each plain lamp while lamps burn (V5). Each lies on the
 * ground picture, and again on the standing pieces it falls on (note 142 F1, `cutOnto`).
 */
function drawRoomLight(farm: FarmScene, ts: number): void {
  const rooms = roomsOf(farm.mapId);
  if (!rooms) return;
  const { plan, set } = rooms;
  const keep = <T extends Phaser.GameObjects.Image>(image: T): T => {
    farm.uiCamera.ignore(image);
    farm.sprites.push(image);
    return image;
  };
  if (plan.shell) drawShellLight(farm, pieceKey(set.prefix, plan.shell), keep);
  const on = farm.lampsOn();
  const lamps = set.lamps ?? {};
  const pieces = placedPieces(farm, plan, set).map((piece) => ({
    piece,
    key: pieceKey(set.prefix, piece.name),
    lit:
      on && piece.name in lamps
        ? litKeyOf(farm, set.prefix, piece.name)
        : undefined,
  }));
  const standing = pieces.filter((p) => p.piece.sortY !== undefined);
  /** A picture filling `box`, cut onto every standing piece but `self`. */
  const onto = (
    key: string,
    box: Box,
    flip: boolean,
    ahead: number,
    self?: PlacedPiece,
    under = standing,
  ) =>
    under.flatMap((s) => {
      if (s.piece === self) return [];
      const shown = ahead === OVER.patch && s.lit ? s.lit : s.key;
      const cut = cutOnto(farm, key, box, flip, s.piece, shown, ahead);
      return cut ? [keep(cut)] : [];
    });
  for (const { piece, lit } of pieces) {
    if (!lit) continue;
    const pic = farm.textures.get(lit).getSourceImage();
    // The lit picture stands on the plain one's foot.
    const box = {
      x: piece.x,
      y: piece.y + piece.h - pic.height,
      w: pic.width,
      h: pic.height,
    };
    keep(
      farm.add
        .image(box.x, box.y, lit)
        .setOrigin(0, 0)
        .setFlipX(piece.flip)
        .setDepth(
          piece.sortY === undefined
            ? DEPTH.decal + 0.45
            : sortDepth(piece.sortY + OVER.lit),
        ),
    );
    onto(lit, box, piece.flip, OVER.lit, piece);
  }
  for (const w of windowBuiltins(plan)) {
    const key = pieceKey(set.prefix, w.name);
    const pic = pictureOf(farm, key);
    if (!pic) continue;
    if (!farm.textures.exists(WINDOW_PATCH_KEY)) makeWindowPatch(farm);
    const r = windowPatchRect(w, pic.width, ts);
    const patch = keep(
      farm.add
        .image(r.x + r.width / 2, r.y, WINDOW_PATCH_KEY)
        .setOrigin(0.5, 0)
        .setDisplaySize(r.width, r.height)
        .setBlendMode(Phaser.BlendModes.ADD)
        .setDepth(DEPTH.decal + 0.5),
    );
    const floor = { x: r.x, y: r.y, w: r.width, h: r.height };
    if (set.dayPainted) patch.setVisible(false);
    else {
      const all = [
        patch,
        ...onto(WINDOW_PATCH_KEY, floor, false, OVER.patch).map((i) =>
          i.setBlendMode(Phaser.BlendModes.ADD),
        ),
      ];
      if (set.patchTint) {
        const { color } = Phaser.Display.Color.HexStringToColor(set.patchTint);
        for (const i of all) i.setTint(color);
      }
      farm.windowPatches.push(...all);
    }
    const nightKey = `${key}-night`;
    if (!farm.textures.exists(nightKey)) continue;
    const glass = {
      x: w.x * ts,
      y: (w.foot + 1) * ts - pic.height - w.lift,
      w: pic.width,
      h: pic.height,
    };
    const night = keep(
      farm.add
        .image(glass.x, glass.y, nightKey)
        .setOrigin(0, 0)
        .setFlipX(w.flip)
        .setDepth(DEPTH.decal + 0.4),
    );
    // As the day glass is painted (`paintedOver`): over the standing pieces the plan sets before it.
    // Those after it, as the greenhouse's shelf, stand in front of the glass.
    const at = pieces.findIndex(
      (p) => p.piece.name === w.name && p.piece.x === glass.x,
    );
    const behind = pieces
      .slice(0, at)
      .filter((p) => p.piece.sortY !== undefined);
    farm.windowNights.push(
      ...[
        night,
        ...onto(nightKey, glass, w.flip, OVER.night, undefined, behind),
      ].map((i) => i.setAlpha(0).setVisible(false)),
    );
  }
}

/** What the barn's or coop's troughs and fixtures show: the filled places and the silo. */
function farmInsideState(farm: FarmScene) {
  const plan = farmPlan(farm.mapId);
  if (!plan) return undefined;
  const places = farm.map.services.filter((s) => s.kind === plan.bench);
  const { bench, silo, incubator } = farm.state.animals;
  const egg = incubator !== undefined;
  const goods = waitingGoods(farm.state, plan.building);
  const b = roomBuilding(farm.mapId);
  const filled = b ? Math.min(bench[b], places.length) : 0;
  const heater =
    b && hasHeater(farm.state.animals, b)
      ? heaterSpot(farm.state.animals, b)
      : undefined;
  return {
    plan,
    places,
    filled,
    silo,
    egg,
    goods,
    heater,
    sig: `${farm.mapId} ${filled} ${silo} ${egg} ${goods.join()} ${heater?.x},${heater?.y}`,
  };
}

/** Redraw when hay is laid or eaten, an animal goes out or comes in, or an egg goes in the incubator, while the player is inside. */
export function syncFarmInside(farm: FarmScene): void {
  const now = farmInsideState(farm);
  if (now && now.sig !== farm.farmInsideSig) farm.render();
}

/** How far the middle of the incubator's glass is above its foot. */
const INCUBATOR_GLASS = 14;

/** Where the incubator's glass glows in the dark: the coop with an egg in (note 142 N2g). Drawing only. */
export function incubatorHead(
  farm: FarmScene,
): { x: number; y: number } | undefined {
  if (!farm.state.animals.incubator) return undefined;
  const now = farmInsideState(farm);
  if (now?.plan.building !== "coop") return undefined;
  const box = farmFixtures(
    now.plan,
    coopVisibleTier(farm.state.animals.tier),
    now.silo,
    now.places[0]?.y ?? 2,
    true,
  ).find((f) => f.key === `${FARM_PREFIX}${INCUBATOR_PIECE}-egg`);
  return box && { x: box.x + 8, y: box.foot - INCUBATOR_GLASS };
}

/** Where the tie beam of the farm set's wall is, below the wall's top: the lantern's hook sits in it. */
const BEAM_FOOT = 9;

/**
 * The barn and coop (note 142 N2f): the trough run with one shadow, the fixtures against the back
 * wall and the barn's partition, each sorted by its foot, and the windows' day patch and night glass.
 */
function drawFarmInside(farm: FarmScene, ts: number): void {
  const now = farmInsideState(farm);
  farm.farmInsideSig = now?.sig;
  if (!now || !farm.textures.exists(`${FARM_PREFIX}doorway`)) return;
  const { plan, places, filled, silo, egg, goods, heater } = now;
  const tier =
    plan.building === "coop"
      ? coopVisibleTier(farm.state.animals.tier)
      : barnVisibleTier(farm.state.animals.barnTier);
  const keep = <T extends Phaser.GameObjects.Image>(image: T): T => {
    farm.uiCamera.ignore(image);
    farm.sprites.push(image);
    return image;
  };
  const wallRow = places[0]?.y ?? 2;
  const troughs = troughRun(places, filled, plan.low);
  if (troughs.length) {
    const left = troughs[0]!.x;
    const width = troughs.length * ts;
    keep(propShadow(farm, left + width / 2, troughs[0]!.foot - 1, width - 2));
  }
  const fixtures = [
    ...farmFixtures(plan, tier, silo, wallRow, egg),
    ...(heater ? [heaterPiece(heater)] : []),
  ];
  for (const f of [...troughs, ...fixtures]) {
    if (!farm.textures.exists(f.key)) continue;
    const image = keep(
      farm.add
        .image(f.x, f.foot, f.key)
        .setOrigin(0, 1)
        .setFlipX(f.flip)
        .setDepth(sortDepth(f.foot - 4)),
    );
    // The troughs share their one shadow; the partition is a wall and casts none.
    const stands = fixtures.includes(f) && !f.key.includes("partition-");
    if (stands)
      keep(
        propShadow(farm, f.x + image.width / 2, f.foot - 1, image.width - 4),
      );
  }
  // What waits to be taken lies on the bench: the hens walk out, and an empty room hid their eggs (note 148).
  goods.slice(0, places.length).forEach((item, i) => {
    const key = iconKey(item);
    const at = places[i]!;
    if (!key || !farm.textures.exists(key)) return;
    keep(
      farm.add
        .image((at.x + 0.5) * ts, (at.y + 0.5) * ts, key)
        .setDisplaySize(10, 10)
        .setDepth(sortDepth((at.y + 1) * ts) + 0.01),
    );
  });
  // The one lantern hangs from the tie beam, in front of what stands under it (note 142 N7a).
  const lantern = farmLantern(plan, tier);
  if (farm.textures.exists(`${FARM_PREFIX}lantern`))
    keep(
      farm.add
        .image(
          lantern.x * ts,
          (wallRow - 2) * ts + BEAM_FOOT,
          `${FARM_PREFIX}lantern`,
        )
        .setOrigin(0, 0)
        .setDepth(sortDepth((wallRow + 1) * ts - 3)),
    );
  const night = `${FARM_PREFIX}window-night`;
  for (const x of farmWindows(plan, tier)) {
    if (!farm.textures.exists(WINDOW_PATCH_KEY)) makeWindowPatch(farm);
    const patch = keep(
      farm.add
        .image((x + 0.5) * ts, (wallRow + 1) * ts, WINDOW_PATCH_KEY)
        .setOrigin(0.5, 0)
        .setDisplaySize(ts, 2 * ts)
        .setBlendMode(Phaser.BlendModes.ADD)
        .setDepth(DEPTH.decal + 0.5),
    );
    farm.windowPatches.push(patch);
    if (!farm.textures.exists(night)) continue;
    const glass = keep(
      farm.add
        .image(x * ts, (wallRow + 1) * ts, night)
        .setOrigin(0, 1)
        .setAlpha(0)
        .setVisible(false)
        .setDepth(DEPTH.decal + 0.4),
    );
    farm.windowNights.push(glass);
  }
}

/**
 * The village hall (`hall-draw.ts`), drawn with the ground, so a room finished in the hall shows
 * when its panel closes. The doorstop beside the door stands until Marl takes it (note 144).
 */
function drawHall(farm: FarmScene): void {
  if (
    farm.mapId !== HALL_ART_MAP ||
    !farm.textures.exists(hallRegionKey(SHARED_REGION, "ruined"))
  )
    return;
  const add = (x: number, y: number, key: string, depth: number) => {
    if (!farm.textures.exists(key)) return undefined;
    const image = farm.add.image(x, y, key).setOrigin(0, 0).setDepth(depth);
    farm.uiCamera.ignore(image);
    farm.sprites.push(image);
    return image;
  };
  paintHall(farm.state.hall, farm.lampsOn(), add, (night) => {
    night.setAlpha(0).setVisible(false);
    farm.windowNights.push(night);
  });
  if (doorstopThere(farm.state)) {
    const ts = farm.map.tileSize;
    const y = (DOORSTOP.y + 1) * ts - 2;
    add(
      DOORSTOP.x * ts - 8, // clear of the door case's west post
      y - 9,
      propTexture(farm, "doorstop"),
      sortDepth(y),
    );
  }
}

/** Whether each tile's stones stand close, by map. */
const crowdedByMap = new WeakMap<object, Map<string, boolean>>();
/** Whether a tree stands near each tile, by map. */
const woodedByMap = new WeakMap<object, Map<string, boolean>>();

export function drawGround(farm: FarmScene): void {
  farm.ground.clear();
  farm.sprites = [];
  farm.windowPatches = [];
  farm.windowNights = [];
  clearLoops(farm);
  farm.chestDraws = [];
  farm.canopies.clear();
  const ts = farm.map.tileSize;
  // A picture stands on its tile: a taller or wider one rises and spreads from the
  // tile's bottom centre, and sorts with the figures by that row (note 99).
  const put = (x: number, y: number, key: string) => {
    const image = farm.add
      .image((x + 0.5) * ts, (y + 1) * ts, key)
      .setOrigin(0.5, 1)
      .setDepth(tileDepth(y, ts));
    farm.uiCamera.ignore(image); // the UI camera does not draw the world
    farm.sprites.push(image);
    return image;
  };
  const looks = clutterLooks(farm);
  // Where the map's stones stand close, small stones draw pebble clusters more often
  // (step 12.13); read from the map's own list, so clearing a stone changes no neighbour.
  const stoneTiles = new Set(farm.map.rocks.map((r) => tileKey(r.x, r.y)));
  // A map's own list does not change, so neither does the answer: kept from draw to draw.
  let known = crowdedByMap.get(farm.map);
  if (!known) crowdedByMap.set(farm.map, (known = new Map()));
  const crowded = (x: number, y: number) => {
    const at = tileKey(x, y);
    let is = known.get(at);
    if (is === undefined) {
      is = countNear(stoneTiles, x, y, STONE_CROWD_RADIUS) >= STONE_CROWD;
      known.set(at, is);
    }
    return is;
  };
  const boulders = looks
    ? new Set(
        farm.map.rocks.filter((r) => r.boulder).map((r) => tileKey(r.x, r.y)),
      )
    : undefined;
  // The carved stones (note 144), snowed on in winter where they stand out of doors.
  const { season } = dateOf(farm.state.day.clock.day);
  for (const c of INSCRIPTIONS) {
    if (!c.picture || c.map !== farm.mapId) continue;
    const key = `carve-${c.picture}-${season}`;
    if (!farm.textures.exists(key)) continue;
    const image = put(c.x, c.y, key);
    // The lintel is the hall's whole door case (note 144): drawn at the way out, not here.
    if (c.picture === "lintel") {
      image.destroy();
      farm.sprites.pop();
      continue;
    }
    // The deep slab is lifted out of the mine's dark a little, so it can be found.
    if (c.picture === "deep")
      put(c.x, c.y, key).setDepth(DEPTH.glow).setAlpha(0.4);
    // The three on open ground cast the ground shadow; the rest are in a wall or in water.
    if (c.block) standing(farm, image, image.width - 3);
  }
  for (const r of farm.rocks()?.each() ?? []) {
    const crack = rockCrackKey(farm, r.hits);
    if (crack) put(r.x, r.y, crack).setDepth(tileDepth(r.y, ts) + 0.01);
    if (!looks || r.kind !== "stone") {
      put(r.x, r.y, ROCK_KEYS[r.kind]);
      continue;
    }
    const boulder = boulders?.has(tileKey(r.x, r.y)) ?? false;
    const image = put(
      r.x,
      r.y,
      stoneLookKey(r.x, r.y, boulder, looks, crowded(r.x, r.y)),
    );
    // A boulder (26 by 21 since step 11.8a) stands centred on its tile and spills a little
    // onto its neighbours; a small stone sits a little off its tile's middle.
    if (!boulder) {
      nudge(image, r.x, r.y);
      // A small stone gets a small shadow; pebble clusters (flat litter) none.
      if (!/pebbles/.test(image.texture.key)) standing(farm, image, 10);
    } else
      objectShadow(farm, image.texture.key, (r.x + 0.5) * ts, (r.y + 1) * ts);
  }
  if (farm.floor !== undefined) {
    const up = farm.map.exits.find((e) => e.id === "up");
    // The two look alike, and the farmer hides the one beside them (note 148, player m7): each says which it is.
    const mark = (x: number, y: number, words: string) => {
      const tag = farm.add
        .text((x + 0.5) * ts, y * ts - 1, words, {
          ...TEXT.world,
          color: INK.ink,
          backgroundColor: "#d9caad",
          padding: { x: 2, y: 1 },
        })
        .setOrigin(0.5, 1)
        .setDepth(DEPTH.glow + 1);
      farm.uiCamera.ignore(tag);
      farm.sprites.push(tag);
    };
    if (up) {
      put(up.x, up.y, LADDER_KEY).setAlpha(0.6).setDepth(DEPTH.decal);
      mark(up.x, up.y, up.map === "mine" ? "Out" : "Up");
    }
    const down = farm.floorState?.ladder;
    if (down) {
      put(down.x, down.y, LADDER_KEY).setDepth(DEPTH.decal);
      mark(down.x, down.y, "Down");
    }
    for (const p of farm.pillars)
      put(p.x, p.y, pitPropKey(farm))
        .setOrigin(0.5, 1)
        .setPosition((p.x + 0.5) * ts, (p.y + 1) * ts)
        .setDepth(sortDepth((p.y + 1) * ts));
  }
  if (isHouseMap(farm.mapId)) farm.drawDecor();
  drawRoomLight(farm, ts);
  drawFarmInside(farm, ts);
  drawHall(farm);
  // The built-in house windows (note 135) draw as the hung window they look like, unless a bought
  // window hangs over one.
  const builtIn = shownHouseWindows(farm.mapId, farm.state.houseTier, (x, y) =>
    farm.state.furniture.wallAt(farm.mapId, x, y),
  );
  for (const p of [...farm.state.furniture.each(farm.mapId), ...builtIn]) {
    const def = furnitureById(p.id);
    const lampLit = !!def?.light && (isHearth(p.id) ? !!p.lit : farm.lampsOn());
    const keepsake = keepsakeById(p.id);
    const frame = keepsake
      ? {
          key: keepsakeStillKey(
            keepsake,
            dateOf(farm.state.day.clock.day).season,
          ),
          flipX: false,
          lit: false,
        }
      : def
        ? furnitureFrame(
            def.id,
            p.rot ?? 0,
            (k) => farm.textures.exists(k),
            lampLit,
          )
        : undefined;
    if (def?.wall) {
      // A wall piece hangs on the wall tile, over the wall and under anything standing (note 130 F3).
      const pic = frame
        ? farm.textures.get(frame.key).getSourceImage()
        : undefined;
      // On a built-in window spot moved off the grid, a hung window moves with it.
      const dx =
        houseWindowAt(farm.mapId, farm.state.houseTier, p.x, p.y)?.dx ?? 0;
      const image = farm.add
        .image(
          dx + p.x * ts + (pic ? pic.width : footprintSize(def, 0)[0] * ts) / 2,
          (p.y + 1) * ts,
          frame?.key ?? ensureFurnitureBox(farm, def, 0),
        )
        .setOrigin(0.5, 1)
        .setFlipX(frame?.flipX ?? false)
        .setDepth(tileDepth(p.y, ts) - 0.5);
      farm.uiCamera.ignore(image);
      farm.sprites.push(image);
      // A window casts a soft day patch on the floor below it, faded by the scene with the indoor night (note 131 ruling 4).
      if (def.kind === "window") {
        if (!farm.textures.exists(WINDOW_PATCH_KEY)) makeWindowPatch(farm);
        const [ww] = footprintSize(def, 0);
        const patch = farm.add
          .image((p.x + ww / 2) * ts + dx, (p.y + 1) * ts, WINDOW_PATCH_KEY)
          .setOrigin(0.5, 0)
          .setDisplaySize(ww * ts, 2 * ts)
          .setBlendMode(Phaser.BlendModes.ADD)
          .setDepth(DEPTH.decal + 0.5);
        farm.uiCamera.ignore(patch);
        farm.sprites.push(patch);
        farm.windowPatches.push(patch);
      }
      continue;
    }
    if (def && frame) {
      // The piece's picture (note 130 FW1): bottom on the footprint's bottom edge, left on its left edge.
      const rot = p.rot ?? 0;
      const [w, d] = footprintSize(def, rot);
      const pic = farm.textures.get(frame.key).getSourceImage();
      const image = farm.add
        .image(p.x * ts + pic.width / 2, (p.y + d) * ts, frame.key)
        .setOrigin(0.5, 1)
        .setFlipX(frame.flipX)
        .setDepth(def.rug ? DEPTH.decal : tileDepth(p.y + d - 1, ts));
      farm.uiCamera.ignore(image);
      farm.sprites.push(image);
      if (keepsake) standKeepsake(farm, image, keepsake, p);
      else if (!def.rug) standing(farm, image, Math.min(w * 16 - 2, 40));
      const cab = boxCabinet(p.id);
      if (cab) liveCabinet(farm, image, cab, p);
      if (p.lit && def.light && !frame.lit) drawHearthFlame(farm, p, w, d);
      drawTableItem(farm, p, w, d);
      continue;
    }
    if (!def || !furnitureIsBlock(def)) {
      standing(farm, put(p.x, p.y, furnitureKey(p.id)));
      continue;
    }
    // A block over the whole turned footprint (note 130 F2): a rug flat on the ground, any other piece
    // sorted by its bottom footprint row like the other standing things.
    const rot = p.rot ?? 0;
    const [w, d] = footprintSize(def, rot);
    const image = farm.add
      .image(
        (p.x + w / 2) * ts,
        (p.y + d) * ts,
        ensureFurnitureBox(farm, def, rot),
      )
      .setOrigin(0.5, 1)
      .setDepth(def.rug ? DEPTH.decal : tileDepth(p.y + d - 1, ts));
    farm.uiCamera.ignore(image);
    farm.sprites.push(image);
    if (!def.rug) standing(farm, image, Math.min(w * 16 - 2, 40));
    if (p.lit && def.light) drawHearthFlame(farm, p, w, d);
    drawTableItem(farm, p, w, d);
  }
  // The lever of dangerous mode: a ladder-like post, red while the mode is on (placeholder art).
  for (const s of farm.map.services)
    if (s.kind === LEVER_KIND)
      put(s.x, s.y, LADDER_KEY).setTint(
        farm.state.mines.dangerous ? 0xff5a4a : 0x9aa0a8,
      );
  // The game boxes in the inn's common room (notes 157 and 171): two tiles each, drawn once from the left one.
  for (const cab of BOX_CABINETS) {
    const box = farm.map.services.find((s) => s.kind === cab.id);
    if (!box || !farm.textures.exists(cab.key(0))) continue;
    const image = put(box.x, box.y, cab.key(0)).setX((box.x + 1) * ts);
    standing(farm, image, 30);
    liveCabinet(farm, image, cab, box);
  }
  for (const s of farm.map.services)
    if (s.kind === "camp-chest")
      standing(
        farm,
        drawChest(
          farm,
          CAMP_CHEST,
          "big-chest",
          undefined,
          (k) => put(s.x, s.y, k),
          farm.campScreenOpen
            ? chestOpenKey("big-chest")
            : chestKey("big-chest"),
        ).base,
      );
  for (const c of farm.state.chests.each(farm.mapId)) {
    const colour = c.colour ? CHEST_COLOURS[c.colour - 1] : undefined;
    standing(
      farm,
      drawChest(
        farm,
        chestLidKey(farm.mapId, c.x, c.y),
        c.id,
        colour,
        (k) => put(c.x, c.y, k),
        chestKey(c.id),
      ).base,
    );
  }
  for (const l of farm.state.placed.each(lightMapKey(farm.mapId))) {
    const as = standsAs(l.id);
    if (as === "decor") {
      // One picture per piece, from the footprint's bottom centre, sorted by its bottom row
      // (a 2 by 2 doghouse or cat tree is a 32 by 32 picture, not four tiles).
      const tiles = decorTiles(l.id, l.x, l.y);
      const w = Math.max(...tiles.map((t) => t.x)) - l.x + 1;
      const bottom = Math.max(...tiles.map((t) => t.y));
      const keepsake = keepsakeById(l.id);
      const img = put(
        l.x,
        bottom,
        keepsake
          ? keepsakeStillKey(keepsake, dateOf(farm.state.day.clock.day).season)
          : farmDecorKey(l.id),
      );
      img.x = (l.x + w / 2) * ts;
      if (keepsake) standKeepsake(farm, img, keepsake, l);
      else standing(farm, img);
    } else if (as === "rod") {
      standing(farm, put(l.x, l.y, lightKey(l.id)));
    } else if (as === "light") {
      // An unlit lamp or fire draws its unlit still and does not flicker (note 129, rulings 5 and 6).
      const lit = isLitNow(farm.state, l, farm.mapId, farm.lampsOn());
      const img = standing(
        farm,
        put(l.x, l.y, lit ? lightStillKey(l.id) : lightUnlitKey(l.id)),
      );
      if (lit) startLoop(farm, img, l.id, l.x, l.y, true);
    }
  }
  if (isFarmMap(farm.mapId))
    for (const p of farm.state.placed.each(lightMapKey(farm.mapId)))
      if (p.id === LIGHTNING_ROD && p.state?.pack === true)
        readyMark(put, p.x, p.y);
  for (const p of farm.state.pots.each(farm.mapId)) {
    put(p.x, p.y, POT_KEY);
    if (p.catch) put(p.x, p.y, POT_READY_KEY);
  }
  for (const c of farm.state.casks.each(farm.mapId)) {
    const img = standing(farm, put(c.x, c.y, machineKey(CASK)));
    if (caskWorking(farm.state, c)) startLoop(farm, img, CASK, c.x, c.y);
    if (caskDone(farm.state, c)) readyMark(put, c.x, c.y);
  }
  for (const m of farm.state.indoorMachines.each()) {
    if (m.map !== farm.mapId) continue;
    const img = standing(farm, put(m.x, m.y, machineKey(m.id)));
    if (machineWorking(farm.state, m)) startLoop(farm, img, m.id, m.x, m.y);
    if (jobDone(farm.state, m)) readyMark(put, m.x, m.y);
  }
  if (farm.mapId === CAVE_MAP) drawCave(farm, put);
  drawFeastLantern(farm);
  if (isFestivalMap(farm.mapId)) drawFestivalProps(farm);
  if (farm.map.hasSoil) drawSoil(farm, put);
  drawWorld(farm, put);
  drawPonds(farm);
  const house = greenhouseLook(farm);
  if (house) {
    // One picture over the 6 by 4 footprint, sorted by its bottom row like a large stump,
    // fading on its own like the cottage while the feet are behind its roof.
    const at = greenhouseSite(farm.state);
    const { w, h } = GREENHOUSE_FOOTPRINT;
    const image = put(at.x, at.y + h - 1, house);
    image.x = (at.x + w / 2) * ts;
    farm.canopies.add(image, GREENHOUSE_FADE_ROW, ts, { alone: true });
  }
  drawFarmBuildingPictures(farm, put);
  // Fade at once a canopy the player already stands behind, so a redraw never flickers.
  farm.canopies.update(farm.pos.x, farm.pos.y, ts);
}

/**
 * A soft shadow under a boulder, stump, log or bin (step 12.17), when its picture has one:
 * `cx` the world x of its foot's middle, `bottom` the world y of its bottom edge. It is
 * adopted like the picture (off the interface camera, gone when the map redraws).
 */
export function objectShadow(
  farm: FarmScene,
  key: string,
  cx: number,
  bottom: number,
): void {
  const width = objectShadowWidth(key);
  if (width === undefined) return;
  const image = propShadow(farm, cx, bottom - 1, width);
  farm.uiCamera.ignore(image);
  farm.sprites.push(image);
}

/** How many tiles round a stone count as "close", and how many stones make a crowd (step 12.13). */
const STONE_CROWD_RADIUS = 2;
const STONE_CROWD = 5;
/** How near a tree makes a twig "wooded", in tiles. */
const TREE_NEAR_RADIUS = 2;

/** How many of `tiles` lie within `r` tiles of (x, y), the tile itself left out. */
function countNear(
  tiles: Set<string>,
  x: number,
  y: number,
  r: number,
): number {
  let n = 0;
  for (let dy = -r; dy <= r; dy++)
    for (let dx = -r; dx <= r; dx++)
      if ((dx || dy) && tiles.has(tileKey(x + dx, y + dy))) n++;
  return n;
}

/** Whether stones, weeds, twigs and stumps draw their pictures: the farms and the wild maps (note 147). */
const clutterDrawn = (mapId: string): boolean =>
  isFarmMap(mapId) || isWildGround(mapId);

/**
 * The season whose field stone and weed pictures draw (note 119 step 10.6), when a sheet
 * gave them. Otherwise undefined and the placeholders draw (other maps, or "Glimpse art off").
 */
function clutterLooks(farm: FarmScene): string | undefined {
  if (!clutterDrawn(farm.mapId)) return undefined;
  const season = dateOf(farm.state.day.clock.day).season;
  if (!hasGlimpseArt(season)) return undefined;
  return farm.textures.exists(stoneLookKey(0, 0, false, season)) &&
    farm.textures.exists(weedLookKey(0, 0, season))
    ? season
    : undefined;
}

/**
 * Whether the new glimpse art draws here (a farm map in spring with the sheets loaded,
 * glimpse art on), the rule the clutter pictures use. Name tags follow it (step 12.5).
 */
export const glimpseArtOn = (farm: FarmScene): boolean =>
  isFarmMap(farm.mapId) && clutterLooks(farm) !== undefined;

/**
 * The season whose stump and log pictures draw (note 119 step 10.7): on a farm map in
 * spring, when a sheet gave all three. Otherwise undefined and the placeholders draw.
 */
function woodLooks(farm: FarmScene): string | undefined {
  if (!clutterDrawn(farm.mapId)) return undefined;
  const season = dateOf(farm.state.day.clock.day).season;
  if (!hasGlimpseArt(season)) return undefined;
  return [
    stumpLookKey(false, season),
    stumpLookKey(true, season),
    logLookKey(season),
  ].every((k) => farm.textures.exists(k))
    ? season
    : undefined;
}

/** Move a clutter picture by its tile's stable look offset (look only). */
function nudge(image: Phaser.GameObjects.Image, x: number, y: number): void {
  const { dx, dy } = clutterOffset(x, y);
  image.x += dx;
  image.y += dy;
}

/** Pixels the tapper and its ready mark rise up a big tree's trunk from the foot (note 119). */
const TRUNK_TAP_LIFT = 6;

/**
 * The sheet key for a grown tree of the glimpse art (note 119 step 3): a mature
 * standing tree in spring whose key a sheet gave. Otherwise undefined, and the
 * placeholder draws (other seasons, stages and stumps, or "Glimpse art off").
 */
function bigTreeKey(farm: FarmScene, t: Tree): string | undefined {
  if (t.stage !== MATURE_STAGE || t.stump || t.large) return undefined;
  const season = dateOf(farm.state.day.clock.day).season;
  if (!hasGlimpseArt(season)) return undefined;
  const key = grownTreeKey(t.kind, season);
  return farm.textures.exists(key) ? key : undefined;
}

/**
 * The sheet key for a young tree of the glimpse art (note 119 step 12.9): a seed,
 * seedling or young tree standing in spring whose key a sheet gave, on the same
 * terms as the grown tree. Otherwise undefined, and the placeholder draws.
 */
function youngLookKey(farm: FarmScene, t: Tree): string | undefined {
  if (t.stump || t.large) return undefined;
  const season = dateOf(farm.state.day.clock.day).season;
  if (!hasGlimpseArt(season)) return undefined;
  const key = youngTreeKey(t.kind, t.stage, season);
  return key && farm.textures.exists(key) ? key : undefined;
}

/**
 * The touch motion (note 119 step 11.7a), on a farm map or a wild area (note 163) with the
 * glimpse art on; undefined elsewhere, and nothing rustles.
 */
function touchOf(farm: FarmScene): TouchMotion | undefined {
  return (isFarmMap(farm.mapId) || isWildGround(farm.mapId)) &&
    glimpseShadows(farm)
    ? farm.touch
    : undefined;
}

/** A tree's or stump's soft ground shadow under the trunk base (x, y), as the wild trees have. */
function groundShadow(
  farm: FarmScene,
  x: number,
  y: number,
  size: ShadowSize,
  crownWidth?: number,
): Phaser.GameObjects.Image {
  const image = farm.add
    .image(
      x,
      y + SHADOW_DROP,
      footShadowKey(farm, size, crownWidth, { x, y: y + SHADOW_DROP }),
    )
    .setDepth(DEPTH.decal);
  farm.uiCamera.ignore(image);
  farm.sprites.push(image);
  return image;
}

/** The rules' stage drawn as a sapling (step 12.9); from it on a young tree has a foot shadow. */
const SAPLING_STAGE = 3;

/**
 * The season the drawn fruit trees and tea bushes show (package TS1): the calendar's, or
 * summer in the greenhouse; undefined where the glimpse art has none ("Glimpse art off").
 */
function fruitArtSeason(farm: FarmScene): Season | undefined {
  const season = farm.map.indoors
    ? "summer"
    : dateOf(farm.state.day.clock.day).season;
  return hasGlimpseArt(season) ? season : undefined;
}

/** Pixels from a tile's bottom edge up to a placeholder stump's base. */
const STUMP_BASE_UP = 0;

/** Whether foot shadows draw: the glimpse art is on (spring, and a sheet gave the grown tree). */
function glimpseShadows(farm: FarmScene): boolean {
  const season = dateOf(farm.state.day.clock.day).season;
  return (
    hasGlimpseArt(season) &&
    farm.textures.exists(grownTreeKey(undefined, season))
  );
}

/** The dug soil, crops, fertilizer, sprinklers and fruit trees of the map. */
export function drawSoil(
  farm: FarmScene,
  put: (x: number, y: number, key: string) => Phaser.GameObjects.Image,
): void {
  const soil = farm.map.indoors ? farm.state.greenhouse : farm.state.farm;
  // On the spring farm with the glimpse art, the soil is a live dual grid layer that
  // redraws only around what changed (note 119 step 6 part B); elsewhere one picture a tile.
  const beds = farm.map.indoors ? undefined : soilLayerOf(farm);
  beds?.sync(
    [...soil.each()].map(({ x, y, plot }) => ({
      x,
      y,
      wet: plot.wateredToday,
    })),
  );
  for (const { x, y, plot } of soil.each()) {
    if (!beds) put(x, y, soilKey(plot.wateredToday)).setDepth(DEPTH.decal);
    const fert = fertilizerById(plot.fertilizer);
    if (fert) put(x, y, fertKey(fert.line)).setDepth(DEPTH.decal);
    const crop = plot.crop;
    const def = crop && cropById(crop.id);
    if (!crop || !def) continue;
    const pic = growthPicture(
      def,
      crop.daysGrown,
      soil.isRipe(x, y),
      crop.harvests > 0,
    );
    put(x, y, cropArtKey(crop.id, pic, plot.wateredToday));
  }
  // Each map shows its own sprinklers and fruit trees.
  const here = farm.store;
  for (const s of here.sprinklers.each()) put(s.x, s.y, sprinklerKey(s.id));
  // The drawn fruit trees and tea bushes (package TS1) in the season's look; the placeholders
  // draw where a sheet gave none ("Glimpse art off"). The greenhouse has no
  // winter, so its trees and bushes draw in summer.
  const season = fruitArtSeason(farm);
  const touch = farm.map.indoors ? undefined : touchOf(farm);
  for (const t of here.fruitTrees.each()) {
    const stage = fruitStageOf(t.age);
    const key =
      season &&
      (stage === 4
        ? fruitTreeGrownKey(t.id, season, t.fruit)
        : fruitTreeYoungKey(t.id, stage, season));
    if (season && key && farm.textures.exists(key)) {
      const tree = put(t.x, t.y, key);
      // The wind sways it as it does the wild trees; the fruit moves with the crown.
      // Its own key prefix, so no facing step or chop shakes it.
      const sway = fruitSway(t.id, stage);
      const hung: Phaser.GameObjects.Image[] = [];
      if (sway)
        touch?.register(`f:${tileKey(t.x, t.y)}`, tree, sway.kind, {
          row: sway.row,
          crown: true,
          hung,
        });
      if (stage < 3) {
        // The small young stages keep the foot shadow (foot 8 for the sprout, 10 after).
        standing(farm, tree, stage === 0 ? 8 : 10);
        continue;
      }
      // The big young crown and the grown tree cast the wild trees' ground shadow (owner,
      // 2026-12-12). Young trees never show fruit.
      const base = trunkBase(tree, key);
      const foot = groundShadow(
        farm,
        base.x,
        base.y,
        "tree",
        tree.displayWidth,
      );
      const fruit = fruitOnKey(t.id, season);
      if (stage === 4 && farm.textures.exists(fruit)) {
        const ts = farm.map.tileSize;
        const left = (t.x + 0.5) * ts - tree.width / 2;
        const top = (t.y + 1) * ts - tree.height;
        const [ax, ay] = artAnchor(fruit) ?? [0, 0]; // the fruit's top left in its cell
        for (const [fx, fy] of fruitSpots(t.id, t.fruit)) {
          const image = farm.add
            .image(left + fx - ax, top + fy - ay, fruit)
            .setOrigin(0, 0)
            .setDepth(tree.depth);
          farm.uiCamera.ignore(image);
          farm.sprites.push(image);
          hung.push(image);
        }
      }
      // Both hide the farmer behind them, so they fade as the wild trees do, fruit and all.
      farm.canopies.add(
        tree,
        artAnchor(key)?.[1] ?? tree.height - 1,
        farm.map.tileSize,
        { shadow: foot, followers: hung },
      );
      continue;
    }
    standing(farm, put(t.x, t.y, fruitTreeKey(stage)), 10);
    if (t.fruit > 0) put(t.x, t.y, fruitOnTreeKey(t.id));
  }
  for (const b of here.teaBushes.each()) {
    const key = season && teaBushKey(teaStageOf(b.age), b.leaves, season);
    const drawn = !!key && farm.textures.exists(key);
    const image = drawn
      ? put(b.x, b.y, key)
      : put(b.x, b.y, fruitTreeKey(teaStageOf(b.age) * 2)).setTint(0x7fd66a);
    touch?.register(
      `b:${tileKey(b.x, b.y)}`,
      standing(farm, image, 10),
      "bush",
    );
  }
  drawGardenPots(farm, put);
}

/** Garden pots (note 97): the pot, and the crop or tea bush growing in it. */
export function drawGardenPots(
  farm: FarmScene,
  put: (x: number, y: number, key: string) => Phaser.GameObjects.Image,
): void {
  for (const p of potsOf(farm.state, farm.map)) {
    put(p.x, p.y, GARDEN_POT_KEY);
    const look = potLook(p);
    if (look?.kind === "tea") {
      const season = fruitArtSeason(farm);
      const key =
        season && teaBushKey(teaStageOf(look.age), look.leaves, season);
      if (key && farm.textures.exists(key)) put(p.x, p.y, key);
      else
        put(p.x, p.y, fruitTreeKey(teaStageOf(look.age) * 2)).setTint(0x7fd66a);
    } else if (look?.kind === "crop") {
      const def = cropById(look.id);
      if (def) {
        const pic = growthPicture(def, look.daysGrown, look.ripe, look.regrown);
        put(p.x, p.y, cropArtKey(look.id, pic, false));
      }
    }
  }
}

/** Goods lying still; a pile still in the air is drawn by `GroundDrops`. */
function drawPiles(
  farm: FarmScene,
  put: (x: number, y: number, key: string) => Phaser.GameObjects.Image,
  piles: readonly Pile[],
): void {
  for (const p of piles) {
    const key = iconKey(p.id);
    if (!key || farm.drops.airborne(p)) continue;
    const image = put(p.x, p.y, key);
    const n = pileNudge(piles, p);
    image.x += n.x;
    image.y += n.y;
  }
}

/** What stands and lies outdoors: forage, weeds, twigs, machines, trees and goods on the ground. */
export function drawWorld(
  farm: FarmScene,
  put: (x: number, y: number, key: string) => Phaser.GameObjects.Image,
): void {
  // Goods left on a mine floor lie in that floor's own ground.
  if (farm.floorState) drawPiles(farm, put, farm.floorState.ground.each());
  if (!farm.outdoorWorld) return;
  // The shade under the trees follows the trees (note 164).
  syncTreeShade(farm, farm.state.trees);
  for (const { x, y, id } of farm.state.forage.each()) put(x, y, forageKey(id));
  for (const s of farm.state.spots.each())
    put(s.x, s.y, SPOT_KEY).setDepth(DEPTH.decal);
  const touch = touchOf(farm);
  const looks = clutterLooks(farm);
  if (farm.outdoorSoil && areaOf(farm.state) === undefined)
    for (const t of farm.state.grass.each()) {
      const image = put(
        t.x,
        t.y,
        looks && farm.textures.exists(grassLookKey(t.x, t.y, looks))
          ? grassLookKey(t.x, t.y, looks)
          : GRASS_KEY,
      ).setDepth(DEPTH.decal);
      touch?.register(`g:${tileKey(t.x, t.y)}`, image, "rustle");
    }
  for (const w of farm.state.weeds.each()) {
    const image = put(
      w.x,
      w.y,
      looks ? weedLookKey(w.x, w.y, looks) : WEED_KEY,
    ).setDepth(DEPTH.decal);
    if (looks) nudge(image, w.x, w.y);
    touch?.register(`w:${tileKey(w.x, w.y)}`, image, "rustle");
  }
  // Twigs draw one of four pictures by tile, nudged as stones and weeds (step 11.8a).
  const twigs =
    looks && farm.textures.exists(twigLookKey(0, 0, looks)) ? looks : undefined;
  // A twig near the map's trees may draw a fallen branch (step 12.13); the map's own list.
  const treeTiles = twigs
    ? new Set(farm.map.trees.map((t) => tileKey(t.x, t.y)))
    : undefined;
  for (const t of farm.state.twigs.each()) {
    // Without the looks there are no trees to ask after, and nothing is kept.
    let wooded = treeTiles
      ? woodedByMap.get(farm.map)?.get(tileKey(t.x, t.y))
      : false;
    if (wooded === undefined) {
      wooded = countNear(treeTiles!, t.x, t.y, TREE_NEAR_RADIUS) > 0;
      let known = woodedByMap.get(farm.map);
      if (!known) woodedByMap.set(farm.map, (known = new Map()));
      known.set(tileKey(t.x, t.y), wooded);
    }
    const image = put(
      t.x,
      t.y,
      twigs ? twigLookKey(t.x, t.y, twigs, wooded) : TWIG_KEY,
    ).setDepth(DEPTH.decal);
    if (twigs) nudge(image, t.x, t.y);
  }
  for (const m of farm.state.machines.each()) {
    const img = standing(farm, put(m.x, m.y, machineKey(m.id)));
    if (machineWorking(farm.state, m)) startLoop(farm, img, m.id, m.x, m.y);
    if (jobDone(farm.state, m)) readyMark(put, m.x, m.y);
  }
  drawFurnace(farm, put);
  const ts = farm.map.tileSize;
  const shadows = glimpseShadows(farm);
  const shadow = (
    x: number,
    y: number,
    size: ShadowSize,
    crownWidth?: number,
  ) => groundShadow(farm, x, y, size, crownWidth);
  const wood = woodLooks(farm);
  // A tree of the opened woods stands as the woods drew it (note 165): nudged and mirrored.
  const putTree = (x: number, y: number, key: string, planted?: boolean) =>
    standAsWoods(put(x, y, key), farm.map, x, y, planted);
  for (const t of farm.state.trees.each()) {
    const big = bigTreeKey(farm, t);
    const young = big ? undefined : youngLookKey(farm, t);
    if (big) {
      const image = putTree(t.x, t.y, big, t.planted);
      const base = trunkBase(image, big);
      touch?.register(`t:${tileKey(t.x, t.y)}`, image, "tree");
      farm.canopies.add(image, artAnchor(big)?.[1] ?? image.height - 1, ts, {
        shadow: shadow(base.x, base.y, "tree", image.displayWidth),
      });
    } else if (wood && t.stump && t.regrow === undefined) {
      // A felled tree leaves its own kind's stump (step 12.9), the oak's if none is drawn.
      const own = t.large ? undefined : felledStumpKey(t.kind, wood);
      const key =
        own && farm.textures.exists(own) ? own : stumpLookKey(!!t.large, wood);
      if (t.large) {
        // One picture over the 2 by 2 block, sorted by its bottom row.
        put(t.x, t.y + 1, key).x += ts / 2;
        objectShadow(farm, key, (t.x + 1) * ts, (t.y + 2) * ts);
      } else {
        putTree(t.x, t.y, key, t.planted);
        objectShadow(farm, key, (t.x + 0.5) * ts, (t.y + 1) * ts);
      }
    } else if (young) {
      // A drawn young tree (step 12.9): a seed or sprout within its tile, a sapling and
      // a bush rising toward the grown tree. From the sprout on it rustles like a bush;
      // a bush, taller than the figures, fades over the player like a grown tree.
      const image = putTree(t.x, t.y, young, t.planted);
      if (t.stage > SEED_STAGE)
        touch?.register(`t:${tileKey(t.x, t.y)}`, image, "bush", {
          crown: true,
        });
      const foot =
        shadows && t.stage >= SAPLING_STAGE
          ? shadow(
              (t.x + 0.5) * ts,
              (t.y + 1) * ts - 1,
              "stump",
              image.displayWidth,
            )
          : undefined;
      if (t.stage === YOUNG_STAGE)
        farm.canopies.add(image, image.height - 1, ts, { shadow: foot });
    } else {
      const image = put(
        t.x,
        t.y,
        treeKey(t.stage, t.stump, t.large, t.regrow !== undefined),
      );
      // A young tree rustles like a bush; a grown placeholder shakes when chopped.
      if (!t.stump && t.regrow === undefined && t.stage > SEED_STAGE)
        touch?.register(
          `t:${tileKey(t.x, t.y)}`,
          image,
          t.stage < MATURE_STAGE ? "bush" : "tree",
          { crown: true },
        );
      if (shadows && (t.stump || t.large))
        shadow((t.x + 0.5) * ts, (t.y + 1) * ts - STUMP_BASE_UP, "stump");
    }
    // On a big tree the tapper and its mark sit up the trunk, below the canopy.
    const lift = big ? TRUNK_TAP_LIFT : 0;
    if (t.tap)
      put(
        t.x,
        t.y,
        t.tap.heavy ? "tapper-on-tree-heavy" : "tapper-on-tree",
      ).y -= lift;
    if (tapReady(farm.state, t)) put(t.x, t.y, MACHINE_READY_KEY).y -= lift;
  }
  // A farm's massive logs have no art layer (the Forest's log is a tile layer that
  // its flag hides). With the glimpse art each log draws one picture over its 2 by 2
  // block (its tiles share a flag); else each tile draws a placeholder. Until chopped.
  if (isFarmMap(farm.mapId)) {
    const blocks = new Map<string, { x: number; y: number }>();
    for (const l of farm.map.logs) {
      if (logCleared(farm.state, l)) continue;
      if (!wood) {
        put(l.x, l.y, LOG_KEY);
        continue;
      }
      const b = blocks.get(l.flag);
      if (!b || l.y < b.y || (l.y === b.y && l.x < b.x))
        blocks.set(l.flag, { x: l.x, y: l.y });
    }
    if (wood)
      for (const b of blocks.values()) {
        put(b.x, b.y + 1, logLookKey(wood)).x += ts / 2;
        objectShadow(farm, logLookKey(wood), (b.x + 1) * ts, (b.y + 2) * ts);
      }
  }
  drawPiles(farm, put, farm.state.ground.each());
  drawBunting(farm);
}

/** Where the farm cave's sleeping bats hang (picture, tile x, px over the map's first floor row), once fruit bats were asked in. */
const BAT_ROOSTS = [
  ["bat-roost", 2, -12],
  ["bat-roost-b", 7.25, -14],
] as const;
/** The mushroom boxes stand on the cave's ledge, a little above their tile's foot; their mould is this far up. */
const BOX_LIFT = 3;
const BOX_MOULD = 9;

/** The cave: bat fruit on the floor, or mushroom boxes and the free dehydrator. */
export function drawCave(
  farm: FarmScene,
  put: (x: number, y: number, key: string) => Phaser.GameObjects.Image,
): void {
  const cave = farm.state.cave;
  const ts = farm.map.tileSize;
  for (const f of cave.eachFruit()) {
    const key = iconKey(f.id);
    if (key) put(f.x, f.y, key);
  }
  if (cave.choice === "bats")
    for (const [name, x, lift] of BAT_ROOSTS) {
      const key = `int-cave-${name}`;
      if (!farm.textures.exists(key)) continue;
      const image = farm.add
        .image(x * ts, ts + lift, key)
        .setOrigin(0, 1)
        .setDepth(DEPTH.decal);
      farm.uiCamera.ignore(image);
      farm.sprites.push(image);
    }
  if (cave.choice !== "mushrooms") return;
  for (const s of farm.map.services) {
    if (s.kind === "mushroom-box") {
      const box = cave.boxes[Number(s.id.split("-")[1]) - 1];
      const look = `int-cave-mushroom-box${s.x % 2 ? "-b" : ""}`;
      if (farm.textures.exists(look)) {
        const drawn = put(s.x, s.y, look);
        drawn.y -= BOX_LIFT;
        // the mushroom that is ready stands in it, so the player sees which it is
        const ready = box?.ready && iconKey(box.ready);
        if (ready) {
          const cap = put(s.x, s.y, ready);
          cap.y -= BOX_LIFT + BOX_MOULD;
          cap.setDepth(drawn.depth + 0.01);
        }
        continue;
      }
      farm.ground
        .fillStyle(0x6b4a2a, 1)
        .fillRect(s.x * ts + 1, s.y * ts + 3, ts - 2, ts - 5);
      farm.ground
        .fillStyle(box?.ready ? 0xe8d8b0 : 0x3a2a1a, 1)
        .fillRect(s.x * ts + 4, s.y * ts + 5, ts - 8, ts - 9);
    } else if (s.kind === "cave-dehydrator") {
      put(s.x, s.y, machineKey("dehydrator"));
      if (caveDehydratorDone(farm.state)) readyMark(put, s.x, s.y);
    }
  }
}

/** On a festival day, hang flags over the green so the village looks changed. */
export function drawBunting(farm: FarmScene): void {
  if (!festivalDayToday(farm.state.day.clock.day)) return;
  const green = farm.map.services.find((s) => s.kind === "festival");
  if (!green) return;
  const ts = farm.map.tileSize;
  const colors = [0xd8503c, 0xf2d16b, 0x4a9fd8, 0x7ac05a];
  const g = farm.ground;
  for (let i = -3; i <= 3; i++) {
    const x = (green.x + i) * ts;
    const y = (green.y - 1) * ts;
    g.fillStyle(0x6b4a2a).fillRect(x, y, ts, 2);
    g.fillStyle(colors[(i + 3) % colors.length]!).fillTriangle(
      x + 2,
      y + 2,
      x + ts - 2,
      y + 2,
      x + ts / 2,
      y + 10,
    );
  }
}

/**
 * The hall's progress display (docs/design/40_hall_layout.md): a room is
 * dim until it is done and warm after, a room that is not ready (locked or
 * with no bundles yet) is also greyed, and the plaque lights one mark per
 * finished room. Placeholder for the real ruined and restored tiles (#58).
 */
export function drawRooms(farm: FarmScene): void {
  const { regions, tileSize: ts } = farm.map;
  farm.wash.clear();
  const hall = farm.state.hall;
  // The hall with its baked art (V6s3): the pictures show done and ready, a room not ready keeps a lighter grey
  // over its region, and the plaque's marks are pictures (`hall-draw.ts`).
  if (
    farm.mapId === HALL_ART_MAP &&
    farm.textures.exists(hallRegionKey(SHARED_REGION, "ruined"))
  ) {
    for (const region of HALL_REGIONS) {
      const room = hallRegionRoom(region);
      if (!room) continue;
      const wash = hallWash(hall.roomStatus(room));
      if (!wash) continue;
      const [x0, y0, x1, y1] = regionRect(region);
      // Wash only the room's floor, back wall and the walls that ring them, not the void the rect reaches into.
      const map = farm.map;
      const inside = (tx: number, ty: number): boolean =>
        !map.isBlocked(tx, ty) || map.isBackWall(tx, ty);
      farm.wash.fillStyle(wash[0], wash[1]);
      for (let ty = Math.floor(y0! / ts); ty < Math.ceil(y1! / ts); ty++) {
        for (let tx = Math.floor(x0! / ts); tx < Math.ceil(x1! / ts); tx++) {
          let near = false;
          for (let dy = -1; dy <= 1 && !near; dy++)
            for (let dx = -1; dx <= 1 && !near; dx++)
              near = inside(tx + dx, ty + dy);
          if (!near) continue;
          const px = Math.max(tx * ts, x0!);
          const py = Math.max(ty * ts, y0!);
          const qx = Math.min((tx + 1) * ts, x1!);
          const qy = Math.min((ty + 1) * ts, y1!);
          farm.wash.fillRect(px, py, qx - px, qy - py);
        }
      }
    }
    return;
  }
  for (const r of regions) {
    // A region that names a forage table is a patch of ground, not a hall room.
    if (r.forage !== undefined) continue;
    // A village lot and the hall forecourt are not hall rooms: their pictures stand there.
    if (r.id.startsWith("lot-") || r.id === "forecourt") continue;
    // Only the hall's own rooms are washed: other regions (the square, the bridges) are not rooms.
    if (r.id !== "plaque" && !hall.rooms.some((room) => room.id === r.id))
      continue;
    if (r.id === "plaque") {
      hall.rooms.forEach((room, i) => {
        const lit = hall.roomComplete(room.id);
        farm.wash
          .fillStyle(lit ? 0xf0c75e : 0x3a3028, 1)
          .fillRect((r.x + i) * ts + 3, r.y * ts + 5, ts - 6, ts - 10);
      });
      continue;
    }
    const status = hall.roomStatus(r.id);
    const [colour, alpha] =
      status === "done"
        ? [0xffd890, 0.12]
        : status === "ready"
          ? [0x1a1410, 0.4]
          : [0x606870, 0.6];
    farm.wash
      .fillStyle(colour, alpha)
      .fillRect(r.x * ts, r.y * ts, r.w * ts, r.h * ts);
  }
}

/**
 * While the carpenter builds the next house tier, scaffold stands on the
 * outside wall, inside the house's footprint (docs/design/41_house.md), with
 * the carpenter at work in front. Placeholder shapes until the art pass (#58).
 */
export function drawBuild(farm: FarmScene): void {
  const house = farm.map.exits.find((e) => e.map === HOUSE_MAP);
  if (!farm.state.houseBuild || !house) return;
  const ts = farm.map.tileSize;
  // The house block is 6 by 4 tiles, with its door on the bottom row.
  const left = (house.x - 2) * ts;
  const top = (house.y - 3) * ts;
  const g = farm.wash;
  g.lineStyle(3, 0x8a6a45, 1);
  for (const dx of [0, 2 * ts])
    g.lineBetween(left + dx, top, left + dx, top + 4 * ts);
  for (let row = 0; row <= 4; row += 2)
    g.lineBetween(left, top + row * ts, left + 2 * ts, top + row * ts);
  g.fillStyle(0xd9a441, 1).fillRect(
    (house.x + 2) * ts + 4,
    (house.y + 1) * ts + 2,
    ts - 8,
    ts - 4,
  );
  g.fillStyle(0x6b4f35, 1).fillRect(
    (house.x + 2) * ts + ts - 6,
    (house.y + 1) * ts,
    4,
    ts / 2,
  );
}

/** The smith's furnace by the house, once given: it stands like any other machine and works while it smelts. */
function drawFurnace(
  farm: FarmScene,
  put: (x: number, y: number, key: string) => Phaser.GameObjects.Image,
): void {
  const { gifted, job } = farm.state.furnace;
  const spot = farm.map.services.find((s) => s.kind === "furnace");
  if (!gifted || !spot) return;
  const img = standing(farm, put(spot.x, spot.y, machineKey("furnace")));
  const waiting = barsReady(farm.state);
  if (job && waiting < job.count)
    startLoop(farm, img, "furnace", spot.x, spot.y);
  if (waiting > 0) readyMark(put, spot.x, spot.y);
}

/** The pack on the store's display while there is a bigger one to buy (note 146 G10). */
export function drawPackStand(farm: FarmScene): void {
  const rooms = roomsOf(farm.mapId);
  if (!rooms || !nextBackpack(farm.state.inventory)) return;
  const stand = placedPieces(farm, rooms.plan, rooms.set).find(
    (p) => p.name === "pack-stand",
  );
  if (!stand || stand.sortY === undefined) return;
  const image = farm.add
    .image(stand.x, stand.y, pieceKey(rooms.set.prefix, "pack-stand-pack"))
    .setOrigin(0, 0)
    .setDepth(sortDepth(stand.sortY + OVER.lit));
  farm.uiCamera.ignore(image);
  farm.sprites.push(image);
}

/** The ancestors' shrine (note 83): the ring in the grass, the family stone and the four candle stands. */
export function drawShrine(farm: FarmScene): void {
  const stone = farm.map.services.find((s) => s.id === "shrine-stone");
  const day = farm.state.day.clock.day;
  const { season } = dateOf(day);
  if (!stone || !hasShrineArt(farm, season)) return;
  const ts = farm.map.tileSize;
  const { shrine } = farm.state;
  const put = (x: number, y: number, key: string, depth: number) => {
    const image = farm.add.image(x, y, key).setOrigin(0.5, 1).setDepth(depth);
    farm.uiCamera.ignore(image);
    farm.sprites.push(image);
    return image;
  };
  const foot = (t: { x: number; y: number }): [number, number] => [
    (t.x + 0.5) * ts,
    (t.y + 1) * ts,
  ];
  const [sx, sy] = foot(stone);
  put(sx, sy, RING_KEY(season), DEPTH.decal).setOrigin(0.5, 0.5);
  standing(
    farm,
    put(sx, sy, stoneKey(shrine, day, season), tileDepth(stone.y, ts)),
  );
  shrineStands(farm).forEach((s, i) => {
    const lit = i < shrine.candles;
    const [x, y] = foot(s);
    const depth = tileDepth(s.y, ts);
    standing(farm, put(x, y, standKey(i, lit, season), depth));
    const wick = WICKS[i];
    if (!lit || !wick) return;
    const flame = put(x + wick.x, y + wick.y, flameKey(0), depth + 0.01);
    playLoop(farm, flame, "shrine-flame", FLAME_LOOP, s, flameKey);
  });
}

/** A cabinet's frames and the glow of its screen, in the inn and at home. */
function liveCabinet(
  farm: FarmScene,
  image: Phaser.GameObjects.Image,
  cab: BoxCabinet,
  at: { x: number; y: number },
): void {
  playLoop(farm, image, cab.id, cab.loop, at, cab.key);
  boxGlow(farm, image, cab);
}

/** The screen's middle, above the cabinet's foot. */
const BOX_SCREEN = 21;

/** The light round a box's screen, by day too, so it is seen past who stands at it (note 157). */
function boxGlow(
  farm: FarmScene,
  box: Phaser.GameObjects.Image,
  cab: BoxCabinet,
): void {
  const key = `${cab.id}-glow`;
  if (!farm.textures.exists(key)) {
    const tex = farm.textures.createCanvas(key, 56, 48)!;
    const c = tex.getContext();
    c.fillStyle = cab.glow;
    // Rings laid over one another, in whole pixels: brightest at the screen.
    for (const r of [24, 20, 16, 12, 9])
      for (let dy = -r; dy <= r; dy++) {
        const w = Math.round(Math.sqrt(r * r - dy * dy) * 1.15);
        c.fillRect(28 - w, 24 + dy, w * 2, 1);
      }
    tex.refresh();
  }
  const glow = farm.add
    .image(box.x, box.y - BOX_SCREEN, key)
    .setBlendMode(Phaser.BlendModes.ADD)
    .setDepth(box.depth + 0.01);
  farm.uiCamera.ignore(glow);
  farm.sprites.push(glow);
  const pulse = farm.tweens.add({
    targets: glow,
    alpha: 0.55,
    duration: 900,
    yoyo: true,
    repeat: -1,
  });
  glow.once("destroy", () => pulse.remove());
}

/** The four candle stands in the order they light. */
export const shrineStands = (farm: FarmScene) =>
  farm.map.services.filter((s) => s.id.startsWith("shrine-stand-"));

/**
 * The drawn timber post box (note 119 step 11.8a) on tile (tx, ty) where the clutter art
 * draws; it stands on its tile like a prop, sorted with the figures, with a soft shadow
 * (step 12.20; the picture's post is its middle, a pixel left of the tile's). Look only:
 * the service tile and its collision are as before. False when the art is off.
 */
function putMailboxPicture(
  farm: FarmScene,
  tx: number,
  ty: number,
  flagUp: boolean,
): boolean {
  const ts = farm.map.tileSize;
  const looks = clutterLooks(farm);
  const key = looks && mailboxLookKey(flagUp, looks);
  if (!key || !farm.textures.exists(key)) return false;
  const x = tx * ts;
  const y = ty * ts;
  const shadow = propShadow(farm, x + ts / 2 - 1, y + ts - 1, 10);
  farm.uiCamera.ignore(shadow);
  farm.sprites.push(shadow);
  const image = farm.add
    .image(x + ts / 2, y + ts, key)
    .setOrigin(0.5, 1)
    .setDepth(tileDepth(ty, ts));
  farm.uiCamera.ignore(image);
  farm.sprites.push(image);
  return true;
}

/** The farm mailbox: a post and box, with the flag up while mail waits (note 51). */
export function drawMailbox(farm: FarmScene): void {
  const spot = farm.map.services.find((s) => s.kind === "mailbox");
  if (!spot) return;
  const ts = farm.map.tileSize;
  const x = spot.x * ts;
  const y = spot.y * ts;
  // The farm's own mailbox is the host's, whoever is looking.
  const flagUp = farm.state.players.get(LOCAL_PLAYER).mail.flagUp;
  if (putMailboxPicture(farm, spot.x, spot.y, flagUp)) return;
  const g = farm.wash;
  g.fillStyle(0x6f4a22, 1).fillRect(x + 7, y + 8, 2, ts - 8);
  g.fillStyle(0x3f6f9a, 1).fillRect(x + 3, y + 3, 10, 6);
  g.fillStyle(0x2a4a6a, 1).fillRect(x + 3, y + 3, 10, 1);
  if (flagUp)
    g.fillStyle(0xd8483a, 1)
      .fillRect(x + 12, y - 1, 2, 6)
      .fillRect(x + 12, y - 1, 4, 2);
  else g.fillStyle(0xd8483a, 1).fillRect(x + 12, y + 5, 3, 2);
}

/** Placeholder colours of the three cabin looks: wall and roof (note 110 rule 2; the art pass names them). */
const CABIN_COLOURS: Record<CabinStyle, { wall: number; roof: number }> = {
  log: { wall: 0x8a5a2b, roof: 0x5a3a1c },
  stone: { wall: 0x9a9aa2, roof: 0x5f6068 },
  plank: { wall: 0xc9a869, roof: 0x8a6a3a },
};

/**
 * Guests' cabins on the farm: a coloured footprint with a door, and a mailbox post beside it with its flag up
 * while that guest has mail waiting (note 110). Placeholder shapes until the art pass.
 */
export function drawCabins(farm: FarmScene): void {
  if (!isFarmMap(farm.mapId)) return;
  const ts = farm.map.tileSize;
  const g = farm.wash;
  const pictured = new Set(cabinPictures(farm).map((p) => p.cabin));
  for (const c of farm.state.cabins?.cabins ?? []) {
    if (isLifted(farm, "cabin", c.id)) continue;
    const mail =
      c.ownerKey !== null && farm.state.players.has(c.ownerKey)
        ? farm.state.players.get(c.ownerKey).mail.flagUp
        : false;
    const m = cabinMailboxTile(c);
    if (pictured.has(c)) {
      if (putMailboxPicture(farm, m.x, m.y, mail)) continue;
    } else {
      const col = CABIN_COLOURS[c.style];
      const r = cabinRect(c);
      g.fillStyle(col.wall, 1).fillRect(r.x * ts, r.y * ts, r.w * ts, r.h * ts);
      g.fillStyle(col.roof, 1).fillRect(r.x * ts, r.y * ts, r.w * ts, ts);
      const d = cabinDoorTile(c);
      g.fillStyle(0x3a2412, 1).fillRect(
        d.x * ts + 3,
        d.y * ts + 2,
        ts - 6,
        ts - 2,
      );
    }
    const x = m.x * ts;
    const y = m.y * ts;
    g.fillStyle(0x6f4a22, 1).fillRect(x + 7, y + 8, 2, ts - 8);
    g.fillStyle(0x3f6f9a, 1).fillRect(x + 3, y + 3, 10, 6);
    g.fillStyle(0xd8483a, 1);
    if (mail) g.fillRect(x + 12, y - 1, 2, 6).fillRect(x + 12, y - 1, 4, 2);
    else g.fillRect(x + 12, y + 5, 3, 2);
  }
}

/** A yellow mark over the request board while a request waits to be taken (note 50). */
export function drawRequestMark(farm: FarmScene): void {
  const spot = farm.map.services.find((s) => s.kind === "requests");
  if (
    !spot ||
    farm.state.quests.posted(
      farm.state.day.clock.day,
      afterLastSeat(farm.state),
    ).length === 0
  )
    return;
  const ts = farm.map.tileSize;
  const x = spot.x * ts;
  const y = spot.y * ts - 12;
  farm.wash
    .fillStyle(0xf2c94c, 1)
    .fillRect(x + 7, y, 3, 7)
    .fillRect(x + 7, y + 9, 3, 3);
}

/** True when a picture draws the building or its site at `site`, so no placeholder block does. */
function pictured(farm: FarmScene, site: { x: number; y: number }): boolean {
  return farmBuildingPictures(farm).some(
    (b) => b.site.x === site.x && b.site.y === site.y,
  );
}

/** True for the building the player is moving in the placing view, which draws it by itself (note 160). */
const isLifted = (farm: FarmScene, thing: string, cabin?: number): boolean =>
  farm.lifted?.thing === thing && farm.lifted.cabin === cabin;

const COOP_TIERS: readonly CoopTier[] = ["coop", "big", "deluxe"];
const BARN_TIERS: readonly BarnTier[] = ["barn", "big", "deluxe"];

/** One built farm building to draw as a picture (note 137 F6b): key, footprint, site. */
type BuildingPicture = {
  key: string;
  site: { x: number; y: number };
  size: { w: number; h: number };
};

/**
 * The closed pictures of the built coop, barn, silo and stable, by tier and season; a
 * building whose sheet is missing ("Glimpse art off", an unloaded texture) is left out and
 * its placeholder block draws instead.
 */
function farmBuildingPictures(farm: FarmScene): BuildingPicture[] {
  if (!isFarmMap(farm.mapId)) return [];
  const season = dateOf(farm.state.day.clock.day).season;
  if (!hasGlimpseArt(season)) return [];
  const a = farm.state.animals;
  const out: BuildingPicture[] = [];
  const add = (
    key: string,
    site: { x: number; y: number } | undefined,
    size: { w: number; h: number },
  ) => {
    if (site && farm.textures.exists(key)) out.push({ key, site, size });
  };
  if (a.coopBuilt && !isLifted(farm, "coop")) {
    const tier = COOP_TIERS[coopVisibleTier(a.tier)] ?? "coop";
    add(
      coopLookKey(tier, buildingOpen(farm.state, "coop"), season),
      coopSite(farm.state, farm.mapId),
      COOP_FOOTPRINT,
    );
  }
  if (a.barnBuilt && !isLifted(farm, "barn")) {
    const tier = BARN_TIERS[barnVisibleTier(a.barnTier)] ?? "barn";
    add(
      barnLookKey(tier, buildingOpen(farm.state, "barn"), season),
      barnSite(farm.state, farm.mapId),
      BARN_FOOTPRINT,
    );
  }
  if (a.silo && !isLifted(farm, "silo"))
    add(siloLookKey(season), siloSite(farm.state, farm.mapId), SILO_FOOTPRINT);
  // The building sites (ruling 10): the carpenter's frame while the building is under way.
  if (!a.coopBuilt && a.build?.building === "coop")
    add(
      siteLookKey("coop", season),
      coopSite(farm.state, farm.mapId),
      COOP_FOOTPRINT,
    );
  if (!a.barnBuilt && a.build?.building === "barn")
    add(
      siteLookKey("barn", season),
      barnSite(farm.state, farm.mapId),
      BARN_FOOTPRINT,
    );
  if (!a.stableBuilt && a.build?.building === "stable")
    add(
      siteLookKey("stable", season),
      siteOf(farm.state, "stable", farm.mapId),
      STABLE_FOOTPRINT,
    );
  if (!a.silo && a.siloDays > 0)
    add(
      siteLookKey("silo", season),
      siloSite(farm.state, farm.mapId),
      SILO_FOOTPRINT,
    );
  if (a.stableBuilt && !isLifted(farm, "stable"))
    add(
      stableLookKey(season),
      siteOf(farm.state, "stable", farm.mapId),
      STABLE_FOOTPRINT,
    );
  return out;
}

/**
 * One building picture over its footprint, sorted by the footprint's bottom row and
 * fading on its own while the feet are behind its roof, like the greenhouse. The fade
 * row is the top of the bottom tile row (picture height less one tile).
 */
function putBuildingPicture(
  farm: FarmScene,
  put: (x: number, y: number, key: string) => Phaser.GameObjects.Image,
  b: BuildingPicture,
): void {
  const ts = farm.map.tileSize;
  const image = put(b.site.x, b.site.y + b.size.h - 1, b.key);
  image.x = (b.site.x + b.size.w / 2) * ts;
  farm.canopies.add(image, image.height - ts, ts, { alone: true });
}

/**
 * The guests' cabin pictures (note 137 F6e) by style, the cabin's own interior tier and
 * season, each with its cabin; a cabin whose sheet is missing is left out and its
 * placeholder block draws instead.
 */
export function cabinPictures(
  farm: FarmScene,
): (BuildingPicture & { cabin: Cabin })[] {
  if (!isFarmMap(farm.mapId)) return [];
  const season = dateOf(farm.state.day.clock.day).season;
  if (!hasGlimpseArt(season)) return [];
  const out: (BuildingPicture & { cabin: Cabin })[] = [];
  for (const c of farm.state.cabins?.cabins ?? []) {
    if (isLifted(farm, "cabin", c.id)) continue;
    const tier = Math.max(0, Math.min(3, c.tier)) as 0 | 1 | 2 | 3;
    const key = cabinLookKey(c.style, tier, season);
    if (farm.textures.exists(key))
      out.push({ key, site: c, size: cabinRect(c), cabin: c });
  }
  return out;
}

function drawFarmBuildingPictures(
  farm: FarmScene,
  put: (x: number, y: number, key: string) => Phaser.GameObjects.Image,
): void {
  for (const b of farmBuildingPictures(farm)) putBuildingPicture(farm, put, b);
  for (const b of cabinPictures(farm)) putBuildingPicture(farm, put, b);
}

/** A picture of a placeable, `x` and `y` its top left from the corner of its footprint, in pixels. */
export interface ThingPart {
  key: string;
  x: number;
  y: number;
  /** The row of its foot in the same pixels, or undefined for a part flat on the ground. */
  foot?: number;
}

/**
 * The pictures of a building as it stands finished, for the placing view (note 160): those the farm draws, at the
 * same place. The season's art, or spring's where the season has none; empty when neither is loaded.
 */
export function thingParts(
  farm: FarmScene,
  thing: Thing,
  cabin?: number,
): ThingPart[] {
  const a = farm.state.animals;
  const home = farm.state.cabins?.cabins.find((c) => c.id === cabin);
  const { w, h } = thingRect(thing, 0, 0);
  const ts = farm.map.tileSize;
  const partsIn = (season: Season): ThingPart[] => {
    if (thing === "pond") return pondParts(season);
    const key =
      thing === "coop"
        ? coopLookKey(
            COOP_TIERS[coopVisibleTier(a.tier)] ?? "coop",
            false,
            season,
          )
        : thing === "barn"
          ? barnLookKey(
              BARN_TIERS[barnVisibleTier(a.barnTier)] ?? "barn",
              false,
              season,
            )
          : thing === "stable"
            ? stableLookKey(season)
            : thing === "silo"
              ? siloLookKey(season)
              : thing === "greenhouse"
                ? greenhouseLookKey(true, season)
                : cabinLookKey(
                    home?.style ?? "log",
                    Math.max(0, Math.min(3, home?.tier ?? 0)) as 0 | 1 | 2 | 3,
                    season,
                  );
    if (!farm.textures.exists(key)) return [];
    const { width, height } = farm.textures.getFrame(key);
    return [
      { key, x: (w * ts - width) / 2, y: h * ts - height, foot: h * ts - 4 },
    ];
  };
  const { season } = dateOf(farm.state.day.clock.day);
  return (
    [partsIn(season), partsIn("spring")].find(
      (parts) =>
        parts.length > 0 && parts.every((p) => farm.textures.exists(p.key)),
    ) ?? []
  );
}

/** A coop or barn on the farm: a plain block, scaffolding while it is built (note 23). */
export function drawFarmBuilding(
  farm: FarmScene,
  site: { x: number; y: number } | undefined,
  size: { w: number; h: number },
  doorX: number,
  built: boolean,
  building: boolean,
  roof: number,
): void {
  if (!site || (!built && !building)) return;
  if (pictured(farm, site)) return;
  const ts = farm.map.tileSize;
  const x = site.x * ts;
  const y = site.y * ts;
  const g = farm.wash;
  if (!built) {
    g.lineStyle(3, 0x8a6a45, 1);
    for (let dx = 0; dx <= size.w; dx += 2)
      g.lineBetween(x + dx * ts, y, x + dx * ts, y + size.h * ts);
    return;
  }
  g.fillStyle(roof, 1).fillRect(x, y, size.w * ts, ts);
  g.fillStyle(0xc9a26b, 1).fillRect(x, y + ts, size.w * ts, (size.h - 1) * ts);
  if (doorX >= 0)
    g.fillStyle(0x4a3220, 1).fillRect(
      x + doorX * ts + 3,
      y + (size.h - 1) * ts + 2,
      ts - 6,
      ts - 2,
    );
}

/**
 * The greenhouse picture key (note 119 step 11.1): on a farm map in spring, when a sheet
 * gave it, the ruin before the Larder reward and the repaired house after. Otherwise
 * undefined, and `drawGreenhouse` draws the placeholder (other seasons, "Glimpse art off").
 */
function greenhouseLook(farm: FarmScene): string | undefined {
  if (!isFarmMap(farm.mapId) || isLifted(farm, "greenhouse")) return undefined;
  const season = dateOf(farm.state.day.clock.day).season;
  if (!hasGlimpseArt(season)) return undefined;
  const key = greenhouseLookKey(greenhouseRepaired(farm.state), season);
  return farm.textures.exists(key) ? key : undefined;
}

/**
 * The greenhouse on the farm, where it stands (note 60): a vine-grown ruin
 * with scaffold poles until the Larder is done, then a glass house. It is
 * drawn here, not in the map, so it can be moved. Placeholder art.
 */
export function drawGreenhouse(farm: FarmScene): void {
  if (!isFarmMap(farm.mapId) || greenhouseLook(farm)) return;
  if (isLifted(farm, "greenhouse")) return;
  const ts = farm.map.tileSize;
  const at = greenhouseSite(farm.state);
  const { w, h, doorX } = GREENHOUSE_FOOTPRINT;
  const [x, y] = [at.x * ts, at.y * ts];
  const g = farm.wash;
  if (greenhouseRepaired(farm.state)) {
    g.fillStyle(0x4f8f6a, 1).fillRect(x, y, w * ts, ts);
    g.fillStyle(0xa9d8c6, 1).fillRect(x, y + ts, w * ts, (h - 1) * ts);
    g.lineStyle(2, 0x3f6f55, 1);
    for (let dx = 0; dx <= w; dx += 2)
      g.lineBetween(x + dx * ts, y + ts, x + dx * ts, y + h * ts);
  } else {
    g.fillStyle(0x6e7a5c, 1).fillRect(x, y, w * ts, h * ts);
    g.fillStyle(0x3a5a3a, 0.55).fillRect(x, y, w * ts, h * ts);
    g.lineStyle(3, 0x8a6a45, 1);
    for (let dx = 0; dx <= w; dx += 2)
      g.lineBetween(x + dx * ts, y, x + dx * ts, y + h * ts);
  }
  g.fillStyle(0x4a3220, 1).fillRect(
    x + doorX * ts + 3,
    y + (h - 1) * ts + 2,
    ts - 6,
    ts - 2,
  );
}

export function drawCoop(farm: FarmScene): void {
  const a = farm.state.animals;
  drawFarmBuilding(
    farm,
    coopSite(farm.state, farm.mapId),
    COOP_FOOTPRINT,
    1,
    a.coopBuilt && !isLifted(farm, "coop"),
    a.build?.building === "coop" && !a.coopBuilt,
    0xb5563c,
  );
  drawFarmBuilding(
    farm,
    barnSite(farm.state, farm.mapId),
    BARN_FOOTPRINT,
    1,
    a.barnBuilt && !isLifted(farm, "barn"),
    a.build?.building === "barn" && !a.barnBuilt,
    0x8f3b2e,
  );
  drawSilo(farm);
  drawStable(farm);
}

/** The stable and the horse beside it, or where it was left. Placeholder blocks. */
export function drawStable(farm: FarmScene): void {
  const a = farm.state.animals;
  drawFarmBuilding(
    farm,
    siteOf(farm.state, "stable", farm.mapId),
    STABLE_FOOTPRINT,
    -1,
    a.stableBuilt && !isLifted(farm, "stable"),
    a.build?.building === "stable" && !a.stableBuilt,
    0x7a5a3a,
  );
  const g = farm.horseGfx?.clear();
  if (!g) return;
  const spot = farm.horseSpot();
  if (!spot) return;
  const ts = farm.map.tileSize;
  // Over the stable picture on the same row, so the horse shows under the roof.
  g.setDepth(tileDepth(spot.y, ts) + 0.05);
  g.fillStyle(0x8a5a33, 1).fillRect(
    spot.x * ts + 3,
    spot.y * ts + ts - 14,
    ts - 6,
    14,
  );
  g.fillStyle(0x5b3a1e, 1).fillRect(
    spot.x * ts + ts - 8,
    spot.y * ts + ts - 18,
    5,
    6,
  );
}

/** The silo: a round grey tower, scaffolding while it is built. */
export function drawSilo(farm: FarmScene): void {
  const site = siloSite(farm.state, farm.mapId);
  const a = farm.state.animals;
  if (!site || (!a.silo && a.siloDays <= 0) || isLifted(farm, "silo")) return;
  if (pictured(farm, site)) return;
  const ts = farm.map.tileSize;
  const x = site.x * ts;
  const y = site.y * ts;
  const g = farm.wash;
  if (!a.silo) {
    g.lineStyle(3, 0x8a6a45, 1);
    for (let dx = 0; dx <= SILO_FOOTPRINT.w; dx += 1)
      g.lineBetween(x + dx * ts, y, x + dx * ts, y + SILO_FOOTPRINT.h * ts);
    return;
  }
  g.fillStyle(0x9aa0a6, 1).fillRect(
    x + 4,
    y + ts,
    SILO_FOOTPRINT.w * ts - 8,
    (SILO_FOOTPRINT.h - 1) * ts,
  );
  g.fillStyle(0x6e747a, 1).fillRect(
    x + 2,
    y + 4,
    SILO_FOOTPRINT.w * ts - 4,
    ts,
  );
}
