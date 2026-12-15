// L1 look: a Brimmer house with built-in wall lamps at 12:00 and 21:00 (note 136 V5 ruling 4).
//   BASE_URL=http://localhost:5173/ node scripts/playtest/l1-look.mjs [map]
// Writes art-source/build/review/l1-lamps.png (two panels, game view only).
import fs from "node:fs";
import { launch, sleepMs } from "./lib.mjs";

const map = process.argv[2] ?? "general-store";
const out = "art-source/build/review";
fs.mkdirSync(out, { recursive: true });
const { b, p } = await launch({
  fresh: true,
  context: { viewport: { width: 1280, height: 720 } },
});
for (let i = 0; i < 40; i++) {
  if (
    await p.evaluate(() =>
      window.__game?.scene.getScenes(true).some((s) => s.scene.key === "farm"),
    )
  )
    break;
  await p.keyboard.press("Enter");
  await sleepMs(300);
}
await sleepMs(800);
const setup = (patch) =>
  p.evaluate(async (patch) => {
    window.__game.registry.set("worldZoom", 100);
    window.farmState(patch);
  }, patch);
const shot = async (minutes, name) => {
  await setup({ map, minutes, season: "winter", weather: "sunny" });
  await sleepMs(3000);
  await p.evaluate(() => {
    const m = window.__game.scene;
    if (m.isActive("name-horse")) m.stop("name-horse");
    m.resume("farm");
    const sc = m.getScene("farm");
    const ts = sc.map.tileSize;
    sc.pos.x = 13 * ts;
    sc.pos.y = 15.5 * ts;
    sc.cameras.main.centerOn(sc.pos.x, sc.pos.y);
    sc.render();
  });
  await sleepMs(1200);
  await p.screenshot({ path: `${out}/${name}` });
};
await shot(720, "l1-day.png");
await shot(1260, "l1-night.png");
await b.close();
