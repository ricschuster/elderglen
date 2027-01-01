import type Phaser from "phaser";
import {
  type BodyDir,
  type BodyFrame,
  lookTones,
  recolourPixels,
  sheetCell,
  hairUnderHat,
  headUnderHood,
  bodyFrame,
  type HairTrim,
  type BodyId,
  DEFAULT_BODY,
  type DrawnBodyId,
  WALK_FRAME_MS,
  WALK_FRAMES,
} from "../core/body";
import {
  type BodyColours,
  type BodyExtras,
  FACE_ITEMS,
  type FaceItem,
  type FacialHair,
  outfitLayers,
  villagerLooks,
} from "../core/villager-look";
import { PLAYER_LOOK, villagerKey } from "./art-people";
import { isSkirt } from "../core/clothes";
import {
  clothLayers,
  legsUnderSkirt,
  pieceLayer,
  type Worn,
} from "../core/wearpic";
import { drawHatForTrim } from "./art-hats";
import {
  hairSheets,
  hasLayer,
  layerSheets,
  registerSheets,
  type Sheet,
  sheetTextureKey,
} from "./art-sheets";

/** The composited player: 16 frames of 16 by 36, named `<dir>-<frame>`. */
export const PLAYER_BODY_KEY = "player-body";
/** The same farmer with the hair as it is without a hat, for pictures that draw no hat (note 150). */
export const PLAYER_BARE_KEY = "player-bare";
/**
 * Feet stay where they stood in the old 16 by 32 cell (origin 30 of 32, the middle row of
 * the boots). The 36 row cell has the same drawing 4 rows down, so the same pixel is 34.
 */
export const PLAYER_ORIGIN_Y = 34 / 36;
export const BODY_W = 16;
export const BODY_H = 36;
const DIRS: BodyDir[] = ["down", "right", "up", "left"];

/** The hat cell for a body frame, and whether it is mirrored. */
export function hatCell(dir: BodyDir, frame: number, body: DrawnBodyId) {
  return sheetCell({ dir, frame, name: "" }, "hat", body);
}

let activeBody: BodyId = DEFAULT_BODY;
/** The body the player was last painted with (the hat sheet follows it). */
export function playerBody(): BodyId {
  return activeBody;
}

let activeLook: BodyColours = PLAYER_LOOK;
/** The colours the player was last painted with (the swing cells follow them). */
export function playerLook(): BodyColours {
  return activeLook;
}

let activeHair = "short";
/** The hair the player is painted with now, and the hat and cuts that are on (the swing cells follow it). */
export function playerHair(): string {
  return activeHair;
}

let activeShirt = "shirt";
/** The layer the player's shirt is drawn from: the shared cut or the piece's own. */
export function playerShirtLayer(): string {
  return activeShirt;
}

let activeSkirt: string | undefined;
/** The layer of the skirt the player has on, if any. */
export function playerSkirtLayer(): string | undefined {
  return activeSkirt;
}

export {
  FACE_ITEMS,
  type FaceItem,
  FACIAL_HAIR,
  type FacialHair,
} from "../core/villager-look";

const drawn = new WeakMap<
  Phaser.Textures.TextureManager,
  Map<string, string>
>();

function cellImage(
  scene: Phaser.Scene,
  key: string,
): CanvasImageSource | undefined {
  if (!scene.textures.exists(key)) return undefined;
  return scene.textures.get(key).getSourceImage() as CanvasImageSource;
}

/** The hairstyle a body wears when none is given, and while another one loads. */
export const DEFAULT_HAIR_STYLE = "short";

/** The eye colour when a look has none (the default look's). */
export const DEFAULT_EYES = "#3a5a8a";

/**
 * Layers back to front for a hairstyle and what is worn on top of the base layers. The hat
 * is a separate sprite.
 */
export function bodyLayers(
  hairStyle: string,
  faceItem?: FaceItem | readonly FaceItem[],
  facialHair?: FacialHair | readonly FacialHair[],
  outfit?: string,
): string[] {
  const items = faceItem ? [faceItem].flat() : [];
  const worn = (at: "under" | "over") =>
    items.filter((i) => FACE_ITEMS[i] === at).map((i) => `acc-${i}`);
  return [
    `hair-${hairStyle}-back`,
    "body",
    "eyes",
    "boots",
    "trousers",
    "shirt",
    ...(outfit ? outfitLayers(outfit) : []),
    ...worn("under"),
    ...(facialHair ? [facialHair].flat().map((i) => `acc-${i}`) : []),
    `hair-${hairStyle}-front`,
    ...worn("over"),
  ];
}

