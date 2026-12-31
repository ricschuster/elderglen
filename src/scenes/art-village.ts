import { DECK_ROWS } from "../core/decklift";
import { BRIDGE_MAP } from "../core/bridge";
import { paintEastBridge } from "./bridge-draw";
import { glimpseKey } from "../core/artseason";
import { footOrigin } from "./ambient";
import { LANTERN_DATA } from "./art-scenery";
import {
  FADE_ALONE_DATA,
  FADE_FOLLOW_DATA,
  WOOD_CANOPY_DATA,
} from "./art-terrain";
import { DEPTH, sortDepth } from "./depth";
import { footShadow } from "./shadows";
import { TILE, type MapArtEnv } from "./mapart";

/** The maps that draw the village building pictures. */
const VILLAGE_MAPS: readonly string[] = ["hearthwell"];

/** Lot region id to the spring picture key (note 127 C7); the hall is its own case. */
const LOT_KEYS: Readonly<Record<string, string>> = {
  library: "library-spring",
  "burrow-young": "burrow-young-spring",
  smithy: "smithy-spring",
  hatter: "hatter-spring",
  "general-store": "store-spring",
  "burrow-gardener": "burrow-gardener-spring",
  inn: "inn-spring",
  "burrow-retired": "burrow-retired-spring",
  outpost: "outpost-spring",
  healer: "healer-spring",
  sawmill: "sawmill-spring",
};

/** Data key on a shop door's overlay or prop: "<exit id>|shut", "|open" or "|props". */
export const SHOP_DOOR_DATA = "shopDoor";
type DoorPart = "shut" | "open" | "props";

interface Box {
  x: number;
  y: number;
  w: number;
  h: number;
}

/**
 * The outlying buildings (note 138 O6 P1): per map, each picture's spring key (the sheet's
 * summer picture, `glimpseKey` gives the winter sibling), its lot in tiles (the shell tiles
 * the picture replaces) and the door column. The picture's anchor is its door's foot, so the
 * picture's door lands on the map's door tile whatever its place in the picture. The lot's
 * bottom row is the door's row. Doors are the maps' `exit` markers.
 */
interface Outlying {
  key: string;
  lot: Box;
  doorX: number;
  /** The shop door's exit id and the picture id of its overlays and props (note 138 O6 P2). */
  door?: {
    exit: string;
    id: string;
    /** The door foot's pixel in the picture (the export anchor). */
    anchorX: number;
    anchorY: number;
    props: readonly Prop[];
    /** The picture row the props' feet stand on. */
    feet: number;
  };
}
/** A put-out prop: sheet cell, the picture x of its left edge, its width. */
type Prop = readonly [index: number, at: number, width: number];
const OUTLYING: Readonly<Record<string, readonly Outlying[]>> = {
  // The two homes that look on the festival green (note 147 M7), as they lie from it in Hearthwell.
  green: [
    {
      key: "burrow-gardener-spring",
      lot: { x: 3, y: 0, w: 8, h: 4 },
      doorX: 7,
    },
    {
      key: "burrow-retired-spring",
      lot: { x: 25, y: 0, w: 8, h: 4 },
      doorX: 29,
    },
  ],
  delta: [
    {
      key: "fisher-hut-spring",
      lot: { x: 40, y: 34, w: 9, h: 7 },
      doorX: 44,
      door: {
        exit: "fisher",
        id: "fisher-hut",
        anchorX: 72,
        anchorY: 143,
        props: [
          [0, 92, 16],
          [1, 45, 16],
          [2, 26, 24],
        ],
        feet: 129,
      },
    },
    {
      key: "beach-elf-house-spring",
      lot: { x: 77, y: 23, w: 7, h: 5 },
      doorX: 80,
      door: {
        exit: "elf",
        id: "beach-elf-house",
        anchorX: 56,
        anchorY: 127,
        props: [
          [0, 0, 16],
          [1, 96, 16],
          [2, 72, 24],
        ],
        feet: 127,
      },
    },
  ],
  forest: [
    {
      key: "farmstead-spring",
      lot: { x: 86, y: 15, w: 16, h: 8 },
      doorX: 90,
      door: {
        exit: "farmstead",
        id: "farmstead",
        anchorX: 72,
        anchorY: 159,
        props: [
          [0, 4, 24],
          [1, 88, 24],
          [2, 112, 16],
        ],
        feet: 165,
      },
    },
    {
      key: "hermit-tower-spring",
      lot: { x: 19, y: 86, w: 7, h: 7 },
      doorX: 22,
    },
  ],
  mountain: [
    {
      key: "forge-hut-spring",
      lot: { x: 15, y: 40, w: 10, h: 7 },
      doorX: 18,
      door: {
        exit: "forge",
        id: "forge-hut",
        anchorX: 56,
        anchorY: 149,
        props: [
          [0, 104, 24],
          [1, 128, 32],
          [2, -19, 24],
        ],
        feet: 155,
      },
    },
    {
      key: "mine-mouth-spring",
      lot: { x: 66, y: 7, w: 5, h: 4 },
      doorX: 68,
    },
  ],
  quarry: [
    {
      key: "quarry-tent-spring",
      lot: { x: 10, y: 7, w: 3, h: 3 },
      doorX: 11,
    },
  ],
};

