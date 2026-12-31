// The delta's fifth pass (note 138, "The lake goes round the hut", owner 2026-12-31): the lake comes
// round the back and right side of the fisher's hut, which now stands out in it on its burrow's own
// islet. The door, the steps, the path and every heart event mark stay where they are. The fisher's
// boat lies at the mooring post, and the walkable spot behind the hut goes.
//
// A ONE TIME RECORD: `delta.json` is the source (ADR 0014). It refuses to run again. `layoutRev`
// stays, as in the fourth pass. Run: node scripts/maps/reshape-delta-5.mjs
import { GROUND, loadMap } from "./reshape-lib.mjs";

const map = loadMap("delta");
if (map.get("ground", 41, 33) === GROUND.water) {
  console.error("The fifth pass is done already: edit delta.json itself.");
  process.exit(1);
}

// The new water, one [row, first column, last column] a run. The east shore bulges and draws in.
const WATER = [
  [31, 50, 50],
  [32, 48, 50],
  [33, 39, 51],
  [34, 39, 50],
  [35, 39, 50],
  [36, 39, 50],
  [37, 39, 50],
  [38, 39, 50],
  [39, 49, 50],
];
for (const [y, x0, x1] of WATER)
  for (let x = x0; x <= x1; x++) {
    map.set("ground", x, y, GROUND.water);
    map.set("collision", x, y, 1);
  }

/** The marker of a class and name at one tile. */
const at = (cls, x, y, name) => {
  const found = map
    .objects(cls)
    .find((m) => m.x === x && m.y === y && (!name || m.o.name === name));
  if (!found) throw new Error(`no ${cls} at ${x},${y}`);
  return found;
};
// Nobody can walk behind the hut any more.
map.remove("markers", (o) => o.name === "behind-fisher");
// The reeds of the old north shore would stand in open water behind the burrow.
for (const [x, y] of [
  [43, 32],
  [45, 32],
  [46, 32],
  [47, 32],
]) {
  const gone = at("scenery", x, y).o;
  map.remove("markers", (o) => o === gone);
}
map.move(at("scenery", 50, 33, "foxglove").o, 52, 32);
// Reeds along the new shore and close in by the islet.
map.scenery("reeds-a", 50, 34, { flip: true });
map.scenery("reeds-c", 50, 38);
map.scenery("reeds-a", 50, 36);
map.scenery("reeds-b", 40, 34, { flip: true });
map.scenery("rowboat-moored", 36, 40);

await map.save({ sameRev: true });
