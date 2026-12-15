// W3 look: a Brimmer room with windows at 10:00 and 22:00 winter (note 136 W3).
//   BASE_URL=http://localhost:5173/ node scripts/playtest/w3-look.mjs
// Writes art-source/build/review/w3-day-night.png (two panels, cropped to the room).
import fs from "node:fs";
import { launch, sleepMs } from "./lib.mjs";

const out = process.argv[2] ?? "art-source/build/review";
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
await setup({
  map: "smithy",
  minutes: 600,
  season: "winter",
  weather: "sunny",
});
await sleepMs(3000);
const info = await p.evaluate(() => {
  const m = window.__game.scene;
  if (m.isActive("name-horse")) m.stop("name-horse");
  m.resume("farm");
  const sc = m.getScene("farm");
  return {
    map: sc.mapId,
    patches: sc.windowPatches.length,
    nights: sc.windowNights.length,
  };
});
console.log(JSON.stringify(info));
const move = () =>
  p.evaluate(() => {
    const sc = window.__game.scene.getScene("farm");
    sc.pos.x = 15 * 16;
    sc.pos.y = 5 * 16;
  });
await move();
await sleepMs(800);
const clip = { x: 240, y: 0, width: 800, height: 400 };
await sleepMs(800);
await p.screenshot({ path: `${out}/w3-day.png`, clip });
await setup({ minutes: 1320 });
await sleepMs(3000);
await move();
await sleepMs(800);
await p.screenshot({ path: `${out}/w3-night.png`, clip });
await b.close();
