// Note 129: the light map is refilled only on a change. Counts refills standing and walking,
// and compares a frame with the skip on against one with it forced off.
//   BASE_URL=http://localhost:5183/ node scripts/playtest/light-redraw-check.mjs [out dir]
import { launch, sleepMs, log } from "./lib.mjs";

const out = process.argv[2] ?? "art-source/build/review";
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

const closeNaming = () =>
  p.evaluate(() => {
    const m = window.__game.scene;
    if (m.isActive("name-horse")) m.stop("name-horse");
    m.resume("farm");
  });
const count = async (ms) => {
  await p.evaluate(() => {
    const s = window.__game.scene.getScene("farm");
    const memo = s.lightRedraw;
    const changed = Object.getPrototypeOf(memo).changed;
    window.__n = { frames: 0, draws: 0 };
    memo.changed = (...a) => {
      const yes = changed.apply(memo, a);
      window.__n.frames++;
      if (yes) window.__n.draws++;
      return yes;
    };
  });
  await sleepMs(ms);
  return p.evaluate(() => {
    delete window.__game.scene.getScene("farm").lightRedraw.changed;
    return `${window.__n.draws} refills in ${window.__n.frames} frames`;
  });
};
/** Draws one frame at a frozen time, as the game runs and then with the refill forced. */
async function compare(name) {
  const shot = async (forced) => {
    await p.evaluate((forced) => {
      const g = window.__game;
      const memo = g.scene.getScene("farm").lightRedraw;
      if (forced) memo.invalidate();
      g.step(g.loop.lastTime, 0);
    }, forced);
    return p.screenshot({
      path: `${out}/light-${name}-${forced ? "forced" : "skip"}.png`,
    });
  };
  await p.evaluate(() => window.__game.loop.sleep());
  await p.evaluate(() => window.__game.step(window.__game.loop.lastTime, 0));
  const a = await shot(false);
  const c = await shot(true);
  const diff = await p.evaluate(
    async ([x, y]) => {
      const load = async (s) =>
        createImageBitmap(
          await (await fetch(`data:image/png;base64,${s}`)).blob(),
        );
      const data = async (s) => {
        const img = await load(s);
        const k = new OffscreenCanvas(img.width, img.height).getContext("2d");
        k.drawImage(img, 0, 0);
        return k.getImageData(0, 0, img.width, img.height).data;
      };
      const [u, v] = [await data(x), await data(y)];
      let n = 0;
      for (let i = 0; i < u.length; i += 4)
        if (u[i] !== v[i] || u[i + 1] !== v[i + 1] || u[i + 2] !== v[i + 2])
          n++;
      return n;
    },
    [a.toString("base64"), c.toString("base64")],
  );
  await p.evaluate(() => window.__game.loop.wake());
  log(`${name}: ${diff} pixels differ, skip against forced`);
}

await p.evaluate(() => {
  window.__game.registry.set("worldZoom", 100);
  window.farmState({
    map: "farm",
    minutes: 1320,
    season: "spring",
    weather: "sunny",
  });
});
await sleepMs(2000);
await closeNaming();
await p.evaluate(() => {
  const s = window.__game.scene.getScene("farm");
  const ts = s.map.tileSize;
  s.state.placed.add("farm", {
    x: Math.round(s.pos.x / ts) + 3,
    y: Math.round(s.pos.y / ts),
    id: "wood-lamp-post",
  });
  s.render();
});
await sleepMs(1500);
log(`farm night standing: ${await count(3000)}`);
await compare("farm");
await p.keyboard.down("s");
log(`farm night walking: ${await count(700)}`);
await p.keyboard.up("s");
await sleepMs(800);
await compare("walked");

// Hidden by day and shown again.
await p.evaluate(() => window.farmState({ minutes: 720 }));
await sleepMs(800);
await p.evaluate(() => window.farmState({ minutes: 1320 }));
await sleepMs(1200);
await compare("shown-again");

// Context loss and restore.
await p.evaluate(async () => {
  const gl = window.__game.renderer.gl;
  const ext = gl.getExtension("WEBGL_lose_context");
  ext.loseContext();
  await new Promise((r) => setTimeout(r, 500));
  ext.restoreContext();
});
await sleepMs(2000);
await p.screenshot({ path: `${out}/light-restored.png` });
log(`after restore standing: ${await count(2000)}`);

// A resize.
await p.setViewportSize({ width: 1100, height: 800 });
await sleepMs(1500);
await compare("resized");

await p.evaluate(() => {
  const st = window.__game.registry.get("state");
  st.inventory.add("glow-ring", 1);
  st.equipment.wear(st.inventory, 0, "glow-ring");
  window.farmState({ map: "mine-10", minutes: 720 });
});
await sleepMs(2500);
await closeNaming();
log(`mine-10 standing: ${await count(3000)}`);
await compare("mine");
await b.close();
