import { joinLine } from "./join-line";
import { LANTERN_BOX } from "../core/lanternbox";
import { itemWords } from "../core/itemwords";
import { boxTiming, gains, messageKind, NewsLog } from "../core/messages";
import { deckLift } from "../core/decklift";
import { furnitureFrame } from "../core/furnitureart";
import { feastGive, lanternOn } from "../core/feastexchange";
import { playFeastReveal } from "./farm-feast-reveal";
import {
  BARN_BUILT,
  stableHome,
  COOP_BUILT,
  gateAt,
  gateLine,
  passAnimalTime,
} from "../core/animals";
import { pierRunning } from "../core/marketpier";
import { DEBUG_TOOLS } from "../core/debugtools";
import {
  actionWords,
  resolveAction,
  type ActionContext,
  resolveUse,
  type ActionIntent,
  type UseContext,
} from "../core/interact";
import { LOCAL_PLAYER } from "../core/players";
import { areaOf as valleyAreaOf, VALLEY_AREAS } from "../core/valleymap";
import {
  currentGoal,
  type GoalView,
  HALL_PIN,
  servedBy,
  tickGoals,
} from "../core/goals";
import type { JournalSection } from "../core/journal";

import Phaser from "phaser";

import { saveSettings, type TouchScheme } from "../core/bindings";
import { sleep, type SleepReport } from "../core/sleep";
import {
  areaOf,
  ensureMapCreatures,
  enterArea,
  isAreaMap,
  leaveArea,
} from "../core/areas";

import {
  BRIDGE_MAP,
  bridgeState,
  FAR_BANK_LINE,
  onFarBank,
  type BridgeState,
} from "../core/bridge";
import { isNoteStone, trailSigns } from "../core/ending";
import { RING_TARGET, ringTile, stewTalk } from "../core/stew";
import { drawRing } from "./fairy-ring";
import { isTravelItem } from "../core/travel";
import { standClear, travelBy } from "./farm-travel";
import { NightGate } from "../core/onenight";
import { tuckIn } from "./bed-cover";
import { propTexture } from "./story-props";
import { eventAtTile, placesAt } from "../core/eventrun";
import {
  dueStoryScene,
  noteRooms,
  stageSong,
  STORY_VISIT,
} from "../core/storyscenes";
import { enterPiece, talkPiece, type Piece } from "../core/songs";
import {
  drawnMinutes,
  inPlaceClockHeld,
  ORGANISER,
  startParade,
} from "../core/festivalclock";
import { huntOffer, type HuntState } from "../core/seedhunt";
import {
  awardIcePrize,
  finishIceFishing,
  iceCounter,
  iceOffer,
  isHole,
  lakeShut,
  startIceFishing,
  type IceFishing,
} from "../core/icefishing";

import { unmetCount } from "../core/menupages";
import { villagerById, shownNameOf } from "../core/villagers";
import {
  giftable,
  meet,
  presentAt,
  quietVillage,
  talkTarget,
  type Present,
} from "../core/townfolk";

import type { GameState } from "../core/save";
import {
  type Held,
  heldAt,
  isLiftTool,
  slotInRow,
  stepRow,
  wheelSlot,
  toolbarSize,
} from "../core/toolbar";
import { forageFloor, pendingChoice } from "../core/professions";
import { keyLabel } from "../core/bindings";
import { tapPick, tapUse } from "../core/tapuse";
import { HALL_ART_MAP } from "../core/hall-art";
import { eat, unbuiltDoor, type Outcome } from "../core/actions";
import { doorStops, exitLanding, isWalkThrough } from "../core/doorstep";
import { dateOf } from "../core/calendar";
import {
  darknessIndoors,
  windowLight,
  POOL_WARM,
  NIGHT_MULT_INDOORS,
  nightDepth,
  SNOW_POOL_REACH,
  lampsLit,
  WINDOW_RAIN,
  nightTint,
} from "../core/clock";
import { mineLight } from "../core/minelight";
import { isRaining, isFairDry } from "../core/weather";
import {
  festivalOfMap,
  festivalDayToday,
  festivalToday,
  festivalGateHolds,
  festivalShutLine,
  walkIntoFestival,
  walkIntoPlace,
  festivalStepShut,
  isFestivalMap,
} from "../core/festivals";
import { nicheLine } from "../core/maze";

import { festivalHolds } from "../core/festivalroutes";
import { marketHolds, stallOf } from "../core/nightmarket";
import { drawHallWay, drawTrail } from "./hall-way";
import { drawGlints } from "./forage-glint";
import { holdsOf, setFlag } from "../core/worldflags";
import {
  exitToward,
  homeLegs,
  nextStretch,
  wayAhead,
  wayOn,
  wayField,
  type WayField,
} from "../core/homeway";
import { gateShutLine, parseGate } from "../core/gates";
import { mendTideBridge } from "../core/tidebridge";
import { HERMIT_LINE } from "../core/forestfolk";
import { hermitStock } from "../core/elderfruit";
import { STONEKEEPER_LINE } from "../core/smith";
import {
  hasDiamond,
  placeDiamond,
  redoLine,
  SHRINE,
  candleGlows,
  shrineNote,
  shrineStep,
  useStatue,
} from "../core/shrine";
import { tailoringLine } from "../core/tailoring";
import {
  campLine,
  QUARRY_BRIDGE_LINE,
  QUARRY_MAP,
  QUARRY_OPEN,
  YARD_EMPTY_LINE,
} from "../core/quarry";
import { FERRY_LINE, takeTreasure } from "../core/cove";
import { isBomb } from "../core/bombs";
import { cropOfSeed, itemById } from "../core/items";
import { distanceShare, rodById, waterAhead } from "../core/fishing";
import { MIXED_SEED } from "../core/weeds";
import { isIdleUse, reasonText } from "../core/tools";

import { mapFiles, maps } from "../content/maps";
import { START, baseMapId, safeSpawn } from "../core/maps";
import {
  hatCell,
  PLAYER_BODY_KEY,
  PLAYER_ORIGIN_Y,
  playerBody,
} from "./art-body";
import { bodyFrame } from "../core/body";
import { DEPTH, sortDepth, liftFigure } from "./depth";
import { FollowShadow } from "./shadows";
import type { PoseMemory } from "../core/creature-pose";
import {
  COTTAGE_ART,
  cottageDraws,
  cottageKey,
  cottageOpenTiles,
} from "../core/cottage";
import { CanopyFade, FadeLayer } from "./canopy";
import { TouchMotion } from "./touch";
import { Ambient, ambientSourcesOf } from "./ambient";
import { Fireflies } from "./fireflies";
import { Rainfall } from "./rainfall";
import { makeRainCast, showRainCast, type RainCast } from "./rain-cast";
import { Snowfall } from "./snowfall";
import { Drift } from "./drift";
import { WoodLight } from "./woodlight";
import { nightTintOn } from "../core/woodlight";
import { MillWheel } from "./mill-wheel";
import { SoilWear } from "./soilwear";
import { syncFootprints, type FootprintLayer } from "./footprint-layer";
import { soilLayerOf } from "./soil-layer";
import { tileKey } from "../core/tilekey";
import { PAINTED_FLOWER } from "../core/goods";
import { SOUTH_VIEW_ROWS } from "../core/edgewoods";
import {
  FADE_ALONE_DATA,
  FADE_FOLLOW_DATA,
  LONE_TREE_DATA,
  WOOD_CANOPY_DATA,
  WOOD_SHADOW_DATA,
  woodMarginOf,
  paintedFlowerAt,
} from "./art-terrain";
import { SHOP_DOOR_DATA, pictureLotAt } from "./art-village";
import {
  WalkState,
  syncVillagers as syncVillagerSprites,
  type VillagerSprite,
} from "./farm-walkers";
import { GateDoors } from "./gate-doors";
import { rowsOver } from "../core/interior-rooms";
import {
  furnishedInterior,
  interiorDrawn,
  outsideColour,
} from "./art-interiors";
import { drawMapArt, type MapLayerArt } from "./mapart";
import {
  BERRY_DATA,
  drawScenery,
  lightScenery,
  wakeScenery,
  WAKE_MS,
  type BerryPicture,
} from "./art-scenery";
import { withQuality } from "../core/quality";
import { berryCount, berryBushAt } from "../core/berrybushes";
import { sceneryAt, sceneryGlows, type SceneryMark } from "../core/scenerymark";
import { houseGlows } from "../core/villagelights";
import { HEDGE_NIGHT, isHedgeMap } from "../core/hedgemaze";
import {
  aheadOptions,
  artOptions,
  buildingTier,
  drawnHolds,
  houseHoldsHere,
  waysOut,
} from "./art-options";
import { BakeAhead } from "./bake-ahead";
import { MAP_PASSES } from "./map-passes";
import { POOL_KEY, poolStamp, poolTexture } from "./night-pool";

import { storeOf } from "../core/mapstore";
import { mapWithDoors } from "../core/placement";
import { cabinOwnerOfId, mapWithCabins } from "../core/cabinmap";
import { cabinSpawnTile } from "../core/cabins";
import {
  bedAt,
  bedPromptAt,
  type BedPiece,
  cabinOfHome,
  ownWakeStand,
} from "../core/homes";
import {
  farmMapOf,
  isFarmMap,
  resolveMapId,
  isWildGround,
} from "../core/farmtypes";
import { noteFarmCall } from "../core/guides";
import { pondCovering, pondStep } from "../core/pond";
import {
  dismountSafely,
  horseName,
  horseTile,
  mount,
  mountProblem,
  needsName,
  settleHorse,
  type ParkWorld,
  rideable,
  speedFactor,
} from "../core/horse";
import {
  exitOpen,
  FarmMap,
  layersAtTier,
  layerScenery,
  layerShows,
  type Exit,
  type TiledLayer,
  type TiledMapJson,
} from "../core/map";
import {
  composeShell,
  faceRow,
  type Shell,
  wallpaperRect,
} from "../core/interior-shell";
import { coveringKey, floorSource, wallSource } from "../core/coverings";
import {
  counterShutLine,
  doorShopId,
  doorShutLine,
  doorLook,
  shopDoorStates,
  shopDoor,
} from "../core/shophours";
import { FURN_STAND_STOCK } from "../core/furniturecorners";

import { traderProblem } from "../core/trader";
import { sellerProblem } from "../core/courtship";
import { PROPS_MARK, propsOf, spouseId } from "../core/spouse";
import { weddingId, weddingMorning } from "../core/courtship";
import {
  CART_IDLE_LINE,
  cartsRunning,
  herbStallProblem,
  stopOfService,
} from "../core/roomrewards";
import {
  exitLabel,
  type LabelTag,
  mergeGroups,
  mergeTags,
  serviceLabel,
  stackOffsets,
  TAG_H,
} from "../core/labels";
import {
  edgeTagAnchor,
  fadeAlpha,
  hasGlimpseArt,
  hasInteriorArt,
  isWayOut,
  isAlwaysDrawn,
  isEdgeExit,
  isWayService,
  tagMode,
  type TagMode,
  SERVICE_NEAR,
  tagWanted,
  tileGap,
  type TileRect,
} from "../core/nametags";
import {
  facingFrom,
  facingTile,
  tileOf,
  FACING_STEP,
  type Facing,
  type Vec,
} from "../core/movement";
import { aimAt } from "../core/aim";
import { createControls, type Controls } from "./controls";
import {
  DEFAULT_SCHEME,
  partsFor,
  schemeById,
  usesTap,
} from "../core/controlschemes";

import { tapStatus } from "../core/tapper";
import {
  browserSettingsStore,
  loadDeviceSettings,
  nightSave,
  resumeSave,
  setSpotProvider,
  takeSaveNotice,
} from "./storage";
import { ResumeGate } from "../core/records";
import { serialize, type ResumeSpot } from "../core/save";
import { spawnTableOf } from "../core/spawns";
import { hallRestored } from "../core/bundles";
import { isWeapon, weaponById, asksForWeapon, unarmed } from "../core/combat";
import { itemTip } from "../core/itemtip";
import { serviceThere } from "../core/presence";
import { keeperBehind, talksAcross } from "../core/counters";
import {
  controlLines,
  learn,
  LESSON_GAP_MS,
  lessonLine,
  nextLesson,
  WALKED_PX,
  type HelpDevice,
  type LessonId,
} from "../core/lessons";
import { creatureById } from "../core/creatures";

import { jobDone, statusText } from "../core/machines";
import { caskStatus } from "../core/cask";

import { chestById } from "../core/chests";
import {
  isLight,
  isLitNow,
  lightAt,
  lightMapKey,
  isHandLit,
  fireLine,
  lightLayer,
} from "../core/lights";
import { LightRedraw } from "../core/lightredraw";
import { drink, isDrink } from "../core/elixirs";

import { type LitBomb } from "../core/bombs";
import { rollStrikes } from "../core/lightning";

import { greencoatDue } from "../core/camp";

import {
  caveDehydratorDone,
  collectCaveDehydrator,
  hasCaveDehydrator,
  loadCaveDehydrator,
  pickBatFruit,
  pickMushroomBox,
} from "../core/cave";
import {
  BUILT_FLOORS,
  pillarsOf,
  floorLayout,
  floorMapJson,
  mineFloorOf,
  mineMapId,
  minesOpen,
  type Floor,
} from "../core/mines";

import type { Rocks } from "../core/rocks";
import { DECOR_ROOMS, decorById, decorKey, roomTiles } from "../core/decor";
import {
  anchorFromFaced,
  canStand,
  carryFurniture,
  footprintSize,
  furnitureById,
  nextTurn,
} from "../core/furniture";
import { hatById, HAT_HOW } from "../core/hats";
import { wornColour } from "../core/look";
import { isGiftRibbon, ribbonHatKey } from "./art-ribbons";
import { greenhouseHolds } from "../core/greenhouse";
import { isHouseMap } from "../core/house";
import { SELECTED_KEY, STATE_KEY } from "./state";
import { initReading } from "./farm-prompt";
import {
  iconKey,
  lightStillKey,
  paintPlayer,
  paintOther,
  TOOL_ICONS,
  toolTierKey,
} from "./art";
import { ToolSwing } from "./toolswing";
import type { Upgradable } from "../core/upgrades";
import { paintPet } from "./art-pet";
import {
  type PetActor,
  maybeStartArrival,
  petAction,
  petFaced,
  petTile,
  syncPet,
} from "./farm-pet";
import {
  animalAction,
  animalFaced,
  animalIdAtTile,
  animalTiles,
  syncAnimals,
  type AnimalHerd,
} from "./farm-animals";
import { clears, creatureWaiting, walkAmongCreatures } from "./farm-creatures";
import { GroundDrops } from "./drops";
import { Hud } from "./hud";
import { PANEL_BOTTOM, PANEL_LEFT_BASE } from "./hudpanel";
import { COVERS_KEY, UI_SIZE_KEY, WINDOW_FILL, WORLD_ZOOM_KEY } from "./panel";
import {
  barInsetH,
  barRoom,
  cameraBounds,
  cornerScroll,
  hudScale,
  hudSlot,
  SLOT_SMALL,
  hudContentW,
  topRowW,
  marginPad,
  padRect,
  pinchPercent,
  stepPercent,
  worldZoom,
  ZOOM_MAX,
  ZOOM_MIN,
  type Rect,
} from "../core/view";
import { makePlaceholderTextures } from "./placeholder-textures";
import { guestMayOpen } from "../core/menupages";
import type { ScreenRef } from "../core/screens";
import type { ShopStock } from "../core/shopoffers";
import { openShared } from "./guestlive";
import { bedNotice } from "../core/bednotice";
import { exhaustedSpeed, tiredWarning } from "../core/energyrules";
import { audio } from "../audio/engine";
import { setFarmProbe } from "../audio/director";
import { doorSoundFor, footstepFor } from "../core/audio";
import { surfaceAt, type Surface } from "../core/surface";
import type { BedStatus } from "../core/room";
import { weddingWaiting } from "../core/marriagecard";
import { proposalFor } from "../core/playermarriage";
import { PlayerBlocking, resolveBlocking } from "../net/interp";
import {
  currentSession,
  GuestSession,
  HostSession,
  isGuest,
  noteHostLost,
  playerNameOf,
  sendWorldIntent,
  type NetSession,
} from "../net/session";
import {
  gateShut,
  outdoorSoil,
  isOutdoorMap,
  outdoorWorld,
  tileBlocked,
  tileBlockedNoHorse,
  type BlockWorld,
} from "../core/blocking";

import {
  drawGround,
  syncFarmInside,
  drawRooms,
  drawBuild,
  drawPackStand,
  drawShrine,
  shrineStands,
  cabinPictures,
  drawCabins,
  drawMailbox,
  glimpseArtOn,
  drawRequestMark,
  drawGreenhouse,
  drawCoop,
  incubatorHead,
} from "./farm-draw";
import {
  CAMP_CHEST,
  chestLidKey,
  setChestLid,
  updateChestLids,
  type ChestDraw,
  type ChestLidState,
} from "./chest-lids";
import { updateLoops, type Looper } from "./machine-loops";
import { drawTracker } from "./farm-tracker";
import {
  tileAtPointer,
  tapMeant,
  planAt,
  cancelTap,
  dropWork,
  nextWork,
  followLight,
  meantAcross,
  goUse,
  lightTipByKeys,
  walkNear,
  walkUp,
  initTapInput,
  tapVector,
  initTapDuration,
} from "./farm-tap";
import {
  DEV_SPEED,
  PLAYER,
  SPEED,
  STEP_PX,
  TICK_MINUTES,
  TICK_MS,
} from "./farm-consts";
import {
  enterFestivalNet,
  festivalAsk,
  pollFestivalNet,
  updateHuntView,
} from "./farm-festival-net";
import {
  updateParade,
  askLeavePlace,
  homeAfterContest,
  festivalAction,
  pierKeeper,
  pierFloat,
  onLaunchLine,
  launchLanternAt,
  updateHunt,
  openFestival,
} from "./farm-festival";
import {
  updateParts,
  updateAttack,
  cast,
  updateBombs,
  detonateAll,
  strikeFlash,
  fightState,
  showHealth,
  syncCombatSettings,
  updateCombat,
  guestBlast,
  guestCombatView,
  guestSwing,
  addCreatureSprite,
  floatText,
  swing,
} from "./farm-combat";
import { RemotePlayerLayer } from "./remoteplayers";
import { mirrorAt } from "./farm-tap";
import { roomBuilding } from "../core/animal-room";
import { heaterFloor, roomAction, roomThing } from "./farm-room";
import { installDebugHooks, type DebugContext } from "./farm-debug";
import { COLOR, INK, TEXT } from "./ui-kit";
import { tickKey } from "./tick-key";
import { updatePonds } from "./pond-draw";
import { redrawKeeping } from "./sprite-keep";
import {
  effectOf,
  effectText,
  mealFactor,
  syncMealHealth,
} from "../core/meals";

/** How near a village door its name shows, in tiles. */
const DOOR_NEAR = 4;
/** How near a door has to be for the goal's box to make room for it, in tiles. */
const DOOR_SEEN = 9;

/** How far the rider is drawn above the ground, so the horse shows under them. */
const RIDER_LIFT = 6;

/** Pixels below a place's tile where a tag hung under it has its foot. */
const LOW_TAG = 18;

/** While Use is held with the axe or pickaxe, swing again this often, in milliseconds. */
const REPEAT_MS = 400;

/** How often the goals are looked at (note 148). */
const GOAL_EVERY_MS = 500;

/** Wheel movement that makes one slot step: one notch of a mouse wheel. */
const WHEEL_STEP = 100;

/** Fade time when the player walks through an exit, in milliseconds. */
const FADE_MS = 200;
/** How long the dark screen waits for the next map's ground, in milliseconds. */
const DARK_MS = 3000;
/** The fades around a night in bed (note 134). */
const SLEEP_FADE_MS = 450;
const WAKE_FADE_MS = 600;
/** Lamps that draw a soft halo at their lit head, with the head's height as a fraction down the picture or pixels from its top (note 129, ruling 2). */
const HALO_HEADS: Record<string, { top?: number; frac?: number; dx?: number }> =
  {
    "wood-lamp-post": { top: 5 },
    "iron-lamp-post": { top: 5 },
    "keepsake-lantern": { frac: 0.66, dx: -3 },
    "hollow-lantern": { frac: 0.68 },
    "gourd-lantern": { frac: 0.77 },
  };
/** The one canvas texture the drawn wallpaper and flooring of a map are composed on. */
const DECOR_CANVAS = "decor-coverings";
const HALO_KEY = "night-halo";

/** Where the scene starts. Game state lives in the game registry, not here. */
export interface SceneData {
  map: string;
  entry: string;
  /** A tile to stand on (a resumed day, note 52), if it is still open. */
  x?: number;
  y?: number;
  /** Reached by a charm (note 156): step aside if something stands on the tile. */
  land?: boolean;
}

/** Whether the map content check has run this game start (note 128, MC1). */
let mapsChecked = false;

/** How many tiles ahead the lights of a lead go, and till which day they show for a plain goal. */
const LEAD_TILES = 10;
const LEAD_DAYS = 28;
const LATE = 22 * 60;
const sameSpot = (a: Vec, b: Vec | undefined): boolean =>
  a.x === b?.x && a.y === b.y;
/** So long a walk along the lights waits for the next map's way. */
const TRAIL_WAIT_MS = 1500;
/** One light's width, in the map's pixels. */
const LEAD_SIZE = 3;

/**
 * A walkable map, a player and one `GameState`. The use key uses the held
 * tool, the end-day key sleeps (both rebindable, see `core/bindings.ts`). Walking through an exit restarts the scene on the next map; the
 * state and the selected toolbar slot survive in the game registry.
 */
export class FarmScene extends Phaser.Scene {
  state!: GameState;
  selected = 0;
  mapId: string = START.map;
  private entryName: string = START.entry;
  private restoreTile: { x: number; y: number } | undefined;
  private gate = new ResumeGate();
  leaving = false;
  /** The mine floor this map is, if it is one. */
  floor: number | undefined;
  floorState: Floor | undefined;
  /** The pit props of the mine floor shown. */
  pillars: { x: number; y: number }[] = [];
  /** False right after arriving on a ladder, until the player steps off it. */
  private ladderArmed = true;
  /** True once the player has stood off every exit tile, so a walk onto one counts. */
  private exitArmed = false;
  /** The last tile a held hoe or can worked by mouse drag. */
  private dragTile: { x: number; y: number } | undefined;
  /** The tile the held key works just now, when it is not the faced one (`dragSoilWork`). */
  private rowAim: Vec | undefined;
  /** The row a held key works: a y for a walk to the side, an x for one up or down. */
  private rowLine: number | undefined;
  /** What the press of a held key had to say. It is said when the key comes up, if no bed was worked till then. */
  private rowMiss: Outcome | undefined;
  /** The faced tile and the row while a held key picks ripe crops (`dragPicks`). */
  private pickTile: Vec | undefined;
  private pickLine: number | undefined;
  /** Conditions that currently hold, for gated exits: "mines-open" from spring 5. */
  private holds = new Set<string>();
  /** Every line said goes through here (note 146 G7): setting it is small news, `tell` opens the box. */
  get message(): string {
    return this.lastLine;
  }
  set message(text: string) {
    this.lastLine = text;
    if (text) this.news.post(text);
  }
  private lastLine = "";
  private readonly news = new NewsLog();
  private boxLines: string[] = [];
  /** The wall line last walked into, so it is said once until the player turns away. */
  private bumped = "";
  private packSeen: { state?: GameState; counts: Map<string, number> } = {
    counts: new Map(),
  };
  /** True while the Hat Parade script holds the farmer in the line (input off, note 82). */
  marching = false;
  /** This map was reached by a charm (note 156). */
  private landing = false;
  hud!: Hud;
  uiCamera!: Phaser.Cameras.Scene2D.Camera;
  /** The placeholder map labels and the world x each is centred on. */
  private halos: Phaser.GameObjects.Image[] = [];
  /** The floor patch under each window piece, drawn with the room and faded in `drawGlow`. */
  windowPatches: Phaser.GameObjects.Image[] = [];
  /** Night pictures over the village windows' glass, alpha `1 - windowLight` (note 136 W3). */
  windowNights: Phaser.GameObjects.Image[] = [];
  /** What the light map texture holds, so `drawGlow` refills it only on a change. */
  private readonly lightRedraw = new LightRedraw();
  private labelView = "";
  private hatTint = { id: "", color: 0 };
  labelTags: {
    /** Whether anything is there now; a tag over empty ground stays off (note 148). */
    there?: () => boolean;
    o: Phaser.GameObjects.Text;
    x: number;
    y: number;
    /** The object's tiles, for the near rule. */
    rect: TileRect;
    /** Always on, faded in near the player, or hidden (`core/nametags.ts`). */
    mode: TagMode;
    /** How near, when not as near as an exit. */
    near?: number;
    /** A counter's or board's tag, not a way out. */
    service: boolean;
    /** Someone stands where the tag would cover them: it makes way (`clearCounterTags`). */
    yields?: boolean;
  }[] = [];
  /** The pictures of things on the map, redrawn by `drawGround`. */
  sprites: (Phaser.GameObjects.Image | Phaser.GameObjects.Text)[] = [];
  /** Working machines playing their loops, rebuilt by `drawGround` (note 115, IR16w-B). */
  loopers: Looper[] = [];
  /** The placed chests on the scene, and the one whose lid is moving (ID7g). */
  chestDraws: ChestDraw[] = [];
  chestLid?: ChestLidState;
  /** The big tree sprites among `sprites` that fade with the player behind them (note 119). */
  /** The faded trees of both lists below, drawn as one see-through picture (note 119 step 10). */
  private fadeLayer = new FadeLayer(
    () => {
      const rt = this.add.renderTexture(0, 0, 1, 1);
      this.uiCamera.ignore(rt);
      return rt;
    },
    // A faded tree's bending crown (note 119 step 12.19).
    (image) => this.touch.partsOf(image),
  );
  canopies = new CanopyFade(this.fadeLayer);
  /** Goods bursting out and flying to the farmer (`drops.ts`). */
  drops = new GroundDrops(this);
  /** The edge wood trees the map art drew, which fade the same way; kept until the map is redrawn (note 119 step 4). */
  woodCanopies = new CanopyFade(this.fadeLayer);
  /** Weeds, grass and bushes rustle and trees shake when touched (note 119 step 11.7a, look only). */
  touch = new TouchMotion((image) => this.uiCamera.ignore(image));
  /** Water glints, bobbing pads, butterflies and birds (note 119 step 11.7b, look only). */
  ambient = new Ambient((image) => this.uiCamera.ignore(image));
  /** The sawmill's turning water wheel in the village river (note 126, WH1, look only). */
  millWheel = new MillWheel((image) => this.uiCamera.ignore(image));
  fireflies = new Fireflies((image) => this.uiCamera.ignore(image));
  /** Falling rain and its splashes (note 161, look only). */
  rainfall = new Rainfall((image) => this.uiCamera.ignore(image));
  /** Falling snow (note 162, look only). */
  snowfall = new Snowfall((image) => this.uiCamera.ignore(image));
  drift = new Drift((image) => this.uiCamera.ignore(image));
  /** The Secret Woods' dim green light and sun shafts (note 147 M6, look only). */
  woodLight = new WoodLight((o) => this.uiCamera.ignore(o));
  ground!: Phaser.GameObjects.Graphics;
  /** The light layer: glow rings of placed lights and the worn ring (note 89). */
  /** Bombs lit and counting down on this map. Never saved: they go off at once on leaving (note 89). */
  litBombs: LitBomb[] = [];
  bombFx!: Phaser.GameObjects.Graphics;
  /** Health bars over hurt creatures, redrawn every frame (host and guests). */
  creatureBars!: Phaser.GameObjects.Graphics;
  /** Bombs the host is counting down for this guest, drawn blinking until the blast message (note 109). */
  guestLit: { x: number; y: number; until: number }[] = [];
  wash!: Phaser.GameObjects.Graphics;
  /** The placeholder horse, sorted over the stable picture (note 137 F6d). */
  horseGfx?: Phaser.GameObjects.Graphics;
  /** Tracker arrows at the screen edge, on the UI camera (note 07). */
  trackerGfx!: Phaser.GameObjects.Graphics;
  /** Dusk over the farm: fades in toward nightfall, which moves by season. */
  protected night!: Phaser.GameObjects.RenderTexture;
  /** The rain cast layers (note 129 ruling 9): a multiply and an additive full-view rectangle. */
  private rainCast: RainCast = [];
  map!: FarmMap;
  /** The building tier the map was loaded at: the house rooms built so far. */
  protected tier = 0;
  /** Drawn layers that show only while a condition holds (`when` or `unless`), such as the log. */
  protected conditional: {
    drawn: { setVisible(v: boolean): unknown };
    layer: TiledLayer;
  }[] = [];
  controls!: Controls;
  player!: Phaser.GameObjects.Image;
  /** The jam rule for walking into other players, and who we may walk through now (note 53). */
  private readonly blocking = new PlayerBlocking();
  private passList: string[] = [];
  /** The multiplayer session, if any, and the other players it shows (note 53). */
  net: NetSession | undefined;
  /** Until this time (ms) no marriage card opens. */
  private cardQuiet = 0;
  remote: RemotePlayerLayer | undefined;
  private target!: Phaser.GameObjects.Rectangle;
  /** The held furniture piece's whole footprint, green where it fits and red where not (note 130 F2). */
  private preview!: Phaser.GameObjects.Rectangle;
  /** The held furniture piece's picture over its footprint preview, when it has one (note 130 FW1). */
  private previewPic!: Phaser.GameObjects.Image;
  /** The turn of the held furniture piece, and the item it was set for (reset when the held thing changes). */
  private heldRot = 0;
  private heldRotFor = "";
  /** Placeholder hat drawn on the player. */
  private hat!: Phaser.GameObjects.Image;
  /** One placeholder block per creature on this floor, by creature id. */
  creatureSprites = new Map<number, Phaser.GameObjects.Image>();
  /** Each creature's ground shadow and what its picture remembers (note 141), by the same id. */
  creatureLooks = new Map<
    number,
    { shadow: FollowShadow; memory?: PoseMemory }
  >();
  /** The soft ground shadow that follows the player (note 125 step 3). */
  playerShadow?: FollowShadow;
  /** The swing flash, drawn in the world. */
  swingFx!: Phaser.GameObjects.Graphics;
  private glints!: Phaser.GameObjects.Graphics;
  /** The lights of a lead, over the night. */
  private leadGfx!: Phaser.GameObjects.Graphics;
  toolSwing!: ToolSwing;
  /** The blow still on its way down: what it sounds like and changes shows when the tool lands. */
  private blow: (() => void) | undefined;
  /** The squares on beds waiting for the tool (`farm-tap.ts`). */
  workMarks!: Phaser.GameObjects.Graphics;
  /** The scene time before which the next weapon swing is refused. */
  swingReady = 0;
  /** The weapon last swung, for auto-attack's equip pick (note 27). */
  lastWeapon: string | undefined;
  /** Burn damage not yet a whole point of health. */
  burnDebt = 0;
  /** True while the naming dialog is open for the first ride. */
  private namingHorse = false;
  /** The pet on this map, the arrival scene flag, its naming callback and where it starts (note 122). */
  petActor?: PetActor;
  petBowl?: Phaser.GameObjects.Image;
  petScene = false;
  petNaming?: { finish: () => void };
  petStart?: { x: number; y: number };
  /** The horse under the rider while mounted (a placeholder block). */
  steed!: Phaser.GameObjects.Image;
  /** What the barn's or coop's troughs and silo showed at the last draw (note 142 N2f). */
  farmInsideSig?: string;
  /** The animals in sight as moving actors (note 140 A4b). Never saved. */
  animalHerd?: AnimalHerd;
  pos: Vec = { x: 0, y: 0 };
  facing: Facing = "down";
  /** Time spent walking, for the walk frame (note 15), and the frame shown. */
  private walkMs = 0;
  private bodyName = "down-0";
  heldMs = 0;
  /** Who aimed last: the cursor or the keys (note 46). Desktop only. */
  mouseAim = false;
  /** True while the left button is held in the world, for the axe repeat. */
  private mouseHeld = false;
  /** A row was worked by holding, beds worked one press at a time, and whether this hold was told of its reach. */
  private rowWorked = false;
  private singleBeds = 0;
  private farDragTold = false;
  /** Wheel movement not yet turned into a slot step, so a trackpad is not too fast. */
  private wheelDelta = 0;
  /** Tap-to-move (note 27): the route still to walk, and what to do at the end. */
  tapPath: Vec[] = [];
  /** Sitting on a seat (not saved): the seat tile and the tile sat down from. */
  sitting?: { seat: Vec; from: Vec };
  /** A tapped spot in the world the sling shoots at, for a moment. */
  scheme: TouchScheme = DEFAULT_SCHEME;
  tapShot?: { x: number; y: number; until: number };
  /** Villagers on this map right now and the placeholder blocks that show them (#599). */
  villagers: Present[] = [];
  villagerSprites = new Map<string, VillagerSprite>();
  /** Where each walker is behind their schedule, and the sprites a script has taken over (note 79). */
  walkers = new WalkState();
  /** The tile last checked for a heart event. */
  private eventTile = "";
  villagerStamp = -1;
  /** When the game clock last ticked (scene time), to walk the parade between ticks. */
  tickMs = 0;
  /** How long this scene has run, never set back: the pond fish swim by it. */
  swimMs = 0;
  /** The clock minute the animals have walked up to (host and single player only). */
  private animalMark: number | undefined;
  /** The running Seedswap hunt (placeholder markers and countdown). */
  hunt?: HuntState;
  huntPackets?: Map<string, Phaser.GameObjects.Image[]>;
  lanternGfx?: Phaser.GameObjects.Graphics;
  huntText?: Phaser.GameObjects.Text;
  /** The Frostday ice fishing count (placeholder, note 82). */
  ice?: IceFishing;
  tapAct?: Vec;
  /** True when the route ends in using the held item on `tapAct` (note 27). */
  tapActUses = false;
  /** The tile the last tap asked for, drawn as the target; red if no route. */
  tapMark?: {
    x: number;
    y: number;
    bad: boolean;
    /** Grey: the tap only walks, the held item has no use there. */
    walk?: boolean;
    until: number;
  };
  tapDown = false;
  tapSwinging = false;
  tapStuckMs = 0;

