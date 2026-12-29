import { glimpseKey, hasGlimpseArt } from "../core/artseason";
import { BOUNDARY_ART, boundaryKey } from "../core/boundaries";
import {
  FENCE_BOXES,
  YARD_DRESSING,
  fencePieces,
  inFenceBox,
} from "../core/fenceart";
import { artAnchor } from "./art-anchors";
import { tileDepth } from "./depth";
import { TILE, type MapArtEnv } from "./mapart";

/** The flat tufts' keys in the spring sheet; `glimpseKey` maps them to the season. */
const TUFT_KEY = (kind: string): string => `ground-meadow-spring-${kind}`;
/** The hay bale's picture (16 by 32, the bale in the bottom 22 rows). */
const HAY_KEY = "farmdecor-ornamental-hay-bale";

/**
 * The wooden post and rail fence on maps other than the standard farm (note 138 O6 P3):
 * the wall tiles inside the map's `FENCE_BOXES` draw as the approved fence pictures (the
 * farm's `fence-post` and `fence-rail`, winter siblings by season) as depth sorted
 * pictures, and the yard's dressing (hay, tufts) goes with them. Returns the cells it
 * drew so the stone wall is not stamped there. Look only: collision is the map's own.
 */
export function paintFences(env: MapArtEnv): Set<string> {
  const skip = new Set<string>();
  if (!FENCE_BOXES[env.mapId] || env.layer.name !== "objects") return skip;
  if (!hasGlimpseArt(env.season)) return skip;
  const textures = env.scene.textures;
  if (
    !BOUNDARY_ART.slice(0, 3).every((a) =>
      textures.exists(boundaryKey(a, env.season)),
    )
  )
    return skip;
  const isFence = (x: number, y: number): boolean =>
    inFenceBox(env.mapId, x, y) && env.tile(x, y) === TILE.wall;
  const cells: { x: number; y: number }[] = [];
  for (let y = 0; y < env.height; y++)
    for (let x = 0; x < env.width; x++)
      if (isFence(x, y)) {
        cells.push({ x, y });
        skip.add(`${x},${y}`);
      }
  const { ts } = env;
  for (const p of fencePieces(isFence, cells, (x, y) => env.rand(x, y, 85))) {
    const key = boundaryKey(p.art, env.season);
    const source = textures.get(key).getSourceImage() as HTMLCanvasElement;
    const [ax, ay] = artAnchor(key) ?? [
      Math.floor(source.width / 2),
      source.height - 1,
    ];
    env.add(
      env.scene.add
        .image(Math.round(p.cx * ts - ax), (p.row + 1) * ts - 1 - ay, key)
        .setOrigin(0, 0)
        .setDepth(tileDepth(p.row, ts)),
    );
  }
  dressYard(env);
  return skip;
}

/** The hand placed yard dressing: standing hay sorted with the player, tufts flat on the layer. */
function dressYard(env: MapArtEnv): void {
  const textures = env.scene.textures;
  const { ts } = env;
  for (const d of YARD_DRESSING[env.mapId] ?? []) {
    if (d.kind === "hay") {
      if (!textures.exists(HAY_KEY)) continue;
      env.add(
        env.scene.add
          .image((d.x + 0.5) * ts, (d.y + 1) * ts, HAY_KEY)
          .setOrigin(0.5, 1)
          .setDepth(tileDepth(d.y, ts)),
      );
      continue;
    }
    const key = glimpseKey(TUFT_KEY(d.kind), env.season);
    if (!textures.exists(key)) continue;
    const source = textures.get(key).getSourceImage() as HTMLCanvasElement;
    env.ctx.drawImage(
      source,
      Math.round(d.x * ts),
      Math.round(d.y * ts) - source.height,
    );
  }
}