/** Per map, the lots last drawn as pictures (outlying buildings, Hearthwell lots, the hall). */
const PICTURE_LOTS = new Map<string, Box[]>();

/**
 * Whether tile `x`, `y` on `mapId` lies on a lot drawn as a building picture. A door there is
 * named by its picture, so its placeholder name tag hides (owner, 2026-12-21).
 */
export function pictureLotAt(mapId: string, x: number, y: number): boolean {
  return !!lotAt(mapId, x, y);
}

/** The lot of the building picture that tile `x`, `y` lies on. */
export function lotAt(mapId: string, x: number, y: number): Box | undefined {
  return (PICTURE_LOTS.get(mapId) ?? []).find(
    (l) => x >= l.x && x < l.x + l.w && y >= l.y && y < l.y + l.h,
  );
}

/** The shell tile ids a drawn picture replaces. */
const SHELL = [TILE.wall, TILE.roof, TILE.door];

/** The map's regions named `name`, in tiles. */
function regionOf(env: MapArtEnv, name: string): Box | undefined {
  for (const layer of env.json.layers) {
    if (layer.type !== "objectgroup") continue;
    for (const o of layer.objects ?? []) {
      if (o.name !== name) continue;
      const ts = env.ts;
      return {
        x: Math.round(o.x / ts),
        y: Math.round(o.y / ts),
        w: Math.round((o.width ?? 0) / ts),
        h: Math.round((o.height ?? 0) / ts),
      };
    }
  }
  return undefined;
}

/**
 * Draw the village buildings of Hearthwell as depth sorted pictures (note 127 C1 to C7):
 * each lot's picture stands with its anchor on the door's foot, and the lot's shell tiles
 * are returned so they are not stamped. A lot whose picture is missing keeps its shell.
 * The hall is the ruined or the restored set (hall, wing, forecourt).
 */
