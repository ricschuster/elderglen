// N2 look: the cottage at 10:00 (window patch) and 21:00 winter (lamp pool, lit hearth, no patch).
//   BASE_URL=http://localhost:5199/ node scripts/playtest/n2-look.mjs
// Writes art-source/build/review/n2-indoors.png (two panels, game view only).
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
  map: "house",
  houseTier: 2,
  minutes: 600,
  season: "winter",
  weather: "sunny",
});
await sleepMs(3000);
// Find the floor around the player, then stand a window on the wall above it, a lamp and a hearth.
const info = await p.evaluate(() => {
  const m = window.__game.scene;
  if (m.isActive("name-horse")) m.stop("name-horse");
  m.resume("farm");
  const sc = m.getScene("farm");
  const ts = sc.map.tileSize;
  const px = Math.floor(sc.pos.x / ts);
  const py = Math.floor((sc.pos.y - ts / 2) / ts);
  let top = py;
  while (!sc.map.isBlocked(px, top - 1)) top--;
  const f = sc.state.furniture;
  const win = ["window", "cottage-window"].find((id) =>
    f.add(sc.mapId, px, top - 1, id, 0),
  );
  const placed = {
    win: win,
    lamp: f.add(sc.mapId, px + 2, top + 1, "oil-lamp", 0),
    hearth: f.add(sc.mapId, px - 3, top + 1, "cottage-hearth", 0),
  };
  const h = f.recordAt(sc.mapId, px - 3, top + 1);
  if (h) h.lit = true;
  sc.render();
  return { mapId: sc.mapId, px, py, top, placed };
});
console.log(JSON.stringify(info));
await sleepMs(1200);
await p.screenshot({ path: `${out}/n2-day.png` });
await setup({ minutes: 1260 });
await sleepMs(3000);
await p.evaluate(() => {
  const sc = window.__game.scene.getScene("farm");
  sc.render();
});
await sleepMs(1200);
await p.screenshot({ path: `${out}/n2-night.png` });
await b.close();
