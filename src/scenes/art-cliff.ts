import { glimpseKey, glimpseKeys, hasGlimpseArt } from "../core/artseason";
import { WOOD_KIND_WEIGHTS } from "../core/edgewoods";
import { isFarmMap } from "../core/farmtypes";
import {
  CLIFF_PIECES,
  cliffKey,
  northCliff,
  type PlacedCliff,
} from "../core/northcliff";
import { grownArtKey } from "../core/treeart";
import { artAnchor } from "./art-anchors";
import { DEPTH } from "./depth";
import { floorShade } from "../core/floorshade";
import { FLOOR_KEYS } from "./art-terrain";
import { TILE, type MapArtEnv } from "./mapart";

/**
 * The farm's north edge as a rock cliff (note 119 step 11.2): on a farm map in spring,
 * when the sheets gave every cliff piece, the woodland floor and the woods' trees, the
 * band of wall and door tiles down from the top row draws a woodland floor, a rock face
 * with a grass lip standing on the band's foot (`northCliff` picks the pieces), the cave's
 * mouth over its door tiles, and the edge woods behind the lip, their canopies peeking
 * over it. Returns the cells it
 * drew, so the placeholder is not stamped there; empty when the placeholder stays. Look
 * only: collision and the cave's door are the map's, as before.
 */
export function paintCliff(env: MapArtEnv): Set<string> {
  const done = new Set<string>();
  if (!isFarmMap(env.mapId) || !hasGlimpseArt(env.season)) return done;
  const textures = env.scene.textures;
  const pieceKeys = CLIFF_PIECES.map((p) => cliffKey(p, env.season));
  const treeKeys = WOOD_KIND_WEIGHTS.map(([k]) => grownArtKey(k, env.season));
  if (
    ![...pieceKeys, ...treeKeys, ...glimpseKeys(FLOOR_KEYS, env.season)].every(
      (k) => textures.exists(k),
    )
  )
    return done;
  const isBand = (x: number, y: number) => {
    const id = env.tile(x, y);
    return id === TILE.wall || id === TILE.door;
  };
  const cliff = northCliff(
    env.width,
    isBand,
    (x, y) => env.tile(x, y) === TILE.door,
    (x, y) => env.tile(x, y) === TILE.tree,
    env.rand,
  );
  const { ctx, ts } = env;
  // The woodland floor over the whole band, shaded as the edge woods' (step 4).
  for (let x = 0; x < env.width; x++)
    for (let y = 0; y < cliff.depth[x]!; y++) {
      done.add(`${x},${y}`);
      const key = glimpseKey(
        FLOOR_KEYS[Math.floor(env.rand(x, y, 66) * FLOOR_KEYS.length)]!,
        env.season,
      );
      const source = textures.get(key).getSourceImage() as CanvasImageSource;
      ctx.drawImage(source, x * ts, y * ts, ts, ts);
    }
  if (done.size === 0) return done;
  ctx.save();
  ctx.globalCompositeOperation = "multiply";
  ctx.fillStyle = floorShade(env.season);
  for (let x = 0; x < env.width; x++)
    if (cliff.depth[x]! > 0) ctx.fillRect(x * ts, 0, ts, cliff.depth[x]! * ts);
  ctx.restore();
  // The edge woods above, on the canvas before the face: each trunk stands behind the
  // rock, so only the canopy peeks over the lip (the player never walks up there).
  for (const t of cliff.trees) {
    const key = grownArtKey(t.kind, env.season);
    const source = textures.get(key).getSourceImage() as HTMLCanvasElement;
    const footX = (t.x + 0.5) * ts + t.dx;
    const footY = cliff.depth[t.x]! * ts - t.rise;
    const x0 = Math.round(footX - source.width / 2);
    const y0 = footY - source.height;
    if (!t.flip) ctx.drawImage(source, x0, y0);
    else {
      ctx.save();
      ctx.translate(x0 + source.width, y0);
      ctx.scale(-1, 1);
      ctx.drawImage(source, 0, 0);
      ctx.restore();
    }
    // The canvas starts at the map's top, so a canopy is cut at row 0: the same picture as
    // a sprite under the map layers shows the part above it, joining the margin's woods
    // with no seam (the band's opaque floor hides the rest of it; step 12.21).
    if (y0 < 0)
      env.add(
        env.scene.add
          .image(x0, y0, key)
          .setOrigin(0)
          .setFlipX(t.flip)
          .setDepth(DEPTH.map - 0.5 + 0.05),
      );
  }
  // The face, each piece on the band's foot, centred on the columns it covers. A mouth in a
  // single column is wider than it, so it goes over its neighbours.
  const narrowMouth = (p: PlacedCliff) => p.piece === "cave" && p.span === 1;
  const pieces = [
    ...cliff.pieces.filter((p) => !narrowMouth(p)),
    ...cliff.pieces.filter(narrowMouth),
  ];
  for (const p of pieces) {
    const key = cliffKey(p.piece, env.season);
    const source = textures.get(key).getSourceImage() as HTMLCanvasElement;
    const [ax, ay] = artAnchor(key) ?? [
      Math.floor(source.width / 2),
      source.height - 1,
    ];
    const cx = (p.x + p.span / 2) * ts;
    const left = Math.round(cx - ax);
    const top = p.rows * ts - 1 - ay;
    ctx.drawImage(source, left, top);
    // A band of one row (the Woodland farm's): the face rises over the map's edge, off the
    // canvas, so a picture shows that part, in front of the margin's woods.
    if (top < 0)
      env.add(
        env.scene.add
          .image(left, top, key)
          .setOrigin(0)
          .setCrop(0, 0, source.width, -top)
          .setDepth(DEPTH.map - 0.5 + 0.06),
      );
  }
  return done;
}