export function paintVillage(env: MapArtEnv): Set<string> {
  const skip = new Set<string>();
  // Once, on the layer that holds the shell tiles (the passes run on every layer).
  if (env.layer.name !== "objects") return skip;
  const outlying = OUTLYING[env.mapId];
  if (!VILLAGE_MAPS.includes(env.mapId) && !outlying) return skip;
  const have = (key: string): boolean => env.scene.textures.exists(key);
  const season = (key: string): string => glimpseKey(key, env.season);

  let placed: Phaser.GameObjects.Image | undefined;
  const stand = (key: string, lot: Box, column?: number): boolean => {
    if (!have(key)) return false;
    const { ts } = env;
    const doorY = lot.y + lot.h - 1;
    let doorX = column ?? lot.x + Math.floor(lot.w / 2);
    if (column === undefined)
      for (let x = lot.x; x < lot.x + lot.w; x++)
        if (env.tile(x, doorY) === TILE.door) {
          doorX = x;
          break;
        }
    const x = (doorX + 0.5) * ts;
    const y = (doorY + 1) * ts;
    const image = footOrigin(env.scene.add.image(x, y, key), key)
      .setDepth(sortDepth(y))
      .setData(WOOD_CANOPY_DATA, 0)
      .setData(FADE_ALONE_DATA, true);
    image.setData(WOOD_CANOPY_DATA, image.originY * image.height);
    env.add(image);
    // An outlying building's door is well off its middle; the shadow lies under the lot.
    const middle = column === undefined ? x : (lot.x + lot.w / 2) * ts;
    // A building over water (the fisher's hut) casts none: it would lie on the lake as a grey box.
    const under = env.json.layers.find((l) => l.name === "ground")?.data;
    const overWater = under?.[doorY * env.json.width + doorX] === TILE.water;
    if (!overWater)
      env.add(footShadow(env.scene, middle, y - 1, lot.w * ts * 0.8));
    // The windows lit from inside (note 147 W2), shown while the village lamps burn.
    const litKey = key.replace(/-([a-z]+)$/, "-lit-$1");
    if (have(litKey)) {
      const lit = footOrigin(env.scene.add.image(x, y, litKey), litKey)
        .setDepth(image.depth + 0.001)
        .setVisible(false);
      lit.setData(LANTERN_DATA, (on: boolean) => lit.setVisible(on));
      image.setData(FADE_FOLLOW_DATA, [lit]);
      env.add(lit);
    }
    placed = image;
    return true;
  };

  /**
   * The shop door's overlay over the picture and, when the shop is open, its props (note 138
   * O6 P2). Overlays share the picture's anchor and fade; props stand in front on their own,
   * scenery only (no collision), each with a foot shadow.
   */
  const paintDoor = (o: Outlying, pic: Phaser.GameObjects.Image): void => {
    const d = o.door;
    if (!d) return;
    const tag = <T extends Phaser.GameObjects.GameObject>(
      object: T,
      part: DoorPart,
    ): T => env.add(object.setData(SHOP_DOOR_DATA, `${d.exit}|${part}`));
    // The overlays fade with the picture they lie on.
    const followers: Phaser.GameObjects.Image[] = [
      ...((pic.getData(FADE_FOLLOW_DATA) as
        Phaser.GameObjects.Image[] | undefined) ?? []),
    ];
    pic.setData(FADE_FOLLOW_DATA, followers);
    for (const part of ["shut", "open"] as const) {
      const overlayKey = season(`${d.id}-door-${part}-spring`);
      if (!have(overlayKey)) continue;
      const over = footOrigin(
        env.scene.add.image(pic.x, pic.y, overlayKey),
        overlayKey,
      ).setDepth(pic.depth + 0.001);
      followers.push(over);
      tag(over, part);
    }
    // Picture coordinates: the door's foot is picture pixel (anchor x, d.anchorY), on pic's foot.
    const left = pic.x - d.anchorX;
    const footY = pic.y + (d.feet - d.anchorY);
    for (const [n, at, width] of d.props) {
      const key = season(`${d.id}-prop-${n}-spring`);
      if (!have(key)) continue;
      tag(
        footOrigin(env.scene.add.image(left + at, footY, key), key).setDepth(
          Math.max(sortDepth(footY), pic.depth + 0.002),
        ),
        "props",
      );
      tag(
        footShadow(env.scene, left + at + width / 2, footY - 1, width * 0.9),
        "props",
      );
    }
  };

  const lots: Box[] = [];
  PICTURE_LOTS.set(env.mapId, lots);
  const drawn = (lot: Box): void => {
    lots.push(lot);
    for (let y = lot.y; y < lot.y + lot.h; y++)
      for (let x = lot.x; x < lot.x + lot.w; x++)
        if (SHELL.includes(env.tile(x, y) as (typeof SHELL)[number]))
          skip.add(`${x},${y}`);
  };

  for (const o of outlying ?? [])
    if (stand(season(o.key), o.lot, o.doorX)) {
      drawn(o.lot);
      if (placed) paintDoor(o, placed);
    }
  if (!VILLAGE_MAPS.includes(env.mapId)) return skip;

  for (const [id, spring] of Object.entries(LOT_KEYS)) {
    const lot = regionOf(env, `lot-${id}`);
    if (lot && stand(season(spring), lot)) drawn(lot);
  }

  const hall = regionOf(env, "lot-hall");
  if (hall) paintHall(env, hall, stand, drawn, season);
  paintBridges(env, season);
  if (env.mapId === BRIDGE_MAP) paintEastBridge(env, env.bridge ?? "broken");
  paintSquareProps(env, season);
  return skip;
}