function layerColour(
  layer: string,
  look: BodyColours,
  extras?: BodyExtras,
): string {
  if (layer.startsWith("hair-") || layer.startsWith("acc-")) return look.hair;
  if (layer.startsWith("outfit-")) return extras?.outfit?.colour ?? look.shirt;
  if (layer === "eyes") return look.eyes ?? DEFAULT_EYES;
  if (layer === "body") return look.skin;
  if (layer === "boots") return look.boots;
  if (layer === "trousers") return look.pants;
  return look.shirt;
}

/**
 * Composite the layered sheets for one person into a 4 by 4 canvas texture `key` (16 frames
 * of 16 by 36, named `<dir>-<frame>`), recoloured to `look`. When `singleKey` is given the
 * down idle frame is also drawn into that 16 by 36 texture. Cached: redrawn in place only
 * when the look changes. `worn`: the hat drawn over it, so the hair it covers is left out, and the
 * shirt and trousers, which may have a cut of their own.
 */
export function paintBody(
  scene: Phaser.Scene,
  key: string,
  bodyId: DrawnBodyId,
  look: BodyColours,
  hairStyle: string = DEFAULT_HAIR_STYLE,
  singleKey?: string,
  worn: Worn = {},
  extras?: BodyExtras,
): void {
  const textures = scene.textures;
  const asked = `${bodyId}/${hairStyle}/${JSON.stringify(worn)}`;
  wanted.set(key, asked);
  const style = hairStyle;
  let cloth = clothLayers(worn, (layer) => hasLayer(bodyId, layer));
  const own = Object.values(cloth).filter((l) => l.startsWith("wear-"));
  if (own.some((l) => !layerReady(scene, bodyId, l))) {
    // The shared cut for the moment the sheets take, as with the hair below.
    cloth = clothLayers({}, () => false);
    void Promise.all(own.map((l) => loadPiece(scene, bodyId, l))).then((ok) => {
      if (ok.every(Boolean) && wanted.get(key) === asked)
        paintBody(scene, key, bodyId, look, style, singleKey, worn, extras);
    });
  }
  if (!hairReady(scene, bodyId, hairStyle)) {
    // Short hair for the moment the sheets take, then the same picture again in the style asked for.
    void loadHair(scene, bodyId, hairStyle).then((ok) => {
      if (ok && wanted.get(key) === asked)
        paintBody(scene, key, bodyId, look, style, singleKey, worn, extras);
    });
    hairStyle = DEFAULT_HAIR_STYLE;
  }
  const skirt = isSkirt(worn.pants) && cloth.trousers.startsWith("wear-");
  if (key === PLAYER_BODY_KEY) {
    activeHair = [hairStyle, worn.hat, cloth.shirt, cloth.trousers].join("/");
    activeShirt = cloth.shirt;
    activeSkirt = skirt ? cloth.trousers : undefined;
  }
  const sig = JSON.stringify([
    bodyId,
    hairStyle,
    look.skin,
    look.hair,
    look.shirt,
    look.pants,
    look.legs,
    look.boots,
    look.eyes,
    worn.hat,
    cloth,
    extras,
  ]);
  let cache = drawn.get(textures);
  if (!cache) drawn.set(textures, (cache = new Map()));
  if (cache.get(key) === sig && textures.exists(key)) return;
  cache.set(key, sig);

  const fresh = !textures.exists(key);
  const body =
    (fresh
      ? textures.createCanvas(key, BODY_W * WALK_FRAMES, BODY_H * DIRS.length)
      : (textures.get(key) as Phaser.Textures.CanvasTexture)) ?? undefined;
  const single = singleKey
    ? ((textures.exists(singleKey)
        ? (textures.get(singleKey) as Phaser.Textures.CanvasTexture)
        : textures.createCanvas(singleKey, BODY_W, BODY_H)) ?? undefined)
    : undefined;
  if (!body || (singleKey && !single)) return;
  const ctx = body.getContext();
  ctx.clearRect(0, 0, body.width, body.height);

  // One recoloured copy of each layer cell, then stacked.
  const scratch = document.createElement("canvas");
  scratch.width = BODY_W;
  scratch.height = BODY_H;
  const sc = scratch.getContext("2d", { willReadFrequently: true })!;
  const layers = bodyLayers(
    hairStyle,
    extras?.faceItems,
    extras?.facialHair,
    extras?.outfit?.name,
  );

  /** The whole trousers of a cell in the colour worn under a skirt. */
  const legCell = (f: BodyFrame, l: BodyColours) => {
    const base = pieceLayer("base-trousers");
    const sheet = layerReady(scene, bodyId, base) ? base : "trousers";
    const img = cellImage(scene, sheetCell(f, sheet, bodyId).key);
    const m = LAYER_META[sheet];
    if (!img || !m) return undefined;
    sc.clearRect(0, 0, BODY_W, BODY_H);
    sc.drawImage(img, 0, 0);
    const { data } = sc.getImageData(0, 0, BODY_W, BODY_H);
    recolourPixels(data, m.tones, lookTones(l.legs ?? l.pants, m.ramp));
    return data;
  };

  DIRS.forEach((dir, row) => {
    for (let frame = 0; frame < WALK_FRAMES; frame++) {
      const f = bodyFrame(dir, true, frame * WALK_FRAME_MS, false);
      const x = frame * BODY_W;
      const y = row * BODY_H;
      if (fresh) body.add(f.name, 0, x, y, BODY_W, BODY_H);
      ctx.save();
      ctx.translate(x + (dir === "left" ? BODY_W : 0), y);
      if (dir === "left") ctx.scale(-1, 1);
      let hat: Uint8ClampedArray | undefined;
      let trim: HairTrim | undefined;
      if (worn.hat) {
        sc.clearRect(0, 0, BODY_W, BODY_H);
        if (typeof worn.hat === "string")
          trim = drawHatForTrim(scene, sc, worn.hat, bodyId, dir, frame);
        const shared = cellImage(scene, sheetCell(f, "hat", bodyId).key);
        if (!trim && shared) sc.drawImage(shared, 0, 0);
        hat = sc.getImageData(0, 0, BODY_W, BODY_H).data;
      }
      for (const layer of layers) {
        const sheet =
          layer === "shirt" || layer === "trousers" ? cloth[layer] : layer;
        const cell = sheetCell(f, sheet, bodyId);
        const img = cellImage(scene, cell.key);
        if (!img) continue;
        const legs =
          skirt && layer === "trousers" ? legCell(f, look) : undefined;
        sc.clearRect(0, 0, BODY_W, BODY_H);
        sc.drawImage(img, 0, 0);
        const m = LAYER_META[sheet];
        const under = layer.startsWith("hair-") ? hat : undefined;
        const tint = extras?.tints?.[layer.slice(4) as FaceItem];
        const facing = dir === "down" || dir === "up";
        const hood = layer === "body" && facing && trim?.tuck ? hat : undefined;
        if (m || under || tint || hood) {
          const data = sc.getImageData(0, 0, BODY_W, BODY_H);
          if (under) hairUnderHat(data.data, under, BODY_W, trim);
          if (hood) headUnderHood(data.data, hood, BODY_W, trim);
          if (m)
            recolourPixels(
              data.data,
              m.tones,
              lookTones(layerColour(layer, look, extras), m.ramp),
            );
          if (tint) tintPixels(data.data, tint);
          if (legs) legsUnderSkirt(data.data, legs);
          sc.putImageData(data, 0, 0);
        }
        // A garment's cut sheet erases what it covers.
        const cuts = layer.endsWith("-cut");
        if (cuts) ctx.globalCompositeOperation = "destination-out";
        ctx.drawImage(scratch, 0, 0);
        if (cuts) ctx.globalCompositeOperation = "source-over";
      }
      ctx.restore();
    }
  });
  body.refresh();

  if (single) {
    const sctx = single.getContext();
    sctx.clearRect(0, 0, BODY_W, BODY_H);
    sctx.drawImage(
      body.getSourceImage() as CanvasImageSource,
      0,
      0,
      BODY_W,
      BODY_H,
      0,
      0,
      BODY_W,
      BODY_H,
    );
    single.refresh();
  }
}

