// DRAFT ONLY (ADR 0014). A one-off re-spacing of the Standard farm's pine stand (note
// 119, step 10.5). It was run on 2026-12-02; the committed src/content/maps/farm.json is
// the source from then on, and a re-run would thin the stand again from its new layout
// (so run it once). The same seed on the same map gives the same stand.
//
// The stand (step 5, `zone-farm-markers.mjs`) was a near solid block of crowns: trunks
// on a staggered grid 2 apart, and our pine crowns are about 3 tiles wide, so each row's
// crowns hid the row above. As Stardew, it becomes almost all conifers, trunks staggered
// about 2 tiles apart, with large stumps and fallen logs between. Judged by eye for our
// wider crowns: no other grown tree in the same row or the next (dy 0 or 1) within 2
// tiles across, and none two rows away (dy 2) within 1 tile across. So every trunk shows
// below the crown in front of it and some ground shows between crowns; three rows apart
// any offset is fine. The 8 direction rule (note 119) holds as a part of this.
//
// The stand is the two ellipses the step 5 zones were bent from (no noise, a little
// larger), west of x 27. In it the script removes every pine tree (grown and young) and
// every `stump` marker (on the farm maps a `stump` is a large stump, copper axe, 2
// Hardwood). It keeps every other marker, and other clutter in the stand (rocks, twigs,
// weeds, the odd oak or birch from the open ground) stays where it is unless a new log
// or stump covers it, when it moves to a free stand tile (so counts are kept).
//
// Then, on the same usable tiles as step 5 (soil, no collision, water, path or object
// tile, clear of doors, exits, services, forage, the yard and building sites, and not
// beside water): grown pines by dart throwing in a shuffled order; massive logs and
// large stumps, both 2 by 2 (Stardew's size), each in a free 2 by 2 block of usable
// tiles with a free ring of 1 tile from other logs and stumps; then young pines to keep
// the wood about the same. A log is four `log` markers, one per tile, sharing one world
// flag (`farm-log-<n>`), as the Forest's log is two: it blocks its whole block, one chop
// with a steel axe clears it and gives 8 Hardwood once. A large stump is one `stump`
// marker on the top left tile of its block, the block's other three tiles kept clear
// (the rules know a 1 tile large stump; note 119 step 10, item 7 draws it 2 by 2).
//
// Run once: node scripts/drafts/pine-stand.mjs && npx prettier --write src/content/maps/farm.json
// DRY=1 prints the counts and an ASCII map of the stand and writes nothing.
import { readFileSync, writeFileSync } from "node:fs";

const OUT = "src/content/maps/farm.json";
const DRY = process.env.DRY === "1";
const T = 16;
const map = JSON.parse(readFileSync(OUT, "utf8"));
const W = map.width;
const H = map.height;
const layer = (n) => map.layers.find((l) => l.name === n);
const ground = layer("ground").data;
const objects = layer("objects").data;
const collision = layer("collision").data;
const soil = layer("soil").data;
const paths = layer("paths").data;
const markersLayer = layer("markers");
const WATER = 4;
const idx = (x, y) => y * W + x;

let seed = 11911;
const rnd = () =>
  (seed = (seed * 1664525 + 1013904223) % 4294967296) / 4294967296;
const shuffle = (a) => {
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rnd() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
};

// ---- how many of each, placeholders (note 119 step 10.5)
const LOGS = 6;
const LARGE_STUMPS = 14;
const YOUNG = 26;

// ---- which tiles may take clutter: as zone-farm-markers.mjs
const CLUTTER = new Set(["tree", "stump", "rock", "twig", "weed", "log"]);
const all = markersLayer.objects;
const fixed = all.filter((o) => !CLUTTER.has(o.type));
const blocked = new Set();
const rect = (x0, y0, w, h, m = 0) => {
  for (let y = y0 - m; y < y0 + h + m; y++)
    for (let x = x0 - m; x < x0 + w + m; x++) blocked.add(idx(x, y));
};
for (const o of fixed) {
  const x = o.x / T;
  const y = o.y / T;
  if (o.type === "entry" || o.type === "service") rect(x, y, 1, 1, 2);
  else if (o.type === "exit") rect(x, y, o.width / T, o.height / T, 2);
  else if (o.type === "forage") rect(x, y, 1, 1, 1);
}
rect(58, 7, 9, 8, 1);
rect(56, 6, 22, 12);
rect(60, 19, 4, 3);
rect(24, 10, 6, 6, 1);
rect(52, 20, 6, 5, 1);
rect(60, 20, 7, 6, 1);
rect(52, 27, 3, 5, 1);
rect(60, 27, 4, 3, 1);
rect(50, 18, 5, 6);
const nearWater = (x, y) => {
  for (let dy = -1; dy <= 1; dy++)
    for (let dx = -1; dx <= 1; dx++) {
      const nx = x + dx;
      const ny = y + dy;
      if (
        nx >= 0 &&
        ny >= 0 &&
        nx < W &&
        ny < H &&
        ground[idx(nx, ny)] === WATER
      )
        return true;
    }
  return false;
};
const usable = (x, y) => {
  if (x < 3 || x > 76 || y < 8 || y > 60) return false;
  const i = idx(x, y);
  return (
    soil[i] !== 0 &&
    collision[i] === 0 &&
    objects[i] === 0 &&
    paths[i] === 0 &&
    ground[i] !== WATER &&
    !blocked.has(i) &&
    !nearWater(x, y)
  );
};

