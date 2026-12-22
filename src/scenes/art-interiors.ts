import type Phaser from "phaser";
import {
  farmPlan,
  farmShell,
  farmStraw,
  drawnTier,
  FARM_PREFIX,
  HUMAN_PREFIX,
  type FarmPlan,
} from "../core/farm-interior";
import { CELLAR_MAP, isHouseMap } from "../core/house";
import { HALL_ART_MAP, hallRegionKey, SHARED_REGION } from "../core/hall-art";
import {
  composeRooms,
  pieceKey,
  roomsOf,
  vaultRuns,
  ROOMS_VOID,
  type RoomSetDef,
  type RoomsPlan,
  type RoomsShell,
} from "../core/interior-rooms";
import {
  composeShell,
  defaultStrip,
  NO_RIM,
  TS,
  type Shell,
} from "../core/interior-shell";
import { OVER, paintedOver, type PlacedPiece } from "../core/room-pieces";
import { houseWindowFace, houseWindows } from "../core/house-windows";
import { GROUND_LAYER, layerBase, type TiledLayer } from "../core/map";
import { stampPlaceholder, type MapArtEnv, type MapArtPass } from "./mapart";
import { TILES_KEY } from "./placeholder-textures";
import { cutOnto, placedPieces } from "./room-pieces-draw";
import { DEPTH, sortDepth } from "./depth";

/**
 * Indoors and underground: rooms, floors, wall faces, doors, fixtures, caves and the
 * mines (note 99). It paints every tile id on maps that are not under the sky.
 * The cellar is drawn the same way in its stone set (`int-stone-*`, note 135 I2e).
 * The farm house is drawn in the human cottage set (note 133 I1e, `int-human-*` from
 * `art/interiors/`) with the shell picker (`src/core/interior-shell.ts`); a map with a room
 * plan in `src/content/interior-rooms.json` (the Brimmer houses, note 136 V2; the healer in the
 * elf set, V4e; the library in the dwarf set, V5e) in its set with
 * the rooms picker (`src/core/interior-rooms.ts`); the barn and coop in the farm set with the
 * human set's wall tops (`src/core/farm-interior.ts`, note 142 N2f); every other indoor map still
 * stamps the old one picture tiles.
 */
export const interiorsPass: MapArtPass = {
  paint(env) {
    if (env.outdoors) return;
    // The hall's ground is its baked key frame pictures, drawn with the ground sprites (`drawHall`, note 136 V6s1).
    if (
      env.mapId === HALL_ART_MAP &&
      env.scene.textures.exists(hallRegionKey(SHARED_REGION, "ruined"))
    ) {
      const base = layerBase(env.layer.name);
      if (base !== GROUND_LAYER && base !== "collision")
        stampPlaceholder(env, TILES_KEY, ALL_IDS);
      return;
    }
    const rooms = roomsOf(env.mapId);
    if (rooms && env.scene.textures.exists(shellKey(rooms))) {
      paintRooms(env, rooms.plan, rooms.set);
      return;
    }
    const farm = farmPlan(env.mapId);
    if (farm && env.scene.textures.exists(`${FARM_PREFIX}doorway`)) {
      paintFarm(env, farm);
      return;
    }
    const set = setOf(env.mapId);
    if (set && env.scene.textures.exists(`${set}rim`)) {
      paintHouse(env, set);
      return;
    }
    stampPlaceholder(env, TILES_KEY, ALL_IDS);
  },
};

const ALL_IDS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12];
/** The picture a rooms map cannot be drawn without: its one shell picture, or the set's rim swatch. */
const shellKey = ({ plan, set }: { plan: RoomsPlan; set: RoomSetDef }) =>
  pieceKey(set.prefix, plan.shell ?? "rim");

/** The art set of a map painted by the shell picker: a set per map (house, cellar); others have none. */
function setOf(mapId: string): string | undefined {
  if (isHouseMap(mapId)) return "int-human-";
  if (mapId === CELLAR_MAP) return "int-stone-";
  return undefined;
}
/** Built-in fixtures with art in the set (I2c: every built-in fixture has art now). */
const FIXTURE_ART: Readonly<Record<string, string>> = {
  "counter-1": "counter",
  "counter-2": "counter",
  sink: "sink",
  fridge: "fridge",
  stove: "stove",
  crib: "crib",
  "child-bed-1": "child-bed",
  "child-bed-2": "child-bed",
  "chest-divorce": "divorce-chest",
  "weather-glass": "weather-glass",
};
/** Rows a fixture's footprint covers when it is more than one (the 2 by 2 nursery pieces). */
const FIXTURE_ROWS: Readonly<Record<string, number>> = {
  crib: 2,
  "child-bed-1": 2,
  "child-bed-2": 2,
};
/** Pixels a wall piece is lifted off the cell's foot, so it hangs clear of the worn base (I2b2). */
const HUNG_LIFT: Readonly<Record<string, number>> = { "weather-glass": 8 };
/** The shade over floor pixels by a wall: a stand in for the key frame's one palette step down. */
const SHADE_ALPHA = 0.3;
const VOID_CLASS = 5;