/** The season's picture key, else the spring one (note 127 C5), else undefined. */
function pick(
  env: MapArtEnv,
  season: (key: string) => string,
  spring: string,
): string | undefined {
  for (const k of [season(spring), spring])
    if (env.scene.textures.exists(k)) return k;
  return undefined;
}

/**
 * The three arch bridges (note 127 C8): `bridge-arch` centred on each `bridge-<name>` region,
 * its foot 74 px below the region's top edge (the key frame's placement), flat on the ground
 * under the figures so a walker on the deck shows over it. The near parapet and the stonework
 * below it are drawn again in front of everyone on the deck (note 146 G14).
 */
function paintBridges(env: MapArtEnv, season: (key: string) => string): void {
  const key = pick(env, season, "bridge-arch-spring");
  if (!key) return;
  const { ts } = env;
  for (const name of ["north", "middle", "south"]) {
    const r = regionOf(env, `bridge-${name}`);
    if (!r) continue;
    const at = (k: string, depth: number): void => {
      env.add(
        footOrigin(
          env.scene.add.image((r.x + r.w / 2) * ts, r.y * ts + 74, k),
          key,
        ).setDepth(depth),
      );
    };
    // Under the figures' ground shadows (decal + 0.5).
    at(key, DEPTH.decal + 0.25);
    at(parapetKey(env.scene, key), sortDepth((r.y + DECK_ROWS) * ts + 1));
  }
}

/** The arch bridge's own picture, in pixels (`art-source/objects/bridge-arch.png`). */
const ARCH_SIZE = [128, 92] as const;

/**
 * The arch picture with everything above its near parapet cut away. The parapet's top follows
 * the hump of the picture's own seed (bridge-arch3-seed.py).
 */
function parapetKey(scene: Phaser.Scene, key: string): string {
  const out = `${key}-near`;
  if (scene.textures.exists(out)) return out;
  const src = scene.textures.get(key).getSourceImage() as CanvasImageSource & {
    width: number;
    height: number;
  };
  const canvas = scene.textures.createCanvas(out, src.width, src.height)!;
  // The sheet's cell is larger than the bridge, which stands at the middle of its foot.
  const [w, h0] = ARCH_SIZE;
  const left = Math.round((src.width - w) / 2);
  for (let x = left; x < left + w; x++) {
    const u = (x + 0.5 - src.width / 2) / (w / 2);
    const top = src.height - h0 + 49 - Math.round(16 * (1 - u * u));
    const h = src.height - top;
    canvas.context.drawImage(src, x, top, 1, h, x, top, 1, h);
  }
  canvas.refresh();
  return out;
}