// ---- the stand
const inStand = (x, y) =>
  x <= 26 &&
  (((x - 12) / 10) ** 2 + ((y - 40) / 15) ** 2 < 1.15 ||
    ((x - 20) / 7) ** 2 + ((y - 55) / 5) ** 2 < 1.15);
const at = (o) => ({ x: o.x / T, y: o.y / T });
const props = (o) =>
  Object.fromEntries((o.properties ?? []).map((q) => [q.name, q.value]));
const isPine = (o) => o.type === "tree" && props(o).kind === "pine";
const removed = all.filter((o) => {
  const { x, y } = at(o);
  return inStand(x, y) && (isPine(o) || o.type === "stump");
});
const removedSet = new Set(removed);
let rest = all.filter((o) => !removedSet.has(o));

// ---- the counts and wood, before
const tally = (list) => {
  const c = { grown: 0, young4: 0, young3: 0, largeStumps: 0, logs: 0 };
  const flags = new Set();
  for (const o of list) {
    if (o.type === "tree") {
      const s = props(o).stage ?? 5;
      if (s === 5) c.grown++;
      else if (s === 4) c.young4++;
      else c.young3++;
    } else if (o.type === "stump") c.largeStumps++;
    else if (o.type === "log") flags.add(props(o).flag);
  }
  c.logs = flags.size;
  // At foraging level 0: a grown tree 12 wood and its stump 4 to 9 (6.5), a stage 4
  // young tree 4, a stage 3 one none; a large stump 2 Hardwood, a log 8.
  c.wood = Math.round(c.grown * 18.5 + c.young4 * 4);
  c.hardwood = c.largeStumps * 2 + c.logs * 8;
  return c;
};
const before = tally(all);
const standBefore = tally(removed);

// ---- placing
const taken = new Map(); // tile index -> marker
const grown = new Set();
for (const o of rest) {
  const { x, y } = at(o);
  if (!CLUTTER.has(o.type)) continue;
  taken.set(idx(x, y), o);
  if (o.type === "tree" && (props(o).stage ?? 5) === 5) grown.add(idx(x, y));
}
const reserved = new Set(); // footprint tiles of logs and large stumps
const ring = new Set(); // footprints and a 1 tile ring round them
const tiles = [];
for (let y = 0; y < H; y++)
  for (let x = 0; x < W; x++)
    if (inStand(x, y) && usable(x, y)) tiles.push({ x, y });

const crowded = (x, y) => {
  for (const g of grown) {
    const dx = Math.abs((g % W) - x);
    const dy = Math.abs(Math.floor(g / W) - y);
    if ((dy <= 1 && dx <= 2) || (dy === 2 && dx <= 1)) return true;
  }
  return false;
};
let nextId = map.nextobjectid;
const prop = (name, value) => ({
  name,
  type: typeof value === "number" ? "int" : "string",
  value,
});
const added = [];
const make = (type, x, y, p = []) => {
  const o = {
    id: nextId++,
    name: type,
    type,
    x: x * T,
    y: y * T,
    width: 0,
    height: 0,
    rotation: 0,
    visible: true,
    ...(p.length ? { properties: p } : {}),
  };
  added.push(o);
  return o;
};

let placedGrown = 0;
for (const t of shuffle([...tiles])) {
  const i = idx(t.x, t.y);
  if (taken.has(i) || crowded(t.x, t.y)) continue;
  taken.set(
    i,
    make("tree", t.x, t.y, [prop("stage", 5), prop("kind", "pine")]),
  );
  grown.add(i);
  placedGrown++;
}

// A 2 by 2 block from its top left tile: every tile usable and in the stand, no grown
// tree, log or stump on it (rocks, twigs, weeds and young trees move off), and no
// other block within 1 tile.
const block = (x, y) => [
  [x, y],
  [x + 1, y],
  [x, y + 1],
  [x + 1, y + 1],
];
const blockFree = (x, y) =>
  block(x, y).every(([bx, by]) => {
    const i = idx(bx, by);
    const o = taken.get(i);
    return (
      inStand(bx, by) &&
      usable(bx, by) &&
      !ring.has(i) &&
      !(o && (o.type === "tree" || o.type === "stump" || o.type === "log"))
    );
  });
