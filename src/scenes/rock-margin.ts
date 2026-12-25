import type { Margin } from "../core/edgewoods";
import { topPiece, wildCliffKey, wildCliffRock } from "../core/wildcliff";
import { DEPTH } from "./depth";
import { mapCanvas, TILE, type MapArtEnv } from "./mapart";

/** Bare rock drawn south of the map, deep enough for the toolbar's room. */
const ROCK_MARGIN: Margin = { left: 0, right: 0, top: 0, bottom: 12 };
/** Share of the tops with a loose mark on them, as in `core/wildcliff.ts`. */
const MARKS = 0.08;

/**
 * A map whose whole south edge is grey rock (the Quarry, note 147 M3) runs on as bare rock top
 * under the toolbar, where the camera shows a strip past the edge. Look only. Returns the margin
 * drawn, or undefined when the edge is anything else or the pictures are missing.
 */
export function paintRockMargin(env: MapArtEnv): Margin | undefined {
  const { width, height, ts, scene, season } = env;
  const top = (x: number, y: number) =>
    wildCliffKey(topPiece(x, y), season, "grey");
  if (!scene.textures.exists(top(0, 0))) return undefined;
  for (let x = 0; x < width; x++)
    if (
      env.tile(x, height - 1) !== TILE.wall ||
      wildCliffRock(env.mapId, x, height - 1) !== "grey"
    )
      return undefined;
  const texture = mapCanvas(scene, width * ts, ROCK_MARGIN.bottom * ts);
  const ctx = texture.getContext();
  const draw = (key: string, x: number, row: number) =>
    ctx.drawImage(
      scene.textures.get(key).getSourceImage() as CanvasImageSource,
      x * ts,
      row * ts,
    );
  for (let row = 0; row < ROCK_MARGIN.bottom; row++)
    for (let x = 0; x < width; x++) {
      const y = height + row;
      draw(top(x, y), x, row);
      if (env.rand(x, y, 152) >= MARKS) continue;
      const mark = "abcd"[Math.floor(env.rand(x, y, 153) * 4)] ?? "a";
      draw(wildCliffKey(`mark-${mark}`, season, "grey"), x, row);
    }
  texture.refresh();
  env.add(
    scene.add
      .image(0, height * ts, texture)
      .setOrigin(0)
      .setDepth(DEPTH.map - 1),
  );
  return ROCK_MARGIN;
}