/**
 * The square's props (note 127 C9), drawn from the `well`, `stall` and `fence-sq` markers: each
 * marker's tiles are the solid footprint, the picture's foot is the marker's bottom edge (the
 * well and stall at its centre, the fence one section a tile from end to end).
 */
function paintSquareProps(
  env: MapArtEnv,
  season: (key: string) => string,
): void {
  const { ts } = env;
  const put = (key: string, x: number, y: number, shadow: number): void => {
    const k = pick(env, season, key);
    if (!k) return;
    env.add(footOrigin(env.scene.add.image(x, y, k), k).setDepth(sortDepth(y)));
    if (shadow > 0) env.add(footShadow(env.scene, x, y - 1, shadow));
    // The lantern hung on it at dusk (note 147 W2b).
    const litKey = k.replace(/-([a-z]+)$/, "-lit-$1");
    if (!env.scene.textures.exists(litKey)) return;
    const lit = footOrigin(env.scene.add.image(x, y, litKey), litKey)
      .setDepth(sortDepth(y) + 0.001)
      .setVisible(false);
    env.add(lit.setData(LANTERN_DATA, (on: boolean) => lit.setVisible(on)));
  };
  const well = regionOf(env, "well");
  if (well)
    put("well-spring", (well.x + well.w / 2) * ts, (well.y + well.h) * ts, 28);
  const stall = regionOf(env, "stall");
  if (stall)
    put(
      "stall-spring",
      (stall.x + stall.w / 2) * ts,
      (stall.y + stall.h) * ts,
      40,
    );
  const fence = regionOf(env, "fence-sq");
  if (fence)
    for (let n = 0; n < fence.w; n++) {
      const part = n === 0 ? "left" : n === fence.w - 1 ? "right" : "mid";
      put(
        `fence-sq-${part}-spring`,
        (fence.x + n + 0.5) * ts,
        (fence.y + fence.h) * ts,
        0,
      );
    }
}

function paintHall(
  env: MapArtEnv,
  hall: Box,
  stand: (key: string, lot: Box, column?: number) => boolean,
  drawn: (lot: Box) => void,
  season: (key: string) => string,
): void {
  const state = env.hallRestored ? "restored" : "ruined";
  const hallKey = season(`long-table-${state}-spring`);
  if (!env.scene.textures.exists(hallKey)) return;
  const { ts } = env;
  stand(hallKey, hall);
  drawn(hall);
  const doorY = hall.y + hall.h - 1;
  let doorX = hall.x + Math.floor(hall.w / 2);
  for (let x = hall.x; x < hall.x + hall.w; x++)
    if (env.tile(x, doorY) === TILE.door) {
      doorX = x;
      break;
    }
  const cx = (doorX + 0.5) * ts;
  const footY = (doorY + 1) * ts;
  const hallWidth = env.scene.textures.get(hallKey).getSourceImage().width;
  // The wing's bottom right stands 22 px inside the hall picture's left edge, a hair behind it.
  const wingKey = season(`long-table-wing-${state}-spring`);
  if (env.scene.textures.exists(wingKey)) {
    // The wing fades on its own box, so a figure behind the part that stands out past the hall
    // picture sees through it too (note 127 F1).
    const wing = footOrigin(
      env.scene.add.image(cx - hallWidth / 2 + 22, footY, wingKey),
      wingKey,
    )
      .setDepth(sortDepth(footY) - 0.001)
      .setData(FADE_ALONE_DATA, true);
    wing.setData(WOOD_CANOPY_DATA, wing.originY * wing.height);
    env.add(wing);
  }
  // The forecourt lies flat on the ground, under the figures.
  const court = regionOf(env, "forecourt");
  const courtKey = season(`long-table-forecourt-${state}-spring`);
  if (court && env.scene.textures.exists(courtKey))
    env.add(
      footOrigin(
        env.scene.add.image(cx, (court.y + court.h) * ts, courtKey),
        courtKey,
      ).setDepth(DEPTH.decal + 0.6),
    );
}