  /** The placing view (`PlacementScene.ts`) is this scene under its own key, drawing the farm alone. */
  constructor(key = "farm") {
    super(key);
  }

  /** The building the player is moving in the placing view: not drawn where it stands (note 160). */
  lifted?: { thing: string; cabin?: number };

  /** True from asking for a reload of this map until it starts (a frame later). */
  private reloading = false;

  /** The frame that last opened a screen over the farm. The farm pauses a frame later. */
  private openedFrame = -1;
  /** What a shop opened just now says first, taken by its screen. */
  shopWord = "";

  init(data: Partial<SceneData>): void {
    this.reloading = false;
    this.wakeSpot = undefined;
    this.driftUntil = 0;
    this.state = this.registry.get(STATE_KEY) as GameState;
    // The code painters first: they paint the default player, so the look must come after
    // (painted in create, they overwrote the chosen look on the first map until a restart).
    makePlaceholderTextures(this);
    // The saved look (cached: a repaint only when the look differs from the last paint).
    paintPlayer(this, this.state);
    paintPet(this, this.state.look.pet);
    this.net = currentSession();
    // A new map load is a new entry: the next area test offers its event (note 62, point 6).
    this.eventTile = "";
    this.registry.set(STORY_VISIT, false);
    this.saidFarBank = false;
    this.signs = [];
    this.signsKey = "";
    const wanted = safeSpawn(
      {
        map: resolveMapId(data.map ?? START.map, this.state.farmType),
        entry: data.entry ?? START.entry,
        x: data.x,
        y: data.y,
      },
      (id) =>
        mapFiles[baseMapId(id)] !== undefined || mineFloorOf(id) !== undefined,
      resolveMapId(START.map, this.state.farmType),
    );
    // An old save may name a map that is gone: start at the farm instead.
    if (wanted.replaced)
      console.warn(`Unknown map "${data.map}": starting at the farm instead.`);
    this.mapId = wanted.spawn.map;
    this.entryName = wanted.spawn.entry;
    this.landing = data.land === true;
    this.restoreTile =
      wanted.spawn.x !== undefined && wanted.spawn.y !== undefined
        ? { x: wanted.spawn.x, y: wanted.spawn.y }
        : undefined;
    this.gate = new ResumeGate();
    this.gate.seed(serialize(this.state));
    // An area map (the Forest) has its own trees, rocks and forage: set them in
    // the state while the player is here, and put the farm's back anywhere else.
    leaveArea(this.state);
    enterArea(this.state, this.mapId);
    this.state.guide.visit(this.mapId);
    this.selected =
      (this.registry.get(SELECTED_KEY) as number | undefined) ?? 0;
    this.leaving = false;
    this.marching = false;
    this.onBed = undefined;
    // A restart while in bed (the menu, a save loaded) drops the timer that would have got the farmer up.
    this.lying = undefined;
    this.woke = undefined;
    this.nightGate.open();
    this.animalHerd = undefined;
    this.petActor = undefined;
    this.petBowl = undefined;
    this.petScene = false;
    this.petNaming = undefined;
    this.ladderArmed = true;
    this.exitArmed = false;
    this.floor = mineFloorOf(this.mapId);
    this.floorState = undefined;
    // A bad effect never leaves the floor it was caught on (note 94).
    this.state.combat.effects.clear();
    this.conditional = [];
    this.refreshHolds();
    this.heldMs = 0;
    this.mouseAim = false;
    this.mouseHeld = false;
    this.wheelDelta = 0;
    dropWork();
    this.leadField = undefined;
    this.goalWait = 0;
    this.trailWait = 0;
    this.tapPath = [];
    this.tapAct = undefined;
    this.tapActUses = false;
    this.tapMark = undefined;
    this.tapDown = false;
    this.tapSwinging = false;
    this.tapStuckMs = 0;
    this.message = "";
  }

