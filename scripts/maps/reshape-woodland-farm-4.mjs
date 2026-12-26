// The Woodland farm, fourth pass (note 147, W2b): the oak that stood before Dilly and the pet on the first
// morning moves out of the way,
// clear of the coop, barn and stable sites. A new game only: an old save keeps its own trees.
// A ONE TIME RECORD: `farm-woodland.json` is the source (ADR 0014).
//   node scripts/maps/reshape-woodland-farm-4.mjs
import { loadMap } from "./reshape-lib.mjs";

const map = loadMap("farm-woodland");
const [FROM, TO] = [
  [11, 10],
  [31, 15],
];
const oak = map.objects("tree").find((t) => t.x === FROM[0] && t.y === FROM[1]);
if (!oak) throw new Error("Done already: edit farm-woodland.json itself.");
if (
  map.blocked(...TO) ||
  map.get("ground", ...TO) !== map.get("ground", ...FROM) ||
  map.objects("tree").some((t) => t.x === TO[0] && t.y === TO[1])
)
  throw new Error("in use");
map.move(oak.o, ...TO);
await map.save({ sameRev: true });
