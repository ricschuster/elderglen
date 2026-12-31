// Note 161 look: falling rain outdoors, none indoors or on a sunny day.
//   node scripts/playtest/rain-look.mjs <out dir>
// Writes rain-*.png (full viewport), rain-*-3x.png (the middle at 3x) and rain-walk.gif (needs ffmpeg).
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import { finding, findings, launch, sleepMs } from "./lib.mjs";

const out = process.argv[2];
fs.mkdirSync(out, { recursive: true });
const VIEW = { width: 1280, height: 720 };
const { b, p } = await launch({ fresh: true, context: { viewport: VIEW } });

/** The rain sprites of the farm scene: how many exist and how many show. */
const rain = () =>
  p.evaluate(() => {
    const all = window.__game.scene
      .getScene("farm")
      .children.list.filter((o) => o.texture?.key.startsWith("rainfall-"));
    return { made: all.length, shown: all.filter((o) => o.visible).length };
  });

/** Naming screens and the like open over the farm on a new game: close them. */
const closeOver = () =>
  p.evaluate(() => {
    const m = window.__game.scene;
    for (const s of m.getScenes(false))
      if (s.scene.key !== "farm" && s.scene.isActive()) m.stop(s.scene.key);
    m.resume("farm");
  });

/** `look` is a tile to hold the camera on, else it follows the player. */
async function at(patch, look) {
  await p.evaluate((patch) => {
    window.farmState({ season: "summer", ...patch });
  }, patch);
  await sleepMs(2500);
  await closeOver();
  if (look)
    await p.evaluate(([x, y]) => {
      const cam = window.__game.scene.getScene("farm").cameras.main;
      cam.stopFollow();
      cam.centerOn(x * 16, y * 16);
    }, look);
  await sleepMs(700);
}

async function shot(name, patch, look, wet) {
  await at(patch, look);
  await p.screenshot({ path: `${out}/rain-${name}.png` });
  await p.screenshot({
    path: `${out}/rain-${name}-3x-src.png`,
    clip: { x: 427, y: 240, width: 426, height: 240 },
  });
  execFileSync("ffmpeg", [
    ...["-y", "-loglevel", "error", "-i", `${out}/rain-${name}-3x-src.png`],
    ...["-vf", "scale=iw*3:ih*3:flags=neighbor", `${out}/rain-${name}-3x.png`],
  ]);
  fs.rmSync(`${out}/rain-${name}-3x-src.png`);
  const r = await rain();
  console.log(name, JSON.stringify(r));
  if (wet ? r.shown === 0 : r.shown !== 0)
    finding(`${name}: ${r.shown} rain sprites showing`);
}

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
  await p.evaluate(() => {
    window.__game.registry.set("worldZoom", 100);
    const g = window.__game.scene.getScene("farm").state;
    g.placed.add("farm", { x: 59, y: 16, id: "wood-lamp-post" });
  });
  const noon = { map: "farm", entry: "start", minutes: 720 };
  await shot("noon", { ...noon, weather: "rainy" }, undefined, true);
  await shot("storm", { ...noon, weather: "stormy" }, undefined, true);
  await shot(
    "night",
    { ...noon, minutes: 1320, weather: "rainy" },
    [60, 16],
    true,
  );
  await shot(
    "green",
    { map: "green", entry: "door", minutes: 720, weather: "rainy" },
    undefined,
    true,
  );
  // The water edge: the north bank of the Forest lake, the water tile with land above it nearest its middle.
  await at({ ...noon, map: "forest", entry: "from_farm" });
  const water = await p.evaluate(() => {
    const m = window.__game.scene.getScene("farm").map;
    let best;
    for (let y = 1; y < m.height; y++)
      for (let x = 0; x < m.width; x++)
        if (m.isWater(x, y) && !m.isWater(x, y - 1)) {
          const d = Math.hypot(x - 49, y - 12);
          if (!best || d < best.d) best = { x, y, d };
        }
    return best && [best.x, best.y];
  });
  console.log("water at", JSON.stringify(water));
  await shot(
    "water",
    { ...noon, map: "forest", entry: "from_farm", weather: "rainy" },
    water,
    true,
  );
  await shot(
    "indoor",
    { map: "house", entry: "door", minutes: 720, weather: "rainy" },
    undefined,
    false,
  );
  await shot("sunny", { ...noon, weather: "sunny" }, undefined, false);

  // The pool does not grow, and 2 s of frames while the player walks.
  await at({ ...noon, weather: "rainy" });
  const before = await rain();
  await sleepMs(10_000);
  const after = await rain();
  console.log("after 10 s", before.made, "->", after.made);
  if (after.made !== before.made)
    finding(`rain sprites grew from ${before.made} to ${after.made}`);
  const frames = `${out}/rain-frames`;
  fs.mkdirSync(frames, { recursive: true });
  // Step the game by hand so the frames are evenly spaced, 40 ms apart.
  await p.keyboard.down("a");
  await p.evaluate(() => window.__game.loop.sleep());
  let now = await p.evaluate(() => window.__game.loop.time);
  for (let i = 0; i < 50; i++) {
    for (let k = 0; k < 2; k++) {
      now += 20;
      await p.evaluate((now) => window.__game.step(now, 20), now);
    }
    await p.screenshot({
      path: `${frames}/${String(i).padStart(2, "0")}.png`,
      clip: { x: 320, y: 180, width: 640, height: 360 },
    });
  }
  await p.keyboard.up("a");
  await p.evaluate(() => window.__game.loop.wake());
  execFileSync("ffmpeg", [
    ...["-y", "-loglevel", "error", "-framerate", "25"],
    ...["-i", `${frames}/%02d.png`, "-vf"],
    "scale=iw*2:ih*2:flags=neighbor,split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=none",
    `${out}/rain-walk.gif`,
  ]);
  fs.rmSync(frames, { recursive: true });
} finally {
  await b.close();
}
console.log(findings.length === 0 ? "PASS" : `FAIL ${findings.length}`);
process.exitCode = findings.length === 0 ? 0 : 1;