/** One shell per drawn map: every layer of a draw shares the same `layers` list. */
const shells = new WeakMap<readonly TiledLayer[], Shell>();

/**
 * Whether the layer being painted draws a cell: the topmost ground layer holding it, and for
 * a blank map cell the topmost layer holding a cell beside it, so the margin and rim the
 * pickers give blank cells beside a room are drawn, inside that layer's canvas (the wall top
 * corner holes, 2026-12-17).
 */
function ownsCell(
  env: MapArtEnv,
  shell: Shell,
): (x: number, y: number) => boolean {
  const { width, height } = env;
  const owner = (x: number, y: number) =>
    x < 0 || y < 0 || x >= width || y >= height
      ? -1
      : (shell.owner[y * width + x] ?? -1);
  return (x, y) => {
    let o = owner(x, y);
    if (o < 0)
      for (let dy = -1; dy <= 1; dy++)
        for (let dx = -1; dx <= 1; dx++) o = Math.max(o, owner(x + dx, y + dy));
    return o === env.index;
  };
}

function paintHouse(env: MapArtEnv, set: string): void {
  const { ctx, scene, layer } = env;
  const base = layerBase(layer.name);
  // Collision grids are not pictures.
  if (base === "collision") return;
  const windows = houseWindows(env.mapId, env.houseTier ?? 0);
  let shell = shells.get(env.layers);
  if (!shell) {
    // A built-in window's wall gets the window lintel strip (note 135, built-in windows).
    shell = composeShell(env.json, env.layers, (x, y) =>
      houseWindowFace(windows, x, y) ? "window" : defaultStrip(x),
    );
    shells.set(env.layers, shell);
  }
  if (layer.name.startsWith("fixtures")) {
    // Fixtures with art are drawn with the ground that holds them; the rest stay placeholder.
    const drawn = new Set<number>();
    for (const f of shell.fixtures)
      if (f.layer === layer.name && FIXTURE_ART[f.name])
        for (let r = 0; r < (FIXTURE_ROWS[f.name] ?? 1); r++)
          for (let x = f.x; x < f.x + f.w; x++)
            drawn.add((f.y + r) * env.width + x);
    stampFixtures(env, drawn);
    return;
  }
  if (base !== GROUND_LAYER) {
    stampPlaceholder(env, TILES_KEY, ALL_IDS);
    return;
  }
  const img = (name: string) => {
    const key = set + name;
    return scene.textures.exists(key)
      ? (scene.textures.get(key).getSourceImage() as CanvasImageSource)
      : undefined;
  };
  const rim = img("rim")!;
  const mine = ownsCell(env, shell);
  for (let y = 0; y < env.height; y++)
    for (let x = 0; x < env.width; x++) {
      if (!mine(x, y)) continue;
      const art = shell.pick(x, y);
      if (!art) continue;
      const ox = x * TS;
      const oy = y * TS;
      const pic = img(art.base);
      if (pic) ctx.drawImage(pic, ox, oy);
      if (art.rule) drawRim(ctx, rim, art.rule, ox, oy);
      for (const o of art.overlays) {
        const p = img(o);
        if (p) ctx.drawImage(p, ox, oy);
      }
      if (art.shade) drawShade(ctx, rim, art.shade, ox, oy);
    }
  // A built-in window moved off the grid: the strip's lintel (pixel rows 14 to 19) and sill
  // (row 38), the only rows where it differs from a plain strip, moved with it.
  const strip = (r: number) => img(`face-window-${r}`);
  for (const w of windows) {
    if (!w.dx || !mine(w.x, w.y)) continue;
    for (const ry of [14, 15, 16, 17, 18, 19, 38]) {
      const pic = strip(ry >> 4);
      if (pic)
        ctx.drawImage(
          pic,
          1,
          ry % TS,
          TS - 2,
          1,
          w.x * TS + 1 + w.dx,
          (w.y - 2) * TS + ry,
          TS - 2,
          1,
        );
    }
  }
  // Worn hollows: inside the door (I1c key frame).
  const wear = img("wear");
  if (wear) {
    for (const e of shell.entries)
      if (mine(e.x, e.y)) ctx.drawImage(wear, e.x * TS, e.y * TS);
  }
  // Built-in fixtures with art: the set's picture standing on the cell's foot. It is drawn by
  // the topmost layer holding any cell it covers, so a later tier's wall layer cannot paint over
  // its top (the tier 2 kitchen: the face rows are ground-t2, the counters' floor ground-t1).
  for (const f of shell.fixtures) {
    const art = FIXTURE_ART[f.name];
    const pic = art ? img(art) : undefined;
    if (!pic) continue;
    const bottom =
      (f.y + (FIXTURE_ROWS[f.name] ?? 1)) * TS - (HUNG_LIFT[f.name] ?? 0);
    const top = bottom - (pic as HTMLImageElement).height;
    let owner = -1;
    for (let y = Math.floor(top / TS); y <= Math.floor((bottom - 1) / TS); y++)
      for (let x = f.x; x < f.x + f.w; x++)
        if (x >= 0 && y >= 0 && x < env.width && y < env.height)
          owner = Math.max(owner, shell.owner[y * env.width + x] ?? -1);
    if (owner === env.index) ctx.drawImage(pic, f.x * TS, top);
  }
}

