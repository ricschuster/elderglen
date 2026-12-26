// Four lanterns in the Forest (note 147, W2b): the farmstead's door and lane, and the main crossing.
// The rest of the Forest stays dark. A ONE TIME RECORD: `forest.json` is the source (ADR 0014).
//   node scripts/maps/lanterns-forest.mjs
import { loadMap } from "./reshape-lib.mjs";

const map = loadMap("forest");
for (const [x, y, flip] of [
  [88, 24, false],
  [95, 31, true],
  [73, 66, false],
  [68, 70, false],
]) {
  if (
    map.blocked(x, y) ||
    map.get("objects", x, y) ||
    map.get("paths", x, y) ||
    ["scenery", "tree", "rock", "forage", "litter"].some((c) =>
      map.objects(c).some((o) => o.x === x && o.y === y),
    )
  )
    throw new Error(`in use: ${x},${y}`);
  map.scenery("cove-lantern", x, y, { flip });
}
await map.save({ sameRev: true });
