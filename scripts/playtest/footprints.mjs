// Footprints that fade (note 159): the farmer on a winter road and on open snow in Hearthwell,
// the fade, none in summer, indoors or on a bridge, villagers and farm animals, the pool's top
// and the layer's cost with 40 walkers. Needs `npm run dev`.
//   STILL=1 node scripts/playtest/footprints.mjs [out dir]
// ONLY=<parts> (walk, none, animals, cost, gif) runs only those. The gif needs ffmpeg.
import fs from "node:fs";
import { execFileSync } from "node:child_process";
import { launch, sleepMs, finding, findings } from "./lib.mjs";

const out = process.argv[2] ?? "art-source/build/review";
fs.mkdirSync(out, { recursive: true });
const PARTS = (process.env.ONLY ?? "walk,none,animals,cost,gif").split(",");
const WINTER = 86;
const SUMMER = 31;

const { b, p, errs } = await launch({ fresh: true, gpu: true });
process.on("uncaughtException", async (e) => {
  console.log(String(e).slice(0, 600));
  await b.close();
  process.exit(1);
});

/** Step the game `ms` in frames of 50 ms, without drawing. */
const step = (ms) =>
  p.evaluate((n) => {
    const g = window.__game;
    for (let i = 0; i < n; i++) window.simStep(g, g.loop.time + 50, 50);
  }, ms / 50);

const go = async (map, day, minutes = 600) => {
  await p.evaluate(
    ([map, day, minutes]) => {
      const s = window.__game.scene.getScene("farm");
      s.state.day.clock.day = day;
      s.state.day.clock.minutes = minutes;
      s.state.weather = "sunny";
      s.scene.restart({ map });
    },
    [map, day, minutes],
  );
  await sleepMs(1800);
  // A screen the stage or the morning opened would hide the picture.
  for (let i = 0; i < 3; i++) {
    const open = await p.evaluate(() =>
      window.__game.scene
        .getScenes(true)
        .map((x) => x.scene.key)
        .filter((k) => k !== "farm"),
    );
    if (!open.length) break;
    console.log("closing", open.join());
    await p.keyboard.press("Escape");
    await sleepMs(400);
  }
};

/** Stand on the first clear run of `len` tiles of a ground (rightwards), away from people. */
const stand = (ids, len = 10) =>
  p.evaluate(
    ([ids, len]) => {
      const s = window.__game.scene.getScene("farm");
      const m = s.map;
      const ok = (x, y) => ids.includes(m.groundAt(x, y)) && !m.isBlocked(x, y);
      const mid = [m.width / 2, m.height / 2];
      let best;
      for (let y = 2; y < m.height - 2; y++)
        for (let x = 2; x < m.width - len - 2; x++) {
          let n = 0;
          while (n < len && ok(x + n, y) && ok(x + n, y - 1)) n++;
          if (n < len) continue;
          const d = Math.hypot(x - mid[0], y - mid[1]);
          if (!best || d < best.d) best = { x, y, d };
        }
      if (!best) return;
      s.pos = { x: (best.x + 0.5) * 16, y: (best.y + 1) * 16 - 3 };
      return best;
    },
    [ids, len],
  );

/** Watch the layer: every print laid, by who laid it. */
const watch = () =>
  p.evaluate(() => {
    const s = window.__game.scene.getScene("farm");
    window.__laid = {};
    const L = s.footprints;
    if (L.__watched) return;
    L.__watched = true;
    // The farmer's own slots, so others' prints do not hide their fade.
    window.__own = new Set();
    let farmer = false;
    const walker = L.walker.bind(L);
    L.walker = (key, kind, x, y) => {
      farmer = key === s.player;
      walker(key, kind, x, y);
    };
    const take = L.pool.take.bind(L.pool);
    let kindNow;
    L.pool.take = (now) => {
      const i = take(now);
      window.__laid[kindNow] = (window.__laid[kindNow] ?? 0) + 1;
      if (farmer) window.__own.add(i);
      else window.__own.delete(i);
      return i;
    };
    const print = L.print.bind(L);
    L.print = (kind, t) => {
      kindNow = kind;
      print(kind, t);
    };
  });