/** The rim rule's pixels of a cell, in the swatch's colours. */
function drawRim(
  ctx: CanvasRenderingContext2D,
  rim: CanvasImageSource,
  rule: Uint8Array,
  ox: number,
  oy: number,
): void {
  rule.forEach((v, i) => {
    if (v === NO_RIM) return;
    ctx.drawImage(rim, v, 0, 1, 1, ox + (i % TS), oy + (i >> 4), 1, 1);
  });
}

/** The contact shade of a floor cell. */
function drawShade(
  ctx: CanvasRenderingContext2D,
  rim: CanvasImageSource,
  shade: Uint8Array,
  ox: number,
  oy: number,
): void {
  ctx.globalAlpha = SHADE_ALPHA;
  shade.forEach((v, i) => {
    if (!v) return;
    ctx.drawImage(rim, VOID_CLASS, 0, 1, 1, ox + (i % TS), oy + (i >> 4), 1, 1);
  });
  ctx.globalAlpha = 1;
}

/** One farm shell per drawn map (note 142 N2f). */
const farmShells = new WeakMap<readonly TiledLayer[], Shell>();

/** The barn and coop: cells, then the flat straw over them, then the shade over both. */
function paintFarm(env: MapArtEnv, plan: FarmPlan): void {
  const { ctx, scene, layer } = env;
  const base = layerBase(layer.name);
  if (base === "collision") return;
  if (base !== GROUND_LAYER) {
    stampPlaceholder(env, TILES_KEY, ALL_IDS);
    return;
  }
  let shell = farmShells.get(env.layers);
  if (!shell) {
    shell = farmShell(env.json, env.layers, plan);
    farmShells.set(env.layers, shell);
  }
  const tex = (key: string) =>
    scene.textures.exists(key)
      ? (scene.textures.get(key).getSourceImage() as HTMLImageElement)
      : undefined;
  const rim = tex(`${HUMAN_PREFIX}rim`)!;
  const mine = ownsCell(env, shell);
  const shades: [Uint8Array, number, number][] = [];
  for (let y = 0; y < env.height; y++)
    for (let x = 0; x < env.width; x++) {
      if (!mine(x, y)) continue;
      const art = shell.pick(x, y);
      if (!art) continue;
      const ox = x * TS;
      const oy = y * TS;
      const pic = tex(art.base);
      if (pic) ctx.drawImage(pic, ox, oy);
      if (art.rule) drawRim(ctx, rim, art.rule, ox, oy);
      for (const o of art.overlays) {
        const p = tex(o);
        if (p) ctx.drawImage(p, ox, oy);
      }
      if (art.shade) shades.push([art.shade, ox, oy]);
    }
  // A straw piece is drawn whole by the topmost layer holding any cell it covers.
  for (const s of farmStraw(plan, drawnTier(env.layers))) {
    const pic = tex(s.key);
    if (!pic) continue;
    let owner = -1;
    for (let y = s.y; y < s.y + pic.height / TS; y++)
      for (let x = s.x; x < s.x + pic.width / TS; x++)
        owner = Math.max(owner, shell.owner[y * env.width + x] ?? -1);
    if (owner === env.index) ctx.drawImage(pic, s.x * TS, s.y * TS);
  }
  for (const [shade, ox, oy] of shades) drawShade(ctx, rim, shade, ox, oy);
}

