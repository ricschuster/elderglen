// The Mountain's third pass (note 147, R3): the independent review's fixes. The cart waits at its own
// stop, a bit of road leaves the plank bridge's east end, and a lantern lights the village end.
//
// A ONE TIME RECORD: `mountain.json` is the source (ADR 0014). It refuses to run again.
// Run: node scripts/maps/reshape-mountain-3.mjs
import { GROUND, loadMap } from "./reshape-lib.mjs";

const map = loadMap("mountain");
const at = (x, y) =>
  map.objects("scenery").filter((s) => s.x === x && s.y === y);
if (at(66, 12).length) {
  console.error("The third pass is done already: edit mountain.json itself.");
  process.exit(1);
}

// The rails came out of the mine and ran east, with the cart at their end: now they run west, to the stop.
for (let x = 68; x <= 74; x++)
  for (const { o } of at(x, 12)) map.clearScenery(o);
map.scenery("rail-bend-up", 68, 12, { flip: true });
map.scenery("rail-across", 67, 12);
map.scenery("rail-across", 66, 12);
map.scenery("rail-buffer", 65, 12, { flip: true });
map.scenery("mine-cart", 66, 12);

for (let y = 46; y <= 48; y++) {
  map.set("ground", 79, y, GROUND.earth);
  map.set("paths", 79, y, 1);
}
map.scenery("pit-lantern", 44, 65);

await map.save({ sameRev: true });
