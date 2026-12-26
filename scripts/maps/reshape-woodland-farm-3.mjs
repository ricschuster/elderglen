// The Woodland farm, third pass (note 147, F1): the cave's mouth three tiles west. At (36, 0) the clock
// on the screen covered it, for the camera stops at the map's corner.
//
// A ONE TIME RECORD: `farm-woodland.json` is the source (ADR 0014). It refuses to run again.
//   node scripts/maps/reshape-woodland-farm-3.mjs
import { GROUND, OBJECT, loadMap } from "./reshape-lib.mjs";

const map = loadMap("farm-woodland");
const FROM = 36;
const TO = 33;
const cave = map.objects("exit").find((e) => e.o.name === "cave");
if (cave.x !== FROM) {
  console.error("Done already: edit farm-woodland.json itself.");
  process.exit(1);
}
const door = map.get("objects", FROM, 0);
map.set("objects", FROM, 0, OBJECT.wall);
map.set("objects", TO, 0, door);
map.set("collision", FROM, 0, 1);
map.set("collision", TO, 0, 0);
map.set("ground", TO, 0, GROUND.grass);
cave.o.x = TO * 16;
map.move(map.objects("entry").find((e) => e.o.name === "from_cave").o, TO, 1);

// Two pines off the mouth and its road, onto the ground the old road crossed.
const trees = map.objects("tree");
for (const [from, to] of [
  [
    [33, 2],
    [36, 2],
  ],
  [
    [32, 1],
    [38, 1],
  ],
])
  map.move(trees.find((t) => t.x === from[0] && t.y === from[1]).o, ...to);
for (const [x, y] of [
  [36, 1],
  [36, 2],
  [36, 3],
])
  map.set("ground", x, y, GROUND.grass);
for (const [x, y] of [
  [33, 1],
  [34, 1],
  [33, 2],
  [34, 2],
  [32, 2],
])
  map.set("ground", x, y, GROUND.earth);
await map.save({ sameRev: true });