/** The placeholder tiles of a fixture layer, but for the cells a drawn piece stands on. */
function stampFixtures(env: MapArtEnv, drawn: ReadonlySet<number>): void {
  const source = env.scene.textures.get(TILES_KEY).getSourceImage() as
    HTMLCanvasElement | HTMLImageElement;
  for (let y = 0; y < env.height; y++)
    for (let x = 0; x < env.width; x++) {
      const id = env.tile(x, y);
      if (!id || drawn.has(y * env.width + x)) continue;
      env.ctx.drawImage(
        source,
        (id - 1) * TS,
        0,
        TS,
        TS,
        x * TS,
        y * TS,
        TS,
        TS,
      );
    }
}

/** One rooms shell per drawn map (note 136 V2). */
const roomShells = new WeakMap<
  readonly TiledLayer[],
  { shell: Shell; rooms?: RoomsShell }
>();

/**
 * A map drawn by the rooms picker: two looks, coverings per room, built-ins from the plan. Flat and
 * wall pieces are painted here, standing ones are added as images sorted by their foot.
 */
function paintRooms(env: MapArtEnv, plan: RoomsPlan, set: RoomSetDef): void {
  const { ctx, scene, layer } = env;
  const base = layerBase(layer.name);
  if (base === "collision") return;
  let entry = roomShells.get(env.layers);
  if (!entry) {
    const shell = composeShell(env.json, env.layers);
    entry = {
      shell,
      rooms: plan.shell
        ? undefined
        : composeRooms(shell.grid, plan, set, shell.doors),
    };
    roomShells.set(env.layers, entry);
  }
  const { shell, rooms } = entry;
  const tex = (key: string) =>
    scene.textures.exists(key)
      ? (scene.textures.get(key).getSourceImage() as HTMLImageElement)
      : undefined;
  const img = (name: string) => tex(pieceKey(set.prefix, name));
  const pieces = placedPieces(scene, plan, set);
  if (layer.name.startsWith("fixtures")) {
    const drawn = new Set<number>();
    for (const b of pieces) {
      // a piece may stand on a half tile (the healer hearth): every cell it overlaps
      const x1 = Math.ceil((b.x + b.w) / TS);
      const ch = Math.ceil(b.h / TS);
      for (let y = b.tile.y - ch + 1; y <= b.tile.y; y++)
        for (let x = b.tile.x; x < x1; x++) drawn.add(y * env.width + x);
    }
    stampFixtures(env, drawn);
    return;
  }
  if (base !== GROUND_LAYER) {
    stampPlaceholder(env, TILES_KEY, ALL_IDS);
    return;
  }
  const mine = ownsCell(env, shell);
  // one picture of the whole shell (round rooms, note 142 N4b), or the picker's cells
  const whole = plan.shell ? img(plan.shell) : undefined;
  if (whole) ctx.drawImage(whole, 0, 0);
  // and what rises above the map's edge, off this canvas (note 142 N7a)
  const over = pieceKey(set.prefix, `${plan.shell}-over`);
  if (plan.over && tex(over))
    env.add(
      scene.add
        .image(0, -plan.over * TS, over)
        .setOrigin(0, 0)
        .setDepth(DEPTH.map),
    );
  const rim = img("rim");
  for (let y = 0; rooms && rim && y < env.height; y++)
    for (let x = 0; x < env.width; x++) {
      if (!mine(x, y)) continue;
      const art = rooms.pick(x, y);
      if (!art) continue;
      const ox = x * TS;
      const oy = y * TS;
      if (art.cover) {
        const pic = tex(art.cover.key);
        if (pic)
          ctx.drawImage(
            pic,
            art.cover.sx,
            art.cover.sy,
            TS,
            TS,
            ox,
            oy,
            TS,
            TS,
          );
      } else if (art.face) {
        const f = art.face;
        // a face row: the cell of the set's strip, or the covering's 16 by 48 strip
        const row = (r: number): [HTMLImageElement | undefined, number] =>
          f.cover ? [tex(f.strip), r * TS] : [img(`${f.strip}-${r}`), 0];
        if (!f.drops && !f.noTrim) {
          const [pic, sy] = row(f.row);
          if (pic) ctx.drawImage(pic, 0, sy, TS, TS, ox, oy, TS, TS);
        } else
          for (let c = 0; c < TS; c++)
            for (const [dst, src, len] of vaultRuns(
              f.row,
              f.drops?.[c] ?? 0,
              f.shift,
              f.noTrim,
            )) {
              const [pic, sy] = row(src >> 4);
              if (pic)
                ctx.drawImage(
                  pic,
                  c,
                  sy + (src & 15),
                  1,
                  len,
                  ox + c,
                  oy + dst,
                  1,
                  len,
                );
            }
      } else if (art.base) {
        const pic = img(art.base);
        if (pic && art.flipX) {
          ctx.save();
          ctx.translate(ox + TS, oy);
          ctx.scale(-1, 1);
          ctx.drawImage(pic, 0, 0);
          ctx.restore();
        } else if (pic) ctx.drawImage(pic, ox, oy);
      }
      // a dwarf pilaster's shade: pixels of the face one ramp step down (clear where it is outline)
      if (art.dim && art.face && !art.face.cover) {
        const dn = img(`${art.face.strip}-dn-${art.face.row}`);
        if (dn)
          art.dim.forEach((v, i) => {
            if (v)
              ctx.drawImage(
                dn,
                i % TS,
                i >> 4,
                1,
                1,
                ox + (i % TS),
                oy + (i >> 4),
                1,
                1,
              );
          });
      }
      // the rim rule and the elf arcade's ribs: rim swatch columns per pixel
      for (const px of [art.rule, art.rib])
        px?.forEach((v, i) => {
          if (v === NO_RIM) return;
          ctx.drawImage(rim, v, 0, 1, 1, ox + (i % TS), oy + (i >> 4), 1, 1);
        });
      for (const o of art.overlays) {
        const p = img(o);
        if (p) ctx.drawImage(p, ox, oy);
      }
      if (art.shade) {
        ctx.globalAlpha = SHADE_ALPHA;
        art.shade.forEach((v, i) => {
          if (v)
            ctx.drawImage(
              rim,
              ROOMS_VOID,
              0,
              1,
              1,
              ox + (i % TS),
              oy + (i >> 4),
              1,
              1,
            );
        });
        ctx.globalAlpha = 1;
      }
    }
  for (const b of pieces) {
    if (!mine(b.tile.x, b.tile.y)) continue;
    const key = pieceKey(set.prefix, b.name);
    if (b.sortY !== undefined) {
      // a standing piece: people pass behind and in front of it (note 142 F1)
      env.add(
        scene.add
          .image(b.x, b.y, key)
          .setOrigin(0, 0)
          .setFlipX(b.flip)
          .setDepth(sortDepth(b.sortY)),
      );
      continue;
    }
    const pic = tex(key)!;
    if (b.flip) {
      // mirrored inside its own footprint: the tile x stays the left edge
      ctx.save();
      ctx.translate(b.x + b.w, b.y);
      ctx.scale(-1, 1);
      ctx.drawImage(pic, 0, 0);
      ctx.restore();
    } else ctx.drawImage(pic, b.x, b.y);
  }
  for (const { piece, on } of paintedOver(pieces)) {
    if (!mine(on.tile.x, on.tile.y)) continue;
    const key = (p: PlacedPiece) => pieceKey(set.prefix, p.name);
    const cut = cutOnto(
      scene,
      key(piece),
      piece,
      piece.flip,
      on,
      key(on),
      OVER.painted,
    );
    if (cut) env.add(cut);
  }
}

