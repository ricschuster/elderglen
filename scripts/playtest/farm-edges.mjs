// K6b review: the farm's four edges at the default zoom, camera pushed against each edge.
//   node scripts/playtest/farm-edges.mjs <out dir> <label> [season] [map]
// Writes <edge>-<label>[-<season>].png (north, west, east, south) and a JSON line per shot
// with the camera scroll and bounds.
import { launch, sleepMs } from "./lib.mjs";

const out = process.argv[2];
const label = process.argv[3] ?? "after";
const season = process.argv[4] ?? "spring";
const map = process.argv[5] ?? "farm";
const suffix = season === "spring" ? "" : `-${season}`;
const { b, p } = await launch({
  fresh: true,
  context: { viewport: { width: 1600, height: 1000 } },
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
await p.evaluate(
  ({ season, map }) => window.farmState({ map, minutes: 600, season }),
  { season, map },
);
await sleepMs(6000);
for (const edge of ["north", "west", "east", "south"]) {
  const r = await p.evaluate((edge) => {
    const cam = window.__game.scene.getScene("farm").cameras.main;
    cam.stopFollow();
    const big = 1e5;
    const cx = edge === "west" ? -big : edge === "east" ? big : cam.midPoint.x;
    const cy =
      edge === "north" ? -big : edge === "south" ? big : cam.midPoint.y;
    cam.centerOn(cx, cy);
    return { zoom: cam.zoom, bounds: cam.getBounds() };
  }, edge);
  await sleepMs(500);
  const r2 = await p.evaluate((edge) => {
    const cam = window.__game.scene.getScene("farm").cameras.main;
    return {
      edge,
      sx: cam.scrollX,
      sy: cam.scrollY,
      w: cam.width,
      h: cam.height,
    };
  }, edge);
  await p.screenshot({ path: `${out}/${edge}-${label}${suffix}.png` });
  console.log(JSON.stringify({ ...r2, zoom: r.zoom, bounds: r.bounds }));
}
await b.close();
