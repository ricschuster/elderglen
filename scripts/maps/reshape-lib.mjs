// Helpers to reshape a Tiled map in place (note 147, packages M1 to M7). A map's JSON is the
// source (ADR 0014), so an area script (`reshape-<area>.mjs`) runs once and stays as the record of
// what it did. Everything not touched, object ids included, is written back as it was.
//
//   const map = loadMap("forest");              // layers, objects and grids by layer name
//   const road = curve([[73, 119], [72, 90]]);  // a smooth line through the points
//   brush(mask, road, 3, { wander: 0.6 });      // a path about 3 tiles wide
//   blob(mask, 50, 48, 7, 5, { rough: 0.25 });  // a glade; `outline` fills a drawn shore
//   scatterClumps(...)                          // trees in clumps, never too close
//   map.scenery("giant-oak", 51, 48);           // the marker and the cells it blocks
//   flood(map, [73, 116]);                      // what can be walked to
//   ascii(map); await map.save();
//
// Masks are plain `Mask` grids of 0 and 1. All chance comes from `rng(seed)`, so a run repeats.
import { readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import prettier from "prettier";
import { SCENERY_PIECES } from "../../src/core/scenery.ts";

const TS = 16;
/** The placeholder tile numbers of the map files. */
export const GROUND = { grass: 1, tuft: 2, path: 3, water: 4, earth: 5 };
export const OBJECT = { none: 0, tree: 6, wall: 7 };

export const mapPath = (id) =>
  fileURLToPath(new URL(`../../src/content/maps/${id}.json`, import.meta.url));

/** A repeatable source of chance, 0 to 1 (mulberry32). */
export function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const hash = (x, y, seed) =>
  rng((Math.imul(x, 374761393) + Math.imul(y, 668265263)) ^ seed)();
const smooth = (t) => t * t * (3 - 2 * t);

/** Smooth noise, 0 to 1, with bumps about `size` tiles across. */
export function noise(x, y, size, seed = 1) {
  const [fx, fy] = [x / size, y / size];
  const [x0, y0] = [Math.floor(fx), Math.floor(fy)];
  const [tx, ty] = [smooth(fx - x0), smooth(fy - y0)];
  const row = (j) => hash(x0, j, seed) * (1 - tx) + hash(x0 + 1, j, seed) * tx;
  return row(y0) * (1 - ty) + row(y0 + 1) * ty;
}

/** A grid of 0 and 1 the size of the map; outside it reads as `edge`. */
export class Mask {
  constructor(w, h, data = new Uint8Array(w * h)) {
    Object.assign(this, { w, h, data });
  }
  inside(x, y) {
    return x >= 0 && y >= 0 && x < this.w && y < this.h;
  }
  has(x, y, edge = 0) {
    return this.inside(x, y) ? this.data[y * this.w + x] : edge;
  }
  set(x, y, v = 1) {
    if (this.inside(x, y)) this.data[y * this.w + x] = v;
    return this;
  }
  rect(x0, y0, x1, y1, v = 1) {
    for (let y = y0; y <= y1; y++)
      for (let x = x0; x <= x1; x++) this.set(x, y, v);
    return this;
  }
  each(fn) {
    for (let y = 0; y < this.h; y++)
      for (let x = 0; x < this.w; x++) if (this.has(x, y)) fn(x, y);
  }
  /** Every cell within `r` tiles (round) of a set one. */
  grow(r) {
    const out = new Mask(this.w, this.h);
    const n = Math.ceil(r);
    this.each((x, y) => {
      for (let dy = -n; dy <= n; dy++)
        for (let dx = -n; dx <= n; dx++)
          if (dx * dx + dy * dy <= r * r + 0.01) out.set(x + dx, y + dy);
    });
    return out;
  }
  or(m) {
    m.each((x, y) => this.set(x, y));
    return this;
  }
  minus(m) {
    m.each((x, y) => this.set(x, y, 0));
    return this;
  }
}

/** Points every quarter tile along a smooth line through `points` (Catmull-Rom). */
export function curve(points, closed = false) {
  const n = points.length;
  const at = (i) =>
    closed ? points[(i + n) % n] : points[Math.max(0, Math.min(n - 1, i))];
  const out = [];
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const [a, b, c, d] = [at(i - 1), at(i), at(i + 1), at(i + 2)];
    const steps = Math.ceil(Math.hypot(c[0] - b[0], c[1] - b[1]) * 4);
    for (let s = 0; s < steps; s++) {
      const t = s / steps;
      out.push(
        [0, 1].map(
          (k) =>
            0.5 *
            (2 * b[k] +
              (c[k] - a[k]) * t +
              (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t +
              (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t * t * t),
        ),
      );
    }
  }
  if (!closed) out.push(points[n - 1]);
  return out;
}

/** Paint a line `width` tiles wide, a little wider and narrower along the way by `wander`. */
export function brush(mask, line, width, { wander = 0.5, seed = 1 } = {}) {
  line.forEach(([px, py], i) => {
    const w = width + (noise(i / 4, 0, 5, seed) * 2 - 1) * wander;
    const r = w / 2;
    for (let y = Math.floor(py - r); y <= Math.ceil(py + r); y++)
      for (let x = Math.floor(px - r); x <= Math.ceil(px + r); x++)
        if (Math.hypot(x + 0.5 - px, y + 0.5 - py) <= r) mask.set(x, y);
  });
  return mask;
}

/** A round patch with an uneven rim: `rough` is how far the rim wanders, as a share. */
export function blob(mask, cx, cy, rx, ry, { rough = 0.25, seed = 1 } = {}) {
  const bend = (a) =>
    1 +
    rough * (noise(Math.cos(a) * 2 + 9, Math.sin(a) * 2 + 9, 1, seed) * 2 - 1);
  for (let y = Math.floor(cy - ry * 2); y <= cy + ry * 2; y++)
    for (let x = Math.floor(cx - rx * 2); x <= cx + rx * 2; x++) {
      const [dx, dy] = [(x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry];
      if (Math.hypot(dx, dy) <= bend(Math.atan2(dy, dx))) mask.set(x, y);
    }
  return mask;
}

/** Fill the smooth closed outline through `points`, for a lake or a wood drawn by hand. */
export function outline(mask, points) {
  const line = curve(points, true);
  for (let y = 0; y < mask.h; y++)
    for (let x = 0; x < mask.w; x++) {
      let inside = false;
      for (let i = 0, j = line.length - 1; i < line.length; j = i++) {
        const [[ax, ay], [bx, by]] = [line[i], line[j]];
        const [px, py] = [x + 0.5, y + 0.5];
        if (
          ay > py !== by > py &&
          px < ((bx - ax) * (py - ay)) / (by - ay) + ax
        )
          inside = !inside;
      }
      if (inside) mask.set(x, y);
    }
  return mask;
}

/** Drop cells with fewer than two neighbours of their own kind and fill such holes. */
export function tidy(mask, passes = 2) {
  for (let p = 0; p < passes; p++) {
    const was = new Mask(mask.w, mask.h, mask.data.slice());
    for (let y = 0; y < mask.h; y++)
      for (let x = 0; x < mask.w; x++) {
        const own = was.has(x, y);
        const same = [
          [1, 0],
          [-1, 0],
          [0, 1],
          [0, -1],
        ].filter(([dx, dy]) => was.has(x + dx, y + dy, own) === own).length;
        if (same < 2) mask.set(x, y, own ? 0 : 1);
      }
  }
  return mask;
}

/**
 * `count` places in clumps round `centres` (`[x, y, spread]`), each at least `gap` tiles from the
 * others and from `taken`; `ok` says which cells may be used. Throws when there is no room.
 */
export function scatterClumps(count, centres, { gap, ok, random, taken = [] }) {
  const out = [];
  const bell = () => (random() + random() + random()) / 1.5 - 1;
  for (let tries = 0; out.length < count; tries++) {
    if (tries > 60000)
      throw new Error(`room for ${out.length} of ${count} round ${centres[0]}`);
    const [cx, cy, spread] = centres[out.length % centres.length];
    const wide = spread * (1 + tries / 20000);
    const x = Math.round(cx + bell() * wide);
    const y = Math.round(cy + bell() * wide);
    if (!ok(x, y)) continue;
    if ([...out, ...taken].some((p) => Math.hypot(p.x - x, p.y - y) < gap))
      continue;
    out.push({ x, y });
  }
  return out;
}

/** The cells a piece blocks, as `sceneryFoot` in `src/core/scenerymark.ts` counts them. */
export function footCells(art, x, y) {
  const piece = SCENERY_PIECES[art];
  if (!piece) throw new Error(`no scenery piece "${art}"`);
  const out = [];
  if (piece.footprint) {
    const [w, h] = piece.footprint;
    const x0 = x - Math.floor((w - 1) / 2);
    for (let cy = y - h + 1; cy <= y; cy++)
      for (let cx = x0; cx < x0 + w; cx++) out.push([cx, cy]);
  }
  return out;
}

export class MapFile {
  constructor(id, json) {
    Object.assign(this, { id, json, w: json.width, h: json.height });
  }
  layer(name) {
    const l = this.json.layers.find((l) => l.name === name);
    if (!l) throw new Error(`${this.id} has no layer "${name}"`);
    return l;
  }
  prop(name) {
    return this.json.properties?.find((p) => p.name === name)?.value;
  }
  setProp(name, value) {
    this.json.properties = (this.json.properties ?? []).filter(
      (p) => p.name !== name,
    );
    const type =
      typeof value === "boolean"
        ? "bool"
        : typeof value === "number"
          ? "int"
          : "string";
    this.json.properties.push({ name, type, value });
  }
  get(layer, x, y) {
    return x < 0 || y < 0 || x >= this.w || y >= this.h
      ? undefined
      : this.layer(layer).data[y * this.w + x];
  }
  set(layer, x, y, v) {
    if (x >= 0 && y >= 0 && x < this.w && y < this.h)
      this.layer(layer).data[y * this.w + x] = v;
  }
  /** Set every cell of a mask on a tile layer. */
  fill(layer, mask, v) {
    mask.each((x, y) => this.set(layer, x, y, v));
  }
  mask(test = () => false) {
    const m = new Mask(this.w, this.h);
    for (let y = 0; y < this.h; y++)
      for (let x = 0; x < this.w; x++) if (test(x, y)) m.set(x, y);
    return m;
  }
  /** The objects of a class, on one layer or on every one, as `{ o, layer, x, y }` in tiles. */
  objects(cls, layerName) {
    return this.json.layers
      .filter((l) => l.objects && (!layerName || l.name === layerName))
      .flatMap((l) =>
        l.objects
          .filter((o) => (o.class || o.type) === cls)
          .map((o) => ({
            o,
            layer: l.name,
            x: Math.floor(o.x / TS),
            y: Math.floor(o.y / TS),
          })),
      );
  }
  /** Move a point marker to a tile, keeping its id and everything else. */
  move(o, x, y) {
    o.x = x * TS + TS / 2;
    o.y = y * TS + TS / 2;
  }
  remove(layerName, test) {
    const l = this.layer(layerName);
    l.objects = l.objects.filter((o) => !test(o));
  }
  /** Add a point marker of a class with plain properties. */
  add(cls, x, y, props = {}, layerName = "markers", name = cls) {
    const o = {
      id: this.json.nextobjectid++,
      name,
      class: cls,
      type: cls,
      x: x * TS + TS / 2,
      y: y * TS + TS / 2,
      width: 0,
      height: 0,
      rotation: 0,
      visible: true,
      point: true,
      properties: Object.entries(props).map(([k, value]) => ({
        name: k,
        type:
          typeof value === "boolean"
            ? "bool"
            : typeof value === "number"
              ? "int"
              : "string",
        value,
      })),
    };
    this.layer(layerName).objects.push(o);
    return o;
  }
  /** Put a scenery piece down: its marker, and its footprint into `collision`. */
  scenery(
    art,
    x,
    y,
    { flip = false, layer = "markers", block = "collision" } = {},
  ) {
    for (const [cx, cy] of footCells(art, x, y)) this.set(block, cx, cy, 1);
    return this.add(
      "scenery",
      x,
      y,
      { art, ...(flip ? { flip: true } : {}) },
      layer,
      art,
    );
  }
  /** Take a scenery marker off again and open its footprint. */
  clearScenery(o, { layer = "markers", block = "collision" } = {}) {
    const art = o.properties.find((p) => p.name === "art").value;
    for (const [cx, cy] of footCells(
      art,
      Math.floor(o.x / TS),
      Math.floor(o.y / TS),
    ))
      this.set(block, cx, cy, 0);
    this.remove(layer, (q) => q === o);
  }
  /** Whether a cell blocks on an ordinary day: `when` layers do not count, `unless` layers do. */
  blocked(x, y) {
    if (x < 0 || y < 0 || x >= this.w || y >= this.h) return true;
    return this.json.layers.some(
      (l) =>
        l.name.startsWith("collision") &&
        !l.properties?.some((p) => p.name === "when") &&
        l.data[y * this.w + x] !== 0,
    );
  }
  /**
   * Write the reshaped map. Its `layoutRev` goes up by one, so that an old save is brought over to
   * the new layout on load (`src/core/relayout.ts`). `sameRev` keeps it, for a second pass over a
   * layout that no player has seen yet.
   */
  async save({ sameRev = false } = {}) {
    if (!sameRev) this.setProp("layoutRev", (this.prop("layoutRev") ?? 1) + 1);
    const file = mapPath(this.id);
    const text = await formatMap(this.json, file);
    writeFileSync(file, text);
  }
}

/** The file's own look: objects one property a line, tile rows filled to the width. */
export async function formatMap(json, file) {
  return prettier.format(JSON.stringify(json, null, 2), {
    ...(await prettier.resolveConfig(file)),
    filepath: file,
  });
}

export const loadMap = (id) =>
  new MapFile(id, JSON.parse(readFileSync(mapPath(id), "utf8")));

/** The cells walked to from a tile; trees past the seed stage stand in the way. */
export function flood(map, [sx, sy], { trees = true, solid } = {}) {
  const shut = solid ?? map.mask((x, y) => map.blocked(x, y));
  const wall = new Mask(map.w, map.h, shut.data.slice());
  if (trees)
    for (const { o, x, y } of map.objects("tree"))
      if (o.properties?.find((p) => p.name === "stage")?.value !== 1)
        wall.set(x, y);
  const seen = new Mask(map.w, map.h);
  if (wall.has(sx, sy, 1)) return seen;
  const queue = [[sx, sy]];
  seen.set(sx, sy);
  for (let i = 0; i < queue.length; i++)
    for (const [dx, dy] of [
      [1, 0],
      [-1, 0],
      [0, 1],
      [0, -1],
    ]) {
      const [x, y] = [queue[i][0] + dx, queue[i][1] + dy];
      if (wall.has(x, y, 1) || seen.has(x, y)) continue;
      seen.set(x, y);
      queue.push([x, y]);
    }
  return seen;
}

const MARKS = {
  tree: "T",
  rock: "r",
  twig: "i",
  weed: "w",
  forage: "f",
  service: "$",
  entry: "E",
  log: "L",
  scenery: "o",
};

/** The map as text, one sign a tile, with rulers. `~` water, `:` path, `t` woods, `#` wall. */
export function ascii(map, [x0, y0, x1, y1] = [0, 0, map.w - 1, map.h - 1]) {
  const marks = new Map();
  for (const [cls, ch] of Object.entries(MARKS))
    for (const { o, x, y } of map.objects(cls)) {
      const small = o.properties?.some((p) => p.name === "cosmetic");
      marks.set(`${x},${y}`, small ? "Y" : ch);
    }
  let ruler = "    ";
  for (let x = x0; x <= x1; x++)
    ruler += x % 10 === 0 ? String(x / 10).slice(-1) : " ";
  const rows = [ruler];
  for (let y = y0; y <= y1; y++) {
    let row = `${String(y).padStart(3)} `;
    for (let x = x0; x <= x1; x++) {
      const g = map.get("ground", x, y);
      const o = map.get("objects", x, y);
      row +=
        marks.get(`${x},${y}`) ??
        (g === GROUND.water
          ? "~"
          : o === OBJECT.wall
            ? "#"
            : o === OBJECT.tree
              ? "t"
              : o
                ? "H"
                : map.blocked(x, y)
                  ? "x"
                  : g === GROUND.path
                    ? ":"
                    : g === GROUND.earth
                      ? "+"
                      : " ");
    }
    rows.push(row);
  }
  return rows.join("\n");
}