  create(): void {
    // The content check is the same on every create: once per game start (note 128, MC1), in development only.
    // The tests check every map, and on a tablet it held the first screen up for three seconds (note 148).
    if (import.meta.env.DEV && !mapsChecked) {
      mapsChecked = true;
      const problems = maps.problems();
      if (problems.length > 0)
        console.warn("Map problems:", problems.join("; "));
    }
    // First of all: the mill wheel and the wood light are kept off this camera as they are made, and a game that
    // goes on in the village or the woods had none yet, which stopped it for good (note 148).
    const { width, height } = this.scale.gameSize;
    this.uiCamera = this.cameras.add(0, 0, width, height);
    const id = this.mapId;
    // The audio director reads the world through this (note 107).
    setFarmProbe(() => ({
      day: this.state.day.clock.day,
      minutes: this.state.day.clock.minutes,
      weather: this.state.weather,
      mapId: this.mapId,
      floor: this.floor,
      ground: this.state.ground.count,
      machinesDone: [...this.state.machines.each()].filter((m) =>
        jobDone(this.state, m),
      ).length,
    }));
    if (isFestivalMap(id)) audio.sfx("festival.start");
    const day = this.state.day.clock.day;
    // A mine floor is made from the day and the floor, so it is built here and
    // cached under a key that holds the day.
    const mineLayout =
      this.floor === undefined ? undefined : floorLayout(this.floor, day);
    this.pillars = mineLayout ? pillarsOf(mineLayout.walls) : [];
    const json = mineLayout
      ? floorMapJson(mineLayout)
      : mapFiles[baseMapId(id)]!;
    // The house is one map that grows: only the layers at or below the house
    // tier are read and drawn, and the rest is black void.
    this.tier = buildingTier(this.state, id);
    const holds = drawnHolds(this.state, id);
    this.map = mineLayout
      ? FarmMap.fromTiled(json)
      : this.standingMap(json, holds);
    if (isHouseMap(id)) carryFurniture(this.state, this.map, id);
    if (this.floor !== undefined)
      this.floorState = this.state.mines.visit(this.floor, day);
    // World objects: the painted map, the player and the facing marker.
    const world: Phaser.GameObjects.GameObject[] = [];
    world.push(...this.paintMap(json, holds));
    const ts = this.map.tileSize;
    // A floor made in dangerous mode takes a red tint over the ground (placeholder).
    if (this.floorState?.dangerous)
      world.push(
        this.add
          .rectangle(
            0,
            0,
            this.map.width * ts,
            this.map.height * ts,
            0x8a1a1a,
            0.18,
          )
          .setOrigin(0)
          .setDepth(DEPTH.decal + 3),
      );
    world.push(...this.drawLabels());
    world.push(...this.drawSpouseProps(holds));
    let spawn: { x: number; y: number } = this.map.entry(this.entryName) ??
      this.map.entries[0] ?? { x: 1, y: 1 };
    // A resumed day puts the player back on the tile they left, if it is open.
    const back = this.restoreTile;
    if (
      back &&
      !this.map.isBlocked(back.x, back.y) &&
      !isNoteStone(this.mapId, back.x, back.y)
    )
      spawn = back;
    // Coming up from below lands on the ladder that was taken down.
    const ladder = this.floorState?.ladder;
    if (this.entryName === "from_below" && ladder) {
      spawn = ladder;
      this.ladderArmed = false;
    }
    this.pos = { x: (spawn.x + 0.5) * ts, y: (spawn.y + 1) * ts - 2 };
    this.steed = this.add
      .image(this.pos.x, this.pos.y, "steed")
      .setOrigin(0.5, 1)
      .setVisible(false);
    world.push(this.steed);
    this.player = this.add
      .image(this.pos.x, this.pos.y, PLAYER_BODY_KEY, "down-0")
      .setOrigin(0.5, PLAYER_ORIGIN_Y);
    this.playerShadow = new FollowShadow(this, 10);
    world.push(this.playerShadow.image);
    this.hat = this.add
      .image(0, 0, hatCell("down", 0, playerBody()).key)
      .setOrigin(0.5, PLAYER_ORIGIN_Y)
      .setVisible(false);
    this.toolSwing = new ToolSwing(this, this.player, this.hat);
    world.push(...this.toolSwing.objects());
    this.target = this.add
      .rectangle(0, 0, ts, ts)
      .setOrigin(0)
      .setStrokeStyle(1, 0xffffff, 0.6)
      .setDepth(DEPTH.decal + 2);
    this.workMarks = this.add.graphics().setDepth(DEPTH.decal + 2);
    this.preview = this.add
      .rectangle(0, 0, ts, ts, 0x40ff60, 0.3)
      .setOrigin(0)
      .setStrokeStyle(1, 0xffffff, 0.8)
      .setDepth(DEPTH.decal + 1)
      .setVisible(false);
    this.previewPic = this.add
      .image(0, 0, "__DEFAULT")
      .setOrigin(0.5, 1)
      .setAlpha(0.75)
      .setDepth(DEPTH.decal + 1.5)
      .setVisible(false);
    world.push(
      this.player,
      this.hat,
      this.target,
      this.workMarks,
      this.preview,
      this.previewPic,
    );
    this.remote = this.net
      ? new RemotePlayerLayer(
          this,
          this.net,
          this.mapId,
          (o) => this.uiCamera.ignore(o),
          () => this.map,
          (id) => paintOther(this, this.state, id),
        )
      : undefined;
    if (this.net instanceof GuestSession) {
      this.net.onHostLost(() => this.hostLost());
      // The guest's farm copy changes only when the host's `applied` comes back (no prediction).
      this.net.onChange = () => this.render();
      this.net.onNight = (n) => {
        this.inBed = false;
        // A guest at the lantern box puts it down for the night's report (note 157).
        this.scene.stop(LANTERN_BOX);
        this.open("report", { lines: n.lines, day: n.day });
      };
      const guest = this.net;
      guest.onBeds = () => this.showBeds(guest.beds);
      this.net.onRejected = (reason) => {
        this.message = `The host said no: ${reason}.`;
        this.render();
      };
      // Fainted in a fight: the host charged the cost, and they wake at home (note 109 rule 6).
      this.net.onFaint = (f) => {
        audio.sfx("player.die");
        this.tell(
          `You fainted and were carried home.${f.gold > 0 ? ` It cost ${f.gold}g.` : ""}`,
        );
        // Home is the guest's own cabin, by their bed (note 110 rule 1).
        if (f.at) this.travel(f.at.map, "door", { x: f.at.x, y: f.at.y });
        else this.travel("farm", "from_house");
      };
      // The new morning: wake where slept, or in their own home after a pass-out (note 110 rule 1).
      this.net.onWake = (w) => {
        this.inBed = false;
        // The report screen is up: wait until it closes, then stand where they woke.
        if (this.scene.isPaused()) this.pendingWake = w;
        else this.applyWake(w);
      };
    } else if (this.net instanceof HostSession) {
      // The typed-address fallback (a router that blocks broadcasts) needs the real port.
      const line = joinLine(this.net);
      if (line?.first) this.tell(line.text);
      else if (line) this.news.post(line.text);
    }
    this.swingFx = this.add.graphics().setDepth(900);
    world.push(this.swingFx);
    this.glints = this.add.graphics().setDepth(900);
    world.push(this.glints);
    this.litBombs = [];
    this.bombFx = this.add.graphics().setDepth(901);
    world.push(this.bombFx);
    this.creatureBars = this.add.graphics().setDepth(902);
    world.push(this.creatureBars);
    this.guestLit = [];
    this.watchBombs();
    this.events.once("shutdown", () => detonateAll(this, true));
    // Play time (note 52) counts under menus too, so it hangs on the game's own step. Read from the
    // clock, since Phaser smooths its delta on slow frames. A hidden page adds a second at most.
    let last = performance.now();
    const played = () => {
      const now = performance.now();
      this.state.playedMs =
        (this.state.playedMs ?? 0) + Math.min(now - last, 1000);
      last = now;
    };
    this.game.events.on(Phaser.Core.Events.STEP, played);
    this.events.once("shutdown", () =>
      this.game.events.off(Phaser.Core.Events.STEP, played),
    );
    this.creatureSprites = new Map();
    this.creatureLooks = new Map();
    syncCombatSettings(this);
    // A map with a creature spawn table (the Secret Woods) places its morning's creatures.
    if (isAreaMap(this.mapId))
      ensureMapCreatures(this.state, this.mapId, Math.random, {
        x: Math.floor(this.pos.x / this.map.tileSize),
        y: Math.floor(this.pos.y / this.map.tileSize),
      });
    for (const c of fightState(this)?.creatures ?? [])
      world.push(addCreatureSprite(this, c));
    this.hunt = this.huntPackets = this.huntText = undefined;
    this.ice = undefined;
    this.villagers = [];
    this.villagerSprites = new Map();
    this.walkers = new WalkState();
    this.villagerStamp = -1;
    this.syncVillagers(world);
    if (this.mapId === "hearthwell" && unmetCount(this.state) > 0) {
      const { day, minutes } = this.state.day.clock;
      this.message = quietVillage(this.state, day, minutes) ?? this.message;
    }
    this.makeLight(world);
    this.leadGfx = this.add.graphics().setDepth(DEPTH.night + 1);
    world.push(this.leadGfx);

    // UI objects, drawn by a second camera that does not zoom.
    const settings = loadDeviceSettings();
    this.scheme = settings.touchScheme;
    this.hud = new Hud(
      this,
      (i) => this.select(i),
      () => this.use(),
      () => this.action(),
      () => this.openMenu("pack"),
      () => this.openMenu("crafting"),
      () => this.open("hats"),
      () => this.openJournal(),
      () => this.openJournal("goals"),
      () => this.select(stepRow(this.state, this.selected, 1)),
      () => this.open("debug"),
      () => this.rotateHeld(),
      settings,
      (o) => this.cameras.main.ignore(o),
    );
    // Esc opens the menu (fixed key, note 45).
    this.events.on("resume", () => {
      this.resumedAt = performance.now();
      this.campScreenOpen = false; // never stale: closed unless its screen is up
      if (this.chestLid?.open) setChestLid(this, this.chestLid.key, false);
    });
    this.input.keyboard?.on("keydown-ESC", () =>
      this.hud.cardOpen ? this.hud.closeCard() : this.openMenu("pack"),
    );
    this.controls = createControls(
      this,
      settings,
      {
        use: () => (this.keyAim(), this.use()),
        action: () => this.actionKey(),
        eat: () => this.eatHeld(),
        rotate: () => this.rotateHeld(),
        openSkills: () => this.openMenu("skills"),
        openCraft: () => this.openMenu("crafting"),
        openMenu: () => this.openMenu("pack"),
        openHats: () => this.open("hats"),
        openJournal: () => this.openJournal(),
        openMap: () => this.openMenu("map"),
        endDay: () => this.askSleep(),
        toggleHints: () => this.hud.toggleCard(controlLines(this.helpDevice())),
        openDebug: () => this.open("debug"),
        nextRow: () => this.select(stepRow(this.state, this.selected, 1)),
        prevRow: () => this.select(stepRow(this.state, this.selected, -1)),
        selectSlot: (i) => this.select(slotInRow(this.state, this.selected, i)),
      },
      (p) => this.hud.covers(p.x, p.y),
    );
    this.trackerGfx = this.add.graphics().setDepth(9000);
    const dim = this.watchCovers();
    const ui = [
      ...this.controls.objects,
      ...this.hud.objects,
      this.trackerGfx,
      dim,
    ];

    this.uiCamera.ignore(world);
    this.cameras.main.startFollow(this.player, true).ignore(ui);
    // The canvas is the window: zoom, bounds and the HUD follow its size and
    // the zoom and UI size settings (note 64).
    this.layoutView();
    const relayout = (): void => this.layoutView();
    this.scale.on(Phaser.Scale.Events.RESIZE, relayout);
    this.events.on(Phaser.Scenes.Events.RESUME, relayout);
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      this.scale.off(Phaser.Scale.Events.RESIZE, relayout);
      this.events.off(Phaser.Scenes.Events.RESUME, relayout);
    });

    // The resume record (note 52): written when the page is hidden or closed.
    // Both writes are synchronous, which is why they work in `pagehide`.
    setSpotProvider(() => this.resumeSpot());
    const hidden = (): void => {
      if (document.visibilityState === "hidden") this.saveResume(true);
    };
    const closing = (): void => this.saveResume(true);
    document.addEventListener("visibilitychange", hidden);
    window.addEventListener("pagehide", closing);
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      document.removeEventListener("visibilitychange", hidden);
      window.removeEventListener("pagehide", closing);
      setSpotProvider(undefined);
    });

    this.initZoomControl();
    this.time.delayedCall(700, () => maybeStartArrival(this));

    // The mouse (note 46): moving the cursor hands it the aim, left-click uses
    // the held tool, right-click is Action. Touch pointers never count, and
    // the HUD gets its own clicks first.
    if (this.controls.profile === "desktop") {
      this.input.mouse?.disableContextMenu();
      const mine = (
        p: Phaser.Input.Pointer,
        over?: Phaser.GameObjects.GameObject[],
      ): boolean => !p.wasTouch && !over?.length && !this.hud.covers(p.x, p.y);
      const onMove = (p: Phaser.Input.Pointer): void => {
        if (mine(p)) this.mouseAim = true;
      };
      const onDown = (
        p: Phaser.Input.Pointer,
        over: Phaser.GameObjects.GameObject[],
      ): void => {
        if (!mine(p, over)) return;
        // On the way along the lights a click only stops the farmer; one on a light means to go on (player n24),
        // and one just beside it too: the view moves on under the mouse (player n30).
        if (this.trailOn) {
          if (!followLight(this, tileAtPointer(this, p), 2)) cancelTap(this);
          return;
        }
        if (this.tapPath.length > 0 || this.tapSwinging) cancelTap(this);
        if (!this.meantAt(p) && followLight(this, tileAtPointer(this, p)))
          return;
        this.turnToAim();
        if (this.outOfReach(p)) return;
        const meant = this.meantBeside(p);
        if (p.rightButtonDown()) this.action(meant);
        // No tool works a door, a shelf or a sign, so a left click there is Action too (note 148).
        else if (p.leftButtonDown() && meant && this.isFixture(meant))
          this.action(meant);
        // Nor does a tool work a person: the rod was cast at a villager on the bridge (note 148, player m19).
        else if (p.leftButtonDown() && meant && this.toolInHand())
          this.action(meant);
        else if (p.leftButtonDown()) {
          this.mouseHeld = true;
          this.dragTile = this.aimTile();
          this.use(tileAtPointer(this, p));
        }
      };
      const onUp = (p: Phaser.Input.Pointer): void => {
        if (!p.leftButtonDown()) this.mouseHeld = false;
      };
      // Wheel down is the next slot, up the previous (Stardew, from memory).
      const onWheel = (
        p: Phaser.Input.Pointer,
        _over: unknown,
        _dx: number,
        dy: number,
      ): void => {
        if (p.wasTouch) return;
        if (Math.sign(dy) !== Math.sign(this.wheelDelta)) this.wheelDelta = 0;
        this.wheelDelta += dy;
        while (Math.abs(this.wheelDelta) >= WHEEL_STEP) {
          const step = this.wheelDelta > 0 ? 1 : -1;
          this.wheelDelta -= step * WHEEL_STEP;
          this.select(wheelSlot(this.state, this.selected, step));
        }
      };
      this.input.on("wheel", onWheel);
      this.input.on("pointermove", onMove);
      this.input.on("pointerdown", onDown);
      this.input.on("pointerup", onUp);
      const release = (): void => void (this.mouseHeld = false);
      // A button let go while a screen had the farm paused is never seen.
      this.events.on("resume", release);
      this.events.once("shutdown", () => {
        this.events.off("resume", release);
        this.input.off("wheel", onWheel);
        this.input.off("pointermove", onMove);
        this.input.off("pointerdown", onDown);
        this.input.off("pointerup", onUp);
      });
    }

    if (this.controls.profile === "touch" && usesTap(settings.touchScheme))
      initTapInput(this);

    if (
      this.controls.profile === "touch" &&
      schemeById(settings.touchScheme).tapDuration
    )
      initTapDuration(this);

    this.reading = initReading(this);

    this.cameras.main.fadeIn(FADE_MS);
    // The villager at the door asks about the cave, once a morning.
    const today = this.state.day.clock.day;
    if (isFarmMap(this.mapId) && greencoatDue(this.state)) {
      this.time.delayedCall(400, () => this.open("greencoat"));
    } else if (isFarmMap(this.mapId) && this.state.cave.due(today)) {
      this.state.cave.shownDay = today;
      noteFarmCall(this.state);
      this.time.delayedCall(400, () => this.open("cave-choice"));
    } else if (
      isFarmMap(this.mapId) &&
      this.state.orders.introDue(today) &&
      this.state.cave.shownDay !== today
    ) {
      this.time.delayedCall(400, () => this.showOrdersIntro());
    }
    this.tickMs = 0;
    this.time.addEvent({
      delay: TICK_MS / DEV_SPEED,
      loop: true,
      callback: () => {
        // Time stands still on a festival map, as in Stardew. In a session the host's gate holds it, once every
        // player is in (note 111), whatever map the host stands on.
        // In bed for the fade: the night is under way, so the day must not run out under it.
        if (this.lying) return;
        if (
          this.net instanceof HostSession
            ? this.net.world.festival.clockHeld()
            : isFestivalMap(this.mapId) ||
              inPlaceClockHeld(
                this.state,
                this.mapId,
                hallRestored(this.state.hall),
              )
        )
          return;
        // A guest's clock follows the host's day message, so it does not tick (note 53).
        if (this.net instanceof GuestSession) return;
        this.tickMs = 0;
        const before = this.state.day.clock.minutes;
        this.state.day.act(0, TICK_MINUTES);
        // Animals walk out and in on the host's clock (note 140). Minutes spent on actions are caught up here too.
        const now = this.state.day.clock.minutes;
        passAnimalTime(
          this.state,
          Math.min(this.animalMark ?? before, before),
          now,
        );
        this.animalMark = now;
        const bolts = rollStrikes(this.state, TICK_MINUTES, Math.random);
        strikeFlash(this, bolts);
        // At rest a redraw is not felt, so there it is always done.
        this.afterAction(!bolts.strikes && this.walkMs > 0);
      },
    });
    // Restarting the scene keeps its event listeners, so drop this one on
    // shutdown or each map change would add another and run it twice.
    const resumed = (
      _sys: unknown,
      data?: {
        sleep?: boolean;
        mend?: boolean;
        goto?: { map: string; entry: string; at?: { x: number; y: number } };
      },
    ) => {
      syncCombatSettings(this);
      // Back from the night's screens: the next night may end.
      this.nightGate.open();
      if (this.pendingWake) {
        const w = this.pendingWake;
        this.pendingWake = undefined;
        return this.applyWake(w);
      }
      if (data?.sleep) return this.goToSleep();
      if (data?.mend) return this.mendBridge();
      if (data?.goto)
        return this.travel(data.goto.map, data.goto.entry, data.goto.at);
      // Passed out anywhere but at home: the morning is in the own bed's room (note 134 ruling 3, note 148).
      if (this.wakeSpot) {
        const { map, x, y } = this.wakeSpot;
        return this.travel(map, "door", { x, y });
      }
      // The night put the farm's world back under an area map: go home.
      if (isAreaMap(this.mapId) && areaOf(this.state) === undefined)
        return this.travel("farm", "from_house");
      if (this.petNaming) return this.petNaming.finish();
      if (this.namingHorse) {
        this.namingHorse = false;
        return this.getOn();
      }
      this.saveResume();
      // A new day on a mine floor: the floor is gone, so wake at home.
      if (
        this.floor !== undefined &&
        !this.state.mines.today(this.floor, this.state.day.clock.day)
      )
        return this.travel("farm", "from_house");
      // A new house tier (the carpenter finished, or the debug menu) means
      // more rooms to draw: reload the house at its door.
      if (this.tier !== buildingTier(this.state, this.mapId)) {
        this.woke = undefined;
        const data: SceneData = { map: this.mapId, entry: "door" };
        this.reloading = true;
        this.scene.restart(data);
        return;
      }
      // The bridge scene has just ended: draw and open the bridge it left.
      if (
        this.mapId === BRIDGE_MAP &&
        this.builtBridge !== bridgeState(this.state)
      ) {
        const { x, y } = this.hereTile();
        const data: SceneData = { map: this.mapId, entry: "door", x, y };
        this.reloading = true;
        this.scene.restart(data);
        return;
      }
      if (this.woke) this.getUp(this.woke);
      this.message = "";
      this.render();
      // Fall 2 of year one: the orders board goes up, in any weather.
      if (
        isFarmMap(this.mapId) &&
        this.state.orders.introDue(this.state.day.clock.day) &&
        this.state.cave.shownDay !== this.state.day.clock.day
      ) {
        this.showOrdersIntro();
        return;
      }
      // The debug menu can hand out XP that earns a profession choice.
      if (pendingChoice(this.state.skills)) this.open("profession");
    };
    this.events.on("resume", resumed);
    this.events.once("shutdown", () => this.events.off("resume", resumed));
    // A charm may put the farmer where something has since grown or been stood.
    if (this.landing) standClear(this);
    // A horse left here may now stand where it should not.
    settleHorse(
      this.state,
      this.mapId,
      this.parkWorld(),
      tileOf(this.pos, PLAYER, this.map.tileSize),
    );
    this.render();

    if (DEBUG_TOOLS) installDebugHooks(this.debugContext());
  }

  /** This map with the buildings that stand on it. */
  protected standingMap(
    json: TiledMapJson,
    holds: ReadonlySet<string>,
  ): FarmMap {
    const id = this.mapId;
    let map = maps.getWith(id, holds, this.tier);
    // The coop and barn doors stand where the buildings were placed.
    if (isFarmMap(id)) {
      map = mapWithDoors(this.state, map, id);
      // Guests' cabins stand on the farm, each with a door to its owner's home (note 110).
      map = mapWithCabins(this.state, map);
      // The cottage frees its upper roof's rows; the placeholder house keeps its block.
      const sheet = cottageKey(dateOf(this.state.day.clock.day).season);
      if (
        cottageDraws({
          mapId: id,
          houseTier: this.state.houseTier,
          hasSheet: this.textures.exists(sheet),
        })
      )
        map = map.withOpen(cottageOpenTiles(json, COTTAGE_ART));
    }
    return map;
  }

  /**
   * Paint the map and what moves on it for looks alone, and make the layers `render` draws on.
   * The play scene and the placing view both come through here, so the farm looks the same in both.
   */
  protected paintMap(
    json: TiledMapJson,
    holds: Set<string>,
    draw: typeof drawMapArt = drawMapArt,
  ): Phaser.GameObjects.GameObject[] {
    const id = this.mapId;
    const world: Phaser.GameObjects.GameObject[] = [];
    const day = this.state.day.clock.day;
    const painted = draw(
      this,
      artOptions(this.state, id, json, holds),
      MAP_PASSES,
    );
    this.builtBridge = bridgeState(this.state);
    this.bakeAhead.reset(id);
    this.goingTo = undefined;
    // After the ground is painted: the shadows take its tint.
    this.scenery = drawScenery(
      this,
      json,
      this.tier,
      holds,
      dateOf(day).season,
    );
    this.sceneryMarks = this.map.scenery;
    painted.push(...this.scenery);
    this.lampArt = painted;
    this.doorParts = [];
    for (const drawn of painted)
      for (const o of drawn.objects)
        if (o.getData(SHOP_DOOR_DATA) !== undefined) this.doorParts.push(o);
    this.doorSig = undefined;
    this.applyShopDoors();
    this.gateDoors = new GateDoors(this, this.mapId, this.map.gates);
    world.push(...this.gateDoors.images);
    for (const drawn of painted) {
      world.push(...drawn.objects);
      if (
        drawn.layer.properties?.some(
          (q) => q.name === "when" || q.name === "unless",
        )
      )
        this.conditional.push({ drawn, layer: drawn.layer });
    }

    const ts = this.map.tileSize;
    // Plots and forage sit on the tiles, under the player.
    this.ground = this.add.graphics().setDepth(DEPTH.decal);
    this.drops.reset();
    this.sprites = [];
    this.canopies.clear();
    this.woodCanopies.clear();
    this.touch.prune();
    this.berryArt = [];
    for (const { objects } of this.scenery)
      for (const o of objects) {
        const bush = o.getData(BERRY_DATA) as BerryPicture | undefined;
        if (!bush || !(o instanceof Phaser.GameObjects.Image)) continue;
        this.touch.register(`b:${tileKey(bush.x, bush.y)}`, o, "bush");
        this.berryArt.push({ bush, image: o, full: false });
      }
    this.checkBerries(true);
    for (const drawn of painted)
      for (const o of drawn.objects) {
        const anchorY = o.data?.get(WOOD_CANOPY_DATA) as number | undefined;
        // A wild area's lone bushes and saplings move as the farm's young trees (note 163).
        if (
          o.data?.get(LONE_TREE_DATA) === true &&
          o instanceof Phaser.GameObjects.Image &&
          isWildGround(this.mapId)
        )
          this.touch.register(`lone:${o.x},${o.y}`, o, "bush", { crown: true });
        if (anchorY !== undefined && o instanceof Phaser.GameObjects.Image) {
          const alone = o.data?.get(FADE_ALONE_DATA) === true;
          this.woodCanopies.add(o, anchorY, ts, {
            alone,
            followers: o.data?.get(FADE_FOLLOW_DATA) as
              Phaser.GameObjects.Image[] | undefined,
            shadow: o.data?.get(WOOD_SHADOW_DATA) as
              Phaser.GameObjects.Image | undefined,
          });
          // An edge wood tree shakes when the player walks under it (not the cottage).
          if (!alone) this.touch.register(`wood:${o.x},${o.y}`, o, "tree");
        }
      }
    // The ambient movement and the wind (step 11.7b): only where the ground painter left
    // its sources (a farm map in spring with the glimpse art on).
    this.ambient.fire = this.state.furniture.fireLit();
    this.ambient.load(this, ambientSourcesOf(this));
    this.touch.setWind(this.ambient.windField());
    this.fireflies.load(
      this,
      this.mapId,
      this.map,
      dateOf(this.state.day.clock.day).season,
      isRaining(this.state.weather),
    );
    this.rainfall.load(this, this.map);
    this.snowfall.load(this);
    this.drift.load(this);
    this.woodLight.load(this, this.mapId, this.map.tileSize);
    this.millWheel.load(
      this,
      this.map.regions,
      this.map.tileSize,
      dateOf(this.state.day.clock.day).season,
    );
    this.wash = this.add.graphics().setDepth(DEPTH.decal + 1);
    this.horseGfx = this.add.graphics();
    world.push(this.ground, this.wash, this.horseGfx);
    return world;
  }

  /** The layers of the night, the rain cast and the lamp halos, which `drawGlow` fills. */
  protected makeLight(world: Phaser.GameObjects.GameObject[]): void {
    // The light map (note 129): a camera-sized multiply layer, refilled at night when what it shows changes.
    this.night = this.add
      .renderTexture(0, 0, 16, 16)
      .setOrigin(0)
      .setRenderMode("all")
      .setBlendMode(Phaser.BlendModes.MULTIPLY)
      .setVisible(false)
      .setDepth(DEPTH.night);
    world.push(this.night);
    this.lightRedraw.invalidate();
    // A restored WebGL context has an empty light map texture.
    const redraw = () => this.lightRedraw.invalidate();
    const restored = Phaser.Renderer.Events.RESTORE_WEBGL;
    this.game.renderer.on(restored, redraw);
    this.events.once("shutdown", () =>
      this.game.renderer.off(restored, redraw),
    );
    this.rainCast = makeRainCast(this);
    world.push(...this.rainCast);
    this.halos = [];
    this.lampsWereOn = undefined;
    this.headOffsets.clear();
  }

  /** What the dev hooks need from this scene (`farm-debug.ts`). */
  private debugContext(): DebugContext {
    return {
      state: () => this.state,
      restart: (data) => this.scene.restart(data),
      setState: (state) => this.registry.set(STATE_KEY, state),
      render: () => this.render(),
      mapId: () => this.mapId,
      entryName: () => this.entryName,
      startMap: START.map,
      startEntry: START.entry,
      mapSize: () => ({ width: this.map.width, height: this.map.height }),
      tileBlocked: (x, y) => this.tileBlocked(x, y),
      cancelTap: () => cancelTap(this),
      walkTo: (x, y) => {
        cancelTap(this);
        const plan = planAt(this, { x, y });
        if (!plan) return false;
        this.tapPath = plan.path;
        return true;
      },
      face: (dir) => {
        this.keyAim();
        this.facing = dir;
      },
      snapshot: () => ({
        pos: this.pos,
        tile: tileOf(this.pos, PLAYER, this.map.tileSize),
        facing: this.facing,
        walking: this.tapPath.length > 0,
        frame: this.bodyName,
        selected: this.selected,
        target: this.aimTile(),
        exit: this.exitAtAim(),
        zoom: this.cameras.main.zoom,
        message: this.message,
        creatures: fightState(this)?.creatures ?? [],
      }),
    };
  }

  update(time: number, delta: number): void {
    this.tickMs += delta;
    this.swimMs += delta;
    if (this.blow && (this.leaving || this.toolSwing.landed)) this.landBlow();
    paintPlayer(this, this.state); // worn clothes may change under any screen
    updateLoops(this, time);
    updatePonds(this);
    const pace = this.leaving ? "dark" : this.walkMs > 0 ? "moving" : "resting";
    this.bakeAhead.step(pace, this.pos, this.goingTo?.map);
    // The screen is dark: nothing moves until the next map is painted.
    if (this.goingTo?.dark) return this.arrive();
    updateChestLids(this, performance.now());
    this.clampLabels();
    this.fadeLabels(delta);
    drawTracker(this);
    this.reading(time);
    this.tickNews(delta);
    this.tickGoal(delta);
    this.tickLessons(delta);
    this.flushBox();
    // Desktop: the toolbar goes to the top while the player is low on the screen (note 102).
    const cam = this.cameras.main;
    this.hud.followPlayer(cam.y + (this.pos.y - cam.worldView.y) * cam.zoom);
    // Cap the step so a stalled frame cannot throw the player across the map.
    const dt = Math.min(delta, 50) / 1000;
    this.drawGlow();
    updateBombs(this, dt);
    this.syncVillagers(undefined, dt);
    this.updateGateDoors(delta);
    syncPet(this, dt);
    syncAnimals(this, dt);
    syncFarmInside(this);
    if (this.net) {
      pollFestivalNet(this);
      updateHuntView(this);
    } else updateHunt(this, dt);
    // One scene at a time: a second opened in the same frame would replace the first.
    // None in the last frame before a reload, or in a frame that has opened a screen (the night's
    // report): the farm would run on under it.
    if (
      !this.lying &&
      !this.reloading &&
      this.openedFrame !== this.game.loop.frame
    )
      void (
        this.checkHeartEvent() ||
        this.checkStoryScene() ||
        this.checkWedding()
      );
    this.syncTrailSigns();
    this.syncRing();
    const marching =
      updateParade(this, dt) || this.petScene || this.lying !== undefined;
    if (marching) cancelTap(this);
    const parts = updateParts(this);
    const stick = marching ? { x: 0, y: 0 } : this.controls.vector();
    // A push on the stick overrides a tap route (tap and stick schemes).
    if (stick.x !== 0 || stick.y !== 0) cancelTap(this);
    if (!marching) this.stepTrail(dt);
    const walking = !marching && this.tapPath.length > 0;
    let v = marching ? { x: 0, y: 0 } : walking ? tapVector(this, dt) : stick;
    if (this.sitting) v = this.sitStep(v);
    updateAttack(this, parts);
    if (!walking && (v.x !== 0 || v.y !== 0)) {
      cancelTap(this);
      lightTipByKeys(this, dt);
    }
    // A diagonal walk shows the side view (owner, 2026-12-04).
    this.facing = facingFrom(v, this.facing, "side");
    if (v.x !== 0 || v.y !== 0) this.keyAim();
    const ts = this.map.tileSize;
    const before = { ...this.pos };
    const slowed =
      this.state.combat.effects.speedFactor() *
      this.state.combat.killSpeedFactor() *
      mealFactor(this.state.meals, "walk", this.state.day.clock) *
      exhaustedSpeed(this.state.day.energy.current);
    const remotes = this.net?.remotes() ?? [];
    this.pos = walkAmongCreatures(this, dt * 1000, v, {
      x: v.x * SPEED * speedFactor(this.state) * slowed * dt,
      y: v.y * SPEED * speedFactor(this.state) * slowed * dt,
    });
    if (this.net) {
      // Other players block, until the jam rule lets us through (note 53, Q5). Untested in a browser.
      const r = resolveBlocking(
        this.blocking,
        dt * 1000,
        before,
        this.pos,
        this.mapId,
        remotes,
      );
      this.pos = { x: r.x, y: r.y };
      this.passList = r.pass;
    }
    this.stepSound(Math.hypot(this.pos.x - before.x, this.pos.y - before.y));
    this.checkBedStep();
    const ahead = facingTile(this.pos, PLAYER, this.facing, ts);
    if (
      (v.x !== 0 || v.y !== 0) &&
      this.tileShutForFestival(ahead.x, ahead.y)
    ) {
      this.bump(festivalShutLine(this.state.day.clock.day));
    } else if ((v.x !== 0 || v.y !== 0) && !this.gateShut(ahead.x, ahead.y))
      this.bumped = "";
    if (v.x !== 0 || v.y !== 0) {
      const g = this.map.gateAt(ahead.x, ahead.y);
      const rule = g && parseGate(g.rule);
      if (rule && this.gateShut(ahead.x, ahead.y)) {
        this.bump(gateShutLine(this.mapId, rule));
      }
    }
    if (walking && this.tapPath.length > 0) {
      const moved = Math.hypot(this.pos.x - before.x, this.pos.y - before.y);
      this.tapStuckMs =
        moved < SPEED * dt * 0.2 && !creatureWaiting(this)
          ? this.tapStuckMs + dt * 1000
          : 0;
      // A body in the way: give up after a short wait, as note 27 says.
      if (this.tapStuckMs > 600) {
        cancelTap(this);
        this.tapMark = undefined;
      }
    }
    const riding = this.state.animals.mounted;
    // In bed the farmer lies between the bed's picture and the copy of its cover.
    const depth = this.lying ? this.lying.depth - 0.02 : sortDepth(this.pos.y);
    this.steed
      .setVisible(riding)
      .setPosition(this.pos.x, this.pos.y)
      .setDepth(depth);
    const lift = deckLift(this.map, this.pos.x, this.pos.y);
    liftFigure(this.steed, 1, lift);
    liftFigure(this.player, PLAYER_ORIGIN_Y, lift);
    liftFigure(this.hat, PLAYER_ORIGIN_Y, lift);
    const moved =
      Math.hypot(this.pos.x - before.x, this.pos.y - before.y) > 0.01;
    this.walkMs = moved ? this.walkMs + dt * 1000 : 0;
    const frame = bodyFrame(this.facing, moved, this.walkMs, riding);
    this.bodyName = frame.name;
    if (this.player.texture.key !== PLAYER_BODY_KEY)
      this.player.setTexture(PLAYER_BODY_KEY, frame.name);
    else if (this.player.frame.name !== frame.name)
      this.player.setFrame(frame.name);
    this.player
      .setPosition(
        this.pos.x,
        this.pos.y - (riding ? RIDER_LIFT : 0) + (this.sitting ? 3 : 0),
      )
      .setDepth(depth);
    this.hat.setDepth(depth);
    this.fadeLayer.under(depth);
    this.playerShadow?.place(
      this.pos.x,
      this.pos.y - lift,
      this.player.visible,
    );
    this.canopies.update(this.pos.x, this.pos.y, ts);
    this.woodCanopies.update(this.pos.x, this.pos.y, ts);
    this.touchUpdate(v);
    this.drawHat();
    this.toolSwing.update(delta * DEV_SPEED, this.heldMs > 0, moved, lift);
    this.syncNet();
    this.footprints = syncFootprints(this, this.footprints, dt * 1000);
    // Until intents exist a guest can only walk and look (note 53).
    if (!isGuest()) {
      this.repeatUse(delta * DEV_SPEED);
      this.dragSoilWork();
      this.dragPicks();
      // What the blow knocks loose flies when it lands.
      if (!this.blow) this.drops.update(delta);
      updateCombat(this, dt);
    } else guestCombatView(this);
    this.drops.updateBerries(delta);

    nextWork(this);
    if (this.outdoorWorld) {
      drawGlints(
        this.glints,
        [...this.state.forage.each(), ...this.ripeNear()],
        this.cameras.main.worldView,
        ts,
        this.time.now,
      );
    } else if (this.mapId === HALL_ART_MAP) drawHallWay(this, this.glints);
    else this.glints.clear();
    this.drawLead(ts);
    this.drawThirst(ts);
    const mark = this.tapMark;
    if (mark && this.time.now > mark.until) this.tapMark = undefined;
    const front = this.tapMark ?? this.aimTile();
    this.target.setPosition(
      front.x * ts,
      front.y * ts -
        deckLift(this.map, (front.x + 0.5) * ts, (front.y + 0.5) * ts),
    );
    this.showFootprint(front);
    // Red when the mouse points at a tile that can never be used (note 46),
    // or a tap found no route (note 27).
    const blocked = this.tapMark
      ? this.tapMark.bad
      : this.mouseAim && this.map.isBlocked(front.x, front.y);
    const grey = !!this.tapMark?.walk;
    this.target.setStrokeStyle(
      1,
      blocked ? 0xff4040 : grey ? 0x909090 : 0xffffff,
      blocked ? 0.9 : grey ? 0.5 : 0.6,
    );

    const here = tileOf(this.pos, PLAYER, ts);
    const down = this.floorState?.ladder;
    if (down && here.x === down.x && here.y === down.y) {
      if (this.ladderArmed) return this.descend();
    } else this.ladderArmed = true;
    // Walking onto an open-land exit, or out of a building, takes it. Doors into buildings need opening (click or Action).
    const found = this.map.exitUnder(here.x, here.y);
    const onExit = found && this.isWalkThrough(found) ? found : undefined;
    this.walkIntoPlaceHere(here);
    if (!onExit) this.exitArmed = true;
    else if (this.exitArmed && !this.leaving && !this.marching) {
      this.exitArmed = false;
      this.useDoor(onExit);
    }
  }

  /** The held furniture piece in a house, if any. */
  /** Sit on a seat: move onto its tile (the seat blocks walking, so no block check), face its way. */
  private sitDown(seat: { x: number; y: number; facing: Facing }): void {
    const ts = this.map.tileSize;
    const from = tileOf(this.pos, PLAYER, ts);
    cancelTap(this);
    this.sitting = { seat: { x: seat.x, y: seat.y }, from };
    this.pos = { x: (seat.x + 0.5) * ts, y: (seat.y + 1) * ts - 2 };
    this.facing = seat.facing;
    audio.sfx("world.place");
  }

  /** While sitting any move input stands up: one tile that way if free, else back where they sat down from. */
  private sitStep(v: Vec): Vec {
    const sit = this.sitting!;
    if (v.x === 0 && v.y === 0) return v;
    const ts = this.map.tileSize;
    const dx = Math.abs(v.x) >= Math.abs(v.y) ? Math.sign(v.x) : 0;
    const dy = dx === 0 ? Math.sign(v.y) : 0;
    let to = { x: sit.seat.x + dx, y: sit.seat.y + dy };
    if (this.tileBlocked(to.x, to.y)) to = sit.from;
    this.pos = { x: (to.x + 0.5) * ts, y: (to.y + 1) * ts - 2 };
    this.sitting = undefined;
    cancelTap(this);
    return { x: 0, y: 0 };
  }

  private heldPiece() {
    if (!isHouseMap(this.mapId)) return undefined;
    const held = heldAt(this.state, this.selected);
    return held.kind === "item" ? furnitureById(held.id) : undefined;
  }

  /** Show the held piece's footprint at its turn on the aimed tile, green where it fits and red where not. */
  private showFootprint(front: { x: number; y: number }): void {
    const def = this.heldPiece();
    const id = def?.id ?? "";
    if (id !== this.heldRotFor) {
      this.heldRotFor = id;
      this.heldRot = 0;
    }
    this.hud.setTurnShown((def?.turns ?? 0) > 1);
    if (!def) {
      this.preview.setVisible(false);
      this.previewPic.setVisible(false);
      this.target.setVisible(true);
      return;
    }
    const ts = this.map.tileSize;
    const [w, d] = footprintSize(def, this.heldRot);
    const a = anchorFromFaced(front, this.facing, w, d);
    const fits = canStand(
      this.state,
      this.map,
      this.mapId,
      a.x,
      a.y,
      def.id,
      this.heldRot,
    );
    this.preview
      .setPosition(a.x * ts, a.y * ts)
      .setSize(w * ts, d * ts)
      .setFillStyle(fits ? 0x40ff60 : 0xff4040, 0.3)
      .setVisible(true);
    const frame = furnitureFrame(def.id, this.heldRot, (k) =>
      this.textures.exists(k),
    );
    if (frame) {
      const pic = this.textures.get(frame.key).getSourceImage();
      this.previewPic
        .setTexture(frame.key)
        .setFlipX(frame.flipX)
        .setPosition(a.x * ts + pic.width / 2, (a.y + d) * ts)
        .setVisible(true);
    } else this.previewPic.setVisible(false);
    this.target.setVisible(false);
  }

  /** Turn the held furniture piece to its next turn (the Rotate key and the touch Turn button). */
  rotateHeld(): void {
    const def = this.heldPiece();
    if (!def || (def.turns ?? 0) < 2) return;
    this.heldRot = nextTurn(def, this.heldRot);
    audio.sfx("ui.click");
  }

  /** The distance walked since the last footstep sound, in pixels. */
  private stride = 0;

  private soilWear?: SoilWear;
  private footprints?: FootprintLayer;

  /** The soil wear effects (note 119 step 12.16), only while the glimpse soil layer is up. */
  private wearOf(): SoilWear | undefined {
    if (!soilLayerOf(this)) {
      this.soilWear?.clear();
      return undefined;
    }
    if (!this.soilWear?.alive) {
      this.soilWear = new SoilWear(this, this.map.tileSize, (g) =>
        this.uiCamera.ignore(g),
      );
      this.soilWear.setWetness(
        (x, y) =>
          !!this.state.farm.plotAt(
            Math.floor(x / this.map.tileSize),
            Math.floor(y / this.map.tileSize),
          )?.wateredToday,
      );
    }
    return this.soilWear;
  }

  /** A footstep every few tiles of walking, by the surface under the feet (note 107). */
  private stepSound(moved: number): void {
    if (moved <= 0 || this.state.animals.mounted) return;
    const wear = this.wearOf();
    if (wear) {
      const f = this.pos;
      const here = tileOf(f, PLAYER, this.map.tileSize);
      const dx = this.facing === "left" ? -1 : this.facing === "right" ? 1 : 0;
      const dy = this.facing === "up" ? -1 : this.facing === "down" ? 1 : 0;
      wear.walk(
        moved,
        f.x,
        f.y,
        dx,
        dy,
        !!this.state.farm.plotAt(here.x, here.y),
        this.time.now,
      );
    }
    this.stride += moved;
    if (this.stride < STEP_PX) return;
    this.stride = 0;
    const t = tileOf(this.pos, PLAYER, this.map.tileSize);
    audio.sfx(footstepFor(this.surfaceUnder(t.x, t.y)));
  }

  /** What the player walks on at a tile (note 150, comment 13). */
  surfaceUnder(x: number, y: number): Surface {
    return surfaceAt({
      mapId: this.mapId,
      floor: this.floor,
      season: dateOf(this.state.day.clock.day).season,
      x,
      y,
      map: this.map,
      tilled: isFarmMap(this.mapId) && !!this.state.farm.plotAt(x, y),
      covering: this.coveringUnder(x, y),
      marketPier: pierRunning(
        this.state.day.clock.day,
        this.state.day.clock.minutes,
      ),
    });
  }

  /** The flooring the player has laid on this cell, if any. */
  private coveringUnder(x: number, y: number): string | undefined {
    const laid = DECOR_ROOMS.filter(
      (r) => this.state.decor.get(decorKey(this.mapId, r.id)).floor,
    );
    if (!laid.length) return undefined;
    const json = mapFiles[baseMapId(this.mapId)];
    if (!json) return undefined;
    const holds = new Set(houseHoldsHere(this.state, this.mapId));
    const room = laid.find((r) =>
      roomTiles(json, this.tier, r, holds).floor.some(
        (c) => c.x === x && c.y === y,
      ),
    );
    return room && this.state.decor.get(decorKey(this.mapId, room.id)).floor;
  }

  /** True where stepping on the tile leads off this map: the ladder down, or a way out that is walked through. */
  wayAt(x: number, y: number): boolean {
    const down = this.floorState?.ladder;
    if (down && down.x === x && down.y === y) return true;
    const e = this.map.exitUnder(x, y);
    return !!e && this.isWalkThrough(e);
  }

  private isWalkThrough(e: Exit): boolean {
    return isWalkThrough(this.state, this.map, this.mapId, e);
  }

  /** The tier layers a growing building map shows: the house rooms or the coop size built so far. */
  /**
   * True if the farmer cannot stand on the tile: a wall, tree, rock, machine or
   * a horse left standing there (never one that is ridden or at the stable).
   */
  tileBlocked(x: number, y: number): boolean {
    return tileBlocked(this.blockWorld(), x, y);
  }

  /** `tileBlocked` for the player's own feet: a door opened by hand stops them on its step (note 146 G24). */
  walkBlocked(x: number, y: number): boolean {
    return (
      this.tileBlocked(x, y) ||
      doorStops(this.state, this.map, this.mapId, x, y)
    );
  }

  tileBlockedNoHorse(x: number, y: number): boolean {
    return tileBlockedNoHorse(this.blockWorld(), x, y);
  }

  /** What `core/blocking.ts` reads of this scene. */
  private blockWorld(): BlockWorld {
    return {
      state: this.state,
      map: this.map,
      mapId: this.mapId,
      rocks: this.rocks(),
      festivalShut: (x, y) => this.tileShutForFestival(x, y),
    };
  }

  /** What the horse may and may not stand on here (note 59, "Blocking"). */
  private parkWorld(): ParkWorld {
    const home = stableHome(this.state, this.mapId);
    const near = (x: number, y: number): boolean => {
      for (let dy = -1; dy <= 1; dy++)
        for (let dx = -1; dx <= 1; dx++) {
          const [tx, ty] = [x + dx, y + dy];
          if (
            this.map.exitAt(tx, ty) ||
            this.map.serviceAt(tx, ty) ||
            this.map.entries.some((e) => e.x === tx && e.y === ty) ||
            (home && home.x === tx && home.y === ty)
          )
            return true;
        }
      return false;
    };
    return {
      width: this.map.width,
      height: this.map.height,
      blocked: (x, y) => this.tileBlockedNoHorse(x, y),
      reserved: near,
    };
  }

  /** The sprinklers, trees and soil of the map the player is on (`mapstore.ts`). */
  get store() {
    return storeOf(this.state, this.map.indoors);
  }

  /** True where the state's plants stand: outdoors on the farm or an area map, or in the greenhouse. A room has none. */
  get growsHere(): boolean {
    return this.map.indoors || this.outdoorWorld;
  }

  /**
   * True when a tree, fruit tree or tea bush stands on this tile of this map. Rooms share tile numbers with the
   * farm, so asking the state alone finds the farm's trees at a shop counter.
   */
  treeAt(x: number, y: number): boolean {
    return (
      this.growsHere &&
      ((!this.map.indoors && !!this.state.trees.at(x, y)) ||
        !!this.store.fruitTrees.at(x, y) ||
        !!this.store.teaBushes.at(x, y))
    );
  }

  /** True on a map with the farm's soil: its trees, weeds, forage and machines live here. The greenhouse has its own soil. */
  get outdoorSoil(): boolean {
    return outdoorSoil(this.map);
  }

  /** True on a map open to the sky (`isOutdoorMap`): the outdoor night, rain and dusk lamps. */
  get openAir(): boolean {
    return isOutdoorMap(this.map, this.mapId);
  }

  /** True outdoors on the farm or an area map: the map whose trees, rocks and forage are the state's. */
  get outdoorWorld(): boolean {
    return outdoorWorld(this.map, this.mapId);
  }

  slingHeld(): boolean {
    const h = heldAt(this.state, this.selected);
    return (
      h.kind === "item" &&
      isWeapon(h.id) &&
      weaponById(h.id)?.family === "sling"
    );
  }

  /**
   * Show the villagers the schedule puts on this map (#599). Runs each frame;
   * people walk between their stops (note 79, `farm-walkers.ts`).
   */
  private syncVillagers(world?: Phaser.GameObjects.GameObject[], dt = 0): void {
    syncVillagerSprites(this, dt, !(this.net instanceof GuestSession), world);
  }

  /** The drawn doors of this map's private rooms (note 146 G6). */
  private gateDoors: GateDoors | undefined;

  private updateGateDoors(delta: number): void {
    const ts = this.map.tileSize;
    const me = {
      ...this.pos,
      ahead: facingTile(this.pos, PLAYER, this.facing, ts),
    };
    const others = [
      ...this.villagers
        .filter((v) => !v.lying)
        .map((v) => ({
          x: ((v.fx ?? v.x) + 0.5) * ts,
          y: ((v.fy ?? v.y) + 1) * ts - 1,
          ahead: v.ahead,
        })),
      ...(this.net?.remotes() ?? []).filter((p) => p.map === this.mapId),
    ];
    this.gateDoors?.update(delta, me, (g) => this.gateShut(g.x, g.y), others);
  }

  /** The tips and the action prompt, run each frame (`farm-prompt.ts`). */
  private reading!: (now: number) => void;

  /** The villager Action last talked to, to settle a tie between two people beside the faced tile. */
  lastTalkedId: string | undefined;

  /** The villager a tap was for, while its talk begins: of two people close together it is this one (note 148). */
  wantedId: string | undefined;

  /** The villager on, or beside, the faced tile. Changes nothing. */
  private villagerFaced(tile: Vec) {
    const wanted = this.villagers.find((v) => v.id === this.wantedId);
    if (wanted) return wanted;
    return talkTarget(
      this.villagers,
      tile,
      tileOf(this.pos, PLAYER, this.map.tileSize),
      this.lastTalkedId,
      // A service on the faced tile wins over someone standing beside it.
      !!this.map.serviceAt(tile.x, tile.y),
    );
  }

  /** Talk to a villager, or give them the held item (#599, note 61). Returns false if nobody is on or beside the faced tile. */
  private meetVillager(tile: Vec): boolean {
    const who = this.villagerFaced(tile);
    if (!who) return false;
    this.lastTalkedId = who.id;
    this.walkers.hold(who.id);
    // In a hedge niche a villager says their one Hollow Eve line (note 82).
    if (festivalOfMap(this.mapId)?.activity === "maze") {
      const line = nicheLine(who.id);
      if (line) {
        this.speak(who.id, line);
        return true;
      }
    }
    if (this.net && this.festivalTalkNet(who.id)) return true;
    const offer =
      this.hunt || this.net
        ? undefined
        : huntOffer(
            festivalDayToday(this.state.day.clock.day),
            this.mapId,
            who.id,
            this.state.day.clock.day,
            this.state.day.clock.minutes,
          );
    if (offer) {
      this.hunt = offer.state;
      if (offer.message) this.speak(who.id, offer.message);
      else this.message = "";
      this.render();
      return true;
    }
    if (!this.net && this.iceTalk(who.id)) return true;
    if (!this.net && who.id === ORGANISER && this.startMarch()) return true;
    const held = heldAt(this.state, this.selected);
    const hall = hallRestored(this.state.hall);
    const feast = this.net
      ? undefined
      : feastGive(
          this.state,
          this.mapId,
          who.id,
          held.kind === "item" ? held.id : undefined,
          hall,
        );
    if (feast) {
      if (feast.giver && feast.present) {
        // The reveal walks on the live farm scene, so its line stays on the message line.
        this.message = feast.message;
        playFeastReveal(this, who.id, feast.giver, feast.present);
      } else this.speak(who.id, feast.message);
      this.render();
      return true;
    }
    let heldItem = held.kind === "item" ? held.id : undefined;
    // The stew quest (note 113): Rosmarin takes the dish, so it is not also given as a gift.
    const stew =
      this.net instanceof GuestSession
        ? undefined
        : stewTalk(this.state, who.id, heldItem);
    if (stew !== undefined) heldItem = undefined;
    // Asked again before the first weapon is taken, Maren shows what she lends out (note 148).
    if (
      !heldItem &&
      stew === undefined &&
      asksForWeapon(this.state, this.mapId, who.id)
    ) {
      this.message = "";
      this.open("trainer");
      return true;
    }
    // A song or a tale comes in place of the day's line, never of a gift (note 144).
    const piece =
      this.net || heldItem || stew !== undefined
        ? undefined
        : talkPiece(this.state, this.mapId, who.id);
    if (piece) {
      meet(this.state, who.id, undefined);
      this.message = "";
      this.playPiece(piece);
      return true;
    }
    const stranger = !this.state.friendship.met(who.id);
    const r = meet(this.state, who.id, heldItem);
    // The goal sends a newcomer to Maren for a weapon: once she has said who she is, she shows them (player m9).
    if (stranger && asksForWeapon(this.state, this.mapId, who.id))
      this.events.once("resume", () =>
        this.time.delayedCall(0, () => {
          if (asksForWeapon(this.state, this.mapId, who.id))
            this.open("trainer");
        }),
      );
    // A guest's talk or gift counts on the host too, against their own friendship (note 53).
    if (this.net instanceof GuestSession)
      this.net.sendIntent({
        kind: "meet",
        id: who.id,
        ...(heldItem ? { held: heldItem } : {}),
      });
    this.message = "";
    if (r.consumed) audio.sfx(r.taste === "love" ? "gift.loved" : "gift.give");
    if (r.kiss) audio.sfx("heart.up");
    let extra = "";
    if (lanternOn(this.state, this.mapId, hall, who.id))
      extra = "A lantern hangs over this seat: hold a gift and give it.";
    // Spoken lines go to the dialogue box (note 124 U5); an empty line stays a HUD notice.
    const said = stew ?? r.message;
    if (said) this.speak(who.id, said, [...r.notes, ...(extra ? [extra] : [])]);
    else this.message = extra;
    if (r.kiss)
      floatText(
        this,
        (tile.x + 0.5) * this.map.tileSize,
        tile.y * this.map.tileSize - 4,
        "\u2665",
        "#ff7aa8",
      );
    this.render();
    return true;
  }

  /** Open the dialogue box over the paused farm with a villager's line. */
  private speak(id: string, text: string, notes?: readonly string[]): void {
    this.speakLine(
      shownNameOf(id) ?? "",
      text,
      villagerById(id) ? id : undefined,
      notes,
    );
  }

  /** A line that stops the player or is to be read: the dialogue box, as soon as it may open. */
  tell(text: string): void {
    this.lastLine = text;
    if (text && !this.boxLines.includes(text)) this.boxLines.push(text);
  }

  private flushBox(): void {
    const text = this.boxLines[0];
    if (text === undefined) return;
    const when = boxTiming({
      busy:
        this.leaving ||
        this.petScene ||
        !!this.lying ||
        this.openedFrame === this.game.loop.frame ||
        this.scene.isPaused(),
      swinging: this.toolSwing.swinging,
      activity: this.marching || !!this.hunt || !!this.ice,
    });
    if (when === "wait") return;
    this.boxLines.shift();
    if (when === "news") this.news.post(text);
    else {
      this.speakLine("", text);
      this.lastLine = text;
    }
  }

  /** The ripe crops in the picture: they glint as wild goods do (note 148, player n7 could not tell which were ripe). */
  private ripeNear(): Vec[] {
    const { soil } = this.store;
    const ts = this.map.tileSize;
    const v = this.cameras.main.worldView;
    const out: Vec[] = [];
    for (const { x, y } of soil.each())
      if (v.contains(x * ts + 8, y * ts + 8) && soil.isRipe(x, y))
        out.push({ x, y });
    return out;
  }

  /** Free slots in the backpack at the last look. */
  private packFree = 0;

  /** Item gains become news, and the news ages (note 146 G7). */
  private tickNews(delta: number): void {
    const counts = new Map<string, number>();
    const inv = this.state.inventory;
    let free = 0;
    for (let i = 0; i < inv.size; i++) {
      const s = inv.slot(i);
      if (!s) free++;
      else counts.set(s.id, (counts.get(s.id) ?? 0) + s.count);
    }
    if (this.packSeen.state === this.state)
      for (const [id, n] of gains(this.packSeen.counts, counts)) {
        // Shaken berries are told when they arrive (note 152).
        const now = n - this.drops.holdNews(id, n);
        if (now) this.news.gain(id, itemById(id)?.name ?? id, now);
      }
    // In good time, not in the middle of the first harvest (note 148, player n8).
    if (this.packSeen.state === this.state && free < 2 && this.packFree >= 2) {
      this.message = `${free ? "One place is left in" : "That was the last place in"} your backpack. The shipping bin by your house sells what you do not need.`;
      this.render();
    }
    this.packFree = free;
    this.packSeen = { state: this.state, counts };
    this.news.tick(delta);
    this.hud.showNews(this.news);
  }

  /** Until the goals are looked at again, and the words of the current one (note 148). */
  private goalWait = 0;
  private goalWords = "";
  private goalItem: string | undefined;
  private hintsOn = false;

  /** Twice a second: tick off the goals that are met, and find the next one for the goal line. */
  private tickGoal(delta: number): void {
    if (isGuest()) return this.hud.showGoal("", false, delta);
    this.goalWait -= delta;
    if (this.goalWait <= 0) {
      this.goalWait = GOAL_EVERY_MS;
      this.goalHides = this.doorUnderGoal();
      this.hintsOn = loadDeviceSettings().hints;
      const met = tickGoals(this.state);
      if (this.hintsOn) for (const d of met) this.hud.goalMet(d.title);
      // With hints off nothing is told unasked: only a place the player picked on the map leads there (note 150).
      const goal = this.hintsOn ? currentGoal(this.state) : undefined;
      this.goalItem = goal?.item;
      const line = (this.mapId === HALL_ART_MAP && goal?.inHall) || goal?.line;
      this.led = undefined;
      this.goalWords = `${line ?? ""}${goal ? this.goalWay(goal) : ""}`;
      const goalLed = this.led;
      this.led = undefined;
      const sought = this.pinWords();
      this.leadField = sought
        ? this.led
        : this.state.day.clock.day <= LEAD_DAYS
          ? goalLed
          : undefined;
      if (sought) [this.goalWords, this.goalItem] = [sought, undefined];
      else if (this.hintsOn && goal?.id !== "sleep") this.lateWords();
      // Down in the mine the hall can wait: which floor, and how to go on (note 148, player m2).
      const deep = this.hintsOn ? this.floorWords() : "";
      if (deep) [this.goalWords, this.goalItem] = [deep, undefined];
      this.endTrail(goal?.id, !!sought);
    }
    const busy =
      this.leaving ||
      this.marching ||
      this.lying ||
      this.petScene ||
      this.hunt ||
      this.ice;
    this.hud.showGoal(
      this.goalWords,
      !!this.goalWords &&
        !busy &&
        !this.goalHides &&
        !isFestivalMap(this.mapId),
      delta,
      this.goalItem,
    );
  }

  /** Where the lights led at the last look, and on which map. */
  private ledTo = { map: "", key: "", pin: false };

  /**
   * A walk along the lights ends with them: when they turn to another place the farmer stops. One who had walked home
   * went on at once along the next goal's lights, off the farm and out of a row being sown (note 148, player n16).
   */
  private endTrail(goal: string | undefined, pin: boolean): void {
    if (!this.leadField) return;
    const known = [...this.ways.fields].find(([, f]) => f === this.leadField);
    const was = this.ledTo;
    this.ledTo = { map: this.mapId, key: known?.[0] ?? goal ?? "", pin };
    if (!this.trailOn || was.map !== this.mapId || was.key === this.ledTo.key)
      return;
    cancelTap(this);
    // A place picked on the map and come to needs no word.
    if (was.pin) return;
    this.message = "The lights lead somewhere new now. See the goal box.";
    this.render();
  }

  /** From ten at night the way to bed stands in the box: at midnight it still sent a player up to the mines (player n14). */
  private lateWords(): void {
    if (this.state.day.clock.minutes < LATE) return;
    const home = this.wayHome()[0];
    // At the door and in the house no way is left to tell, and the box went back to the mines at midnight.
    this.goalWords = isHouseMap(this.mapId)
      ? "It is late. Time for bed"
      : !home && isFarmMap(this.mapId)
        ? "It is late. Go in to bed"
        : `It is late. Go home to bed${home ? ` (${home})` : ""}`;
    this.goalItem = undefined;
    this.leadField = this.homeField();
  }

  /** The way the last words of `stretch` told. */
  private led: WayField | undefined;
  /** The way the lights on the ground follow: the one in the goal's box. */
  private leadField: WayField | undefined;

  /**
   * A few lights on the ground along the way in the goal's box. Its words turn about as soon as another way is as short:
   * a player in the Forest followed them into the thickets and gave up (note 148, player n1). For a goal in the first
   * spring, for a place picked on the map at any time.
   */
  private drawLead(ts: number): void {
    this.leadGfx.clear();
    const trail = this.trailTiles();
    if (trail.length > 0)
      drawTrail(
        this.leadGfx,
        this.shownLights(trail),
        ts,
        this.time.now,
        LEAD_SIZE,
      );
  }

  /**
   * The lights as drawn: none where a click can mean work, a bed, a wild good or litter, nor where a plant below
   * reaches up to (note 148, players n22 and n28: a click on a ripe parsnip led off to the village).
   */
  shownLights(trail = this.trailTiles()): Vec[] {
    if (!this.openAir) return trail;
    const { forage, weeds, twigs } = this.state;
    const plot = (x: number, y: number) =>
      this.map.hasSoil ? this.store.soil.plotAt(x, y) : undefined;
    return trail.filter(
      ({ x, y }) =>
        !plot(x, y) &&
        !plot(x, y + 1)?.crop &&
        !forage.itemAt(x, y) &&
        !forage.itemAt(x, y + 1) &&
        !(this.map.hasSoil && (weeds.at(x, y) || twigs.at(x, y))) &&
        !this.rocks()?.at(x, y),
    );
  }

  /** The tiles of the way ahead, the one the lights lie on. */
  trailTiles(): Vec[] {
    if (!this.leadField || !this.openAir) return [];
    const at = tileOf(this.pos, PLAYER, this.map.tileSize);
    return wayAhead(this.leadField, at, LEAD_TILES);
  }

  /**
   * A light was tapped: the farmer walks the whole trail, over the edge of the map too, until another tap or the end of
   * it. By touch each errand to the village was a string of ten taps, one screen at a time (note 148, player n11).
   */
  trailOn = false;
  /** How long the walk has waited for the way on a map just come to. */
  trailWait = 0;

  private stepTrail(dt: number): void {
    if (!this.trailOn || this.leaving || this.tapPath.length > 0) return;
    this.trailWait += dt * 1000;
    if (!this.openAir || this.trailWait > TRAIL_WAIT_MS)
      return void (this.trailOn = false);
    if (!this.leadField) return;
    const at = tileOf(this.pos, PLAYER, this.map.tileSize);
    const way = wayOn(this.leadField, at);
    // A door at the end is not walked into: its prompt says what the next tap does.
    // A wild plant at the end is walked up to, and the next tap picks it.
    const wall = way.findIndex(
      (t) =>
        this.walkBlocked(t.x, t.y) ||
        (sameSpot(t, this.wildSpot) && this.wildSpot?.map === this.mapId),
    );
    this.tapPath = wall < 0 ? way : way.slice(0, wall);
    if (this.tapPath.length === 0) this.trailOn = false;
    else this.trailWait = 0;
  }

  /** True while a door close by lies under the goal's box: the box makes room for it (note 148, player m2). */
  private goalHides = false;

  private doorUnderGoal(): boolean {
    if (!this.openAir) return false;
    const cam = this.cameras.main;
    const view = cam.worldView;
    const ts = this.map.tileSize;
    const here = tileOf(this.pos, PLAYER, ts);
    return this.map.exits.some(
      (e) =>
        !isEdgeExit(e, this.map.width, this.map.height) &&
        Math.abs(e.x - here.x) <= DOOR_SEEN &&
        Math.abs(e.y - here.y) <= DOOR_SEEN &&
        [e.y - 0.5, e.y + 0.5].some((y) =>
          this.hud.goalOver(
            cam.x + ((e.x + e.w / 2) * ts - view.x) * cam.zoom,
            cam.y + (y * ts - view.y) * cam.zoom,
          ),
        ),
    );
  }

  /** "Mine, floor 2. Take the ladder down...", or nothing above ground. */
  private floorWords(): string {
    // At the top, before the first fight: player m7 of note 148 went down with a pickaxe and no word of a weapon.
    if (this.mapId === "mine" && unarmed(this.state))
      return "Before you go down: ask Maren for a weapon, or take one from the rack.";
    if (this.floor === undefined) return "";
    const at = `The mine, floor ${this.floor}.`;
    if (this.floor >= BUILT_FLOORS) return at;
    return this.floorState?.ladder
      ? `${at} The ladder marked Down leads on.`
      : `${at} Break rocks to find the ladder down.`;
  }

  /** The place picked on the map to be led to, until it is reached or the day ends (note 148, player 30). */
  private pin: { id: string; day: number } | undefined;

  get pinned(): string | undefined {
    return this.pin?.id;
  }

  /** Lead the farmer to a place of the map in the goal's box, or stop. */
  pinArea(id: string | undefined): void {
    this.pin = id ? { id, day: this.state.day.clock.day } : undefined;
    this.goalWait = 0;
  }

  /** "To the mines (go north about 60 steps, then east)", or nothing when no place is sought. */
  private pinWords(): string {
    if (!this.pin) return "";
    const { id, day } = this.pin;
    if (id === HALL_PIN) {
      if (day !== this.state.day.clock.day || this.mapId === HALL_ART_MAP) {
        this.pin = undefined;
        return "";
      }
      const way = this.stretch(this.hallField(), this.mapId !== "hearthwell");
      return `To the village hall${way ? ` (go ${way})` : ""}`;
    }
    const area = VALLEY_AREAS.find((a) => a.id === id);
    const here = tileOf(this.pos, PLAYER, this.map.tileSize);
    // To the farm means to the house: the lead ended at the wood's edge, at night (note 148, player m20).
    if (id === "farm" && day === this.state.day.clock.day && this.openAir) {
      const home = this.fieldTo("house", () =>
        this.exitTo((map) => map === "house"),
      );
      const way = this.stretch(home, !isFarmMap(this.mapId));
      if (way) return `To your house (go ${way})`;
    }
    if (
      !area ||
      day !== this.state.day.clock.day ||
      valleyAreaOf(this.mapId, here.x) === id
    ) {
      this.pin = undefined;
      return "";
    }
    const go = this.wayToArea(id);
    return `To ${area.name.replace(/^The /, "the ")}${go ? ` (go ${go})` : ""}`;
  }

  /** The way to each place asked for, from everywhere on this map, made once a visit: trees that fall since hardly change it. */
  private ways: { of: FarmMap; fields: Map<string, WayField | undefined> } = {
    of: undefined as unknown as FarmMap,
    fields: new Map(),
  };

  /** The way on foot from everywhere here to what `find` names, kept under `key` (note 148). */
  private fieldTo(
    key: string,
    find: () => { x: number; y: number; w: number; h: number } | undefined,
  ): WayField | undefined {
    if (this.ways.of !== this.map)
      this.ways = { of: this.map, fields: new Map() };
    const { fields } = this.ways;
    if (!fields.has(key)) {
      const to = find();
      const { width, height } = this.map;
      const ground = {
        width,
        height,
        blocked: (x: number, y: number) => this.tileBlocked(x, y),
        isPath: (x: number, y: number) => this.map.isPath(x, y),
      };
      fields.set(key, to && wayField(ground, to));
    }
    return fields.get(key);
  }

  /** ["north", "east"]: the stretches of a way from where the farmer stands. */
  private legsOf(field: WayField | undefined): string[] {
    return field
      ? homeLegs(field, tileOf(this.pos, PLAYER, this.map.tileSize))
      : [];
  }

  private exitTo(there: (mapId: string) => boolean): Exit | undefined {
    const holds = holdsOf(this.state);
    return exitToward(
      this.mapId,
      (id) => maps.getWith(id, holds).exits.filter((e) => exitOpen(e, holds)),
      there,
    );
  }

  /** The way home on foot from here, outdoors and out of sight of the house. */
  wayHome(): string[] {
    return this.legsOf(this.homeField());
  }

  private homeField(): WayField | undefined {
    if (!this.openAir) return undefined;
    return this.fieldTo("house", () => this.exitTo((map) => map === "house"));
  }

  /** The way to the hall's door, from anywhere outdoors. */
  private hallField(): WayField | undefined {
    if (!this.openAir) return undefined;
    return this.fieldTo("hall", () =>
      this.exitTo((map) => map === HALL_ART_MAP),
    );
  }

  /** "north about 60 steps, then east": from here to a place of the map page, outdoors. Empty in it, close by, or where none is open. */
  wayToArea(id: string): string {
    const within = VALLEY_AREAS.find((a) => a.id === id)?.within;
    return this.stretch(this.areaField(id), within !== this.mapId);
  }

  /** The next two stretches of a way. One that only leads off this map says that it goes on: "east a few steps" was read as arriving. */
  private stretch(field: WayField | undefined, leaves: boolean): string {
    const go =
      field && nextStretch(field, tileOf(this.pos, PLAYER, this.map.tileSize));
    if (!go) return "";
    this.led = field;
    return leaves && !go.includes(",") ? `${go}, then along the road` : go;
  }

  /** "the mountain": the place the way to another one leads by, or empty where it leads straight there. */
  viaArea(id: string): string {
    const area = VALLEY_AREAS.find((a) => a.id === id);
    if (!area || area.within === this.mapId) return "";
    const to = area.within ? [area.within] : area.maps;
    const next = this.exitTo((map) => to.includes(map))?.map;
    if (!next || to.includes(next)) return "";
    const by = VALLEY_AREAS.find((a) => a.maps.includes(next));
    return by && by.id !== id ? by.name.replace(/^The /, "the ") : "";
  }

  private areaField(id: string): WayField | undefined {
    const area = VALLEY_AREAS.find((a) => a.id === id);
    if (!area || !this.openAir || area.maps.includes(this.mapId))
      return undefined;
    if (area.within === this.mapId) {
      // The beach is a part of the delta's map: its direction must not end at the delta's edge (note 148).
      const here = tileOf(this.pos, PLAYER, this.map.tileSize);
      if (valleyAreaOf(this.mapId, here.x) === id) return undefined;
      return this.fieldTo(id, () => this.partSpot(area.fromTileX ?? 0));
    }
    const to = area.within ? [area.within] : area.maps;
    return this.fieldTo(id, () => this.exitTo((map) => to.includes(map)));
  }

  /** The open tile beside the sea, west to east, in the part of the map from column `from` on. */
  private partSpot(
    from: number,
  ): { x: number; y: number; w: number; h: number } | undefined {
    const { map } = this;
    for (let x = from; x < map.width; x++)
      for (let y = map.height - 2; y > 0; y--)
        if (!this.tileBlocked(x, y) && map.waterKindAt(x, y + 1) === "sea")
          return { x, y, w: 1, h: 1 };
    return undefined;
  }

  /**
   * "(go east about 30 steps, then north)" after a goal that is somewhere else: the next two stretches of the way. One word
   * alone turned about with every crossroads passed, and a player stopped believing it (note 148, player 25).
   */
  private goalWay(goal: GoalView): string {
    if (goal.id === "sleep") {
      const home = this.wayHome()[0];
      this.led = this.homeField();
      return home ? ` (home: ${home})` : "";
    }
    // Its own words say east, along the road: the first stretch may bend another way.
    if (goal.id === "village") {
      this.led = this.hallField();
      return "";
    }
    // Up to the plant itself: in the Forest the lights went out and a player gave up its search (note 148, player n13).
    const wild = goal.item && this.wildWay(goal.item);
    if (wild) return wild;
    let field: WayField | undefined;
    let leaves = false;
    const door = goal.shop ? shopDoor(goal.shop) : undefined;
    if (door?.map === this.mapId)
      field = this.fieldTo(`shop:${goal.shop}`, () =>
        this.map.exits.find((e) => e.id === door.exit),
      );
    else if (goal.room && this.mapId === HALL_ART_MAP)
      field = this.fieldTo(goal.room, () => {
        const s = this.map.services.find((s) => s.id === goal.room);
        return s && { x: s.x, y: s.y + 1, w: 1, h: 1 };
      });
    else if ((goal.spot || goal.id === "hall") && this.openAir) {
      leaves = this.mapId !== "hearthwell";
      field = this.hallField();
    } else if (goal.where) {
      const go = this.wayToArea(goal.where);
      return go ? ` (go ${go})` : "";
    }
    const go = this.stretch(field, leaves);
    return go ? ` (go ${go})` : "";
  }

  /** The wild plant the goal leads to: the same one until it is picked, so the way does not turn about. */
  private wildSpot:
    { map: string; id: string; x: number; y: number } | undefined;

  /** The way to a wild good of this kind that lies on this map today, the nearest first. */
  private wildWay(id: string): string {
    if (!this.openAir || !this.outdoorWorld) return "";
    const { forage } = this.state;
    const at = tileOf(this.pos, PLAYER, this.map.tileSize);
    const was = this.wildSpot;
    if (
      was?.map !== this.mapId ||
      was.id !== id ||
      forage.itemAt(was.x, was.y) !== id
    ) {
      const far = (s: Vec) => Math.abs(s.x - at.x) + Math.abs(s.y - at.y);
      const near = [...forage.each()]
        .filter((s) => s.id === id)
        .sort((a, b) => far(a) - far(b))
        .find((s) => {
          const field = this.wildField(s);
          return !!field && wayOn(field, at).length > 0;
        });
      this.wildSpot = near && { map: this.mapId, id, x: near.x, y: near.y };
    }
    const field = this.wildSpot && this.wildField(this.wildSpot);
    if (!field) return "";
    const go = this.stretch(field, false);
    return go ? ` (go ${go})` : " (close by: it glints)";
  }

  private wildField({ x, y }: Vec): WayField | undefined {
    return this.fieldTo(`wild:${x},${y}`, () => ({ x, y, w: 1, h: 1 }));
  }

  /** The lesson on screen, how long since the last one was learned, and how far the farmer has walked. */
  private lessonShown: LessonId | undefined;
  private lessonQuiet = 0;
  private lessonCount = -1;
  private walked = 0;
  private walkedFrom: Vec | undefined;

  /** How this device is played now, for the help lines. */
  private helpDevice(): HelpDevice {
    const s = loadDeviceSettings();
    if (this.controls.profile !== "touch")
      return { touch: false, bindings: s.bindings };
    const held = heldAt(this.state, this.selected);
    const weapon = held.kind === "item" && isWeapon(held.id);
    return { touch: true, parts: partsFor(this.scheme, weapon) };
  }

  /** The first lessons (note 148): one short line at a time, on a new farm. */
  private tickLessons(delta: number): void {
    const g = this.state;
    const busy =
      isGuest() ||
      !g.lessons ||
      g.story.arrival ||
      this.leaving ||
      this.marching ||
      this.lying ||
      this.petScene ||
      this.hunt ||
      this.ice;
    if (busy || !g.lessons) {
      this.walkedFrom = undefined;
      return this.hud.showLesson("");
    }
    // Walking is learned by walking; a jump across the map is not a step.
    const from = this.walkedFrom;
    if (from) {
      const step = Math.hypot(this.pos.x - from.x, this.pos.y - from.y);
      if (step < this.map.tileSize) this.walked += step;
      if (this.walked >= WALKED_PX) learn(g, "walk");
    }
    this.walkedFrom = { x: this.pos.x, y: this.pos.y };
    if (g.lessons.length !== this.lessonCount) {
      this.lessonCount = g.lessons.length;
      this.lessonQuiet = 0;
      this.lessonShown = undefined;
    }
    this.lessonQuiet += delta;
    const held = heldAt(g, this.selected);
    // A lesson on screen stays until it is learned, or stops being useful.
    this.lessonShown =
      this.lessonQuiet < LESSON_GAP_MS
        ? undefined
        : nextLesson(g.lessons, {
            tool: held.kind === "tool",
            thing:
              !g.lessons.includes("act") && this.actionPrompt() !== undefined,
            row: !g.lessons.includes("row") && this.rowToWater(),
          });
    this.hud.showLesson(
      this.lessonShown
        ? lessonLine(
            this.lessonShown,
            this.helpDevice(),
            held.kind === "tool"
              ? itemTip(`tool:${held.tool}`).name.toLowerCase()
              : undefined,
          )
        : "",
    );
  }

  /** With the can in hand a small drop stands over each plant that is still dry: wet soil is only a shade darker (note 148, player m6). */
  private drawThirst(ts: number): void {
    const held = heldAt(this.state, this.selected);
    if (!this.growsHere || held.kind !== "tool" || held.tool !== "can") return;
    const g = this.glints;
    const view = this.cameras.main.worldView;
    const bob = Math.floor(this.time.now / 400) % 2;
    for (const { x, y } of this.store.soil.each()) {
      if (!this.store.soil.isThirsty(x, y) || !view.contains(x * ts, y * ts))
        continue;
      const px = x * ts + ts / 2;
      const py = y * ts - 3 + bob;
      g.fillStyle(0x1a1430, 0.9);
      g.fillRect(px - 1, py - 1, 2, 9).fillRect(px - 2, py, 4, 7);
      g.fillRect(px - 3, py + 2, 6, 5);
      g.fillStyle(0x6cc4f0, 1);
      g.fillRect(px - 1, py, 2, 2).fillRect(px - 2, py + 2, 4, 4);
      g.fillStyle(0xe8f8ff, 1).fillRect(px - 1, py + 3, 1, 2);
    }
  }

  /** Tapping, with the can in hand and enough dry plants that a drawn finger saves work (note 148). */
  private rowToWater(): boolean {
    const held = heldAt(this.state, this.selected);
    const device = this.helpDevice();
    if (!device.touch || !device.parts.tap || !this.growsHere) return false;
    if (held.kind !== "tool" || held.tool !== "can") return false;
    let dry = 0;
    for (const { x, y } of this.store.soil.each())
      if (this.store.soil.isThirsty(x, y) && ++dry >= 3) return true;
    return false;
  }

  /** Open the dialogue box with any speaker: a name, and a portrait where one exists (the pet has none). */
  speakLine(
    name: string,
    text: string,
    portrait?: string,
    notes?: readonly string[],
  ): void {
    this.message = "";
    this.openedFrame = this.game.loop.frame;
    this.scene.launch("dialogue", { name, text, portrait, notes });
    this.scene.pause();
  }

  /** Walking into something shut says why, once. */
  private bump(line: string): void {
    if (this.bumped === line) return;
    this.bumped = line;
    this.tell(line);
  }

  /** A click turns the farmer toward the aim, on click only (note 46). */
  private turnToAim(): void {
    this.mouseAim = true;
    const ts = this.map.tileSize;
    const p = this.input.activePointer;
    const cursor = tileAtPointer(this, p);
    this.facing = aimAt(
      tileOf(this.pos, PLAYER, ts),
      cursor,
      this.facing,
    ).facing;
  }

  /**
   * A click on a plant too far away says so (note 148). Without this the tool worked the faced tile instead, and a
   * new player who watered a bed from one spot left its far row dry without knowing. The same for a rock, a tree or
   * litter that the tool in hand clears: "Nothing to break here" made a player leave a floor's last rock standing.
   */
  private outOfReach(p: Phaser.Input.Pointer): boolean {
    const at = tileAtPointer(this, p);
    const aim = this.aimTile();
    if (at.x === aim.x && at.y === aim.y) return false;
    const right = p.rightButtonDown();
    if (right && this.openAir) {
      const wild = this.state.forage.itemAt(at.x, at.y);
      if (wild && walkUp(this, at)) return true;
      if (wild || paintedFlowerAt(at.x, at.y)) {
        this.message = wild ? "Too far to reach. Step closer." : PAINTED_FLOWER;
        this.render();
        return true;
      }
    }
    const meant = this.meantAt(p);
    if (
      meant &&
      (p.rightButtonDown() || this.isFixture(meant) || this.toolInHand()) &&
      (!this.meantBeside(p) || meantAcross())
    ) {
      if (walkUp(this, meant)) return true;
      this.message = "Too far to reach. Step closer.";
      this.render();
      return true;
    }
    if (p.leftButtonDown() && clears(this, at) && !clears(this, aim)) {
      if (goUse(this, at)) return true;
      this.message = "Too far to reach. Step closer.";
      this.render();
      return true;
    }
    if (p.leftButtonDown() && !this.heldSoilTool()) return false;
    if (!this.map.indoors && !this.map.hasSoil) return false;
    if (!this.store.soil.plotAt(at.x, at.y)?.crop) return false;
    if (p.leftButtonDown() && goUse(this, at)) return true;
    this.message = "Too far to reach. Step closer.";
    this.render();
    return true;
  }

  /**
   * A right click on a door, a shelf, a sign or a person: the tile it means, tall pictures and name tags counted as
   * for a finger (`tapMeant`). Undefined where the click means nothing of the kind.
   */
  private meantAt(p: Phaser.Input.Pointer): Vec | undefined {
    const at = tapMeant(this, p, tileAtPointer(this, p));
    const exit = this.map.exitAt(at.x, at.y);
    return this.map.serviceAt(at.x, at.y) ||
      roomThing(this, at) ||
      (roomBuilding(this.mapId) && animalIdAtTile(this, at) !== undefined) ||
      presentAt(this.villagers, at.x, at.y) ||
      this.bedFaced(at) ||
      (exit && !this.isWalkThrough(exit) && !unbuiltDoor(this.state, exit))
      ? at
      : undefined;
  }

  /** True for a door, a shelf, a sign, a counter or the bed: a thing that stands there, not a person. */
  private isFixture(at: Vec): boolean {
    return (
      !!(this.map.serviceAt(at.x, at.y) ?? this.map.exitAt(at.x, at.y)) ||
      roomThing(this, at) ||
      (roomBuilding(this.mapId) && animalIdAtTile(this, at) !== undefined) ||
      this.bedFaced(at)
    );
  }

  /** A tool or the rod in hand, or nothing: a click with it on a person can only mean to talk. */
  private toolInHand(): boolean {
    const held = heldAt(this.state, this.selected);
    return held.kind !== "item" || !!rodById(held.id);
  }

  /** True when the player is near enough to a tile to work what stands on it. */
  private inReach(at: Vec): boolean {
    const here = tileOf(this.pos, PLAYER, this.map.tileSize);
    const across = Math.abs(at.x - here.x);
    const down = here.y - at.y;
    // A hall scroll hangs over its tile, so a head beside it has its feet up to three tiles under (note 148).
    return this.map.serviceAt(at.x, at.y)?.kind === "hall"
      ? across <= 2 && down >= -1 && down <= 3
      : across <= 1 && Math.abs(down) <= 1;
  }

  /** What a click means, when it is within the player's reach. */
  private meantBeside(p: Phaser.Input.Pointer): Vec | undefined {
    const at = this.meantAt(p);
    return at && this.inReach(at) ? at : undefined;
  }

  /**
   * The two tiles beside the faced one. A new player seldom lines up with a door or a sign to the tile, so a door or
   * a service there answers when the faced tile has nothing (note 148).
   */
  private sideTiles(): Vec[] {
    if (this.mouseAim) return [];
    const { x, y } = this.aimTile();
    const across = this.facing === "up" || this.facing === "down";
    return across
      ? [
          { x: x - 1, y },
          { x: x + 1, y },
        ]
      : [
          { x, y: y - 1 },
          { x, y: y + 1 },
        ];
  }

  /** A shut door just beside the faced tile. */
  private sideDoor(): Exit | undefined {
    for (const t of this.sideTiles()) {
      const e = this.map.exitAt(t.x, t.y);
      if (e && !this.isWalkThrough(e) && !unbuiltDoor(this.state, e)) return e;
    }
    return undefined;
  }

  /** The end the day key asks first, as the bed does: one stray press must not cost a day (note 148). */
  private askSleep(): void {
    if (this.leaving || this.marching || this.lying || this.inBed) return;
    if (this.scene.isPaused()) return;
    this.open("bed");
  }

  /** A key press or a step hands the aim back to the faced tile. */
  keyAim(): void {
    this.mouseAim = false;
  }

  /**
   * The tile a use, an action and the highlight work on: the faced tile, or in
   * mouse mode the tile under the cursor (note 46). The pointer is read each
   * call, so the aim follows the camera as the farmer walks.
   */
  aimTile(): { x: number; y: number } {
    if (this.rowAim) return this.rowAim;
    const ts = this.map.tileSize;
    if (!this.mouseAim) return facingTile(this.pos, PLAYER, this.facing, ts);
    const p = this.input.activePointer;
    const cursor = tileAtPointer(this, p);
    const here = tileOf(this.pos, PLAYER, ts);
    // The hoe, can and seeds work the tile the farmer stands on when the cursor is on it.
    if (cursor.x === here.x && cursor.y === here.y && this.heldSoilTool())
      return here;
    return aimAt(here, cursor, this.facing).tile;
  }

  /** True when the held thing is the hoe, the watering can or a seed packet. */
  heldSoilTool(): boolean {
    const held = heldAt(this.state, this.selected);
    if (held.kind === "item")
      return !!cropOfSeed(held.id) || held.id === MIXED_SEED;
    return held.kind === "tool" && (held.tool === "hoe" || held.tool === "can");
  }

  /**
   * Holding Use or the mouse with the hoe, can or seeds drags the work along: each new tile the farmer walks up to or
   * the cursor reaches is dug, watered or planted at once, where it needs it. By keys this was only promised by the
   * controls card (note 148, player m21).
   */
  private dragSoilWork(): void {
    const mouse = this.mouseHeld && this.mouseAim;
    if (
      !(this.mouseHeld || this.controls.useHeld()) ||
      !this.heldSoilTool() ||
      this.controls.profile !== "desktop"
    ) {
      this.dragTile = undefined;
      this.farDragTold = false;
      this.rowLine = undefined;
      const miss = this.rowMiss;
      this.rowMiss = undefined;
      if (miss) this.report(miss, true);
      return;
    }
    const held = heldAt(this.state, this.selected);
    const needs = (v: Vec): boolean =>
      tapUse(this.state, this.map, held, v.x, v.y) === "use";
    const t = this.aimTile();
    // Not at the press itself: a click that dug the bed beside the farmer said so as well (note 148, player n6).
    if (
      mouse &&
      !this.farDragTold &&
      this.input.activePointer.getDuration() > 500
    ) {
      const c = tileAtPointer(this, this.input.activePointer);
      if ((c.x !== t.x || c.y !== t.y) && needs(c)) {
        this.farDragTold = true;
        this.message = "Too far to reach. Walk along the row as you hold.";
        this.render();
      }
    }
    const last = this.dragTile;
    if (last && last.x === t.x && last.y === t.y) return;
    this.dragTile = t;
    if (mouse || (held.kind === "tool" && held.tool === "hoe")) {
      if (last && needs(t)) this.workRow(t);
      return;
    }
    const row = this.rowTiles(t, needs, this.rowLine);
    this.rowLine = row.line;
    for (const at of row.tiles)
      if ((last || at.x !== t.x || at.y !== t.y) && needs(at)) this.workRow(at);
  }

  /**
   * Holding Action, or Use with the hoe, can or seeds, picks each ripe crop of the row the farmer walks along. A row
   * could be dug, planted and watered so and then had to be picked plant by plant (note 148, player n4).
   */
  private dragPicks(): void {
    const p = this.input.activePointer;
    const act =
      this.controls.actHeld() ||
      (this.mouseAim && !p.wasTouch && p.rightButtonDown());
    const use =
      (this.mouseHeld || this.controls.useHeld()) && this.heldSoilTool();
    if (
      !(act || use) ||
      !this.growsHere ||
      this.controls.profile !== "desktop"
    ) {
      this.pickTile = this.pickLine = undefined;
      return;
    }
    const t = this.aimTile();
    const last = this.pickTile;
    if (last && last.x === t.x && last.y === t.y) return;
    this.pickTile = t;
    // The press itself did its own work: the row begins with the first step.
    if (!last) return;
    const { soil } = this.store;
    const row = this.rowTiles(t, (v) => soil.isRipe(v.x, v.y), this.pickLine);
    this.pickLine = row.line;
    for (const at of row.tiles) {
      if (!soil.isRipe(at.x, at.y)) continue;
      this.rowAim = at;
      try {
        this.action(at);
      } finally {
        this.rowAim = undefined;
      }
    }
  }

  /** One bed of a row, worked without a press of its own. */
  private workRow(at: Vec): void {
    this.rowWorked = true;
    this.rowMiss = undefined;
    learn(this.state, "row");
    this.rowAim = at;
    try {
      this.use();
    } finally {
      this.rowAim = undefined;
    }
  }

  /**
   * The beds a held can or seed packet reaches while the farmer walks: the one underfoot and the one ahead, in the row
   * walked along, else in the row beside it. The row once begun is kept till the key comes up. A step too high or too
   * low watered nothing at all (note 148, player n2). Not for the hoe, which would dig up the ground beside.
   */
  private rowTiles(
    ahead: Vec,
    needs: (v: Vec) => boolean,
    kept: number | undefined,
  ): { tiles: Vec[]; line?: number } {
    const ts = this.map.tileSize;
    const here = tileOf(this.pos, PLAYER, ts);
    const flat = this.facing === "left" || this.facing === "right";
    const own = flat ? here.y : here.x;
    const both = (line: number): Vec[] =>
      flat
        ? [
            { x: here.x, y: line },
            { x: ahead.x, y: line },
          ]
        : [
            { x: line, y: here.y },
            { x: line, y: ahead.y },
          ];
    const foot = (flat ? this.pos.y - PLAYER.h / 2 : this.pos.x) / ts - own;
    const near = foot < 0.5 ? -1 : 1;
    const lines =
      kept === undefined ? [own, own + near, own - near] : [own, kept];
    const line = lines.find((l) => both(l).some(needs));
    if (line === undefined)
      return { tiles: [], ...(kept === undefined ? {} : { line: kept }) };
    return { tiles: both(line), line };
  }

  /** The third bed worked with a press of its own: say that a row can be done in one go. */
  private rowTip(): void {
    if (
      this.rowWorked ||
      this.controls.profile !== "desktop" ||
      !this.heldSoilTool() ||
      ++this.singleBeds !== 3
    )
      return;
    const key = keyLabel(loadDeviceSettings().bindings.use ?? "KeyC");
    this.message = `Hold ${key} or the mouse button and walk along a row to do it in one go.`;
    this.render();
  }

  /**
   * Holding Use swings again every `REPEAT_MS`: the axe until the tree is
   * gone, the pickaxe until the rock is broken.
   */
  private repeatUse(delta: number): void {
    const held = heldAt(this.state, this.selected);
    const front = this.aimTile();
    // Holding carries on from a felled tree to its stump, as Stardew's held
    // tool does. It stops once there is nothing left on the tile.
    const axe =
      held.kind === "tool" &&
      held.tool === "axe" &&
      this.treeAt(front.x, front.y);
    const pick =
      held.kind === "tool" &&
      held.tool === "pickaxe" &&
      !!this.rocks()?.at(front.x, front.y);
    if (
      !(axe || pick) ||
      !(
        this.controls.useHeld() ||
        this.hud.useHeld ||
        this.mouseHeld ||
        this.tapSwinging
      )
    ) {
      this.heldMs = 0;
      if (!(axe || pick)) this.tapSwinging = false;
      return;
    }
    this.heldMs += delta;
    if (this.heldMs < REPEAT_MS) return;
    this.heldMs = 0;
    this.use();
  }

  /**
   * The touch motion this frame (note 119 step 11.7a): the weed or tall grass under the
   * feet, the bush walked into (the faced tile while moving towards it) start their wobble
   * on entry (walking behind a tree does not move it, note 163); then the live wobbles move, with the wind's
   * sway added (step 11.7b), and the ambient water, butterflies and birds.
   */
  protected touchUpdate(v: Vec): void {
    const ts = this.map.tileSize;
    const here = tileOf(this.pos, PLAYER, ts);
    const at = tileKey(here.x, here.y);
    const keys = [`w:${at}`, `g:${at}`];
    if (v.x !== 0 || v.y !== 0) {
      const ahead = facingTile(this.pos, PLAYER, this.facing, ts);
      const k = tileKey(ahead.x, ahead.y);
      for (const key of [`t:${k}`, `b:${k}`])
        if (this.touch.kindOf(key) === "bush") keys.push(key);
    }
    const dir = v.x < 0 || (v.x === 0 && this.facing === "left") ? -1 : 1;
    const now = this.time.now;
    this.touch.touch(keys, now, dir);
    this.ambient
      .windField()
      ?.setDay(this.state.weather, this.state.day.clock.day);
    this.fadeLayer.refresh(
      this.touch.update(now, this.cameras.main.worldView, this.state.weather),
    );
    this.wearOf()?.update(now);
    this.millWheel.update(now);
    const light = this.lightMinutes();
    const night = this.openAir
      ? nightDepth(dateOf(this.state.day.clock.day).season, light)
      : 0;
    this.fireflies.update(now, night);
    this.ambient.fire = this.state.furniture.fireLit();
    this.ambient.update(now, light, this.pos.x, this.pos.y, night);
  }

  /** The door on the faced tile, or the one under the player. */
  private exitAtAim(): Exit | undefined {
    const front = this.aimTile();
    const here = tileOf(this.pos, PLAYER, this.map.tileSize);
    // An unbuilt coop's or barn's door is no door yet (its label is hidden too).
    const door = (x: number, y: number) => {
      const e = this.map.exitAt(x, y);
      return e && !unbuiltDoor(this.state, e) ? e : undefined;
    };
    return door(front.x, front.y) ?? door(here.x, here.y);
  }

  /**
   * Open the door on the faced tile, or the one under the player. Returns
   * false when there is no door there. A door that is not open yet says so.
   */
  private useDoor(at: Exit | undefined = this.exitAtAim()): boolean {
    if (this.leaving || this.marching) return false;
    const exit = at;
    if (!exit) return false;
    // The Larder may have been finished at the hall since the last morning.
    this.refreshHolds();
    const doorShut = doorShutLine(this.state, this.mapId, exit.id);
    if (!doorShut) {
      const sid = doorShopId(this.mapId, exit.id);
      if (sid) this.state.guide.visitShop(sid);
    }
    if (doorShut) {
      audio.sfx("door.locked");
      this.tell(doorShut);
      this.render();
    } else if (this.exitShutForFestival(exit)) {
      audio.sfx("door.locked");
      this.tell(festivalShutLine(this.state.day.clock.day));
      this.render();
    } else if (exitOpen(exit, this.holds)) this.leave(exit);
    else {
      audio.sfx("door.locked");
      this.tell(
        exit.requires?.startsWith("festival-gate")
          ? "Nothing is on there today."
          : exit.id === "greenhouse"
            ? "The greenhouse is a ruin. Finish the Larder bundles at the village hall to repair it."
            : exit.id === "to_quarry"
              ? QUARRY_BRIDGE_LINE
              : exit.id === "ferry"
                ? FERRY_LINE
                : "It is shut.",
      );
      this.render();
    }
    return true;
  }

  /** Where the player stands now, as a map and a tile. */
  hereTile(): { map: string; x: number; y: number } {
    const t = tileOf(this.pos, PLAYER, this.map.tileSize);
    return { map: this.mapId, x: t.x, y: t.y };
  }

  /**
   * True when the exit lands in a festival place that is not open yet
   * (note 82 decision 12). Only exits whose target map is built are checked.
   * The hall's restored state is derived from the bundles (`hallRestored`).
   */
  private exitShutForFestival(exit: Exit): boolean {
    const at = exitLanding(exit, this.state.farmType);
    if (!at) return false;
    const clock = this.state.day.clock;
    return festivalStepShut(
      clock.day,
      clock.minutes,
      this.hereTile(),
      {
        map: resolveMapId(exit.map, this.state.farmType),
        x: at.x,
        y: at.y,
      },
      hallRestored(this.state.hall),
    );
  }

  /** True on a gated bedroom door the player has not earned the hearts for yet. */
  private gateShut(x: number, y: number): boolean {
    return gateShut(this.state, this.map, this.mapId, x, y);
  }

  /** The last tile checked for walking into a festival held in place. */
  private placeTile = "";

  /** Standing in today's festival place while it is open joins it (note 82 decision 11). */
  private walkIntoPlaceHere(here: { x: number; y: number }): void {
    const key = `${this.mapId}:${here.x},${here.y}`;
    if (key === this.placeTile) return;
    this.placeTile = key;
    const hats = this.state.wardrobe.list();
    const f = walkIntoPlace(
      this.state,
      this.mapId,
      here.x,
      here.y,
      hallRestored(this.state.hall),
    );
    if (f) {
      // Joining can hand over a hat (the Hat Parade's ribbon).
      const got = this.state.wardrobe.list().find((id) => !hats.includes(id));
      this.message = `You join the ${f.name}.${got ? ` You get the ${hatById(got)?.name ?? "hat"}. ${HAT_HOW}` : ""}`;
      this.render();
      // The host's gate counts this player in; it shows "Waiting for ..." until every player is (note 111).
      if (this.net) enterFestivalNet(this, () => undefined);
    }
  }

  private tileShutForFestival(x: number, y: number): boolean {
    const clock = this.state.day.clock;
    return festivalStepShut(
      clock.day,
      clock.minutes,
      this.hereTile(),
      {
        map: this.mapId,
        x,
        y,
      },
      hallRestored(this.state.hall),
    );
  }

  private leave(exit: Exit): void {
    // Walking out of a festival held in place asks first (the clock stands still there).
    if (askLeavePlace(this, exit)) return;
    // In a session the host's gate takes the player in first, and says "Waiting for ..." until all are in (note 111).
    if (this.net && !isFestivalMap(this.mapId) && isFestivalMap(exit.map))
      return enterFestivalNet(this, () => this.leaveInto(exit));
    this.leaveInto(exit);
  }

  private leaveInto(exit: Exit): void {
    // Walking onto a festival map joins the festival (note 82 decision 11).
    if (!isFestivalMap(this.mapId)) {
      const problem = walkIntoFestival(this.state, exit.map);
      if (problem) {
        this.tell(problem);
        return this.render();
      }
    }
    const door = doorSoundFor(this.mapId, exit.map);
    if (door) audio.sfx(door);
    // The way out of a guest's cabin is its own door on the farm, not the farmhouse's (note 110).
    const cabin = cabinOfHome(this.state, this.mapId);
    if (cabin && exit.id === "door" && isFarmMap(exit.map))
      return this.travel(exit.map, exit.entry, cabinSpawnTile(cabin));
    this.travel(exit.map, exit.entry);
  }

  /**
   * In game zoom (note 64): the minus and plus keys step it, and two fingers
   * pinch it. Both apply at once and save for this device.
   */
  private initZoomControl(): void {
    const current = (): number =>
      (this.registry.get(WORLD_ZOOM_KEY) as number | undefined) ?? 100;
    const apply = (percent: number, save: boolean): void => {
      if (percent === current()) return;
      this.registry.set(WORLD_ZOOM_KEY, percent);
      this.layoutView();
      if (save) {
        const s = loadDeviceSettings();
        s.worldZoom = percent;
        saveSettings(browserSettingsStore, s);
      }
    };
    const keys = this.input.keyboard;
    const onKey = (e: KeyboardEvent): void => {
      if (e.repeat) return;
      if (e.code === "Minus" || e.code === "NumpadSubtract") {
        apply(stepPercent(current(), -1, ZOOM_MIN, ZOOM_MAX), true);
      } else if (e.code === "Equal" || e.code === "NumpadAdd") {
        apply(stepPercent(current(), 1, ZOOM_MIN, ZOOM_MAX), true);
      }
    };
    keys?.on("keydown", onKey);

    let startDist = 0;
    let startPercent = 100;
    const fingers = (): Phaser.Input.Pointer[] =>
      this.input.manager.pointers.filter((p) => p.isDown && p.wasTouch);
    const onMove = (): void => {
      const [a, b] = fingers();
      if (!a || !b) return;
      const dist = Phaser.Math.Distance.Between(a.x, a.y, b.x, b.y);
      if (startDist === 0) {
        startDist = dist;
        startPercent = current();
        return;
      }
      apply(pinchPercent(startPercent, startDist, dist), false);
    };
    const onUp = (): void => {
      if (startDist > 0 && fingers().length < 2) {
        startDist = 0;
        const s = loadDeviceSettings();
        s.worldZoom = current();
        saveSettings(browserSettingsStore, s);
      }
    };
    this.input.on("pointermove", onMove);
    this.input.on("pointerup", onUp);
    this.events.once("shutdown", () => {
      keys?.off("keydown", onKey);
      this.input.off("pointermove", onMove);
      this.input.off("pointerup", onUp);
    });
  }

  /**
   * Set the cameras and the HUD for the window size and the zoom and UI size
   * settings. A map smaller than the view is centred, and the rest is black.
   */
  private layoutView(): void {
    const { width, height } = this.scale.gameSize;
    const zoomPercent =
      (this.registry.get(WORLD_ZOOM_KEY) as number | undefined) ?? 100;
    const uiPercent =
      (this.registry.get(UI_SIZE_KEY) as number | undefined) ?? 100;
    const touchProfile = this.controls.profile === "touch";
    const slot = hudSlot(uiPercent, touchProfile, width, height);
    const scale = hudScale(
      uiPercent,
      touchProfile,
      width,
      // The touch column is not a bar: keep the small bar width as the limit. Desktop
      // fits the top row, so the bar can move up beside the clock panel (note 102).
      touchProfile ? hudContentW(SLOT_SMALL) : topRowW(slot),
    );
    // On touch the toolbar is a column down the left, and the map is drawn
    // beside it, so no tile is ever under a button.
    const inset = Math.round(this.hud.insetLeft(scale));
    const viewW = width - inset;
    const zoom = worldZoom(zoomPercent, viewW, height);
    const world = this.groundRect(
      touchProfile ? 0 : (barInsetH(slot) * scale) / zoom,
    );
    const b = cameraBounds(
      world.w,
      world.h,
      viewW / zoom,
      height / zoom,
      world.x,
      world.y,
    );
    this.cameras.main
      .setPosition(inset, 0)
      .setSize(viewW, height)
      .setBackgroundColor(outsideColour(this, this.mapId))
      .setZoom(zoom)
      .setBounds(b.x, b.y, b.w, b.h);
    const corner = cornerScroll(width, height, scale);
    this.uiCamera
      .setSize(width, height)
      .setZoom(scale)
      .setScroll(corner.x, corner.y);
    this.hud.layout(width / scale, height / scale, scale, slot);
    this.controls.setUiScale(scale);
  }

  /** What the camera may show of this map, in world pixels, with `bar` of them more under the south row. */
  protected groundRect(bar: number): Rect {
    const ts = this.map.tileSize;
    // The camera stops at the built rooms; unbuilt space stays black. Where woods are
    // drawn past the map edge (the farm in spring, note 119 step 11.8b) it may show
    // them, and lift the south row clear of the desktop toolbar.
    const built = this.map.bounds;
    let world = {
      x: built.x * ts,
      y: built.y * ts,
      w: built.w * ts,
      h: built.h * ts,
    };
    // Rooms whose back wall rises above the map's edge (the greenhouse's glass, note 142 N7a).
    const over = interiorDrawn(this, this.mapId)
      ? rowsOver(this.mapId) * ts
      : 0;
    world.y -= over;
    world.h += over;
    const margin = woodMarginOf(this);
    if (margin) {
      world = padRect(world, marginPad(margin, ts, bar, SOUTH_VIEW_ROWS));
    } else if (this.outdoorWorld && bar > 0) {
      // Step 12.22: no woods drawn, so the bar's height of black under the south row.
      world = padRect(world, barRoom(bar));
    }
    return world;
  }

  private pendingWake: { map: string; x: number; y: number } | undefined;

  private applyWake(w: { map: string; x: number; y: number }): void {
    if (w.map === this.mapId) this.placeAt(w.x, w.y);
    else this.travel(w.map, "door", { x: w.x, y: w.y });
  }

  /** Stand the player on a tile of this map (the host moved them: a morning in bed). */
  placeAt(x: number, y: number): void {
    const ts = this.map.tileSize;
    this.pos = { x: (x + 0.5) * ts, y: (y + 1) * ts - 2 };
    this.render();
  }

  /** Fade out and restart the scene on another map. */
  /** The map being left for, and since when the screen has been dark. */
  private goingTo?: { map: string; data: SceneData; dark?: number };

  travel(
    map: string,
    entry: string,
    at?: { x: number; y: number },
    land?: boolean,
  ): void {
    if (this.leaving) return;
    this.leaving = true;
    this.drops.landBerries();
    // Doors and the Mines dismount: the horse waits outside (note 59).
    if (
      this.state.animals.mounted &&
      !rideable(maps.get(resolveMapId(map, this.state.farmType)))
    ) {
      const here = tileOf(this.pos, PLAYER, this.map.tileSize);
      dismountSafely(
        this.state,
        this.mapId,
        this.parkWorld(),
        here,
        facingTile(this.pos, PLAYER, this.facing, this.map.tileSize),
      );
      this.saveResume();
    }
    const data: SceneData = { map, entry, ...at, ...(land ? { land } : {}) };
    this.goingTo = { map: resolveMapId(map, this.state.farmType), data };
    this.cameras.main.fadeOut(FADE_MS);
    this.cameras.main.once("camerafadeoutcomplete", () => {
      if (this.goingTo) this.goingTo.dark = performance.now();
    });
  }

  /** Goes on to the next map once its ground is there, or after `DARK_MS` all the same. */
  private arrive(): void {
    const { map, data, dark } = this.goingTo!;
    const late = performance.now() - dark! > DARK_MS;
    if (!late && !this.bakeAhead.ready(map)) return;
    this.goingTo = undefined;
    this.scene.restart(data);
  }

  /** The tile the horse stands on here, when it is not being ridden. */
  horseSpot(): { x: number; y: number } | undefined {
    return horseTile(
      this.state,
      this.mapId,
      stableHome(this.state, this.mapId),
    );
  }

  /** How the player gets off the horse: a tap on the farmer, or the Action key. */
  private getOffHint(): string {
    return this.controls.profile === "touch" && usesTap(this.scheme)
      ? "Tap yourself"
      : "Press Action";
  }

  /** Get on the horse. The first ride asks for a name (note 59). */
  private getOn(): void {
    const problem = mountProblem(this.state, this.map);
    if (problem !== undefined) {
      this.message = problem;
      return this.render();
    }
    if (needsName(this.state)) {
      // The naming dialog resumes the farm, which finishes getting on.
      this.namingHorse = true;
      return this.open("name-horse");
    }
    mount(this.state, this.map);
    audio.sfx("animal.horse");
    this.message = `You are riding ${horseName(this.state)}. ${this.getOffHint()} to get off.`;
    this.saveResume();
    this.render();
  }

  /** Get off where the rider stands. The horse waits there until morning. */
  getOff(): void {
    const here = tileOf(this.pos, PLAYER, this.map.tileSize);
    const spot = dismountSafely(
      this.state,
      this.mapId,
      this.parkWorld(),
      here,
      this.aimTile(),
    );
    audio.sfx("animal.horse");
    this.message = spot
      ? `${horseName(this.state)} waits here.`
      : `${horseName(this.state)} trots back to the stable.`;
    this.saveResume();
    this.render();
  }

  /** Take the ladder down. The last built floor has none. */
  private descend(): void {
    if (this.floor === undefined || this.floor >= BUILT_FLOORS) return;
    audio.sfx("mine.stairs");
    this.travel(mineMapId(this.floor + 1), "from_above");
  }

  /** The rocks on this map: the farm's, or this mine floor's. */
  rocks(): Rocks | undefined {
    if (this.floorState) return this.floorState.rocks;
    return isFarmMap(this.mapId) || isAreaMap(this.mapId)
      ? this.state.rocks
      : undefined;
  }

  select(index: number): void {
    if (index < 0 || index >= toolbarSize(this.state)) return;
    if (index !== this.selected) learn(this.state, "choose");
    this.selected = index;
    this.heldRot = 0;
    this.registry.set(SELECTED_KEY, index);
    this.message = "";
    this.render();
  }

  /** Take a thing in the pack in hand, wherever it sits. */
  holdItem(id: string): void {
    const at = this.state.inventory.save().findIndex((s) => s?.id === id);
    if (at >= 0) this.select(at);
  }

  /** The worn hat, as a placeholder block on top of the player sprite. */
  private drawHat(): void {
    const worn = this.state.wardrobe.worn;
    const def = worn ? hatById(worn) : undefined;
    this.hat.setVisible(def !== undefined);
    if (!def) return;
    const f = bodyFrame(this.facing, false, 0, false);
    const cell = hatCell(
      f.dir,
      Number(this.bodyName.split("-")[1] ?? 0),
      playerBody(),
    );
    // A gift ribbon is the straw hat with its band recoloured, so it takes no tint.
    const ribbon = isGiftRibbon(def.id);
    const key = ribbon
      ? ribbonHatKey(this, def.id, def.color, cell.key)
      : cell.key;
    if (this.hat.frame.texture.key !== key) this.hat.setTexture(key);
    this.hat.setFlipX(cell.flip);
    const colour = wornColour(this.state.wardrobe, "hat")!;
    if (this.hatTint.id !== colour)
      this.hatTint = {
        id: colour,
        color: Phaser.Display.Color.HexStringToColor(colour).color,
      };
    this.hat
      .setTint(ribbon ? 0xffffff : this.hatTint.color)
      .setPosition(this.player.x, this.player.y);
  }

  /** The short scene that opens the Special Orders board (note 65). Shown once. */
  private showOrdersIntro(): void {
    this.state.orders.opened = true;
    noteFarmCall(this.state);
    this.saveResume();
    this.open("orders", { intro: true });
  }

  private weddingDay = -1;

  /**
   * The wedding morning (note 12, 84): once a day, when it is the wedding day
   * the scene starts at once. A festival or a rain day puts it off a day.
   */
  private checkWedding(): boolean {
    const g = this.state;
    const day = g.day.clock.day;
    if (this.weddingDay === day || g.marriage.stage !== "engaged") return false;
    this.weddingDay = day;
    const r = weddingMorning(g);
    // A put-off wedding is told in the morning report, with the reason (marriage.putOffWhy).
    if (r !== "go" || !g.marriage.spouse) return false;
    this.open("heart-event", { id: weddingId(g.marriage.spouse) });
    return true;
  }

  /**
   * Walking into an event's area, or into its building, starts its scene (note 62, point 6). The
   * scene starts at once, with no warning (owner decision 2026-11-21). The area is tested when the
   * tile changes, so an event starts once on entry; the clock moving on inside an area checks
   * again, for a window that opens while the player stands there. A seen event is never due.
   */
  private checkHeartEvent(): boolean {
    if (isFestivalMap(this.mapId) || this.state.animals.mounted) return false;
    const t = tileOf(this.pos, PLAYER, this.map.tileSize);
    const places = placesAt(this.mapId, t.x, t.y);
    // Nothing to offer outside every area; forget it so the next entry counts as one.
    if (places.length === 0) {
      this.eventTile = "";
      return false;
    }
    const minute = this.state.day.clock.minutes;
    const key = `${this.mapId}|${places.join(",")}|${minute}`;
    if (key === this.eventTile) return false;
    this.eventTile = key;
    const day = this.state.day.clock.day;
    const event = eventAtTile(this.state, this.mapId, t.x, t.y, {
      day,
      weather: this.state.weather,
      minute,
    });
    if (event) this.open("heart-event", { id: event.id });
    return !!event;
  }

  /** Show a song or tale with whoever is here (`core/songs.ts`). */
  private playPiece(piece: Piece): void {
    const id = stageSong(piece, this.mapId, {
      player: tileOf(this.pos, PLAYER, this.map.tileSize),
      present: this.villagers.map((v) => ({
        ...v,
        look: v.look ?? this.villagerSprites.get(v.id)?.dir,
      })),
      open: (x, y) => !this.map.isBlocked(x, y) && !this.map.isWater(x, y),
    });
    this.open("heart-event", { id });
  }

  /** Until when the lantern just set afloat is seen drifting, in scene time (`driftLantern`). */
  driftUntil = 0;

  /**
   * Story scenes (note 144): note the day a hall room is finished, and start the scene owed on
   * this map. A guest sees none yet (ADR 0020 leaves that to M4).
   */
  private checkStoryScene(): boolean {
    if (this.leaving) return false;
    if (this.checkFarBank()) return true;
    if (isGuest()) return false;
    noteRooms(this.state);
    const s = isFestivalMap(this.mapId)
      ? undefined
      : dueStoryScene(
          this.state,
          this.mapId,
          this.registry.get(STORY_VISIT) === true,
          this.atSceneStart(),
        );
    // A story scene goes before a song or a tale that starts by itself (note 144).
    if (!s) {
      // The player's own lantern is watched out to sea before anyone sings.
      if (this.time.now < this.driftUntil) return false;
      const here = tileOf(this.pos, PLAYER, this.map.tileSize);
      const piece = enterPiece(this.state, this.mapId, here);
      if (piece) this.playPiece(piece);
      return !!piece;
    }
    this.registry.set(STORY_VISIT, true);
    this.open("heart-event", { id: s.id });
    return true;
  }

  /** Stand where a guide's scene left the player, if nothing of theirs is on the tile. */
  standAt(t: { x: number; y: number }, facing: Facing): void {
    if (this.tileBlockedNoHorse(t.x, t.y)) return;
    const ts = this.map.tileSize;
    this.pos = { x: (t.x + 0.5) * ts, y: (t.y + 1) * ts - 2 };
    this.facing = facing;
    this.render();
  }

  /** By the door a guide's scene begins at, so nobody is carried across the map (note 148). */
  private atSceneStart(): boolean {
    const door = this.map.entry(isFarmMap(this.mapId) ? "from_house" : "door");
    if (!door) return false;
    const at = tileOf(this.pos, PLAYER, this.map.tileSize);
    return Math.max(Math.abs(at.x - door.x), Math.abs(at.y - door.y)) <= 2;
  }

  private ring: Phaser.GameObjects.Image | undefined;

  /** The fairy ring on the farm, once sown (note 113). */
  private syncRing(): void {
    const t = ringTile(this.state, this.mapId);
    if (!t === !this.ring?.active) return;
    this.ring?.destroy();
    const { season } = dateOf(this.state.day.clock.day);
    this.ring = t && drawRing(this, t, this.map.tileSize, season);
    if (this.ring) this.uiCamera.ignore(this.ring);
  }

  private builtBridge: BridgeState = "broken";
  private signs: Phaser.GameObjects.Image[] = [];
  private signsKey = "";

  /** The note trail's stone, papers and chalk candle (note 113), redrawn when they change. */
  private syncTrailSigns(): void {
    const signs = trailSigns(this.state, this.mapId);
    const { season } = dateOf(this.state.day.clock.day);
    const key = JSON.stringify([season, signs]);
    if (key === this.signsKey) return;
    this.signsKey = key;
    for (const s of this.signs) s.destroy();
    const ts = this.map.tileSize;
    this.signs = signs.map(({ kind, x, y, lift }) => {
      const flat = kind !== "notestone";
      const img = this.add
        .image(
          (x + 0.5) * ts,
          (y + 1) * ts - 2 - (lift ?? 0),
          propTexture(this, kind, season),
        )
        .setOrigin(0.5, 1)
        // Chalk and paper lie on a wall or a shelf whose picture reaches a row further down.
        .setDepth(sortDepth((y + 1) * ts + (flat ? 2 : 0)));
      this.uiCamera.ignore(img);
      return img;
    });
  }
  private saidFarBank = false;

  /** Over the bridge the road goes on, and says so once a visit (note 144). */
  private checkFarBank(): boolean {
    if (this.saidFarBank || this.mapId !== BRIDGE_MAP) return false;
    const t = tileOf(this.pos, PLAYER, this.map.tileSize);
    if (!onFarBank(this.mapId, t.x)) return false;
    this.saidFarBank = true;
    cancelTap(this);
    this.open("dialogue", { name: "", text: FAR_BANK_LINE });
    return true;
  }

  /** Open a screen over the farm. The farm is paused until it closes. */
  /** The tabbed in-game menu (note 49), on a tab. */
  private resumedAt = 0;
  private doorSig: string | undefined;
  private doorParts: Phaser.GameObjects.GameObject[] = [];
  private doorStamp = "";

  private openMenu(tab: string): void {
    if (this.leaving || this.marching || this.lying) return;
    // A menu that closes on Esc or E resumes the farm in the same key event:
    // do not open it again.
    if (performance.now() - this.resumedAt < 250) return;
    learn(this.state, "menu");
    this.open("menu", { tab });
  }

  /** The journal window (note 49), on J or its HUD button. */
  private openJournal(section?: JournalSection): void {
    if (this.leaving || this.marching || this.lying) return;
    if (performance.now() - this.resumedAt < 250) return;
    learn(this.state, "journal");
    this.open("journal", section && { section });
  }

  /** The host's socket closed: close any screen over the farm and go to the Title with a note. */
  private hostLost(): void {
    noteHostLost();
    for (const s of this.scene.manager.getScenes(true))
      if (s.scene.key !== "farm") s.scene.stop();
    this.scene.start("title");
  }

  /** True only while the camp chest screen is up; the chest is drawn closed otherwise, emptied or not. */
  campScreenOpen = false;

  /** The camp chest screen closed: redraw the chest and toast what was found, if anything. */
  campClosed(found?: string): void {
    this.campScreenOpen = false;
    if (found) this.message = found;
    this.render();
  }

  open(kind: string, data?: object): void {
    this.drops.landBerries();
    // A guest sees read-only screens only; the rest would edit a local copy (note 53).
    if (isGuest() && !guestMayOpen(kind)) {
      this.message = "Only the host can do that for now.";
      return this.render();
    }
    if (kind === "chest") {
      const d = data as {
        camp?: number;
        mapId?: string;
        x?: number;
        y?: number;
      };
      setChestLid(
        this,
        d.camp !== undefined
          ? CAMP_CHEST
          : chestLidKey(d.mapId ?? "", d.x ?? 0, d.y ?? 0),
        true,
      );
    }
    this.openedFrame = this.game.loop.frame;
    this.scene.launch(kind, data);
    this.scene.pause();
  }

  /**
   * A guest's Action on a shop, stall, bin or chest (note 108, group 1): ask the host to open it
   * (it takes the chest lock and checks where they stand), and show the screen once it says yes.
   * True when the faced tile held one of these, so the caller stops.
   */
  private guestSharedScreen(at: { x: number; y: number }): boolean {
    const service = this.map.serviceAt(at.x, at.y);
    const base = { map: this.mapId, x: at.x, y: at.y };
    let ref: ScreenRef | undefined;
    let scene = "";
    let data: object | undefined;
    const closed = (line: string): true => {
      this.tell(line);
      this.render();
      return true;
    };
    if (service) {
      const shut = counterShutLine(this.state, this.mapId, service.kind);
      const stock: Record<string, ShopStock | undefined> = {
        shop: undefined,
        "fisher-shop": "fisher",
        "pin-stall": "pin",
        "herb-stall": "herb",
        hermit: "hermit",
        trader: "trader",
        "rain-seller": "rain",
        ...FURN_STAND_STOCK,
      };
      if (service.kind in stock) {
        if (shut) return closed(shut);
        const g = this.state;
        const why =
          service.kind === "herb-stall"
            ? herbStallProblem(g)
            : service.kind === "trader"
              ? traderProblem(g.day.clock.day, g.day.clock.minutes)
              : service.kind === "rain-seller"
                ? sellerProblem(g)
                : service.kind === "hermit" && hermitStock(g).length === 0
                  ? HERMIT_LINE
                  : "";
        if (why) return closed(why);
        const s = stock[service.kind];
        ref = { kind: "shop", ...base, ...(s ? { stock: s } : {}) };
        scene = "shop";
        data = s ? { stock: s } : undefined;
      } else if (service.kind === "market-stall" && stallOf(service.id)) {
        ref = { kind: "market", ...base, stock: stallOf(service.id)! };
        scene = "market";
        data = { stall: stallOf(service.id) };
      } else if (service.kind === "bin" || service.kind === "ore-bin") {
        const ore = service.kind === "ore-bin";
        ref = { kind: "bin", ...base, ore };
        scene = "bin";
        data = ore ? { oreOnly: true } : undefined;
      } else if (service.kind === "furnace") {
        if (!this.state.furnace.gifted) return closed("Nothing is here yet.");
        ref = { kind: "furnace", ...base };
        scene = "furnace";
      } else if (service.kind === "cooking") {
        ref = { kind: "cooking", ...base };
        scene = "cooking";
      } else if (service.kind === "keeper") {
        if (shut) return closed(shut);
        ref = { kind: service.kind, ...base };
        scene = service.kind;
      } else if (service.kind === "hall") {
        // A hall room's scroll: the room is the service's id (note 108 group 4).
        ref = { kind: "hall", ...base, room: service.id };
        scene = "hall";
        data = { room: service.id };
      } else if (service.kind === "orders" || service.kind === "requests") {
        ref = { kind: service.kind, ...base };
        scene = service.kind;
      } else if (service.kind === "carpenter" || service.kind === "smith") {
        // The carpenter and the smith dwarf (note 108 group 5): they take everyone's custom, with each one's own purse.
        if (shut) return closed(shut);
        ref = { kind: service.kind, ...base };
        scene = service.kind;
      } else if (service.kind === "smithy") {
        if (shut) return closed(shut);
        ref = { kind: "smithy", ...base };
        scene = "smithy";
      } else if (service.kind === "counter-library") {
        if (shut) return closed(shut);
        ref = { kind: "gallery", ...base };
        scene = "gallery";
      } else if (
        service.kind === "sewing-machine" ||
        service.kind === "dye-pots"
      ) {
        const line = tailoringLine(this.state);
        if (line) return closed(line);
        const mode = service.kind === "sewing-machine" ? "sew" : "dye";
        ref = { kind: "tailor", ...base, stock: mode };
        scene = "tailor";
        data = { mode };
      } else if (service.kind === "mailbox") {
        // Each player has a mailbox of their own beside their cabin door (note 110 rule 3).
        if (cabinOwnerOfId(service.id) !== this.net?.localId)
          return closed(this.mailboxLine(service.id));
        ref = { kind: "mailbox", ...base };
        scene = "mailbox";
      } else if (service.kind === "wall-list") {
        // Maren's slayer list: claims and buys run on the host against this player's own kills (note 109).
        ref = { kind: "walllist", ...base };
        scene = "walllist";
      } else if (service.kind === "lost-found") {
        // The village hall's box for a demolished cabin's things: a take intent against this player's own box (note 110).
        ref = { kind: "lostfound", ...base };
        scene = "lostfound";
      } else if (service.kind === "shrine") {
        return this.guestShrine(base);
      } else if (service.kind === "camp-chest" && this.floor !== undefined) {
        ref = { kind: "camp-chest", ...base, floor: this.floor };
        scene = "chest";
        data = { camp: this.floor };
      }
    } else if (
      isHouseMap(this.mapId) &&
      furnitureById(this.state.furniture.at(this.mapId, at.x, at.y))
        ?.station === "workbench"
    ) {
      ref = { kind: "crafting", ...base };
      scene = "crafting";
      data = { bench: { mapId: this.mapId, x: at.x, y: at.y } };
    } else if (this.state.chests.get(this.mapId, at.x, at.y)) {
      ref = { kind: "chest", ...base };
      scene = "chest";
      data = { mapId: this.mapId, x: at.x, y: at.y };
    } else if (isFarmMap(this.mapId) && pondCovering(this.state, at.x, at.y)) {
      // A pond: a held fish, the quest item or a waiting product is the host's Action rule (a `pond-use`
      // intent); otherwise the menu opens, and it locks like a chest (note 108 group 3).
      const p = pondCovering(this.state, at.x, at.y)!;
      const held = heldAt(this.state, this.selected);
      const item = held.kind === "item" ? held.id : undefined;
      if (this.net instanceof GuestSession && pondStep(p, item) !== "status") {
        this.net.sendIntent({
          kind: "pond-use",
          x: at.x,
          y: at.y,
          ...(item !== undefined ? { item } : {}),
        });
        return true;
      }
      ref = { kind: "pond", map: this.mapId, x: p.x, y: p.y };
      scene = "pond";
      data = { x: p.x, y: p.y };
    }
    if (!ref) return false;
    openShared(
      ref,
      () => {
        if (ref.kind === "camp-chest") this.campScreenOpen = true;
        if (ref.kind === "chest") audio.sfx("chest.open");
        this.open(scene, data);
      },
      (why) => closed(why),
    );
    return true;
  }

  /** What a player is told at a mailbox that is not theirs. */
  private mailboxLine(id: string): string {
    const owner = cabinOwnerOfId(id);
    return owner === undefined
      ? "That is the host's mailbox."
      : `That is ${playerNameOf(this.net, owner)}'s mailbox.`;
  }

  /**
   * A guest's Action at the ancestors' shrine (note 108 group 5). A note is read from the guest's copy; a Diamond or
   * the open statue is a `shrine-act` the host judges, from within reach of the stone. After a Diamond the candles
   * relight in the same screen the host sees.
   */
  private guestShrine(base: { map: string; x: number; y: number }): true {
    const net = this.net;
    const g = this.state;
    const held = heldAt(g, this.selected);
    const step = shrineStep(g, held.kind === "item" ? held.id : undefined);
    const say = (text: string): true => {
      this.tell(text);
      this.render();
      return true;
    };
    const speakShrine = (text: string): true => {
      this.speakLine("The shrine", text);
      this.render();
      return true;
    };
    if (step === "note" || !(net instanceof GuestSession))
      return speakShrine(
        g.shrine.statueOpen ? SHRINE.statueUsed : shrineNote(g),
      );
    const diamond = step === "diamond";
    openShared(
      { kind: "shrine", ...base },
      () =>
        net.ask({ kind: "shrine-act", diamond }, (why) => {
          net.sendIntent({ kind: "close" });
          if (why !== undefined) return void say(why);
          // The host's `applied` reaches this copy just after this answer.
          this.time.delayedCall(80, () => {
            if (!diamond) return void speakShrine(SHRINE.statueLine);
            const candles = this.state.shrine.candles;
            this.open("shrine", {
              mode: "redo",
              candles,
              line: redoLine(candles),
            });
          });
        }),
      (why) => void say(why),
    );
    return true;
  }

  /**
   * A guest's Use: the hoe, can and crop seeds on farm soil become intents for the host, which
   * answers with `applied` (note 53). Anything else stays host-only for now.
   * Untested in a browser.
   */
  private guestUse(): void {
    const net = this.net;
    if (!(net instanceof GuestSession)) return;
    const held = heldAt(this.state, this.selected);
    const front = this.aimTile();
    // Every map the host runs for a guest (note 109): the farm, an area map or a mine floor.
    const map = this.mapId;
    // In any house a guest stands down furniture and paper and lifts a piece with the axe or pickaxe (note 110).
    if (isHouseMap(map)) {
      const home = {
        map,
        x: front.x,
        y: front.y,
        facing: this.facing,
        rot: this.heldRot,
      };
      if (
        held.kind === "item" &&
        (decorById(held.id) ||
          furnitureById(held.id) ||
          chestById(held.id) ||
          isLight(held.id))
      )
        net.sendIntent({ kind: "home-place", ...home, item: held.id });
      else if (
        isLiftTool(held) &&
        (this.state.furniture.at(map, front.x, front.y) ||
          this.state.chests.at(map, front.x, front.y) ||
          isLight(lightAt(this.state, map, front.x, front.y)?.id))
      )
        net.sendIntent({ kind: "home-pickup", ...home });
      else {
        this.message = "Only the host can do that for now.";
        this.render();
      }
      return;
    }
    if (!(isFarmMap(map) || isAreaMap(map) || this.floor !== undefined)) return;
    const at = { map, x: front.x, y: front.y };
    const weapon =
      held.kind === "item" && isWeapon(held.id)
        ? weaponById(held.id)
        : undefined;
    if (weapon) return guestSwing(this, net, weapon);
    if (held.kind === "item" && rodById(held.id))
      return this.guestCast(held.id);
    // A bomb: the host places it, counts the fuse and blasts as this player (note 109).
    if (held.kind === "item" && isBomb(held.id))
      return void net.sendIntent({ kind: "bomb", ...at, item: held.id });
    this.swingTool(true);
    if (held.kind === "tool" && held.tool === "hoe")
      net.sendIntent({ kind: "till", ...at });
    else if (held.kind === "tool" && held.tool === "can")
      net.sendIntent({ kind: "water", ...at });
    else if (isLiftTool(held)) net.sendIntent({ kind: held.tool, ...at });
    else if (
      isFarmMap(map) &&
      held.kind === "item" &&
      this.state.machines.at(front.x, front.y)
    )
      net.sendIntent({ kind: "machine-load", ...at, item: held.id });
    else if (held.kind === "item" && cropOfSeed(held.id))
      net.sendIntent({ kind: "plant", ...at, seed: held.id });
    else {
      this.message = "Only the host can do that for now.";
      this.render();
    }
  }

  /**
   * A guest casts: the host rolls the bite and answers with `bite`; the guest then plays the catch bar on their
   * own screen and sends `catch {perfect}` or `catch {miss}` (note 109, "Fishing").
   */
  private guestCast(rodId: string): void {
    const net = this.net;
    if (!(net instanceof GuestSession)) return;
    const rod = rodById(rodId)!;
    const here = tileOf(this.pos, PLAYER, this.map.tileSize);
    const step = FACING_STEP[this.facing];
    const water = waterAhead(
      this.map,
      here.x,
      here.y,
      step.x,
      step.y,
      rod.range,
    );
    const first = water[0];
    if (first === undefined) {
      this.message = "Face the water to fish.";
      return this.render();
    }
    net.onBite = (b) => {
      if (b.kind === "none") {
        this.message = "Nothing is biting.";
        return this.render();
      }
      this.open("fishing", {
        rod: rodId,
        water: [],
        at: here,
        guest: {
          kind: b.kind,
          ...(b.item ? { item: b.item } : {}),
          ...(b.chest ? { chest: b.chest } : {}),
        },
      });
    };
    net.sendIntent({
      kind: "cast",
      map: this.mapId,
      x: here.x + step.x * first,
      y: here.y + step.y * first,
      rod: rodId,
      distance: distanceShare(first, rod.range),
    });
  }

  /** A guest sees the host's bombs on their map: blink for the fuse, then the blast (note 109). */
  private watchBombs(): void {
    const net = this.net;
    if (!(net instanceof GuestSession)) return;
    net.onBomb = (m) => {
      if (m.map !== this.mapId) return;
      if (m.t === "bomb") {
        this.guestLit.push({
          x: m.x,
          y: m.y,
          until: this.time.now + m.fuse * 1000,
        });
        audio.sfx("bomb.fuse");
        return;
      }
      this.guestLit = this.guestLit.filter((b) => b.x !== m.x || b.y !== m.y);
      guestBlast(this, m);
    };
    this.events.once("shutdown", () => {
      if (net.onBomb) net.onBomb = undefined;
    });
  }

  /** The tool lands: the sound, the message and the changed ground of the last blow. */
  private landBlow(): void {
    const land = this.blow;
    this.blow = undefined;
    land?.();
  }

  /** The farmer swings the held tool; `worked` is false when it did nothing (an empty can pours no drops). */
  private swingTool(worked: boolean): void {
    const held = heldAt(this.state, this.selected);
    if (held.kind !== "tool") return;
    this.toolSwing.pouring = worked;
    this.toolSwing.start(
      held.tool === "can" ? "pour" : held.tool === "scythe" ? "sweep" : "chop",
      toolTierKey(
        TOOL_ICONS[held.tool],
        this.state.toolTiers[held.tool as Upgradable] ?? 0,
      ),
      this.facing,
    );
  }

  /** The rod goes back for a cast, out with the line, and is lowered when the fishing screen closes. */
  showRod(rodId: string, held: "back" | "out" | undefined): void {
    if (!held) return this.toolSwing.start("rod", iconKey(rodId), this.facing);
    this.toolSwing.rod(iconKey(rodId), this.facing, held);
    this.toolSwing.update(
      0,
      false,
      false,
      deckLift(this.map, this.pos.x, this.pos.y),
    );
  }

  private castLine: Phaser.GameObjects.Graphics | undefined;

  /**
   * The fishing line in the water, `tiles` out from the farmer, or while the cast charges a ring where it would land
   * (note 148): the panel used to hide all of it. `bites`: the float is pulled under.
   */
  drawCast(
    what: "aim" | "out" | undefined,
    tiles: number,
    bites = false,
  ): void {
    if (!this.castLine?.scene) {
      this.castLine = this.add.graphics().setDepth(DEPTH.glow);
      this.uiCamera.ignore(this.castLine);
    }
    const g = this.castLine.clear();
    if (!what || tiles <= 0) return;
    const ts = this.map.tileSize;
    const here = tileOf(this.pos, PLAYER, ts);
    const by = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] }[
      this.facing
    ] as [number, number];
    // The last tile of water is half bank to the eye: the ring lay on dry land there (note 148, player m12).
    const wet = (d: number) =>
      this.map.isWater(here.x + by[0] * d, here.y + by[1] * d);
    const at = tiles + (wet(tiles + 1) ? 0 : -0.4) + (wet(tiles - 1) ? 0 : 0.4);
    const x = (here.x + by[0] * at + 0.5) * ts;
    const y = (here.y + by[1] * at + 0.5) * ts;
    if (what === "aim") {
      g.lineStyle(3, 0x2e0217, 0.6).strokeEllipse(x, y, 14, 9);
      g.lineStyle(1, 0xf7f2e1, 1).strokeEllipse(x, y, 14, 9);
      return;
    }
    const down = bites ? 2 : 0;
    g.lineStyle(1, 0xf7f2e1, 0.8).lineBetween(
      this.pos.x + by[0] * 14,
      this.pos.y - 20 + by[1] * 6,
      x,
      y - 2 + down,
    );
    g.fillStyle(0xf7f2e1, 0.35).fillEllipse(x, y + 1, bites ? 14 : 8, 4);
    g.fillStyle(0xc23b2e, 1).fillRect(x - 1, y - 3 + down, 3, 3);
    g.fillStyle(0xf7f2e1, 1).fillRect(x - 1, y + down, 3, bites ? 1 : 2);
  }

  /**
   * The Action key does what the prompt says: with the mouse the prompt is for the tile under the cursor, and the key
   * worked the faced one (note 148, player n26). With nothing there it takes a wild good right beside the farmer.
   */
  private actionKey(): void {
    if (!(this.mouseAim && this.actionPrompt())) this.keyAim();
    const wild = this.actionPrompt() ? undefined : this.wildBeside();
    this.rowAim = wild;
    this.action();
    this.rowAim = undefined;
  }

  private wildBeside(): Vec | undefined {
    if (!this.openAir) return undefined;
    const here = tileOf(this.pos, PLAYER, this.map.tileSize);
    for (const dy of [0, -1, 1])
      for (const dx of [0, -1, 1]) {
        const t = { x: here.x + dx, y: here.y + dy };
        if (this.state.forage.itemAt(t.x, t.y)) return t;
      }
    return undefined;
  }

  /** A branch, stone or weed for the tool in hand, right beside the farmer and next to the tile aimed at. */
  private litterBeside(): Vec | undefined {
    const here = tileOf(this.pos, PLAYER, this.map.tileSize);
    const aim = this.aimTile();
    const off = (t: Vec) => Math.abs(t.x - aim.x) + Math.abs(t.y - aim.y);
    const all: Vec[] = [];
    for (let y = here.y - 1; y <= here.y + 1; y++)
      for (let x = here.x - 1; x <= here.x + 1; x++) {
        const t = { x, y };
        if (off(t) <= 2 && clears(this, t) && !this.treeAt(x, y)) all.push(t);
      }
    return all.sort((a, b) => off(a) - off(b))[0];
  }

  /** Use the held thing on the tile the player faces; `click` is the tile a mouse click was on. Services are Action's. */
  use(click?: Vec): void {
    if (this.leaving || this.marching || this.lying || this.petScene) return;
    this.landBlow();
    if (heldAt(this.state, this.selected).kind === "tool")
      learn(this.state, "use");
    if (this.useDoor()) return;
    const inHand = heldAt(this.state, this.selected);
    const charm =
      inHand.kind === "item" && isTravelItem(inHand.id) ? inHand.id : undefined;
    // A click some way off walks there: a charm is not spent on a stray click.
    if (charm && click && !this.inReach(click)) {
      this.mouseHeld = false;
      walkNear(this, click);
      return this.render();
    }
    // A heater goes down on the floor of the coop or barn (note 167).
    const spot = this.aimTile();
    if (heaterFloor(this, spot)) {
      if (click && !this.inReach(click) && goUse(this, click)) {
        this.mouseHeld = false;
        return;
      }
      if (animalFaced(this, spot)) this.message = "An animal stands there.";
      else roomAction(this, spot);
      this.mouseHeld = false;
      return this.render();
    }
    if (isGuest()) return charm ? travelBy(this, charm) : this.guestUse();
    if (this.state.animals.mounted) {
      this.message = `${this.getOffHint()} to get off ${horseName(this.state)} first.`;
      return this.render();
    }
    const intent = resolveUse(
      this.state,
      LOCAL_PLAYER,
      this.useContext(),
      heldAt(this.state, this.selected),
      this.aimTile(),
    );
    const idle =
      "result" in intent &&
      !intent.result.ok &&
      isIdleUse(intent.result.reason);
    // A click some way off, where the hand has nothing to do beside the farmer, goes there (note 148, player n17), and
    // sows or digs there if it can (player n20).
    if (
      idle &&
      click &&
      !this.inReach(click) &&
      (goUse(this, click) || walkNear(this, click))
    ) {
      this.mouseHeld = false;
      this.message = "";
      return this.render();
    }
    // Beside something wild or ripe a click picks it, as one from afar does (player n26).
    if (
      idle &&
      click &&
      this.inReach(click) &&
      tapPick(this.state, this.map, click.x, click.y)
    ) {
      this.mouseHeld = false;
      this.rowAim = click;
      this.action(click);
      this.rowAim = undefined;
      return;
    }
    // The axe or the pickaxe beside a branch or a stone means it, a tile off or not (player n20).
    const near = idle && !this.rowAim ? this.litterBeside() : undefined;
    if (near) {
      this.rowAim = near;
      this.use();
      this.rowAim = undefined;
      return;
    }
    if (intent.kind !== "swing" && intent.kind !== "cast")
      this.swingTool("result" in intent && intent.result.ok);
    switch (intent.kind) {
      case "none":
        return;
      case "message":
        this.message = intent.text;
        return this.render();
      case "swing":
        return swing(this, intent.weapon);
      case "cast":
        return cast(this, intent.rod);
      case "travel":
        return travelBy(this, intent.item);
      case "report":
        if (intent.bomb) {
          this.litBombs.push(intent.bomb);
          audio.sfx("bomb.fuse");
        }
        return this.report(intent.result);
      case "tool": {
        const tool = heldAt(this.state, this.selected);
        const aim = this.aimTile();
        const land = () => this.landTool(intent, tool, aim);
        // The hoe, axe and pickaxe come down first; the end of the day does not wait for them.
        const chops =
          tool.kind === "tool" &&
          (tool.tool === "hoe" ||
            tool.tool === "axe" ||
            tool.tool === "pickaxe");
        if (chops && !this.state.day.over) this.blow = land;
        else land();
      }
    }
  }

  /** What the player hears and sees of a tool's work on the tile `aim`. */
  private landTool(
    intent: { result: Outcome; cue?: string },
    at: Held,
    aim: Vec,
  ): void {
    if (intent.cue) audio.sfx(intent.cue);
    if (intent.cue === "tool.hoe" && intent.result.ok)
      this.wearOf()?.hoe(aim.x, aim.y, this.time.now);
    // The key goes down a step before the row begins: "Dig the soil first." was said at every sweep.
    if (
      !intent.result.ok &&
      this.heldSoilTool() &&
      !(at.kind === "tool" && at.tool === "hoe") &&
      this.controls.profile === "desktop" &&
      this.controls.useHeld()
    )
      this.rowMiss = intent.result;
    else {
      // The words of a refusal are about the tile that was worked, wherever the farmer looks now.
      const row = this.rowAim;
      this.rowAim = aim;
      this.report(intent.result, true);
      this.rowAim = row;
    }
    if (intent.result.ok) this.rowTip();
    // A chop hit shakes the tree (note 119 step 11.7a); a felled one is no longer drawn.
    if (at.kind === "tool" && at.tool === "axe") {
      const k = tileKey(aim.x, aim.y);
      const dir = this.facing === "left" ? -1 : 1;
      this.touch.poke(`t:${k}`, this.time.now, dir);
      this.touch.poke(`b:${k}`, this.time.now, dir);
    }
    // Chopping the massive log raises a world flag: open its exit, drop its art.
    this.refreshHolds();
  }

  /** What the Use and Action rules need to know about this place (`core/interact.ts`). */
  private useContext(): UseContext {
    return {
      mapId: this.mapId,
      map: this.map,
      ...(this.floor !== undefined ? { floor: this.floor } : {}),
      facing: this.facing,
      rot: this.heldRot,
      rockAt: (x, y) => !!this.rocks()?.at(x, y),
      litBombAt: (x, y) => this.litBombs.some((b) => b.x === x && b.y === y),
      personAt: (x, y) => !!presentAt(this.villagers, x, y),
    };
  }

  /** The Frostday contest for a cast landing on this tile: the state at a hole, "shut" before opening. */
  iceFor(x: number, y: number): IceFishing | "shut" | undefined {
    const f = festivalDayToday(this.state.day.clock.day);
    if (f?.id !== "frostday" || this.mapId !== "forest") return undefined;
    if (lakeShut(f, this.state.day.clock.minutes)) return "shut";
    if (!isHole(f, x, y)) return undefined;
    this.ice ??= startIceFishing(f);
    return this.ice;
  }

  /**
   * Talk to someone at a festival with other players (note 111): Cuthbert starts the hunt and judges the ice
   * contest, and the lantern's recipient takes the gift. The host judges each; its words come back as festival lines.
   */
  private festivalTalkNet(who: string): boolean {
    const f = festivalDayToday(this.state.day.clock.day);
    if (!f) return false;
    const say = (why?: string) => {
      if (why === undefined) return;
      this.message = why;
      this.render();
    };
    if (
      who === ORGANISER &&
      f.id === "hat-parade" &&
      this.mapId === "hearthwell"
    ) {
      festivalAsk(this.net, { kind: "parade-start" }, say);
      return true;
    }
    if (
      who === "cuthbert" &&
      f.id === "seedswap-fair" &&
      this.mapId === "forest"
    ) {
      festivalAsk(this.net, { kind: "hunt-start" }, say);
      return true;
    }
    if (who === "cuthbert" && f.id === "frostday" && this.mapId === "forest") {
      festivalAsk(this.net, { kind: "ice-judge" }, say);
      return true;
    }
    const held = heldAt(this.state, this.selected);
    const hall = hallRestored(this.state.hall);
    if (held.kind === "item" && lanternOn(this.state, this.mapId, hall, who)) {
      festivalAsk(
        this.net,
        { kind: "feast-give", map: this.mapId, id: who, held: held.id },
        say,
      );
      return true;
    }
    return false;
  }

  /** Cuthbert starts the Hat Parade march (single player): the clock goes to two o'clock and runs for the march. */
  private startMarch(): boolean {
    const f = festivalDayToday(this.state.day.clock.day);
    if (f?.id !== "hat-parade" || this.mapId !== "hearthwell") return false;
    const r = startParade(this.state);
    this.message = r.line;
    this.villagerStamp = -1;
    this.render();
    return true;
  }

  /** Talk to Cuthbert at the contest: the count, or the judging, the prize and the end of the festival. */
  private iceTalk(who: string): boolean {
    const f = festivalDayToday(this.state.day.clock.day);
    if (f?.id !== "frostday" || this.mapId !== "forest") return false;
    this.ice ??= startIceFishing(f);
    const line = iceOffer(this.ice, who, this.state.day.clock.minutes);
    if (!line) return false;
    let text = line;
    const s = this.ice;
    if (s && s.status !== "fishing") {
      const won = awardIcePrize(this.state, s);
      if (won)
        text =
          `${text} ${won.hat ? `You get the ${hatById(won.hat)?.name ?? "hat"}. ${HAT_HOW} ` : ""}${won.frostfin ? "You get a Frostfin." : ""}`.trim();
      if (finishIceFishing(this.state, s)) homeAfterContest(this);
      this.ice = undefined;
    }
    this.speak(who, text);
    this.render();
    return true;
  }

  /**
   * The ancestors' shrine (note 83): a held Diamond is set in the stone and the
   * candles are scored again; at four candles the bare stone gives ore once a
   * day; otherwise the note at the stone is read.
   */
  private shrineAction(): void {
    const held = heldAt(this.state, this.selected);
    if (
      held.kind === "item" &&
      held.id === "diamond" &&
      hasDiamond(this.state)
    ) {
      const r = placeDiamond(this.state);
      if (r.ok)
        return this.open("shrine", {
          mode: "redo",
          candles: r.candles,
          line: r.line,
        });
    }
    this.speakLine(
      "The shrine",
      this.state.shrine.statueOpen
        ? useStatue(this.state, Math.random)
        : shrineNote(this.state),
    );
    this.render();
  }

  /**
   * The Action button on the faced tile (note 47): open a service, else shake,
   * pick or harvest, else eat the held food. A tile with nothing on it, and
   * nothing edible held, does nothing and says nothing.
   */
  action(on?: Vec): void {
    if (this.leaving || this.marching || this.lying) return;
    if (this.actionPrompt()) learn(this.state, "act");
    if (this.useDoor(on && this.map.exitAt(on.x, on.y)) || this.useDoor())
      return;
    if (this.getOutOfBed()) return;
    // Action on a bed tile asks the same question as walking onto it (note 134).
    if (this.onBedHere()) return this.open("bed");
    if (isGuest()) {
      // A guest's Action opens only the screens a guest may use: the bed, the shop, the bin, the ledger.
      const at = this.aimTile();
      const kind = this.map.serviceAt(at.x, at.y)?.kind;
      if (roomThing(this, at) || heaterFloor(this, at)) {
        roomAction(this, at);
        return;
      }
      if (this.guestSharedScreen(at)) return;
      // The box won from Korvi is played, not lifted, like the one in the inn (note 157).
      if (
        isHouseMap(this.mapId) &&
        this.state.furniture.at(this.mapId, at.x, at.y) === LANTERN_BOX
      )
        return this.open(LANTERN_BOX);
      if (animalAction(this, at)) return;
      if (kind && guestMayOpen(kind)) return this.open(kind);
      if (this.bedFaced(at)) return this.askOnBed(at);
      // The mirror changes only their own face (note 158).
      if (mirrorAt(this, at)) return this.open("mirror");
      // A campfire or brazier is lit or put out by the host for them: the same Action rule (note 129).
      const fire = kind
        ? undefined
        : lightAt(this.state, this.mapId, at.x, at.y);
      if (fire && isHandLit(fire.id) && this.net instanceof GuestSession) {
        const lit = fire.state?.lit !== true;
        this.net.ask(
          { kind: "fire-set", map: this.mapId, x: at.x, y: at.y, lit },
          (why) => {
            this.message = why ?? fireLine(fire.id, lit);
            this.render();
          },
        );
        return;
      }
      // A full berry bush is shaken by the host for them (note 152), whoever gets there first.
      const bush = kind
        ? undefined
        : berryBushAt(this.state, this.mapId, at.x, at.y);
      if (bush && this.net instanceof GuestSession) {
        const map = this.mapId;
        const skills = this.state.skills;
        const id = withQuality(bush.berry, forageFloor(skills, "normal"));
        const count = berryCount(skills.level("foraging"));
        this.net.ask({ kind: "bush-shake", map, x: at.x, y: at.y }, (why) => {
          if (why) this.message = `The host said no: ${why}.`;
          else if (map === this.mapId) this.dropBerries(bush, id, count);
          this.render();
        });
        return;
      }
      // A plain piece of furniture is lifted into the guest's own pack by the host (note 110).
      const piece = isHouseMap(this.mapId)
        ? this.state.furniture.at(this.mapId, at.x, at.y)
        : undefined;
      const def = furnitureById(piece);
      if (
        piece &&
        !def?.station &&
        !def?.catalogueBook &&
        this.net instanceof GuestSession
      ) {
        this.net.sendIntent({
          kind: "home-pickup",
          map: this.mapId,
          x: at.x,
          y: at.y,
        });
        return;
      }
      // The coop or barn gate is worked by the host for them: the same Action rule (note 140).
      const gate = isFarmMap(this.mapId)
        ? gateAt(this.state, this.mapId, at.x, at.y)
        : undefined;
      if (gate && this.net instanceof GuestSession) {
        const line = gateLine(
          this.state,
          gate,
          !this.state.animals.gates[gate],
        );
        this.net.ask({ kind: "animal-gate", x: at.x, y: at.y }, (why) => {
          this.message = why ?? line;
          this.render();
        });
        return;
      }
      // A finished batch in a machine is taken by the host for them (an intent, note 108 group 2).
      const machine =
        isFarmMap(this.mapId) && this.state.machines.get(at.x, at.y);
      if (machine && this.net instanceof GuestSession) {
        if (machine.job && jobDone(this.state, machine))
          this.net.sendIntent({ kind: "machine-collect", x: at.x, y: at.y });
        else {
          this.message = statusText(this.state, at.x, at.y);
          this.render();
        }
        return;
      }
      // Wild goods on any map are picked by the host for them (note 109), whoever gets there first.
      if (
        !kind &&
        this.net instanceof GuestSession &&
        this.state.forage.itemAt(at.x, at.y)
      ) {
        this.net.sendIntent({
          kind: "forage",
          map: this.mapId,
          x: at.x,
          y: at.y,
        });
        return;
      }
      // A ripe crop on farm soil is picked by the host for them (an intent).
      if (
        !kind &&
        this.net instanceof GuestSession &&
        isFarmMap(this.mapId) &&
        this.state.farm.isRipe(at.x, at.y)
      ) {
        this.net.sendIntent({ kind: "harvest", x: at.x, y: at.y });
        return;
      }
      const held = heldAt(this.state, this.selected);
      if (held.kind === "item" && isTravelItem(held.id))
        travelBy(this, held.id);
      return;
    }
    if (on) return this.actionChoice(on).run();
    const choice = this.actionChoice();
    if (choice.words) return choice.run();
    const door = this.sideDoor();
    if (door && this.useDoor(door)) return;
    const side = this.sideChoice();
    if (!side && this.openAir) {
      const at = this.aimTile();
      if (paintedFlowerAt(at.x, at.y)) {
        this.message = PAINTED_FLOWER;
        return this.render();
      }
    }
    (side ?? choice).run();
  }

  /** What a service beside the faced tile offers. */
  /** True when Action on a tile would take a machine or a sprinkler up. */
  liftsAt(at: Vec): boolean {
    return !!this.actionChoice(at).words?.startsWith("Pick up the ");
  }

  private sideChoice(): ReturnType<FarmScene["actionChoice"]> | undefined {
    for (const t of this.sideTiles()) {
      if (!this.map.serviceAt(t.x, t.y)) continue;
      const side = this.actionChoice(t);
      if (side.words) return { at: t, ...side };
    }
    const scroll = this.map.services.find(
      (s) => s.kind === "hall" && this.inReach(s),
    );
    if (scroll) {
      const at = { x: scroll.x, y: scroll.y };
      const side = this.actionChoice(at);
      if (side.words) return { at, ...side };
    }
    return undefined;
  }

  /** True when the tile is a bed's: Action there is for sleeping, and the axe or pickaxe takes the bed up. */
  private bedFaced(t: Vec): boolean {
    return (
      isHouseMap(this.mapId) && bedPromptAt(this.state, this.mapId, t.x, t.y)
    );
  }

  /** Get onto a bed and be asked: the night reads the bed slept in from the tile under the feet. */
  private askOnBed(t: Vec): void {
    this.placeAt(t.x, t.y);
    this.onBed = true;
    this.open("bed");
  }

  /**
   * What the Action button does right now, outside a guest's game: the words for
   * the prompt (note 148) and the rule itself. `action` runs it and the prompt
   * reads it, so the two cannot disagree. Finding it changes nothing.
   */
  private actionChoice(front: Vec = this.aimTile()): {
    words?: string;
    at?: Vec;
    run: () => void;
  } {
    const choice = (words: string | undefined, run: () => void, at?: Vec) => ({
      ...(words ? { words } : {}),
      ...(at ? { at } : {}),
      run,
    });
    if (this.state.animals.mounted)
      return choice("Get off", () => this.getOff());
    const spot = this.horseSpot();
    if (spot && spot.x === front.x && spot.y === front.y)
      return choice("Ride the horse", () => this.getOn());
    const counter = this.map.serviceAt(front.x, front.y);
    const keeper =
      counter && talksAcross(counter.kind)
        ? keeperBehind(this.villagers, front, this.facing)
        : undefined;
    // Across a counter the keeper answers (note 148); their own tile is what is faced.
    const faced = keeper ? { x: keeper.x, y: keeper.y } : front;
    const who = keeper ?? this.villagerFaced(front);
    if (who)
      return choice(
        this.villagerWords(who.id),
        () => {
          this.meetVillager(faced);
        },
        { x: who.x, y: who.y },
      );
    if (petFaced(this, front))
      return choice(
        `Pet ${this.state.pet.name}`,
        () => {
          petAction(this, front);
        },
        petTile(this),
      );
    const animal = animalFaced(this, front);
    if (animal)
      return choice(
        animal.petted ? `Look at ${animal.name}` : `Pet ${animal.name}`,
        () => {
          animalAction(this, front);
        },
        animalTiles(this).find((t) => t.id === animal.id),
      );
    // A guest's mailbox is theirs: the host reads only the farm's own (note 110).
    const post = this.map.serviceAt(front.x, front.y);
    if (post?.kind === "mailbox" && cabinOwnerOfId(post.id) !== undefined)
      return choice("Look at the mailbox", () => {
        this.tell(this.mailboxLine(post.id));
        this.render();
      });
    if (onLaunchLine(this, front))
      return choice("Launch a lantern", () => launchLanternAt(this));
    if (this.bedFaced(front))
      return choice("Go to bed", () => this.askOnBed(front), front);
    const ctx: ActionContext = {
      ...this.useContext(),
      ladderAt: (x, y) => {
        const ladder = this.floorState?.ladder;
        return !!ladder && ladder.x === x && ladder.y === y;
      },
    };
    const held = heldAt(this.state, this.selected);
    return choice(
      actionWords(this.state, LOCAL_PLAYER, ctx, held, front),
      () => {
        const flags = this.state.flags?.length ?? 0;
        const intent = resolveAction(
          this.state,
          LOCAL_PLAYER,
          ctx,
          held,
          front,
        );
        const server =
          counter && keeperBehind(this.villagers, front, this.facing);
        this.applyAction(intent, front);
        if (server && this.openedFrame === this.game.loop.frame) {
          setFlag(this.state, servedBy(server.id));
          // A present held out over the counter only opened the shop, with no word on how to give it (player m14).
          this.shopWord =
            held.kind === "item" &&
            giftable(held.id) &&
            !this.state.friendship.giftLimit(
              server.id,
              this.state.day.clock.day,
            )
              ? `${shownNameOf(server.id) ?? "The keeper"} is serving. For a present, step round behind the counter, or meet them after work.`
              : "";
        }
        if ((this.state.flags?.length ?? 0) > flags) this.wakeWaiting();
      },
    );
  }

  /** "Talk to Hattie", or "Give parsnip to Hattie" when the held thing would be handed over. */
  private villagerWords(id: string): string {
    const name = shownNameOf(id) ?? "them";
    const held = heldAt(this.state, this.selected);
    const gives =
      held.kind === "item" &&
      giftable(held.id) &&
      this.state.friendship.met(id) &&
      this.state.friendship.canGift(id, this.state.day.clock.day);
    return gives ? `Give ${itemWords(held.id)} to ${name}` : `Talk to ${name}`;
  }

  /**
   * The words for the prompt over the thing the player stands at, and the tile it
   * stands on. Undefined while nothing is to be said: a scene is on, the player
   * lies or walks out, or a guest (whose Action has its own, smaller rules).
   */
  actionPrompt(): { words: string; tile: Vec; person?: boolean } | undefined {
    if (
      this.leaving ||
      this.marching ||
      this.petScene ||
      this.lying ||
      this.sitting ||
      this.hunt ||
      this.ice ||
      isGuest()
    )
      return undefined;
    const tile = this.aimTile();
    const exit = this.exitAtAim();
    if (exit) {
      // An open way out is walked through; only a door wants the button.
      // The door's name tag hangs over it, so the prompt goes above that, as over a person.
      return this.isWalkThrough(exit)
        ? undefined
        : {
            words: this.floor && exit.id === "up" ? "Climb up" : "Go in",
            tile,
            person: true,
          };
    }
    if (this.inBed && this.net) return { words: "Get up", tile };
    if (this.onBedHere()) return { words: "Go to bed", tile: this.hereTile() };
    let { words, at } = this.actionChoice();
    if (!words) {
      const door = this.sideDoor();
      if (door) {
        const x = Math.max(door.x, Math.min(door.x + door.w - 1, tile.x));
        const y = Math.max(door.y, Math.min(door.y + door.h - 1, tile.y));
        return { words: "Go in", tile: { x, y }, person: true };
      }
      ({ words, at } = this.sideChoice() ?? {});
    }
    if (!words) return undefined;
    const spot = at ?? tile;
    const person = !!presentAt(this.villagers, spot.x, spot.y);
    return { words, tile: spot, ...(person ? { person } : {}) };
  }

  /** Show what the Action rule decided: sounds, lines, screens and the scene-owned follow-ups. */
  private applyAction(intent: ActionIntent, front: Vec): void {
    switch (intent.kind) {
      case "none":
        return;
      case "animal-room":
        roomAction(this, front);
        return;
      case "message":
        if (intent.cue) audio.sfx(intent.cue);
        if (messageKind({ kind: intent.kindOfLine ?? "box" }) === "box")
          this.tell(intent.text);
        else this.message = intent.text;
        return this.render();
      case "open":
        if (intent.cue) audio.sfx(intent.cue);
        // Chests, ponds and the furnace are used by one player at a time (note 108 rule 2): the host
        // takes the lock too.
        if (
          intent.scene === "furnace" ||
          intent.scene === "chest" ||
          intent.scene === "pond"
        ) {
          const scene = intent.scene;
          // A pond's ref is its top left tile, which its menu data carries.
          const at =
            scene === "pond"
              ? (intent.data as { x: number; y: number })
              : front;
          const ref: ScreenRef = {
            kind: scene,
            map: this.mapId,
            x: at.x,
            y: at.y,
          };
          return openShared(
            ref,
            () => this.open(scene, intent.data),
            (why) => {
              this.message = why;
              this.render();
            },
          );
        }
        return this.open(intent.scene, intent.data);
      case "report":
        return this.report(intent.result);
      case "act":
        if (intent.cue) audio.sfx(intent.cue);
        return this.report(intent.result, true);
      case "eat":
        return this.eatHeld();
      case "travel":
        return travelBy(this, intent.item);
      case "fairy-ring":
        audio.sfx("door.open");
        return this.travel(RING_TARGET.map, RING_TARGET.entry);
      case "ride-cart":
        return this.rideCart(intent.id);
      case "sit":
        return this.sitDown(intent);
      case "pier-keeper":
        return pierKeeper(this);
      case "pier-float":
        return pierFloat(this);
      case "shrine":
        return this.shrineAction();
      case "mend-bridge":
        return this.open("mend");
      case "treasure":
        return this.openTreasure();
      case "stonekeeper":
        this.refreshHolds();
        this.tell(
          this.mapId === QUARRY_MAP
            ? campLine(this.state.day.clock.day)
            : this.holds.has(QUARRY_OPEN)
              ? YARD_EMPTY_LINE
              : STONEKEEPER_LINE,
        );
        return this.render();
      case "festival":
        return openFestival(this);
      case "festival-action":
        return festivalAction(this, intent.service);
      case "camp-chest":
        // Opens as a take-only chest screen (note 22, 2026-11-20).
        this.campScreenOpen = true;
        this.render();
        return this.open("chest", { camp: intent.floor });
      case "cave":
        return this.caveAction(front, intent.service);
      case "descend":
        return this.descend();
      case "stairs":
        audio.sfx("mine.stairs");
        return this.travel(mineMapId(1), "from_above");
    }
  }

  /**
   * The player said yes at the ruined tide pool footbridge. Mending reloads the
   * map, since the way through is a collision layer read at load (note 75).
   */
  private mendBridge(): void {
    if (!mendTideBridge(this.state).ok) return;
    this.saveResume();
    this.travel(this.mapId, "at_bridge");
  }

  /** The cove's hidden chest: one a season, opened with Action (note 76, decision 8). */
  /** The Hearth room's cart: free once it runs (note 16), an empty cart before. */
  private rideCart(serviceId: string): void {
    const stop = stopOfService(serviceId);
    if (!stop || !cartsRunning(this.state)) {
      this.tell(CART_IDLE_LINE);
      return this.render();
    }
    this.open("cart", { from: stop.id });
  }

  private openTreasure(): void {
    const r = takeTreasure(this.state);
    if (r.ok) {
      const name = itemById(r.id)?.name ?? r.id;
      audio.sfx("chest.open");
      this.message = `A chest under the ledge. Inside: ${r.count} ${name}.`;
      this.saveResume();
    } else if (r.reason === "taken")
      this.tell("The ledge is bare. Something may turn up next season.");
    else this.tell(reasonText("backpack full"));
    this.render();
  }

  /** Action in the farm cave: pick bat fruit, pick a mushroom box, or use the free dehydrator. */
  private caveAction(front: Vec, kind: string | undefined): void {
    const g = this.state;
    const nothing = (text: string) => {
      this.message = text;
      this.render();
    };
    if (kind === "mushroom-box") {
      if (g.cave.choice !== "mushrooms") return nothing("");
      const index =
        Number(this.map.serviceAt(front.x, front.y)?.id.split("-")[1]) - 1;
      if (!g.cave.boxes[index]?.ready)
        return nothing("The mushrooms are not ready yet.");
      return this.report(pickMushroomBox(g, index));
    }
    if (kind === "cave-dehydrator") {
      if (!hasCaveDehydrator(g)) return nothing("");
      if (caveDehydratorDone(g)) return this.report(collectCaveDehydrator(g));
      if (g.cave.dehydrator)
        return nothing("The dehydrator is still drying its batch.");
      const held = heldAt(g, this.selected);
      if (held.kind !== "item")
        return nothing("Hold 5 fruit or mushrooms, then use it.");
      return this.report(loadCaveDehydrator(g, held.id));
    }
    if (g.cave.fruitAt(front.x, front.y))
      return this.report(pickBatFruit(g, front.x, front.y));
    nothing("");
  }

  /** What to say to a pickaxe swung at a creature: some look like a rock until they wake (note 148, player 25). */
  private foeAt(at: Vec): string | undefined {
    const ts = this.map.tileSize;
    const foe = fightState(this)?.creatures.find(
      (c) =>
        Math.abs(c.x - (at.x + 0.5) * ts) < ts &&
        Math.abs(c.y - (at.y + 0.75) * ts) < ts,
    );
    const def = foe && creatureById(foe.kind);
    return def && `That is alive! Fight the ${def.name} with a weapon.`;
  }

  /** Show what an action did, then settle the day, a level choice and the screen. */
  private report(result: Outcome, silent = false): void {
    const shaken = result.ok ? result.shaken : undefined;
    if (shaken && result.ok && result.item)
      this.dropBerries(shaken, result.item, shaken.count);
    if (!silent)
      audio.sfx(
        // goods on their way out of a tree, rock or bush sound when they reach the farmer
        result.ok
          ? result.item && !shaken && !this.drops.pending()
            ? "item.pickup"
            : "world.place"
          : "ui.error",
      );
    if (result.ok && result.levelUp) audio.sfx("ui.levelup");
    if (!result.ok) {
      const front = this.aimTile();
      const why =
        result.reason === "machine busy"
          ? statusText(this.state, front.x, front.y)
          : result.reason === "cask busy"
            ? caskStatus(this.state, front.x, front.y, this.mapId)
            : result.reason === "tap busy"
              ? tapStatus(this.state, front.x, front.y)
              : result.reason === "cannot place here" && isHouseMap(this.mapId)
                ? "It does not fit there."
                : (result.reason === "nothing to mine" && this.foeAt(front)) ||
                  reasonText(result.reason);
      if (messageKind({ refusal: result.reason }) === "box") this.tell(why);
      else this.message = why;
    } else if (result.note) {
      this.message = result.note;
    } else if (result.ladder) {
      this.message = "A ladder is revealed!";
    } else if (result.levelUp) {
      const { skill, level } = result.levelUp;
      this.message = `${skill} is now level ${level}.`;
    } else {
      this.message = "";
    }
    this.afterAction();
    if (result.ok && result.page) this.open("lore", { id: result.page });
  }

  /** Eat the held item, if it is food. */
  eatHeld(): void {
    if (this.leaving || this.marching || this.lying) return;
    const held = heldAt(this.state, this.selected);
    const id = held.kind === "item" ? held.id : "";
    const elixir = isDrink(id);
    const drinking = elixir || effectOf(id)?.slot === "drink";
    const done = (why: string | undefined) => {
      audio.sfx(why === undefined ? (drinking ? "drink" : "eat") : "ui.error");
      if (why === undefined) {
        const effect = effectText(id);
        this.news.post(
          (this.lastLine = `${drinking ? "Drank" : "Ate"} ${itemWords(id)}.${effect ? ` ${effect}` : ""}`),
          id,
        );
      } else this.message = reasonText(why);
      this.afterAction();
    };
    // A guest's food is eaten on the host, so its energy and effect are the ones that count.
    if (!elixir && id && this.net instanceof GuestSession)
      return this.net.ask({ kind: "eat", item: id }, done);
    const result = !id
      ? { ok: false as const, reason: "not food" }
      : elixir
        ? drink(this.state, id)
        : eat(this.state, id);
    done(result.ok ? undefined : result.reason);
  }

  /** `tick`: only the clock went on, so the map is drawn again only when that shows. */
  private afterAction(tick = false): void {
    const energy = this.state.day.energy.current;
    const warning = tiredWarning(this.lastEnergy, energy);
    this.lastEnergy = energy;
    if (warning && !this.state.day.over) {
      audio.sfx("ui.error");
      // The last one stops the work: a line at the edge went unseen, and the day ended (note 150).
      if (energy <= 0) this.tell(warning);
      else this.message = warning;
    }
    if (this.state.day.over) this.endDay();
    else if (pendingChoice(this.state.skills)) this.open("profession");
    else if (tick && !this.net && this.drawnKey === this.spriteKey())
      this.drawHud();
    else this.render();
  }

  /** Where the farmer wakes after passing out on another map, until the way home begins. */
  private wakeSpot: ResumeSpot | undefined;

  /**
   * Where the player stands, for the resume record. Not in the mines or on a
   * map with a creature table: a tile inside a fight is not safe to restore.
   */
  private resumeSpot(): ResumeSpot | undefined {
    if (this.wakeSpot) return this.wakeSpot;
    if (this.floor !== undefined || spawnTableOf(this.mapId)) return undefined;
    const ts = this.map.tileSize;
    return {
      map: this.mapId,
      x: Math.floor(this.pos.x / ts),
      y: Math.floor((this.pos.y - 1) / ts),
    };
  }

  /**
   * Write the resume record, so Continue picks the day up (note 52). Skipped
   * when nothing changed or one was written under two seconds ago, unless
   * forced (Exit, the page hidden). Never while the night is being written.
   */
  saveResume(force = false): void {
    // A guest's copy of the farm is never written to a save slot.
    if (this.state.day.over || isGuest()) return;
    const text = serialize(this.state);
    const now = performance.now();
    if (!this.gate.shouldWrite(text, now, force)) return;
    resumeSave(this.state, this.resumeSpot());
    this.gate.wrote(text, now);
    this.noteSaveFailure();
  }

  /** Tell the session where we are and draw the others; a guest's clock follows the host. */
  private syncNet(): void {
    const net = this.net;
    if (!net) return;
    net.reportPosition(
      {
        x: this.pos.x,
        y: this.pos.y,
        map: this.mapId,
        dir: ["up", "down", "left", "right"].indexOf(this.facing),
        pass: this.passList,
      },
      performance.now(),
    );
    if (net instanceof GuestSession) {
      const { day, minutes } = this.state.day.clock;
      if (net.followDay(this.state.day.clock)) {
        // Animals walk out and in on the host's clock: the copy takes the same steps (A4e, they are deterministic).
        const now = this.state.day.clock;
        if (now.day === day && now.minutes > minutes)
          passAnimalTime(this.state, minutes, now.minutes);
        this.render();
      }
    }
    this.remote?.sync();
    if (net instanceof HostSession) {
      const night = net.world.takeHostNight();
      if (night) {
        this.inBed = false;
        this.finishNight(night);
      } else this.showBeds(net.world.bedStatus());
    }
    this.checkMarriageCards(net.localId);
  }

  /**
   * Open the proposal card when someone asks this player, and the wedding scene when theirs is
   * waiting (note 12, two-player steps). Both close at once on a stale answer. Untested in a browser.
   */
  private checkMarriageCards(me: string): void {
    if (this.leaving || this.scene.isPaused()) return;
    // A guest's answer comes back a moment later: do not ask again until it has.
    if (performance.now() < this.cardQuiet) return;
    const b = this.state.playerMarriage;
    const kind = proposalFor(b, me)
      ? "proposal"
      : weddingWaiting(b, me)
        ? "wedding"
        : "";
    if (!kind) return;
    this.events.once("resume", () => {
      this.cardQuiet = performance.now() + 2500;
    });
    this.open(kind);
  }

  /** Say once that a write was refused, so the player can export the game. */
  private noteSaveFailure(): void {
    if (takeSaveNotice())
      this.tell("Could not save. Export from Options to keep your game.");
  }

  /** The ground of the maps next door, painted before the player goes there (note 147 W3). */
  private readonly bakeAhead = new BakeAhead(
    this,
    () => {
      const { x, y } = tileOf(this.pos, PLAYER, this.map.tileSize);
      return waysOut(this.map, this.mapId, this.state.farmType, { x, y });
    },
    (id) => aheadOptions(this.state, id),
  );

  /** The conditions that open doors. Rebuilt after sleeping, when a building may have landed overnight. */
  protected refreshHolds(): void {
    this.holds = new Set(holdsOf(this.state));
    if (minesOpen(this.state.day.clock.day)) this.holds.add("mines-open");
    if (this.state.animals.coopBuilt) this.holds.add(COOP_BUILT);
    if (this.state.animals.barnBuilt) this.holds.add(BARN_BUILT);
    for (const h of houseHoldsHere(this.state, this.mapId)) this.holds.add(h);
    for (const h of greenhouseHolds(this.state)) this.holds.add(h);
    for (const h of festivalHolds(
      this.state.day.clock.day,
      hallRestored(this.state.hall),
    ))
      this.holds.add(h);
    for (const h of festivalGateHolds(this.state.day.clock.day))
      this.holds.add(h);
    for (const h of marketHolds(this.state.day.clock.day)) this.holds.add(h);
    for (const c of this.conditional)
      c.drawn.setVisible(layerShows(c.layer, this.holds));
  }

  /** True while the player stands on a bed tile they were already asked about; undefined until the map is entered. */
  private onBed: boolean | undefined;

  private onBedHere(): boolean {
    return this.bedTile(tileOf(this.pos, PLAYER, this.map.tileSize));
  }

  /** A tile of a bed that asks "Go to sleep?" when stepped on. */
  bedTile(t: Vec): boolean {
    return (
      isHouseMap(this.mapId) && bedPromptAt(this.state, this.mapId, t.x, t.y)
    );
  }

  /** Stepping onto a bed asks "Go to bed?" once; stepping off and on asks again (note 134 ruling 2). */
  private checkBedStep(): void {
    const on = this.onBedHere();
    const was = this.onBed;
    this.onBed = on;
    // Arriving on a bed (a restored position) does not ask.
    if (!on || was !== false) return;
    if (
      this.leaving ||
      this.marching ||
      this.inBed ||
      this.lying ||
      this.scene.isPaused()
    )
      return;
    this.open("bed");
  }

  /** The cover over the farmer while they lie in a bed (note 134); the controls are held meanwhile. */
  lying: Phaser.GameObjects.Image | undefined;
  /** Lets each night run once, whoever asks. */
  private readonly nightGate = new NightGate();
  /** The bed to be seen waking in, once the night's screens are closed. */
  private woke: BedPiece | undefined;

  /** The bed under the player's feet in a game of one, where the fades show them lying. */
  private bedUnderFeet(): BedPiece | undefined {
    if (this.net || !isHouseMap(this.mapId)) return undefined;
    const t = tileOf(this.pos, PLAYER, this.map.tileSize);
    return bedAt(this.state, this.mapId, t.x, t.y);
  }

  /** Lie on the pillow of a bed, under its cover. Returns false for a bed with no picture. */
  private lieIn(bed: BedPiece): boolean {
    const tucked = tuckIn(this, bed, this.map.tileSize);
    if (!tucked) return false;
    this.uiCamera.ignore(tucked.cover);
    this.lying = tucked.cover;
    this.facing = "down";
    this.pos = tucked.at;
    return true;
  }

  private riseFromBed(at: { x: number; y: number }): void {
    this.lying?.destroy();
    this.lying = undefined;
    this.pos = at;
  }

  /** Yes to "Go to sleep?": the farmer is seen in bed while the light goes, then the day ends. */
  private goToSleep(): void {
    if (this.lying) return;
    const night = this.state.day.clock.day;
    const bed = this.bedUnderFeet();
    const stood = { ...this.pos };
    if (!bed || !this.lieIn(bed)) return void this.endDay(night);
    this.cameras.main.fadeOut(SLEEP_FADE_MS);
    this.cameras.main.once("camerafadeoutcomplete", () => {
      this.riseFromBed(stood);
      this.cameras.main.resetFX();
      if (!this.endDay(night)) return;
      this.woke = bed;
    });
  }

  /** The night's screens are closed: the light comes back on the farmer in bed, who then gets up. */
  private getUp(bed: BedPiece): void {
    this.woke = undefined;
    const stood = { ...this.pos };
    if (!this.lieIn(bed)) return;
    this.cameras.main.fadeIn(WAKE_FADE_MS);
    this.time.delayedCall(WAKE_FADE_MS + 300, () => this.riseFromBed(stood));
  }

  /** True once this player is in bed in a session, until they get up or the night passes. */
  private inBed = false;
  private bedLine = "";

  /** The "who is left" notice, shown when it changes (a guest's from `beds`, the host's polled). */
  private showBeds(s: BedStatus): void {
    const line = bedNotice(s, this.inBed);
    if (line === this.bedLine) return;
    this.bedLine = line;
    this.message = line;
    this.render();
  }

  /** In a session, Action gets the player out of bed again (the `wake` intent). */
  private getOutOfBed(): boolean {
    if (!this.inBed || !this.net) return false;
    this.inBed = false;
    sendWorldIntent(this.net, { kind: "wake" });
    this.bedLine = "";
    this.message = "You get out of bed.";
    this.render();
    return true;
  }

  /** In a session the player gets in bed and the room ends the day once everyone is (note 53). */
  private getInBed(net: NetSession): void {
    if (this.inBed) return;
    this.inBed = true;
    this.bedLine = "";
    sendWorldIntent(net, { kind: "sleep" });
    this.message = "You are in bed. The day ends when everyone is.";
    this.render();
  }

  /** Energy at the last check, for the tired warnings. */
  private lastEnergy = Infinity;

  /** End the day of `night`; false when that night has already been run (note 134). */
  endDay(night = this.state.day.clock.day): boolean {
    if (this.net instanceof GuestSession) {
      this.getInBed(this.net);
      return false;
    }
    this.drops.landBerries();
    detonateAll(this, true);
    if (this.net instanceof HostSession) {
      this.getInBed(this.net);
      return false;
    }
    if (!this.nightGate.take(night, this.state.day.clock.day)) return false;
    const g = this.state;
    const farmMap = farmMapOf(g);
    // The bed slept in is held by its anchor tile (note 134); none under the player means a pass-out.
    const here = tileOf(this.pos, PLAYER, this.map.tileSize);
    const bed = isHouseMap(this.mapId)
      ? bedAt(g, this.mapId, here.x, here.y)
      : undefined;
    const sleptAt = bed ? { x: bed.x, y: bed.y } : undefined;
    this.finishNight(
      sleep(
        g,
        farmMap.forageSpots,
        Math.random,
        farmMap,
        isHouseMap(this.mapId),
      ),
      sleptAt,
    );
    return true;
  }

  /** The morning after: redraw, save, and open the report (the steps after sleep()). */
  private finishNight(
    report: SleepReport,
    sleptAt?: { x: number; y: number },
  ): void {
    audio.sfx("day.end");
    const g = this.state;
    this.refreshHolds();
    this.message = "";
    // The morning stands below the foot of the bed slept in, facing down (note 134).
    const wake = ownWakeStand(g, LOCAL_PLAYER, sleptAt);
    if (wake && wake.map === this.mapId) {
      this.facing = "down";
      this.placeAt(wake.x, wake.y);
    }
    // Passed out elsewhere: the app closed on the morning's report must not carry on out here (note 148).
    this.wakeSpot =
      wake && wake.map !== this.mapId
        ? { map: wake.map, x: wake.x, y: wake.y }
        : undefined;
    nightSave(g, sleptAt);
    this.noteSaveFailure();
    this.render();
    // The shipping summary comes first when the bin paid; it opens the report.
    const shipping = report.shipped.lines.length > 0;
    // The spouse's question comes first (note 12, slice 5); it hands on to the report.
    if (report.childAsk) this.open("childask", { report, shipping });
    else this.open(shipping ? "shipping" : "report", { report });
  }

  /** Whether a cabin door's picture draws, so its tag hides under it (note 137 F6e). */
  private cabinDrawn(id: string): boolean {
    const owner = id.startsWith("cabin-") ? cabinOwnerOfId(id) : undefined;
    return (
      owner !== undefined &&
      cabinPictures(this).some((p) => p.cabin.ownerKey === owner)
    );
  }

  /** The tag over a guest's cabin door or mailbox, with the occupant's name (note 110), or undefined for any other id. */
  private cabinLabel(id: string): string | undefined {
    const owner = cabinOwnerOfId(id);
    if (owner === undefined) return undefined;
    const name = playerNameOf(this.net, owner);
    return id.startsWith("cabin-") ? `${name}'s cabin` : `${name}'s mailbox`;
  }

  /**
   * Placeholder name tags over the doors and counters, so the owner can tell
   * what is what until the art pass (#58). Names come from `core/labels.ts`.
   * Under the glimpse art (note 119 step 12.5, `core/nametags.ts`) the tags of
   * objects drawn in it are hidden and the exit tags fade in near the player, an edge exit's
   * tag on its path; hidden tags stay in the scene at alpha 0, so probes that
   * read the scene's texts still find them. Elsewhere every tag shows as before.
   */
  private drawLabels(): Phaser.GameObjects.Text[] {
    const ts = this.map.tileSize;
    const interior = furnishedInterior(this, this.mapId);
    const glimpse = glimpseArtOn(this) || interior;
    const drawnHere = interior ? hasInteriorArt : hasGlimpseArt;
    // Out of doors an edge exit's tag shows near its path only (note 147), as on the farm.
    const nearEdges = glimpse || this.openAir;
    // On the other maps out of doors every place's tag does, so none covers the people there (note 147 R2).
    const nearAll = this.openAir && !isFarmMap(this.mapId);
    const tags: (LabelTag & {
      rect: TileRect;
      exit: boolean;
      /** A hall room that is not open yet. */
      shut?: boolean;
      /** An exit at the map's edge, or a service whose tag shows only near it. */
      edge?: boolean;
      /** How near its tag shows, when not as near as an exit's. */
      near?: number;
      drawn: boolean;
      /** A door on a lot drawn as a building picture: the tag hides on any map. */
      pictured?: boolean;
      there?: () => boolean;
    })[] = [];
    for (const e of this.map.exits) {
      // The coop and barn doors have nothing behind them until built.
      if (
        (e.requires === COOP_BUILT || e.requires === BARN_BUILT) &&
        !exitOpen(e, this.holds)
      )
        continue;
      const text = this.cabinLabel(e.id) ?? exitLabel(e.id);
      if (!text) continue;
      const rect = { x: e.x, y: e.y, w: e.w, h: e.h };
      const edge = isEdgeExit(rect, this.map.width, this.map.height);
      const exit = edge || (interior && isWayOut(e.id));
      const at =
        nearEdges && edge
          ? edgeTagAnchor(rect, TAG_H / ts)
          : // Over the top of a street door, which is two tiles tall, and clear of the name of what hangs beside it.
            { x: e.x + e.w / 2, y: nearAll ? e.y - 1 : e.y };
      tags.push({
        x: at.x * ts,
        y: at.y * ts,
        text,
        rect,
        exit,
        edge,
        // Far enough to read the hall's name from the foot of its steps.
        ...(nearAll && !edge ? { near: DOOR_NEAR } : {}),
        drawn: drawnHere("exit", e.id) || this.cabinDrawn(e.id),
        // In the village a door says whose it is once the player is near: a newcomer took the library for the hall
        // (note 148). On the farm the player knows the buildings.
        pictured:
          (!nearAll && pictureLotAt(this.mapId, e.x, e.y + e.h - 1)) ||
          // The hall's door case is its own sign, and the tag would cover its words.
          (this.mapId === HALL_ART_MAP && e.id === "door"),
      });
    }
    for (const s of this.map.services) {
      // The furnace is only there once the smith has given it.
      if (s.kind === "furnace" && !this.state.furnace.gifted) continue;
      // A fixture drawn on every map (the weather glass) has no tag.
      if (isAlwaysDrawn(s.kind)) continue;
      const text = this.cabinLabel(s.id) ?? serviceLabel(s.kind, s.id);
      if (!text) continue;
      const rect = { x: s.x, y: s.y, w: 1, h: 1 };
      tags.push({
        x: (s.x + 0.5) * ts,
        // The party arrives just above the signpost home, so its tag hangs below it (note 147 R6).
        // The way down in the mine hangs a tile higher, clear of the name of whoever trains beside it (note 148).
        // So does the furnace's, clear of its top and the mark over it when a bar is done.
        y:
          s.kind === "festival-leave"
            ? (s.y + 1) * ts + LOW_TAG
            : (s.kind === "stairs" || s.kind === "furnace" ? s.y - 1 : s.y) *
              ts,
        text,
        rect,
        exit: isWayService(s.kind),
        near: SERVICE_NEAR,
        there: () => serviceThere(this.state, s.kind, s.id),
        shut: s.kind === "hall" && !this.state.hall.roomOpen(s.id),
        // A cabin's mailbox keeps its tag: it tells whose cabin it is (note 137 F6e).
        drawn:
          drawnHere("service", s.kind) && cabinOwnerOfId(s.id) === undefined,
        // A festival's stall stands there in its own picture (note 147 W1).
        // The ways home keep theirs: the tag says what the signpost and the wicket do.
        pictured:
          !isWayService(s.kind) &&
          (sceneryAt(this.map.scenery, s.x, s.y) || s.kind === "hedge-chest"),
      });
    }
    this.labelTags = [];
    this.labelView = "";
    // One tag per object (a two tile stall or desk has two service tiles), and
    // tags that would overlap are stacked upward so each stays readable.
    // A place that is its own sign takes no room: a tag beside it stays over its own place (note 147 R6).
    const shown = tags.filter((t) => !t.pictured);
    const placed = shown.map((t) => ({ ...t, y: t.y - 2 }));
    const groups = mergeGroups(placed, ts * 2.5);
    const merged = mergeTags(placed, ts * 2.5);
    const offsets = stackOffsets(merged);
    return merged.map((t, i) => {
      const group = groups[i]!.map((k) => shown[k]!);
      const x0 = Math.min(...group.map((g) => g.rect.x));
      const y0 = Math.min(...group.map((g) => g.rect.y));
      const x1 = Math.max(...group.map((g) => g.rect.x + g.rect.w));
      const y1 = Math.max(...group.map((g) => g.rect.y + g.rect.h));
      const mode = tagMode(
        glimpse || nearAll || (this.openAir && group.every((g) => g.edge)),
        nearAll || group.some((g) => g.exit),
        group.every((g) => g.drawn),
      );
      const label = this.add
        .text(t.x, t.y + offsets[i]!, t.text, {
          ...TEXT.world,
          // Ink on vellum (the kit's tooltip face) so it reads on any ground.
          // A hall room that is not open yet stands back behind the ones that are (note 148).
          color: group.every((g) => g.shut) ? "#5e5244" : INK.ink,
          backgroundColor: group.every((g) => g.shut) ? "#a89c86" : "#d9caad",
          padding: { x: 2, y: 1 },
        })
        .setOrigin(0.5, 1)
        // Over the dusk wash: a sign has to be readable in a dark hall and on an evening road too.
        .setDepth(DEPTH.glow + 1)
        .setAlpha(
          mode === "always" && group.some((g) => g.there?.() ?? true) ? 1 : 0,
        )
        .setVisible(!this.covered());
      this.labelTags.push({
        o: label,
        x: t.x,
        y: label.y,
        rect: { x: x0, y: y0, w: x1 - x0, h: y1 - y0 },
        mode,
        near: nearAll ? group[0]!.near : undefined,
        service: group.every((g) => !g.exit && g.near !== undefined),
        there: () => group.some((g) => g.there?.() ?? true),
      });
      return label;
    });
  }

  private covered(): boolean {
    return ((this.registry.get(COVERS_KEY) as number | undefined) ?? 0) > 0;
  }

  /**
   * While a menu window is open over the farm (`coverWorld`), dim the world and the HUD a little and put
   * away the hint box and the place tags (note 146 G3). Returns the dim, for the HUD camera.
   */
  private watchCovers(): Phaser.GameObjects.Rectangle {
    // The registry tells of changes only once a value is there.
    if (!this.registry.has(COVERS_KEY)) this.registry.set(COVERS_KEY, 0);
    const dim = this.add
      .rectangle(0, 0, WINDOW_FILL, WINDOW_FILL, COLOR.outline, 0.4)
      .setScrollFactor(0)
      .setDepth(100000);
    const apply = (): void => {
      const on = this.covered();
      dim.setVisible(on);
      this.hud.setCovered(on);
      for (const t of this.labelTags) t.o.setVisible(!on);
    };
    apply();
    const event = `changedata-${COVERS_KEY}`;
    this.registry.events.on(event, apply);
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () =>
      this.registry.events.off(event, apply),
    );
    return dim;
  }

  /** Fade the exit tags under the glimpse art in near the player and out again. */
  private fadeLabels(deltaMs: number): void {
    if (this.labelTags.length === 0) return;
    const ts = this.map.tileSize;
    const feet = { x: this.pos.x / ts, y: this.pos.y / ts };
    for (const t of this.labelTags) {
      const want =
        !t.yields &&
        (t.there?.() ?? true) &&
        (t.mode === "always" ||
          tagWanted(t.mode, tileGap(feet, t.rect), t.near));
      const a = fadeAlpha(t.o.alpha, want, deltaMs);
      // A tag over the player goes faint, so nobody loses themselves under a name (note 148).
      const box = want ? t.o.getBounds() : undefined;
      const over =
        !!box &&
        box.left < this.pos.x + ts / 2 &&
        box.right > this.pos.x - ts / 2 &&
        box.top < this.pos.y - ts / 4 &&
        box.bottom > this.pos.y - ts;
      const shown = over ? Math.min(a, 0.35) : a;
      if (shown !== t.o.alpha) t.o.setAlpha(shown);
    }
  }

  /**
   * Keep each placeholder map label on screen and clear of the top right HUD
   * (clock panel, Menu, Journal, Craft, Hats, DBG), which the UI camera draws
   * over the world. The label stays centred on its door or stall unless that
   * would clip, then it slides sideways. A frame behind a fast scroll is fine
   * for a placeholder label.
   */
  private clampLabels(): void {
    if (this.labelTags.length === 0) return;
    const cam = this.cameras.main;
    const view = cam.worldView;
    const zoom = cam.zoom || 1;
    const scale = this.uiCamera.zoom || 1;
    // Labels are static, so only a moved or resized view can change their clamp.
    const viewKey = `${view.x},${view.y},${view.right},${cam.x},${zoom},${scale},${this.scale.gameSize.width}`;
    if (viewKey === this.labelView) return;
    this.labelView = viewKey;
    const screenW = this.scale.gameSize.width;
    const colX = screenW - (960 - PANEL_LEFT_BASE) * scale;
    const colBottom = (PANEL_BOTTOM + 140) * scale;
    const stripX = screenW - 400 * scale;
    const stripBottom = 64 * scale;
    for (const t of this.labelTags) {
      const half = t.o.displayWidth / 2;
      // A place off to the side of the view keeps its tag there, out of sight.
      if (t.x + half < view.x || t.x - half > view.right) {
        t.o.x = t.x;
        continue;
      }
      const top = (t.o.y - t.o.displayHeight - view.y) * zoom;
      // The edge, in world pixels, that the label's right side may reach.
      let limit = view.right - 1;
      if (top < colBottom)
        limit = Math.min(limit, view.x + (colX - cam.x) / zoom);
      if (top < stripBottom)
        limit = Math.min(limit, view.x + (stripX - cam.x) / zoom);
      // A place off to the side keeps its tag out there: only one in view is held on screen.
      if (t.x < view.x || t.x > view.right) {
        t.o.x = t.x;
        continue;
      }
      const lo = view.x + half + 1;
      t.o.x = Math.max(lo, Math.min(t.x, limit - half));
    }
    // Clamping can pull two labels onto the same spot (Cart and Hearthwell at the
    // right edge): stack any that now overlap, upward, so both stay readable.
    const placed: Phaser.GameObjects.Text[] = [];
    for (const t of this.labelTags) {
      t.o.y = t.y;
      for (let n = 0; n < placed.length; n++) {
        const hit = placed.find(
          (p) =>
            Math.abs(p.x - t.o.x) < (p.displayWidth + t.o.displayWidth) / 2 &&
            Math.abs(p.y - t.o.y) < t.o.displayHeight,
        );
        if (!hit) break;
        t.o.y = hit.y - t.o.displayHeight - 1;
      }
      placed.push(t.o);
    }
  }

  /**
   * The spouse's placeholder props in the 4 by 4 block at the back right corner
   * of the spouse room (note 85): one coloured block and a name tag per prop,
   * from `spouse.json`. They do not block movement. Art comes with the art pass.
   */
  private drawSpouseProps(
    holds: ReadonlySet<string>,
  ): Phaser.GameObjects.GameObject[] {
    const who = spouseId(this.state);
    if (!who || !isHouseMap(this.mapId)) return [];
    const mark = maps
      .marksWith(this.mapId, holds, this.tier)
      .marks.find((m) => m.name === PROPS_MARK);
    if (!mark) return [];
    const ts = this.map.tileSize;
    const out: Phaser.GameObjects.GameObject[] = [];
    for (const p of propsOf(who)) {
      const x = (mark.x + p.dx) * ts;
      const y = (mark.y + p.dy) * ts;
      out.push(
        this.add
          .rectangle(x, y, p.w * ts, p.h * ts, 0x9a7b5a, 0.85)
          .setOrigin(0)
          .setStrokeStyle(1, 0x3b2a1a, 0.9)
          .setDepth(DEPTH.decal + 1),
        this.add
          .text(x + (p.w * ts) / 2, y + (p.h * ts) / 2, p.name, {
            ...TEXT.small,
            color: "#ffffff",
            wordWrap: { width: p.w * ts },
            align: "center",
          })
          .setOrigin(0.5)
          .setDepth(DEPTH.decal + 2),
      );
    }
    return out;
  }

  /** Cover each built room's floor and walls with its wallpaper and flooring (note 10, 135): the drawn pictures, or the tint without them. */
  drawDecor(): void {
    const json = mapFiles[baseMapId(this.mapId)];
    if (!json) return;
    const ts = this.map.tileSize;
    const holds = new Set(houseHoldsHere(this.state, this.mapId));
    let shell: Shell | null | undefined;
    // One canvas of the drawn coverings for the whole map, an image over the ground.
    let canvas: Phaser.Textures.CanvasTexture | undefined;
    const canvasOf = (): CanvasRenderingContext2D => {
      if (!canvas) {
        if (this.textures.exists(DECOR_CANVAS))
          this.textures.remove(DECOR_CANVAS);
        canvas = this.textures.createCanvas(
          DECOR_CANVAS,
          json.width * ts,
          json.height * ts,
        )!;
      }
      return canvas.getContext();
    };
    for (const room of DECOR_ROOMS) {
      const cover = this.state.decor.get(decorKey(this.mapId, room.id));
      const floor = decorById(cover.floor);
      const wall = decorById(cover.wallpaper);
      if (!floor && !wall) continue;
      const tiles = roomTiles(json, this.tier, room, holds);
      // With the interior set drawn (note 133 I1e) the wallpaper covers the faces only,
      // never the cap or the wall tops; I2 redraws both as faces and floors (ruling 2).
      shell ??= this.textures.exists("int-human-rim")
        ? composeShell(
            json,
            layersAtTier(json, this.tier, holds).filter(
              (l) => l.type === "tilelayer",
            ),
          )
        : null;
      for (const [def, cells] of [
        [floor, tiles.floor],
        [wall, tiles.wall],
      ] as const) {
        if (!def) continue;
        // The drawn picture (note 135 ruling 3) when its texture is loaded, else the tint.
        const key = coveringKey(def.id);
        const src = this.textures.exists(key)
          ? (this.textures.get(key).getSourceImage() as CanvasImageSource)
          : null;
        const tint = Phaser.Display.Color.HexStringToColor(def.color).color;
        for (const c of cells) {
          // stairs are not covered (note 85)
          if (shell?.stairs.has(c.y * json.width + c.x)) continue;
          if (!shell || cells === tiles.floor) {
            if (src && cells === tiles.floor) {
              const [sx, sy] = floorSource(c.x, c.y);
              canvasOf().drawImage(
                src,
                sx,
                sy,
                ts,
                ts,
                c.x * ts,
                c.y * ts,
                ts,
                ts,
              );
            } else {
              this.ground.fillStyle(tint, 1);
              this.ground.fillRect(c.x * ts, c.y * ts, ts, ts);
            }
            continue;
          }
          const r = wallpaperRect(shell.grid, c.x, c.y);
          if (!r) continue;
          const w = r[2] - r[0];
          const h = r[3] - r[1];
          if (src) {
            const [sx, sy] = wallSource(faceRow(shell.grid, c.x, c.y));
            canvasOf().drawImage(
              src,
              sx + r[0],
              sy + r[1],
              w,
              h,
              c.x * ts + r[0],
              c.y * ts + r[1],
              w,
              h,
            );
          } else {
            this.ground.fillStyle(tint, 1);
            this.ground.fillRect(c.x * ts + r[0], c.y * ts + r[1], w, h);
          }
        }
      }
    }
    if (canvas) {
      canvas.refresh();
      this.sprites.push(
        this.add.image(0, 0, DECOR_CANVAS).setOrigin(0).setDepth(DEPTH.decal),
      );
    }
  }

  /** The pool and halo textures, made once. */
  private nightTextures(): void {
    poolTexture(this);
    if (!this.textures.exists(HALO_KEY)) {
      const n = 64;
      const sigma = 7.2;
      const c = this.textures.createCanvas(HALO_KEY, n, n)!;
      const ctx = c.getContext();
      const img = ctx.createImageData(n, n);
      for (let y = 0; y < n; y++)
        for (let x = 0; x < n; x++) {
          const d2 = (x + 0.5 - n / 2) ** 2 + (y + 0.5 - n / 2) ** 2;
          const i = (y * n + x) * 4;
          img.data[i] = POOL_WARM[0];
          img.data[i + 1] = POOL_WARM[1];
          img.data[i + 2] = POOL_WARM[2];
          img.data[i + 3] = 255 * Math.exp(-d2 / (2 * sigma * sigma));
        }
      ctx.putImageData(img, 0, 0);
      c.refresh();
    }
  }

  /**
   * Show each shop door's overlay and props for its state (note 139 settled detail 1, via
   * `doorLook`): the art holds both overlays and the props, tagged, and only the visibility
   * changes, so a door changes with the hour without a repaint.
   */
  private applyShopDoors(): void {
    const states = shopDoorStates(this.state, this.mapId);
    this.doorSig = JSON.stringify(states);
    for (const o of this.doorParts) {
      const [exit = "", part] = (o.getData(SHOP_DOOR_DATA) as string).split(
        "|",
      );
      const state = states[exit];
      const look = state && doorLook(state);
      (o as Phaser.GameObjects.Image).setVisible(
        !!look && (part === "props" ? look.props : look.overlay === part),
      );
    }
  }

  /** Checked when the clock minute changes only. */
  private checkShopDoors(): void {
    const clock = this.state.day.clock;
    const stamp = `${clock.day}|${clock.minutes}`;
    if (stamp === this.doorStamp) return;
    this.doorStamp = stamp;
    if (this.doorParts.length === 0) return;
    if (JSON.stringify(shopDoorStates(this.state, this.mapId)) !== this.doorSig)
      this.applyShopDoors();
  }

  /**
   * The light map (notes 89 and 129): the night colour over the camera's view, multiplied
   * onto the world, with a pool lifted at each placed light and the worn ring, plus a soft
   * halo at lamp heads. Placed lights show once it is dusk outdoors, and always in the mines.
   */
  protected drawGlow(): void {
    const clock = this.state.day.clock;
    // Lamps change picture when it turns dusk, without the player leaving the map.
    const on = this.lampsOn();
    this.lampsNow = on;
    if (this.lampsWereOn !== undefined && this.lampsWereOn !== on)
      this.render();
    if (this.lampsWereOn !== on) lightScenery(this.lampArt, on);
    this.lampsWereOn = on;
    this.checkLights();
    this.checkBerries();
    this.checkShopDoors();
    const season = dateOf(clock.day).season;
    const minutes = this.lightMinutes();
    const outdoors = this.openAir;
    const raining = outdoors && isRaining(this.state.weather);
    const depth = outdoors
      ? nightDepth(season, minutes)
      : this.floor !== undefined
        ? 1
        : darknessIndoors(season, minutes);
    showRainCast(this.rainCast, this.cameras.main.worldView, raining);
    this.rainfall.update(
      this.time.now,
      this.cameras.main.worldView,
      this.state.weather,
      outdoors,
    );
    this.snowfall.update(
      this.time.now,
      this.cameras.main.worldView,
      this.state.weather,
      outdoors,
    );
    const wind = this.ambient.windField();
    this.drift.update(
      this.time.now,
      this.cameras.main.worldView,
      this.state.weather,
      season,
      this.state.day.clock.day,
      outdoors,
      wind && ((t, x, y) => wind.strength(t, x, y)),
    );
    this.woodLight.update(
      this.time.now,
      this.cameras.main.worldView,
      season,
      minutes,
      raining,
      isFairDry(this.state.weather),
    );
    const shaft = windowLight(season, minutes);
    const patch = raining ? shaft * WINDOW_RAIN : shaft;
    for (const w of this.windowPatches) w.setAlpha(patch).setVisible(patch > 0);
    for (const w of this.windowNights)
      w.setAlpha(1 - shaft).setVisible(shaft < 1);
    if (depth <= 0) {
      this.night.setVisible(false);
      this.lightRedraw.invalidate();
      for (const h of this.halos) h.setVisible(false);
      return;
    }
    this.nightTextures();
    const ts = this.map.tileSize;
    const view = this.cameras.main.worldView;
    const w = Math.ceil(view.width) + 2;
    const h = Math.ceil(view.height) + 2;
    if (this.night.width !== w || this.night.height !== h)
      this.night.resize(w, h);
    const ox = Math.floor(view.x) - 1;
    const oy = Math.floor(view.y) - 1;
    this.night.setPosition(ox, oy).setVisible(true);
    const [r, g, b] = outdoors
      ? isHedgeMap(this.mapId)
        ? nightTint(depth, HEDGE_NIGHT)
        : nightTintOn(this.mapId, depth, raining)
      : this.floor !== undefined
        ? mineLight(this.floor)
        : nightTint(depth, NIGHT_MULT_INDOORS);
    const colour =
      (Math.round(255 * r) << 16) |
      (Math.round(255 * g) << 8) |
      Math.round(255 * b);
    const at = { x: this.pos.x / ts, y: (this.pos.y - ts / 2) / ts };
    const lights = [
      ...lightLayer(this.state, this.mapId, at, on),
      ...(on ? sceneryGlows(this.sceneryMarks) : []),
      ...(on
        ? houseGlows(
            this.map,
            this.mapId,
            hallRestored(this.state.hall),
            festivalToday(clock.day) !== undefined,
          )
        : []),
      ...candleGlows(shrineStands(this), this.state.shrine.candles),
    ].filter(
      // Only what reaches the view: a village has some eighty lights.
      ({ x, y, radius }) =>
        (x + radius * SNOW_POOL_REACH + 1) * ts > ox &&
        (x - radius * SNOW_POOL_REACH) * ts < ox + w &&
        (y + radius * SNOW_POOL_REACH + 1) * ts > oy &&
        (y - radius * SNOW_POOL_REACH) * ts < oy + h,
    );
    // The texture keeps its picture between frames, so refill it only on a change.
    if (this.lightRedraw.changed(this.mapId, ox, oy, w, h, colour, lights)) {
      this.night.fill(colour, 1);
      const size = this.textures.getFrame(POOL_KEY).width;
      const snow = outdoors && season === "winter";
      for (const l of lights) {
        const cx = (l.worn ? l.x : l.x + 0.5) * ts;
        const cy = (l.worn ? l.y : l.y + 0.5) * ts;
        // `stamp` keeps the scale with each draw. One resized image would give every pool the last one's
        // size, since the texture reads the image only when it renders.
        this.night.stamp(
          ...poolStamp(
            l,
            depth,
            cx - ox,
            cy - oy,
            (l.radius * 2 * ts) / size,
            snow,
          ),
        );
      }
    }
    this.drawHalos(depth, ts);
  }

  /** True when placed lamps burn: dusk or later outdoors, and always indoors (they light themselves, note 131 ruling 3; the indoor dark map fades their pools in). */
  lampsOn(): boolean {
    const { day } = this.state.day.clock;
    return !this.openAir || lampsLit(dateOf(day).season, this.lightMinutes());
  }
  /** The minute the light is drawn at: the clock's, or late dusk at Lamplight Evening (note 82). */
  private lightMinutes(): number {
    return drawnMinutes(this.state, this.mapId, hallRestored(this.state.hall));
  }
  private lampsWereOn: boolean | undefined;
  /** The map's fixed scenery, whose lanterns light with the lamps. */
  private scenery: MapLayerArt[] = [];
  /** All the map's painted art, whose lanterns and lit windows go on with the lamps. */
  private lampArt: readonly MapLayerArt[] = [];
  /** The scenery that shows now, for its light. */
  private sceneryMarks: readonly SceneryMark[] = [];

  /**
   * After an Action that raised a flag: fade in the marker layers that wait for it, such as the
   * spirit's stone awake (note 147 M6). On the next visit they are drawn with the map.
   */
  private wakeWaiting(): void {
    const json = mapFiles[baseMapId(this.mapId)];
    if (!json || this.floor !== undefined) return;
    const holds = holdsOf(this.state);
    const woken = wakeScenery(
      this,
      json,
      this.tier,
      holds,
      dateOf(this.state.day.clock.day).season,
      this.scenery,
    );
    if (woken.length === 0) return;
    for (const drawn of woken) {
      this.uiCamera.ignore(drawn.objects);
      this.conditional.push({ drawn, layer: drawn.layer });
    }
    this.scenery.push(...woken);
    this.sceneryMarks = layersAtTier(json, this.tier, holds).flatMap((l) =>
      layerScenery(l, this.tier, this.map.tileSize),
    );
    lightScenery(woken, this.lampsNow);
    // What stood there goes once the new picture has faded in over it.
    this.time.delayedCall(WAKE_MS, () => this.refreshHolds());
  }

  /**
   * Show the bushes full or bare as they are now (note 152): after a shake, by whoever shook it,
   * and on a new morning. One that has just been shaken rustles.
   */
  private checkBerries(fresh = false): void {
    for (const b of this.berryArt) {
      const { x, y, show } = b.bush;
      const full = this.state.berries.has(this.mapId, x, y);
      if (full === b.full) continue;
      b.full = full;
      const key = `b:${tileKey(x, y)}`;
      this.touch.settle(key);
      show(full);
      if (!full && !fresh) this.touch.poke(key, this.time.now);
    }
  }
  private berryArt: {
    bush: BerryPicture;
    image: Phaser.GameObjects.Image;
    full: boolean;
  }[] = [];

  /** The berries shaken off the bush at `at` tumble down and fly to the farmer (note 152). */
  private dropBerries(
    at: { x: number; y: number },
    id: string,
    count: number,
  ): void {
    const drawn = this.berryArt.find(
      (b) => b.bush.x === at.x && b.bush.y === at.y,
    );
    if (!drawn) return;
    this.drops.shaken(drawn.image, id, count, (held) => {
      if (held) this.news.gain(id, itemById(id)?.name ?? id, held);
    });
  }

  /** With other players, a light one of them places, lifts, lights or puts out changes here too (note 129). */
  private checkLights(): void {
    if (!this.net) return;
    let now = `${this.mapId}:`;
    for (const p of this.state.placed.each(lightMapKey(this.mapId)))
      if (isLight(p.id))
        now += `${p.id},${p.x},${p.y},${p.state?.lit === true};`;
    if (this.lightsWere !== undefined && this.lightsWere !== now) this.render();
    this.lightsWere = now;
  }
  private lightsWere: string | undefined;
  /** `lampsOn()` as drawGlow found it this frame. */
  private lampsNow = true;
  /** Each lamp texture's head offset above its foot, by texture key. */
  private headOffsets = new Map<string, number>();

  /** The soft halo at each lit lamp head and the incubator's glass, above the dark. */
  private drawHalos(depth: number, ts: number): void {
    const heads: { x: number; y: number }[] = [];
    for (const p of this.state.placed.each(lightMapKey(this.mapId))) {
      const spec = HALO_HEADS[p.id];
      if (!spec || !isLitNow(this.state, p, this.mapId, this.lampsNow))
        continue;
      const key = lightStillKey(p.id);
      let ph = this.headOffsets.get(key);
      if (ph === undefined) {
        ph = this.textures.get(key).getSourceImage().height;
        this.headOffsets.set(key, ph);
      }
      const up =
        spec.top !== undefined ? ph - spec.top : ph * (1 - (spec.frac ?? 0.5));
      heads.push({
        x: (p.x + 0.5) * ts + (spec.dx ?? 0),
        y: (p.y + 1) * ts - up,
      });
    }
    const hatch = incubatorHead(this);
    if (hatch) heads.push(hatch);
    while (this.halos.length < heads.length) {
      const img = this.add
        .image(0, 0, HALO_KEY)
        .setBlendMode(Phaser.BlendModes.ADD)
        .setDepth(DEPTH.glow);
      this.uiCamera.ignore(img);
      this.halos.push(img);
    }
    const alpha = 0.55 * Math.min(1, depth * 1.5);
    this.halos.forEach((img, i) => {
      const hd = heads[i];
      if (!hd) return img.setVisible(false);
      img.setPosition(hd.x, hd.y).setAlpha(alpha).setVisible(true);
    });
  }

  /** What the clock can change in the map's pictures, as they were last drawn. */
  private drawnKey = "";
  private spriteKey(): string {
    return tickKey(this.state, this.mapId, this.lampsOn());
  }

  render(): void {
    this.drawnKey = this.spriteKey();
    redrawKeeping(
      this,
      this.sprites,
      (gone) => this.touch.prune(gone),
      () => this.drawMapSprites(),
      () => this.sprites,
    );
    this.drawHud();
  }

  /** Every picture of the map that a redraw makes anew or keeps (`sprite-keep.ts`). */
  private drawMapSprites(): void {
    drawGround(this);
    // drawRooms clears the wash layer, so everything else draws after it.
    drawRooms(this);
    drawCoop(this);
    drawGreenhouse(this);
    drawPackStand(this);
    drawMailbox(this);
    drawCabins(this);
    drawShrine(this);
    drawRequestMark(this);
    drawBuild(this);
  }

  /** The clock box, the bars and the toolbar as they are now: also from a screen beside which they still show. */
  drawHud(): void {
    syncMealHealth(this.state, this.state.day.clock);
    this.hud.update(
      this.state,
      this.selected,
      showHealth(this),
      this.ice ? iceCounter(this.ice) : "",
    );
  }
}
