// The delta's third pass (note 147, R4): the independent review's fixes. The launch line of Lamplight
// Evening takes in the sand that runs on to row 52, and the lamp by the elf's cottage stands along the
// path instead of on the lamp painted into the cottage.
//
// A ONE TIME RECORD: `delta.json` is the source (ADR 0014). It refuses to run again.
// Run: node scripts/maps/reshape-delta-3.mjs
import { loadMap } from "./reshape-lib.mjs";

const map = loadMap("delta");
const lamp = map.objects("scenery").find((s) => s.x === 77 && s.y === 28);
if (!lamp) {
  console.error("The third pass is done already: edit delta.json itself.");
  process.exit(1);
}
map.clearScenery(lamp.o);
if (map.blocked(73, 28)) throw new Error("no room for the lamp at 73,28");
map.scenery("cove-lantern", 73, 28);

const line = map
  .layer("markers-lamplight-evening")
  .objects.concat(map.layer("markers").objects)
  .find((o) => o.name === "launch-line");
Object.assign(line, { x: 67 * 16, y: 51 * 16, width: 13 * 16, height: 32 });

await map.save({ sameRev: true });
