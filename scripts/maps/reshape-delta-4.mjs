// The delta's fourth pass (note 138, owner 2026-12-31): the marsh lake comes to the fisher's hut. Its
// east shore moves to the hut's left side and an inlet runs under the stilts to a rounded bank past
// the right end. The hut, its door, the steps' landing and every heart event mark stay where they are.
//
// A ONE TIME RECORD: `delta.json` is the source (ADR 0014). It refuses to run again. `layoutRev`
// stays: a rebuild would bring back felled trees, so `src/core/relayout.ts` only lifts the player's
// things off the new water. Run: node scripts/maps/reshape-delta-4.mjs
import { GROUND, OBJECT, loadMap } from "./reshape-lib.mjs";

const map = loadMap("delta");
if (map.get("ground", 41, 40) === GROUND.water) {
  console.error("The fourth pass is done already: edit delta.json itself.");
  process.exit(1);
}

// The new water, one [row, first column, last column] a run.
const WATER = [
  [34, 39, 39],
  [36, 39, 39],
  [37, 39, 39],
  [38, 39, 39],
  [39, 39, 48],
  [40, 39, 49],
  [41, 39, 42],
  [41, 46, 48],
];
// Where the steps cross: (39, 41) is on a heart event path and stays dry.
const DRY = new Set(["39,41"]);
for (const [y, x0, x1] of WATER)
  for (let x = x0; x <= x1; x++) {
    if (DRY.has(`${x},${y}`)) continue;
    map.set("ground", x, y, GROUND.water);
    // The hut's placeholder shell gives way on its front row: that row is real water for the rules.
    if (y >= 40 && map.get("objects", x, y) === OBJECT.wall)
      map.set("objects", x, y, 0);
    // The door's tile stays open: the steps cross the water there.
    if (!(x === 44 && y === 40)) map.set("collision", x, y, 1);
  }

/** Move the marker of a class at one tile to another. */
const move = (cls, [x, y], [nx, ny]) => {
  const at = map.objects(cls).find((m) => m.x === x && m.y === y);
  if (!at) throw new Error(`no ${cls} at ${x},${y}`);
  map.move(at.o, nx, ny);
};
move("rock", [40, 41], [39, 45]);
move("twig", [42, 41], [46, 45]);
move("scenery", [47, 41], [48, 43]);
// Reeds in the water at the two ends of the inlet.
map.scenery("reeds-a", 49, 40, { flip: true });
map.scenery("reeds-c", 39, 34);
map.scenery("reeds-b", 48, 41);

await map.save({ sameRev: true });