const read = () =>
  p.evaluate(() => {
    const L = window.__game.scene.getScene("farm").footprints;
    const alive = L.bobs.filter((o) => o.visible);
    const own = [...(window.__own ?? [])]
      .map((i) => L.bobs[i])
      .filter((o) => o.visible);
    return {
      own: own.length,
      ownMost: Math.max(0, ...own.map((o) => o.alpha)),
      n: alive.length,
      most: Math.max(0, ...alive.map((o) => o.alpha)),
      laid: window.__laid,
    };
  });

const walk = async (key, ms) => {
  await p.keyboard.down(key);
  await step(ms);
  await p.keyboard.up(key);
  await step(100);
};

const clip = () =>
  p.evaluate(() => {
    const s = window.__game.scene.getScene("farm");
    const c = s.cameras.main;
    const x = (s.pos.x - c.worldView.x) * c.zoom;
    const y = (s.pos.y - c.worldView.y) * c.zoom;
    const fit = (v, size, max) =>
      Math.round(Math.max(0, Math.min(max - size, v - size / 2)));
    return {
      x: fit(x, 560, 960),
      y: fit(y, 340, 540),
      width: 560,
      height: 340,
    };
  });

const shot = async (name) => {
  await sleepMs(250);
  await p.screenshot({ path: `${out}/${name}.png`, clip: await clip() });
};

/** A short out and back, one row down, so the trail shows behind the farmer. */
const loop = async () => {
  await walk("ArrowRight", 1500);
  await walk("ArrowDown", 250);
  await walk("ArrowLeft", 700);
};

await p.evaluate(() => window.farmStage?.("winter"));
await sleepMs(500);

if (PARTS.includes("walk")) {
  for (const [name, ids] of [
    ["road", [5, 3]],
    ["snow", [1]],
  ]) {
    await go("hearthwell", WINTER);
    console.log(name, "at", JSON.stringify(await stand(ids)));
    await step(200);
    await watch();
    await loop();
    const fresh = await read();
    await shot(`footprints-${name}-day`);
    await step(9500);
    const aged = await read();
    await step(6000);
    const gone = await read();
    console.log(name, JSON.stringify({ fresh, aged, gone }));
    if (!fresh.own) finding(`${name}: no prints`);
    if (!(aged.ownMost < fresh.ownMost && aged.own))
      finding(`${name}: not weaker after 10 s`);
    if (gone.own) finding(`${name}: still there after 16 s`);
    if (name === "road")
      console.log("others laid too", JSON.stringify(gone.laid));
  }
  await go("hearthwell", WINTER, 22 * 60);
  await stand([5, 3]);
  await step(200);
  await loop();
  await shot("footprints-night");
  // Villagers on their way, over a stretch of the day.
  await go("hearthwell", WINTER, 8 * 60);
  await step(200);
  await watch();
  const mine = await read();
  for (let i = 0; i < 6; i++) await step(10000);
  const v = await read();
  console.log("villagers", JSON.stringify({ before: mine.laid, ...v }));
  if (!v.laid.person) finding("no villager prints");
}

if (PARTS.includes("none")) {
  const none = async (what, map, day, place) => {
    await go(map, day);
    if (place) await place();
    await step(200);
    await walk("ArrowRight", 600);
    await walk("ArrowLeft", 600);
    const n = await p.evaluate(() => {
      const L = window.__game.scene.getScene("farm").footprints;
      const s = window.__game.scene.getScene("farm");
      // Only the farmer's own: within two tiles of where he walks.
      return L.bobs.filter(
        (o) =>
          o.visible && Math.hypot(o.x + 4 - s.pos.x, o.y + 4 - s.pos.y) < 32,
      ).length;
    });
    console.log(what, n);
    if (n) finding(`${what}: ${n} prints`);
  };
  await none("summer road", "hearthwell", SUMMER, () => stand([5, 3]));
  await none("indoors", "house", WINTER);
  await none("bridge", "hearthwell", WINTER, () =>
    p.evaluate(() => {
      window.__game.scene.getScene("farm").pos = {
        x: 59.5 * 16,
        y: 62 * 16 - 3,
      };
    }),
  );
}

