import {
  HEDGE_MARGIN,
  HEDGE_SHADE_PX,
  hedgeRows,
  hedgeWood,
  isHedgeMap,
} from "../core/hedgemaze";
import { glimpseKey } from "../core/artseason";
import { grownArtKey } from "../core/treeart";
import { DEPTH, sortDepth } from "./depth";
import { mapCanvas, type MapArtEnv } from "./mapart";

/** The wood's floor round the maze: the lawn under a dark wash. */
const FLOOR = "ground-grass-spring-full";
const FLOOR_DARK = "rgba(24, 16, 40, 0.45)";
const SHADE = "rgba(28, 18, 34, 0.3)";

/**
 * The clipped hedges of the Hollow Eve mazes (note 147 A6b and M7): one picture a map row, depth
 * sorted by the row's bottom edge, with a strip of shade on the ground in front of it, and a dark
 * wood past the outer hedge. False when this is no maze or a picture is missing.
 */
export function paintHedges(
  env: MapArtEnv,
  treeId: number,
  grow: (margin: typeof HEDGE_MARGIN) => void,
): boolean {
  if (!isHedgeMap(env.mapId) || env.layer.name !== "objects") return false;
  const { scene, ts, width, height } = env;
  const { textures } = scene;
  const rows = hedgeRows(width, height, (x, y) => env.tile(x, y) === treeId);
  if (!rows.every((r) => r.cells.every((c) => textures.exists(c.key))))
    return false;
  const picture = (key: string) =>
    textures.get(key).getSourceImage() as HTMLCanvasElement;

  // One canvas for all rows' lower halves, to fall as one shade.
  const { ctx } = env;
  const mask = document.createElement("canvas");
  mask.width = width * ts;
  mask.height = height * ts + HEDGE_SHADE_PX;
  const onMask = mask.getContext("2d")!;
  for (const { y, cells } of rows) {
    const x0 = cells[0]!.x;
    const across = cells.at(-1)!.x - x0 + 1;
    const texture = mapCanvas(scene, across * ts, ts * 2);
    const row = texture.getContext();
    for (const { x, key } of cells) {
      const from = picture(key);
      row.drawImage(from, (x - x0) * ts, 0);
      if (y < height)
        for (let k = 1; k <= HEDGE_SHADE_PX; k++)
          onMask.drawImage(from, 0, ts, ts, ts, x * ts, y * ts + k, ts, ts);
    }
    texture.refresh();
    const foot = (y + 1) * ts;
    env.add(
      scene.add
        .image(x0 * ts, foot, texture)
        .setOrigin(0, 1)
        // As the scenery: 4 px above the foot, so what hangs on the front draws over it.
        .setDepth(sortDepth(foot - 4)),
    );
  }
  onMask.globalCompositeOperation = "source-in";
  onMask.fillStyle = SHADE;
  onMask.fillRect(0, 0, mask.width, mask.height);
  ctx.drawImage(mask, 0, 0);

  const floor = glimpseKey(FLOOR, env.season);
  const m = HEDGE_MARGIN;
  if (textures.exists(floor)) {
    const w = (width + m.left + m.right) * ts;
    const h = (height + m.top + m.bottom) * ts;
    const texture = mapCanvas(scene, w, h);
    const on = texture.getContext();
    on.fillStyle = on.createPattern(picture(floor), "repeat")!;
    on.fillRect(0, 0, w, h);
    on.fillStyle = FLOOR_DARK;
    on.fillRect(0, 0, w, h);
    texture.refresh();
    env.add(
      scene.add
        .image(-m.left * ts, -m.top * ts, texture)
        .setOrigin(0)
        .setDepth(DEPTH.map - 1),
    );
    grow(m);
    for (const t of hedgeWood(width, height, env.rand)) {
      const key = grownArtKey(t.kind, env.season);
      if (!textures.exists(key)) continue;
      const foot = (t.y + 1) * ts + t.dy;
      env.add(
        scene.add
          .image((t.x + 0.5) * ts + t.dx, foot, key)
          .setOrigin(0.5, 1)
          .setFlipX(t.flip)
          .setDepth(sortDepth(foot - 4)),
      );
    }
  }
  return true;
}