/** Every opaque pixel of a face item in one colour. */
function tintPixels(data: Uint8ClampedArray, colour: string): void {
  const n = parseInt(colour.slice(1), 16);
  for (let i = 0; i < data.length; i += 4)
    if (data[i + 3]) data.set([n >> 16, (n >> 8) & 255, n & 255], i);
}

/** The body and style each texture was last asked for, so a late load never paints over a newer choice. */
const wanted = new Map<string, string>();
const loading = new Map<string, Promise<boolean>>();

const layerReady = (scene: Phaser.Scene, body: DrawnBodyId, layer: string) =>
  scene.textures.exists(`people-${body}-${layer}-down-0`);

function hairReady(
  scene: Phaser.Scene,
  body: DrawnBodyId,
  style: string,
): boolean {
  return (
    style === DEFAULT_HAIR_STYLE ||
    layerReady(scene, body, `hair-${style}-front`)
  );
}

/**
 * Load one hairstyle's two sheets for one body (note 150). It does not use the scene's own loader,
 * so it goes on when the player leaves the screen. False when a sheet did not come.
 */
function loadHair(
  scene: Phaser.Scene,
  body: DrawnBodyId,
  style: string,
): Promise<boolean> {
  const id = `${body}/${style}`;
  const now = loading.get(id);
  if (now) return now;
  const job = hairSheets([{ body, style }])
    .then((sheets) => takeSheets(scene, body, sheets))
    .then(() => hairReady(scene, body, style))
    .catch(() => false)
    .finally(() => loading.delete(id));
  loading.set(id, job);
  return job;
}

