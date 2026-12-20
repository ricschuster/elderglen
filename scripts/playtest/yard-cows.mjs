// The keeper's two cows in the forest farmstead's yard (note 140 A5): by day inside the yard, walking
// in at 6 pm, walking out in the morning, and none in rain, winter and at night. One browser launch.
//   node scripts/playtest/yard-cows.mjs <out dir>
// Writes yard-*.png, yard-walk.gif, yard-walk-in.gif and yard-walk-out.gif (when ffmpeg is there) with their
// frames-* folders, and prints one JSON line.
// The review picture (art-source/build/review/a5-yard.png) is made from these by the caller.
import fs from "node:fs";
import { execFileSync } from "node:child_process";
import { launch, sleepMs } from "./lib.mjs";

const out = process.argv[2] ?? "playtest-out";
fs.mkdirSync(out, { recursive: true });
const BOX = { x0: 84, y0: 14, x1: 110, y1: 31 };
const YARD = { x0: 95, y0: 23, x1: 107, y1: 28 };
const { b, p } = await launch({
  fresh: true,
  context: { viewport: { width: 1600, height: 1000 } },
});
p.on(
  "console",
  (m) => m.type() === "error" && console.error("PAGE", m.text().slice(0, 300)),
);
p.on("pageerror", (e) => console.error("PAGEERR", String(e).slice(0, 400)));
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

const enter = async (patch) => {
  await p.evaluate((patch) => {
    window.__game.registry.set("worldZoom", 70);
    window.farmState({ map: "forest", entry: "from_farmstead", ...patch });
  }, patch);
  await sleepMs(3500);
  return p.evaluate(
    ({ BOX }) => {
      const s = window.__game.scene.getScene("farm");
      s.pos = { x: (92 + 0.5) * 16, y: (26 + 1) * 16 - 2 };
      const cam = s.cameras.main;
      cam.stopFollow();
      cam.centerOn(
        ((BOX.x0 + BOX.x1 + 1) / 2) * 16,
        ((BOX.y0 + BOX.y1 + 1) / 2) * 16,
      );
    },
    { BOX },
  );
};
const clipOf = () =>
  p.evaluate(
    ({ BOX }) => {
      const s = window.__game.scene.getScene("farm");
      const cam = s.cameras.main;
      const rect = document.querySelector("canvas").getBoundingClientRect();
      const z = cam.zoom * (rect.width / cam.width);
      return {
        x: Math.max(0, rect.left + (BOX.x0 * 16 - cam.worldView.x) * z),
        y: Math.max(0, rect.top + (BOX.y0 * 16 - cam.worldView.y) * z),
        width: (BOX.x1 - BOX.x0 + 1) * 16 * z,
        height: (BOX.y1 - BOX.y0 + 1) * 16 * z,
        zoom: z,
      };
    },
    { BOX },
  );
const shot = async (name) => {
  const c = await clipOf();
  const { zoom, ...clip } = c;
  await p.screenshot({ path: `${out}/${name}.png`, clip });
};
/** The herd now: each actor's tile, coat, mode, alpha. */
const look = () =>
  p.evaluate(
    ({ YARD }) => {
      const s = window.__game.scene.getScene("farm");
      const h = s.animalHerd;
      const list = [...(h?.actors.values() ?? [])].map((a) => ({
        id: a.id,
        x: Math.floor(a.x / 16),
        y: Math.floor((a.y - 1) / 16),
        px: Math.round(a.x),
        mode: a.mode,
        alpha: +a.alpha.toFixed(2),
        tex: a.sprite.texture.key,
        inYard:
          Math.floor(a.x / 16) >= YARD.x0 &&
          Math.floor(a.x / 16) <= YARD.x1 &&
          Math.floor((a.y - 1) / 16) >= YARD.y0 &&
          Math.floor((a.y - 1) / 16) <= YARD.y1,
      }));
      return {
        n: list.length,
        list,
        min: s.state.day.clock.minutes,
        weather: s.state.weather,
      };
    },
    { YARD },
  );
