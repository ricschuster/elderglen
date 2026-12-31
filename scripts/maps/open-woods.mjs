// The thick woods can be chopped (note 165): every tree of a wild map's woods becomes a real tree,
// save those in the outer band along the edge. A marker of the drawn tree's kind goes where each
// inner wood tree was drawn (`pickWoodTrees`), the wall cells inside the band are opened, and the
// hidden layer `woods-open` records them, so the painter draws the band as before and old saves get
// the new trees (`src/core/relayout.ts`). One script for every map; it refuses a map done already.
// `layoutRev` stays. Run: node scripts/maps/open-woods.mjs forest [mountain ...]
import { pickWoodTrees, cellRand } from "../../src/core/edgewoods.ts";
import { woodMasses } from "../../src/core/woodmass.ts";
import { OBJECT, loadMap } from "./reshape-lib.mjs";

/** The wall left along the map's edge, in tiles. */
const BAND = 4;

/** Each map's kind weights (`woodWeightsOf`) and the cells that stay wall as a barrier. */
const MAPS = {
  forest: { keep: [] },
  mountain: {
    weights: [
      ["pine", 6],
      ["yew", 3],
      ["birch", 1],
    ],
    keep: [],
  },
  // The lake round the fisher's hut stays as the owner approved it, its woods with it.
  delta: { keep: [[39, 30, 53, 41]] },
};

/** A drawn tree's marker kind. No map places mahogany (note 36), so a yew is a pine. */
const KIND = { oak: "oak", birch: "maple", pine: "pine", yew: "pine" };

async function open(id) {
  const spec = MAPS[id];
  if (!spec) throw new Error(`no woods to open on "${id}"`);
  const map = loadMap(id);
  if (map.json.layers.some((l) => l.name === "woods-open")) {
    console.error(`${id} is done already: edit ${id}.json itself.`);
    process.exit(1);
  }
  const { w, h } = map;
  const tree = (x, y) => map.get("objects", x, y) === OBJECT.tree;
  const mass = woodMasses(w, h, tree);
  const isWood = (x, y) => mass[y * w + x] === 1;
  const keep = new Set();
  for (const [x0, y0, x1, y1] of spec.keep)
    for (let y = y0; y <= y1; y++)
      for (let x = x0; x <= x1; x++) keep.add(`${x},${y}`);
  const inner = (x, y) =>
    Math.min(x, y, w - 1 - x, h - 1 - y) >= BAND &&
    isWood(x, y) &&
    !keep.has(`${x},${y}`);
  const picks = pickWoodTrees(w, h, isWood, cellRand, 4, spec.weights);
  const record = new Array(w * h).fill(0);
  let cells = 0;
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      if (!inner(x, y)) continue;
      map.set("objects", x, y, 0);
      map.set("collision", x, y, 0);
      record[y * w + x] = 1;
      cells++;
    }
  let trees = 0;
  for (const t of picks) {
    if (!record[t.y * w + t.x]) continue;
    map.add("tree", t.x, t.y, { stage: 5, kind: KIND[t.kind] });
    trees++;
  }
  map.json.layers.push({
    data: record,
    height: h,
    id: map.json.nextlayerid++,
    name: "woods-open",
    opacity: 1,
    type: "tilelayer",
    visible: false,
    width: w,
    x: 0,
    y: 0,
  });
  await map.save({ sameRev: true });
  const band = picks.length - trees;
  console.log(`${id}: ${trees} trees, ${cells} cells opened, ${band} stay`);
}

for (const id of process.argv.slice(2)) await open(id);
