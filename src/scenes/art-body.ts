import type Phaser from "phaser";
import {
  BODY_LAYERS,
  type BodyDir,
  LAYER_LOOK,
  lookTones,
  recolourPixels,
  sheetCell,
  bodyFrame,
  type BodyId,
  DEFAULT_BODY,
  WALK_FRAME_MS,
  WALK_FRAMES,
} from "../core/body";
import { PLAYER_LOOK, type PersonLook } from "./art-people";

/** The composited player: 16 frames of 16 by 36, named `<dir>-<frame>`. */
export const PLAYER_BODY_KEY = "player-body";
/**
 * Feet stay where they stood in the old 16 by 32 cell (origin 30 of 32, the middle row of
 * the boots). The 36 row cell has the same drawing 4 rows down, so the same pixel is 34.
 */
export const PLAYER_ORIGIN_Y = 34 / 36;
export const BODY_W = 16;
export const BODY_H = 36;
const DIRS: BodyDir[] = ["down", "right", "up", "left"];

/** The hat cell for a body frame, and whether it is mirrored. */
export function hatCell(dir: BodyDir, frame: number, body: BodyId) {
  return sheetCell({ dir, frame, name: "" }, "hat", body);
}

let activeBody: BodyId = DEFAULT_BODY;
/** The body the player was last painted with (the hat sheet follows it). */
export function playerBody(): BodyId {
  return activeBody;
}

const drawn = new WeakMap<Phaser.Textures.TextureManager, string>();

function cellImage(
  scene: Phaser.Scene,
  key: string,
): CanvasImageSource | undefined {
  if (!scene.textures.exists(key)) return undefined;
  return scene.textures.get(key).getSourceImage() as CanvasImageSource;
}

/**
 * Composite the layered player sheets into `player-body` (and the down idle
 * frame into `player`), recoloured to `look`. Cached: redrawn in place only
 * when the look changes.
 */
export function paintPlayerBody(
  scene: Phaser.Scene,
  playerKey: string,
  bodyId: BodyId = DEFAULT_BODY,
  look: PersonLook = PLAYER_LOOK,
): void {
  const textures = scene.textures;
  activeBody = bodyId;
  const sig = JSON.stringify([
    bodyId,
    look.skin,
    look.hair,
    look.shirt,
    look.pants,
    look.boots,
  ]);
  if (drawn.get(textures) === sig && textures.exists(PLAYER_BODY_KEY)) return;
  drawn.set(textures, sig);

  const body =
    (textures.exists(PLAYER_BODY_KEY)
      ? (textures.get(PLAYER_BODY_KEY) as Phaser.Textures.CanvasTexture)
      : textures.createCanvas(
          PLAYER_BODY_KEY,
          BODY_W * WALK_FRAMES,
          BODY_H * DIRS.length,
        )) ?? undefined;
  const single =
    (textures.exists(playerKey)
      ? (textures.get(playerKey) as Phaser.Textures.CanvasTexture)
      : textures.createCanvas(playerKey, BODY_W, BODY_H)) ?? undefined;
  if (!body || !single) return;
  const ctx = body.getContext();
  ctx.clearRect(0, 0, body.width, body.height);

  // One recoloured copy of each layer cell, then stacked.
  const scratch = document.createElement("canvas");
  scratch.width = BODY_W;
  scratch.height = BODY_H;
  const sc = scratch.getContext("2d", { willReadFrequently: true })!;

  DIRS.forEach((dir, row) => {
    for (let frame = 0; frame < WALK_FRAMES; frame++) {
      const f = bodyFrame(dir, true, frame * WALK_FRAME_MS, false);
      const x = frame * BODY_W;
      const y = row * BODY_H;
      body.add(f.name, 0, x, y, BODY_W, BODY_H);
      ctx.save();
      ctx.translate(x + (dir === "left" ? BODY_W : 0), y);
      if (dir === "left") ctx.scale(-1, 1);
      for (const layer of BODY_LAYERS) {
        const cell = sheetCell(f, layer, bodyId);
        const img = cellImage(scene, cell.key);
        if (!img) continue;
        sc.clearRect(0, 0, BODY_W, BODY_H);
        sc.drawImage(img, 0, 0);
        const m = LAYER_META[layer];
        if (m) {
          const data = sc.getImageData(0, 0, BODY_W, BODY_H);
          recolourPixels(
            data.data,
            m.tones,
            lookTones(look[LAYER_LOOK[layer]], m.ramp),
          );
          sc.putImageData(data, 0, 0);
        }
        ctx.drawImage(scratch, 0, 0);
      }
      ctx.restore();
    }
  });
  body.refresh();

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

/** Each recolourable layer's ramp and tones, read from its name file. */
const LAYER_META: Record<
  string,
  { ramp: string; tones: string[] } | undefined
> = {};
// Hairstyles other than hair-short are left out, as in art-sheets.ts.
const jsons = {
  ...import.meta.glob<{ ramp?: string; tones?: string[] }>(
    ["/art/people/*/people-*.json", "!/art/people/*/*-hair-*"],
    { import: "default", eager: true },
  ),
  ...import.meta.glob<{ ramp?: string; tones?: string[] }>(
    "/art/people/*/people-*-hair-short-*.json",
    { import: "default", eager: true },
  ),
};
for (const [path, file] of Object.entries(jsons)) {
  const layer = path
    .replace(/^.*people-(?:[a-z]+)-[mf]-/, "")
    .replace(/\.json$/, "");
  if (file.ramp && file.tones?.length === 6)
    LAYER_META[layer] = { ramp: file.ramp, tones: file.tones };
}