const bumped = [];
const claim = (x, y) => {
  for (const [bx, by] of block(x, y)) {
    const i = idx(bx, by);
    const o = taken.get(i);
    if (o) {
      bumped.push(o);
      taken.delete(i);
    }
    reserved.add(i);
  }
  for (let dy = -1; dy <= 2; dy++)
    for (let dx = -1; dx <= 2; dx++) ring.add(idx(x + dx, y + dy));
};
const placeBlocks = (n, put) => {
  let placed = 0;
  for (const t of shuffle([...tiles])) {
    if (placed >= n) break;
    if (!blockFree(t.x, t.y)) continue;
    claim(t.x, t.y);
    put(t.x, t.y, placed);
    placed++;
  }
  return placed;
};
const placedLogs = placeBlocks(LOGS, (x, y, n) => {
  const flag = `farm-log-${n + 1}`;
  for (const [bx, by] of block(x, y))
    taken.set(idx(bx, by), make("log", bx, by, [prop("flag", flag)]));
});
const placedLarge = placeBlocks(LARGE_STUMPS, (x, y) => {
  taken.set(idx(x, y), make("stump", x, y));
});

// Bumped clutter moves to a free stand tile, off every block; a bumped rule marker is
// an error.
const freeTile = () =>
  shuffle(
    tiles.filter(
      (t) => !taken.has(idx(t.x, t.y)) && !reserved.has(idx(t.x, t.y)),
    ),
  );
const moved = [];
{
  const pool = freeTile();
  for (const o of bumped) {
    const t = pool.pop();
    if (!t) throw new Error("no free tile for a bumped marker");
    if (o.type === "tree" && (props(o).stage ?? 5) === 5)
      throw new Error("a grown tree was bumped");
    o.x = t.x * T;
    o.y = t.y * T;
    taken.set(idx(t.x, t.y), o);
    moved.push(o.type);
  }
}

let placedYoung = 0;
for (const t of freeTile()) {
  if (placedYoung >= YOUNG) break;
  const i = idx(t.x, t.y);
  if (taken.has(i) || reserved.has(i)) continue;
  taken.set(
    i,
    make("tree", t.x, t.y, [
      prop("stage", rnd() < 0.7 ? 4 : 3),
      prop("kind", "pine"),
    ]),
  );
  placedYoung++;
}

// ---- checks
const out = [...rest, ...added];
const seen = new Map();
for (const o of out) {
  if (!CLUTTER.has(o.type)) continue;
  const { x, y } = at(o);
  const k = idx(x, y);
  if (seen.has(k)) throw new Error(`two markers on ${x},${y}`);
  seen.set(k, o);
  if (added.includes(o) && !usable(x, y)) throw new Error(`bad tile ${x},${y}`);
  if (reserved.has(k) && o.type !== "log" && o.type !== "stump")
    throw new Error(`${o.type} on a block at ${x},${y}`);
}
for (const g of grown) {
  const x = g % W;
  const y = Math.floor(g / W);
  for (let dy = -1; dy <= 1; dy++)
    for (let dx = -1; dx <= 1; dx++)
      if ((dx || dy) && grown.has(idx(x + dx, y + dy)))
        throw new Error(`grown trees touch at ${x},${y}`);
}

const after = tally(out);
const standAfter = tally(out.filter((o) => inStand(at(o).x, at(o).y)));
const standBeforeAll = tally(all.filter((o) => inStand(at(o).x, at(o).y)));
console.log({
  standTiles: tiles.length,
  removed: removed.length,
  placedGrown,
  placedLogs,
  placedLarge,
  placedYoung,
  moved,
  standBefore: standBeforeAll,
  standAfter,
  removedFromStand: standBefore,
  before,
  after,
});

if (DRY) {
  const grid = [];
  for (let y = 0; y < H; y++)
    grid.push(
      Array.from({ length: W }, (_, x) =>
        ground[idx(x, y)] === WATER
          ? "~"
          : collision[idx(x, y)]
            ? "#"
            : inStand(x, y)
              ? "."
              : ",",
      ),
    );
  for (const o of out) {
    const { x, y } = at(o);
    const p = props(o);
    const ch =
      o.type === "tree"
        ? (p.stage ?? 5) === 5
          ? p.kind === "pine"
            ? "P"
            : "O"
          : "y"
        : o.type === "stump"
          ? "S"
          : o.type === "log"
            ? "L"
            : o.type === "rock"
              ? "r"
              : o.type === "twig"
                ? "t"
                : o.type === "weed"
                  ? "w"
                  : "E";
    if (grid[y]?.[x] !== undefined) grid[y][x] = ch;
  }
  for (let y = 22; y <= 62; y++)
    console.log(String(y).padStart(2) + " " + grid[y].slice(0, 32).join(""));
} else {
  markersLayer.objects = out;
  map.nextobjectid = nextId;
  writeFileSync(OUT, JSON.stringify(map, null, 2) + "\n");
}
