import { CELLAR_MAP, isHouseMap } from "../core/house";
import { composeShell, NO_RIM, TS, type Shell } from "../core/interior-shell";
import { GROUND_LAYER, layerBase, type TiledLayer } from "../core/map";
import { stampPlaceholder, type MapArtEnv, type MapArtPass } from "./mapart";
import { TILES_KEY } from "./placeholder-textures";

/**
 * Indoors and underground: rooms, floors, wall faces, doors, fixtures, caves and the
 * mines (note 99). It paints every tile id on maps that are not under the sky.
 * The cellar is drawn the same way in its stone set (`int-stone-*`, note 135 I2e).
 * The farm house is drawn in the human cottage set (note 133 I1e, `int-human-*` from
 * `art/interiors/`) with the shell picker (`src/core/interior-shell.ts`); every other
 * indoor map still stamps the old one picture tiles.
 */
export const interiorsPass: MapArtPass = {
  paint(env) {
    if (env.outdoors) return;
    const set = setOf(env.mapId);
    if (set && env.scene.textures.exists(`${set}rim`)) {
      paintHouse(env, set);
      return;
    }
    stampPlaceholder(env, TILES_KEY, ALL_IDS);
  },
};

const ALL_IDS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12];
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

function paintHouse(env: MapArtEnv, set: string): void {
  const { ctx, scene, layer } = env;
  const base = layerBase(layer.name);
  // Collision grids are not pictures.
  if (base === "collision") return;
  let shell = shells.get(env.layers);
  if (!shell) {
    shell = composeShell(env.json, env.layers);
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
    const source = scene.textures.get(TILES_KEY).getSourceImage() as
      HTMLCanvasElement | HTMLImageElement;
    for (let y = 0; y < env.height; y++)
      for (let x = 0; x < env.width; x++) {
        const id = env.tile(x, y);
        if (!id || drawn.has(y * env.width + x)) continue;
        ctx.drawImage(source, (id - 1) * TS, 0, TS, TS, x * TS, y * TS, TS, TS);
      }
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
  const mine = (x: number, y: number) =>
    shell.owner[y * env.width + x] === env.index;
  for (let y = 0; y < env.height; y++)
    for (let x = 0; x < env.width; x++) {
      if (!mine(x, y)) continue;
      const art = shell.pick(x, y);
      if (!art) continue;
      const ox = x * TS;
      const oy = y * TS;
      const pic = img(art.base);
      if (pic) ctx.drawImage(pic, ox, oy);
      if (art.rule)
        art.rule.forEach((v, i) => {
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
          if (!v) return;
          ctx.drawImage(
            rim,
            VOID_CLASS,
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
  // Worn hollows: inside the door (I1c key frame).
  const wear = img("wear");
  if (wear) {
    for (const e of shell.entries)
      if (mine(e.x, e.y)) ctx.drawImage(wear, e.x * TS, e.y * TS);
  }
  // Built-in fixtures with art: the set's picture standing on the cell's foot.
  for (const f of shell.fixtures) {
    const art = FIXTURE_ART[f.name];
    const pic = art && mine(f.x, f.y) ? img(art) : undefined;
    if (pic)
      ctx.drawImage(
        pic,
        f.x * TS,
        (f.y + (FIXTURE_ROWS[f.name] ?? 1)) * TS -
          (pic as HTMLImageElement).height -
          (HUNG_LIFT[f.name] ?? 0),
      );
  }
}
