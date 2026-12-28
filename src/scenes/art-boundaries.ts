import { hasGlimpseArt } from "../core/artseason";
import { BOUNDARY_ART, boundaryKey, farmBoundaries } from "../core/boundaries";
import { houseOf } from "../core/cottage";
import { addPerchPicture } from "./ambient";
import { artAnchor } from "./art-anchors";
import { tileDepth } from "./depth";
import { TILE, type MapArtEnv } from "./mapart";

/** The map the fence and hedgerows are placed for (the standard farm). */
const BOUNDARY_MAP = "farm";

/**
 * The north fence and the hedgerows (note 119 step 11.3; the yard wall went at step
 * 11.8a): on the standard farm in spring, when the sheet gave every picture,
 * `farmBoundaries` places them. The hedges stand as depth sorted pictures; the fence is
 * drawn on the canvas at the cliff's foot, and only when the cliff drew (`cliffDrawn`).
 * Look only: nothing here blocks, the map and its collision are as they were.
 */
export function paintBoundaries(env: MapArtEnv, cliffDrawn: boolean): void {
  if (env.mapId !== BOUNDARY_MAP || !hasGlimpseArt(env.season)) return;
  if (env.layer.name !== "objects") return;
  const textures = env.scene.textures;
  if (!BOUNDARY_ART.every((a) => textures.exists(boundaryKey(a, env.season))))
    return;
  const { pieces } = farmBoundaries(
    env.width,
    env.height,
    houseOf(env.json),
    (x, y) => env.tile(x, y) === TILE.wall || env.tile(x, y) === TILE.door,
    (x, y) => env.tile(x, y) === TILE.tree,
    env.rand,
  );
  const { ts } = env;
  for (const p of pieces) {
    const key = boundaryKey(p.art, env.season);
    const source = textures.get(key).getSourceImage() as HTMLCanvasElement;
    const [ax, ay] = artAnchor(key) ?? [
      Math.floor(source.width / 2),
      source.height - 1,
    ];
    const footY = (p.row + 1) * ts;
    const left = Math.round(p.cx * ts - ax);
    // Birds perch on the posts and the hedges' top edges (note 119 step 12.18); the
    // flat rails are left alone.
    const perch = (kind: "fence" | "hedge", sortY: number) =>
      addPerchPicture(env.scene, key, {
        kind,
        footX: left + Math.floor(source.width / 2),
        footY: footY - 1 - ay + source.height,
        sortY,
      });
    if (!p.sorted) {
      if (cliffDrawn) {
        env.ctx.drawImage(source, left, footY - 1 - ay);
        if (p.art.startsWith("post")) perch("fence", footY);
      }
      continue;
    }
    env.add(
      env.scene.add
        .image(left, footY - 1 - ay, key)
        .setOrigin(0, 0)
        .setDepth(tileDepth(p.row, ts)),
    );
    perch("hedge", footY - 4);
  }
}