/** Run the scene `n` frames of 50 ms at once; `fn` is called each `every` frames with the herd. */
const run = (n, opts = {}) =>
  p.evaluate(
    ({ n, YARD, stopAt }) => {
      const g = window.__game;
      const s = g.scene.getScene("farm");
      let t = s.time.now;
      const still = new Map();
      let longest = 0;
      let left = 0;
      let frames = 0;
      for (let i = 0; i < n; i++) {
        t += 50;
        window.simStep(g, t, 50);
        frames++;
        const h = s.animalHerd;
        for (const a of h?.actors.values() ?? []) {
          const tx = Math.floor(a.x / 16);
          const ty = Math.floor((a.y - 1) / 16);
          const stall = ty === 22 && tx >= 95 && tx <= 96;
          if (
            !stall &&
            (tx < YARD.x0 || tx > YARD.x1 || ty < YARD.y0 || ty > YARD.y1)
          )
            left++;
          const r = still.get(a.id);
          if (!r || r.x !== a.x || r.y !== a.y)
            still.set(a.id, { x: a.x, y: a.y, i });
          else longest = Math.max(longest, ((i - r.i) * 50) / 1000);
        }
        if (stopAt === "empty" && i > 20 && !h?.actors.size) break;
      }
      return { frames, left, longestStillS: longest };
    },
    { n, YARD, stopAt: opts.stopAt },
  );

