// The last furniture art in the running game (note 154): every new piece and turn stood in the farm house by the
// game's own placing rule, by day and at night with the lamps on and the fireplace lit.
//   BASE_URL=http://localhost:5173/ node scripts/playtest/furniture-154-look.mjs   (about 30 seconds)
// Exit code 1 when a piece has no picture or no place, or on a page error.
// Writes art-source/build/review/furniture-154-game-{day,night}.png.
import { launch, sleepMs } from "./lib.mjs";

const OUT = "art-source/build/review/furniture-154-game";
const FLOOR = [
  ["market-fireplace"],
  ["frost-shelf"],
  ["workbench"],
  ["human-catalogue"],
  ["furniture-catalogue"],
  ["elf-catalogue"],
  ["dwarf-catalogue"],
  ["wizard-catalogue"],
  ["warm-rug"],
  ["fireside-chair", 0],
  ["fireside-chair", 1],
  ["fireside-chair", 2],
  ["fireside-chair", 3],
  ["harvest-bench", 0],
  ["harvest-bench", 1],
  ["harvest-bench", 2],
  ["harvest-bench", 3],
  ["sleigh-bench", 0],
  ["sleigh-bench", 1],
  ["sleigh-bench", 2],
  ["sleigh-bench", 3],
  ["gourd-lamp"],
  ["snow-lamp"],
  ["frost-glass-candle"],
  ["hay-bale-seat"],
  ["spinning-top"],
  ["shell-dish"],
  ["tide-bowl"],
  ["feather-jar"],
  ["poetry-book-stand"],
  ["steadfast-lamp"],
  ["green-glass-lantern"],
];
const WALL = [["winter-wreath"], ["pine-garland"], ["lantern-string"]];

const { b, p } = await launch({
  fresh: true,
  context: { viewport: { width: 1600, height: 1000 } },
});
const errors = [];
p.on("pageerror", (e) => errors.push(e.message));
let bad = [];
try {
  for (let i = 0; i < 40; i++) {
    if (
      await p.evaluate(() =>
        window.__game?.scene
          .getScenes(true)
          .some((s) => s.scene.key === "farm"),
      )
    )
      break;
    await p.keyboard.press("Enter");
    await sleepMs(300);
  }
  await sleepMs(800);
  await p.evaluate(() =>
    window.farmState({ map: "house", houseTier: 2, minutes: 660 }),
  );
  await sleepMs(1500);
  const r = await p.evaluate(
    async ([floor, wall]) => {
      const F = await import("/src/core/furniture.ts");
      const f = window.__game.scene.getScene("farm");
      const g = f.state;
      const fu = g.furniture;
      for (const q of [...fu.each("house")]) fu.removeRecord(q);
      const bad = [];
      const used = [];
      const box = { x0: 1e9, y0: 1e9, x1: 0, y1: 0 };
      const put = (id, rot = 0) => {
        const def = F.furnitureById(id);
        const own = `${id}-${rot === 3 ? 1 : rot}`;
        if (!f.textures.exists(own)) bad.push(`${own}: no picture`);
        if (def.light && !f.textures.exists(`${own}-lit`))
          bad.push(`${own}: no lit picture`);
        const [w, d] = F.footprintSize(def, rot);
        for (let y = 0; y < f.map.height; y++)
          for (let x = 0; x < f.map.width; x++) {
            // One free tile round each piece, two above for its height.
            const near = used.some(
              (u) =>
                x < u.x + u.w + 1 &&
                u.x < x + w + 1 &&
                (def.wall !== u.wall ||
                  (y < u.y + u.d + 1 && u.y < y + d + 1)) &&
                Math.abs(y - u.y) < 4,
            );
            if (near || !F.canStand(g, f.map, "house", x, y, id, rot)) continue;
            fu.add("house", x, y, id, rot);
            if (F.isHearth(id)) fu.pieceAt("house", x, y).lit = true;
            used.push({ x, y, w, d, wall: def.wall });
            box.x0 = Math.min(box.x0, x);
            box.y0 = Math.min(box.y0, y);
            box.x1 = Math.max(box.x1, x + w);
            box.y1 = Math.max(box.y1, y + d);
            return;
          }
        bad.push(`${id} turn ${rot}: no place`);
      };
      for (const [id, rot] of wall) put(id, rot);
      for (const [id, rot] of floor) put(id, rot);
      f.render();
      const cam = f.cameras.main;
      cam.stopFollow();
      cam.removeBounds();
      const w = (box.x1 - box.x0 + 2) * 16;
      const h = (box.y1 - box.y0 + 4) * 16;
      cam.setZoom(Math.min(cam.width / w, cam.height / h));
      cam.centerOn(
        ((box.x0 + box.x1) / 2) * 16,
        ((box.y0 + box.y1) / 2 - 1) * 16,
      );
      return { bad, box, zoom: cam.zoom, placed: used.length };
    },
    [FLOOR, WALL],
  );
  bad = r.bad;
  await sleepMs(900);
  await p.screenshot({ path: `${OUT}-day.png` });
  await p.evaluate(() => {
    const f = window.__game.scene.getScene("farm");
    f.state.day.clock.minutes = 1260;
    f.render();
  });
  await sleepMs(1500);
  await p.screenshot({ path: `${OUT}-night.png` });
  console.log(JSON.stringify(r));
} finally {
  await b.close();
}
for (const e of [...bad, ...errors]) console.log("FAULT", e);
console.log(
  bad.length + errors.length ? "furniture-154: FAULTS" : "furniture-154: ok",
);
process.exit(bad.length + errors.length ? 1 : 0);