/** The colour outside the walls of an interior drawn in the art sets: the void of every set's rim swatch. */
const VOID_COLOUR = 0x170f0b;

/**
 * Whether a map is an interior drawn in the art sets, so with their void around it and its doors
 * and counters pictured. The other maps keep their placeholder tiles, on black.
 */
export function interiorDrawn(scene: Phaser.Scene, mapId: string): boolean {
  const has = (key: string) => scene.textures.exists(key);
  const rooms = roomsOf(mapId);
  if (rooms) return has(shellKey(rooms));
  if (mapId === HALL_ART_MAP)
    return has(hallRegionKey(SHARED_REGION, "ruined"));
  if (farmPlan(mapId)) return has(`${FARM_PREFIX}doorway`);
  const set = setOf(mapId);
  return set !== undefined && has(`${set}rim`);
}

/** Whether a map is a furnished interior drawn in its art: a room plan, or the barn and coop. */
export const furnishedInterior = (
  scene: Phaser.Scene,
  mapId: string,
): boolean =>
  (roomsOf(mapId) ?? farmPlan(mapId)) !== undefined &&
  interiorDrawn(scene, mapId);

/** The camera's background on a map: the interiors' void, or black. */
export const outsideColour = (scene: Phaser.Scene, mapId: string): number =>
  interiorDrawn(scene, mapId) ? VOID_COLOUR : 0x000000;