/** Load one piece's own cut for one body (note 170), once: one that did not come stays the shared cut. */
function loadPiece(
  scene: Phaser.Scene,
  body: DrawnBodyId,
  layer: string,
): Promise<boolean> {
  const id = `${body}/${layer}`;
  let job = loading.get(id);
  if (!job) {
    job = layerSheets([{ body, layer }])
      .then((sheets) => takeSheets(scene, body, sheets))
      .then(() => layerReady(scene, body, layer))
      .catch(() => false);
    loading.set(id, job);
  }
  return job;
}

/** Make the textures of sheets that came after the boot. */
async function takeSheets(
  scene: Phaser.Scene,
  body: DrawnBodyId,
  sheets: Sheet[],
): Promise<void> {
  for (const s of sheets) {
    const img = new Image();
    img.src = s.url;
    await img.decode();
    const key = sheetTextureKey(s);
    if (!scene.textures.exists(key)) scene.textures.addImage(key, img);
    noteLayerMeta(s.name.slice(`people-${body}-`.length), s.file);
  }
  registerSheets(scene, sheets);
}

/**
 * Composite the player into `player-body` (and the down idle frame into `player`), and the
 * bareheaded one into `player-bare`.
 */
export function paintPlayerBody(
  scene: Phaser.Scene,
  playerKey: string,
  bodyId: BodyId = DEFAULT_BODY,
  look: BodyColours = PLAYER_LOOK,
  hairStyle: string = DEFAULT_HAIR_STYLE,
  worn: Worn = {},
): void {
  activeBody = bodyId;
  activeLook = look;
  const paint = (key: string, on: Worn, single?: string) =>
    paintBody(scene, key, bodyId, look, hairStyle, single, on);
  paint(PLAYER_BODY_KEY, worn, playerKey);
  paint(PLAYER_BARE_KEY, { ...worn, hat: false });
}

/** The bare body's standing picture: the head without its hair, for measuring how tall a people stands. */
export function bareBody(
  scene: Phaser.Scene,
  body: DrawnBodyId,
): CanvasImageSource | undefined {
  const f = bodyFrame("down", true, 0, false);
  return cellImage(scene, sheetCell(f, "body", body).key);
}

/** Composite every villager into `villager-<id>` on their own body, hair and colours. */
export function paintVillagers(scene: Phaser.Scene): void {
  for (const l of villagerLooks())
    paintBody(
      scene,
      villagerKey(l.id),
      l.body,
      l.colours,
      l.hairStyle,
      undefined,
      {},
      l.extras,
    );
}

/** Each recolourable layer's ramp and tones, read from its name file. */
const LAYER_META: Record<
  string,
  { ramp: string; tones: string[] } | undefined
> = {};
// Hairstyles other than hair-short and the face items are left out here; the ones the villagers wear are
// loaded by `loadVillagerHair` in art-sheets.ts and noted with `noteLayerMeta`.
const jsons = {
  ...import.meta.glob<{ ramp?: string; tones?: string[] }>(
    [
      "/art/people/*/people-*.json",
      "!/art/people/*/*-hair-*",
      "!/art/people/*/*-acc-*",
      "!/art/people/*/*-outfit-*",
      "!/art/people/*/*-wear-*",
    ],
    { import: "default", eager: true },
  ),
  ...import.meta.glob<{ ramp?: string; tones?: string[] }>(
    "/art/people/*/people-*-wear-base-*.json",
    { import: "default", eager: true },
  ),
  ...import.meta.glob<{ ramp?: string; tones?: string[] }>(
    "/art/people/*/people-*-hair-short-*.json",
    { import: "default", eager: true },
  ),
};
for (const [path, file] of Object.entries(jsons)) {
  const layer = path
    .replace(/^.*people-[a-z]+(?:-child)?-[mf]-/, "")
    .replace(/\.json$/, "");
  if (file.ramp && file.tones?.length === 6)
    LAYER_META[layer] = { ramp: file.ramp, tones: file.tones };
}

/** Note a lazily loaded layer's ramp and tones (hair, accessory and garment sheets), by layer name. */
export function noteLayerMeta(
  layer: string,
  file: { ramp?: string; tones?: string[] },
): void {
  if (file.ramp && file.tones?.length === 6)
    LAYER_META[layer] = { ramp: file.ramp, tones: file.tones };
}