const sum = {};
// 1. Day: both out, in the yard, white and brown. Player in the lane outside the fence.
await enter({ season: "summer", minutes: 600, weather: "sunny" });
await sleepMs(1500);
sum.day = await look();
await shot("yard-day");
// Frames for a short GIF: real time, the cows walking and grazing.
fs.rmSync(`${out}/frames-walk`, { recursive: true, force: true });
fs.mkdirSync(`${out}/frames-walk`, { recursive: true });
const c0 = await clipOf();
const { zoom: z0, ...clip0 } = c0;
for (let i = 0; i < 48; i++) {
  const t = Date.now();
  await p.screenshot({
    path: `${out}/frames-walk/f${String(i).padStart(4, "0")}.png`,
    clip: clip0,
  });
  await sleepMs(Math.max(0, 170 - (Date.now() - t)));
}
try {
  execFileSync("ffmpeg", [
    "-y",
    "-loglevel",
    "error",
    "-framerate",
    "6",
    "-i",
    `${out}/frames-walk/f%04d.png`,
    "-vf",
    "split[a][b];[a]palettegen[p];[b][p]paletteuse",
    `${out}/yard-walk.gif`,
  ]);
} catch (e) {
  console.error("gif failed", String(e).slice(0, 150));
}
// 2. Tap on a cow: the player's aim must not move to the cow.
const tap = await p.evaluate(() => {
  const s = window.__game.scene.getScene("farm");
  const a = [...s.animalHerd.actors.values()][0];
  const cam = s.cameras.main;
  const rect = document.querySelector("canvas").getBoundingClientRect();
  const z = cam.zoom * (rect.width / cam.width);
  return {
    id: a.id,
    tile: { x: Math.floor(a.x / 16), y: Math.floor((a.y - 1) / 16) },
    sx: rect.left + (a.x - cam.worldView.x) * z,
    sy: rect.top + (a.y - 6 - cam.worldView.y) * z,
  };
});
await p.mouse.click(tap.sx, tap.sy);
await sleepMs(300);
const after = await p.evaluate(() => window.farmDebug());
const animalTap = await p.evaluate(() => {
  const s = window.__game.scene.getScene("farm");
  return [...s.animalHerd.actors.values()].some((a) => a.hold > 0 || a.aside);
});
sum.tap = {
  cowTile: tap.tile,
  target: after.target,
  targetIsCow: after.target?.x === tap.tile.x && after.target?.y === tap.tile.y,
  cowHeld: animalTap,
};
await p.evaluate(() => {
  const s = window.__game.scene.getScene("farm");
  s.pos = { x: (92 + 0.5) * 16, y: (26 + 1) * 16 - 2 };
  s.cancelTap?.();
});
// 3. Run the herd clock on: nobody leaves the yard, nobody waits long.
sum.run = await run(2400);
sum.afterRun = await look();
// 4. 6 pm: walk in. Both are due by 18:10. Take a still when one is in the stall mouth.
await p.evaluate(() => {
  window.__game.scene.getScene("farm").state.day.clock.minutes = 1090;
});
await sleepMs(300);
// The game clock is held and stepped by hand (100 ms a picture), so the GIFs run at true speed, fade and all.
const film = async (name, frames, each) => {
  const dir = `${out}/frames-${name}`;
  fs.rmSync(dir, { recursive: true, force: true });
  fs.mkdirSync(dir, { recursive: true });
  const { zoom, ...clip } = await clipOf();
  await p.evaluate(() => window.__game.loop.sleep());
  let tail = 0;
  for (let k = 0; k < frames && tail < 10; k++) {
    await p.evaluate(() => {
      const g = window.__game;
      const t = g.scene.getScene("farm").time.now;
      window.simStep(g, t + 50, 50);
      g.step(t + 100, 50);
    });
    await p.screenshot({
      path: `${dir}/f${String(k).padStart(4, "0")}.png`,
      clip,
    });
    // `each` says when the scene is over; ten more pictures follow.
    if (await each(await look())) tail++;
  }
  await p.evaluate(() => window.__game.loop.wake());
  try {
    execFileSync("ffmpeg", [
      "-y",
      "-loglevel",
      "error",
      "-framerate",
      "10",
      "-i",
      `${dir}/f%04d.png`,
      "-vf",
      "split[a][b];[a]palettegen[p];[b][p]paletteuse",
      `${out}/yard-${name}.gif`,
    ]);
  } catch (e) {
    console.error("gif failed", String(e).slice(0, 150));
  }
};
const brief = (l) => l.list.map((a) => [a.x, a.y, a.px, a.alpha]);
const fadesIn = new Set();
await film("walk-in", 200, async (l) => {
  if (!sum.inAt && l.list.some((a) => a.y <= 22)) {
    await shot("yard-in");
    sum.inAt = brief(l);
  }
  for (const a of l.list) if (a.alpha < 1) fadesIn.add(a.id);
  return l.n === 0;
});
sum.walkIn = { faded: [...fadesIn], remaining: (await look()).n };
await shot("yard-gone");
// 5. Morning: cows turn out and walk from the stall.
await p.evaluate(() => {
  window.__game.scene.getScene("farm").state.day.clock.minutes = 370;
});
let pictures = 0;
await film("walk-out", 160, async (l) => {
  // The second is due at 6:30: move the clock on once the first has left the stall.
  if (++pictures === 40)
    await p.evaluate(() => {
      window.__game.scene.getScene("farm").state.day.clock.minutes = 390;
    });
  if (!sum.outAt && l.list.some((a) => a.y >= 23 && a.alpha > 0.5)) {
    await shot("yard-out");
    sum.outAt = brief(l);
  }
  return l.n === 2 && pictures > 70;
});
sum.morning = (await look()).n;
// 6. None in rain, in winter and at night.
for (const [name, patch] of [
  ["rain", { season: "summer", minutes: 600, weather: "rainy" }],
  ["winter", { season: "winter", minutes: 600, weather: "sunny" }],
  ["night", { season: "summer", minutes: 1320, weather: "sunny" }],
]) {
  await enter(patch);
  await sleepMs(1200);
  const l = await look();
  sum[name] = l.n;
  if (name === "night") await shot("yard-night");
  if (name === "rain") await shot("yard-rain");
}
// The herd's frame time on the yard map with no cows out (night).
sum.nightFrameMs = await p.evaluate(() => {
  const g = window.__game;
  const s = g.scene.getScene("farm");
  let t = s.time.now;
  const a = performance.now();
  for (let i = 0; i < 300; i++) g.step((t += 50), 50);
  return +((performance.now() - a) / 300).toFixed(2);
});
console.log(JSON.stringify(sum));
await b.close();
process.exit(0);
