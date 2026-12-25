import { hasGlimpseArt } from "../core/artseason";
import { inFenceBox } from "../core/fenceart";
import { isFarmMap } from "../core/farmtypes";
import {
  wildCliffKey,
  wildCliffMass,
  wildCliffPieces,
  wildCliffRock,
  wildCliffs,
  type CliffDraw,
} from "../core/wildcliff";
import { artAnchor } from "./art-sheets";
import { pictureLotAt } from "./art-village";
import { sortDepth } from "./depth";
import { mapCanvas, TILE, type MapArtEnv } from "./mapart";

/** The cells of a layer (this one when not given) that draw as cliff. */
function massOf(
  env: MapArtEnv,
  claimed: (x: number, y: number) => boolean,
  layer = env.layer,
): Set<string> {
  return wildCliffMass(
    env.width,
    env.height,
    (x, y) => env.tile(x, y, layer) === TILE.wall && !claimed(x, y),
    claimed,
    (x, y) => {
      const id = env.tile(x, y, layer);
      return (id === TILE.roof || id === TILE.door) && !claimed(x, y);
    },
  );
}

/**
 * The cliffs of the wild maps (note 147 E2): the wall cells of an outdoor map past the farm and
 * the village as raised rock, from the pieces `core/wildcliff.ts` places. Everything lies on the
 * layer's canvas, under the figures: nobody walks inside a mass, so whoever stands south of a face
 * or on a top is in front of it. Only what reaches over the open ground north of a thin mass is
 * a picture of its own, sorted so that it hides the feet of a figure there. `claimed` holds the
 * cells other pictures drew. Returns the cells drawn here. Look only.
 */
export function paintWildCliffs(
  env: MapArtEnv,
  claimed: ReadonlySet<string>,
): Set<string> {
  const none = new Set<string>();
  if (isFarmMap(env.mapId) || env.mapId === "hearthwell") return none;
  if (!hasGlimpseArt(env.season)) return none;
  if (!env.layer.data?.includes(TILE.wall)) return none;
  const { ctx, ts, scene, season, width, height } = env;
  const own = massOf(env, (x, y) => claimed.has(`${x},${y}`));
  if (own.size === 0) return none;
  // A conditional layer's rock (the rockfall) closes a gap in the standing cliffs: it is placed
  // together with them, and draws its own columns and the ones it joins.
  const base = env.json.layers.find((l) => l.name === "objects");
  const mass = new Set(own);
  if (base && base !== env.layer)
    for (const cell of massOf(
      env,
      (x, y) => pictureLotAt(env.mapId, x, y) || inFenceBox(env.mapId, x, y),
      base,
    ))
      mass.add(cell);
  const mine = (x: number, y: number) =>
    [x - 1, x, x + 1].some((q) => own.has(`${q},${y}`)) ||
    own.has(`${x},${y + 1}`) ||
    own.has(`${x},${y - 1}`);
  const ready = (["brown", "grey"] as const).every((rock) =>
    wildCliffPieces(rock).every((p) =>
      scene.textures.exists(wildCliffKey(p, season, rock)),
    ),
  );
  if (!ready) return none;
  const plan = wildCliffs(
    width,
    height,
    (x, y) => mass.has(`${x},${y}`),
    (x, y) => wildCliffRock(env.mapId, x, y),
    (x, y, salt) => env.rand(x, y, salt),
  );
  const draw = (to: CanvasRenderingContext2D, d: CliffDraw): void => {
    const key = wildCliffKey(d.piece, season, d.rock);
    const source = scene.textures
      .get(key)
      .getSourceImage() as HTMLCanvasElement;
    if (d.kind === "tile") {
      const [x0, y0, x1, y1] = d.clip ?? [0, 0, ts, ts];
      const [w, h] = [x1 - x0, y1 - y0];
      to.drawImage(source, x0, y0, w, h, d.x * ts + x0, d.y * ts + y0, w, h);
      return;
    }
    const [ax, ay] = artAnchor(key) ?? [source.width / 2, source.height - 1];
    const cx = (d.x + d.span / 2) * ts;
    const top = (d.y + 1) * ts - 1 - ay;
    if (d.half) {
      const from = d.half === "l" ? 0 : ax;
      const w = d.half === "l" ? ax : source.width - ax;
      to.drawImage(
        source,
        from,
        0,
        w,
        source.height,
        cx - ax + from,
        top,
        w,
        source.height,
      );
    } else if (d.flip) {
      to.save();
      to.translate(cx + ax, top);
      to.scale(-1, 1);
      to.drawImage(source, 0, 0);
      to.restore();
    } else to.drawImage(source, cx - ax, top);
  };
  const draws =
    own.size === mass.size
      ? plan.draws
      : plan.draws.filter(
          (d) => mine(d.x, d.y) || (d.span === 2 && mine(d.x + 1, d.y)),
        );
  // A stream on a brown top runs over its back edge to the fall: no rim across the water.
  const ground = env.json.layers.find((l) => l.name === "ground");
  const wet = (d: CliffDraw): boolean =>
    d.piece.startsWith("back") &&
    ground !== undefined &&
    env.tile(d.x, d.y, ground) === TILE.water;
  for (const d of draws) if (!wet(d)) draw(ctx, d);

  // The lips over open ground, one picture a run. 3 px more at each end for the rough edges.
  const EDGE = 3;
  for (const o of plan.over) {
    if (!mine(o.x, o.foot) && !mine(o.x + o.w - 1, o.foot)) continue;
    const texture = mapCanvas(scene, o.w * ts + EDGE * 2, o.px);
    const to = texture.getContext();
    to.imageSmoothingEnabled = false;
    const left = o.x * ts - EDGE;
    const top = o.top * ts - o.px;
    to.translate(-left, -top);
    for (const d of plan.draws)
      if (
        d.kind === "face" &&
        d.y === o.foot &&
        d.x < o.x + o.w &&
        d.x + d.span > o.x
      )
        draw(to, d);
    texture.refresh();
    env.add(
      scene.add
        .image(left, top, texture)
        .setOrigin(0)
        .setDepth(sortDepth(o.top * ts + 4)),
    );
  }
  return own;
}