if (PARTS.includes("animals")) {
  await p.evaluate(() => {
    const s = window.__game.scene.getScene("farm");
    const a = s.state.animals;
    Object.assign(a, {
      tier: 3,
      barnTier: 3,
      coopBuilt: true,
      barnBuilt: true,
    });
    a.gates.coop = a.gates.barn = true;
    const kinds = ["chicken", "duck", "chicken", "cow", "goat", "sheep"];
    a.animals = kinds.map((species, i) => ({
      id: i + 1,
      species,
      name: species,
      age: 30,
      friendship: 0,
      fedToday: true,
      pettedToday: false,
      outside: true,
      coat: 0,
    }));
  });
  await go("farm", WINTER);
  await watch();
  for (let i = 0; i < 40; i++) {
    await step(500);
    const open = await p.evaluate(() =>
      window.__game.scene
        .getScenes(true)
        .map((x) => x.scene.key)
        .filter((k) => k !== "farm"),
    );
    if (!open.length) continue;
    console.log("closing", open.join());
    await p.keyboard.press("Escape");
    await sleepMs(300);
  }
  const r = await read();
  console.log("animals", JSON.stringify(r));
  if (!r.laid.animal && !r.laid.small) finding("no animal prints");
  // Turn the camera to where most animals are.
  await p.evaluate(() => {
    const s = window.__game.scene.getScene("farm");
    const all = [...(s.animalHerd?.actors.values() ?? [])];
    const near = (a) =>
      all.filter((o) => Math.hypot(o.x - a.x, o.y - a.y) < 90).length;
    const at = all.sort((a, b) => near(b) - near(a))[0];
    s.cameras.main.stopFollow();
    s.cameras.main.centerOn(at.x, at.y);
  });
  await sleepMs(500);
  await p.screenshot({
    path: `${out}/footprints-animals.png`,
    clip: { x: 200, y: 100, width: 560, height: 340 },
  });
}

if (PARTS.includes("cost")) {
  await go("hearthwell", WINTER);
  await stand([1]);
  await step(200);
  const cost = await p.evaluate(() => {
    const g = window.__game;
    const s = g.scene.getScene("farm");
    const L = s.footprints;
    const who = Array.from({ length: 40 }, (_, i) => ({
      key: {},
      x: s.pos.x - 200 + (i % 10) * 40,
      y: s.pos.y - 80 + Math.floor(i / 10) * 40,
    }));
    const feed = L.feed.bind(L);
    let t = 0;
    L.feed = () => {
      feed();
      t++;
      for (const w of who)
        L.walker(w.key, "person", w.x + 12 * Math.sin(t / 12), w.y);
    };
    const run = (frames) => {
      const from = performance.now();
      for (let i = 0; i < frames; i++) L.update(16);
      return (performance.now() - from) / frames;
    };
    run(1200); // fill the pool
    const update = run(2000);
    const live = L.bobs.filter((o) => o.visible).length;
    // Drawn frames, with the layer shown and hidden, turn about.
    const draw = (shown) => {
      L.blitter.setVisible(shown);
      const from = performance.now();
      for (let i = 0; i < 60; i++) g.step(g.loop.time + 16, 16);
      g.renderer.gl?.finish();
      return (performance.now() - from) / 60;
    };
    let on = 0;
    let off = 0;
    for (let k = 0; k < 4; k++) {
      on += draw(true) / 4;
      off += draw(false) / 4;
    }
    L.blitter.setVisible(true);
    return { update, live, pool: L.pool.size, on, off };
  });
  console.log("cost (ms a frame)", JSON.stringify(cost));
  if (cost.live > cost.pool) finding("the pool passed its top");
}

if (PARTS.includes("gif")) {
  const dir = "playtest-out/footprints-walk";
  fs.rmSync(dir, { recursive: true, force: true });
  fs.mkdirSync(dir, { recursive: true });
  await go("hearthwell", WINTER);
  await stand([5, 3]);
  await step(300);
  const box = await clip();
  let f = 0;
  const frame = () =>
    p.screenshot({
      path: `${dir}/f${String(f++).padStart(3, "0")}.png`,
      clip: box,
    });
  await p.keyboard.down("ArrowRight");
  for (let i = 0; i < 16; i++) {
    await step(100);
    await frame();
  }
  await p.keyboard.up("ArrowRight");
  // The fade, at five times the pace of the walk.
  for (let i = 0; i < 30; i++) {
    await step(500);
    await frame();
  }
  execFileSync("ffmpeg", [
    "-y",
    "-loglevel",
    "error",
    "-framerate",
    "10",
    "-i",
    `${dir}/f%03d.png`,
    "-vf",
    "split[a][b];[a]palettegen[p];[b][p]paletteuse",
    `${out}/footprints-walk.gif`,
  ]);
}

console.log("findings", findings.length, "errors", errs.slice(0, 5));
await b.close();
