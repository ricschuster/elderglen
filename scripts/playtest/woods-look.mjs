// Look shots and frame times for note 165, the woods that can be chopped. For a map and a tile,
// the game at a zoom as it stands and with half the trees round it felled, and the CPU time of a
// frame there. Writes PNGs to SHOT_DIR with the given name.
//   BASE_URL=http://localhost:5191/ node scripts/playtest/woods-look.mjs name map:x,y[,fell] ...
import fs from "node:fs";
import { launch, log, sleepMs, OUT } from "./lib.mjs";

const [name, ...spots] = process.argv.slice(2);
const shots = process.env.SHOT_DIR ?? `${OUT}/shots`;
fs.mkdirSync(shots, { recursive: true });
const { b, p, errs } = await launch({
  fresh: true,
  context: { viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 },
});
try {
  const farm = (fn, arg) =>
    p.evaluate(
      ([src, arg]) => {
        const f = window.__game.scene.getScene("farm");
        const s = window.__game.registry.get("state");
        return new Function("f", "s", "arg", `return (${src})(f, s, arg)`)(
          f,
          s,
          arg,
        );
      },
      [fn.toString(), arg],
    );
  for (let i = 0; i < 40; i++) {
    const ok = await p.evaluate(() =>
      window.__game?.scene.getScenes(true).some((s) => s.scene.key === "farm"),
    );
    if (ok) break;
    await p.keyboard.press("Enter");
    await sleepMs(300);
  }
  let at;
  for (const [i, spot] of spots.entries()) {
    const [map, rest] = spot.split(":");
    const [x, y, fell] = rest.split(",");
    if (at !== map) {
      await farm((f, s, map) => {
        s.day.clock.day = 1;
        s.day.clock.minutes = 600;
        s.weather = "sunny";
        s.orders.opened = true;
        f.scene.restart({ map });
      }, map);
      await sleepMs(4000);
      at = map;
    }
    await farm(
      (f, s, a) => {
        f.pos.x = a.x * 16 + 8;
        f.pos.y = a.y * 16 + 8;
      },
      { x: +x, y: +y },
    );
    await sleepMs(1500);
    if (fell) {
      // Half the trees of the screen's middle, the same ones every run.
      await farm(
        (f, s, a) => {
          for (const t of [...f.state.trees.each()]) {
            if (Math.abs(t.x - a.x) > 9 || Math.abs(t.y - a.y) > 6) continue;
            const h =
              (Math.imul(t.x, 73856093) ^ Math.imul(t.y, 19349663)) >>> 3;
            if (h % 2) f.state.trees.remove(t.x, t.y);
            else if (h % 9 === 0) t.stump = true;
          }
          f.render();
        },
        { x: +x, y: +y },
      );
      await sleepMs(1500);
    }
    await p.screenshot({ path: `${shots}/${name}-${i}.png` });
    const ms = await p.evaluate(async () => {
      const g = window.__game;
      const times = [];
      let from = 0;
      const pre = () => (from = performance.now());
      const post = () => from && times.push(performance.now() - from);
      g.events.on("prestep", pre);
      g.events.on("postrender", post);
      await new Promise((r) => setTimeout(r, 4000));
      g.events.off("prestep", pre);
      g.events.off("postrender", post);
      times.sort((a, b) => a - b);
      return {
        median: times[times.length >> 1],
        p95: times[Math.floor(times.length * 0.95)],
        frames: times.length,
      };
    });
    if (process.env.PROBE)
      for (let k = 0; k < 3; k++) {
        await p.screenshot({ path: `${shots}/${name}-${i}-probe${k}.png` });
        log(
          await farm((f) => {
            const out = [];
            for (const [key, e] of f.touch.entries) {
              if (!e.bend?.parts || !e.image.visible) continue;
              const bad = e.bands.filter(
                (c) =>
                  !c.visible ||
                  c.alpha === 0 ||
                  c.depth <= e.image.depth ||
                  !c.active,
              ).length;
              if (bad || e.bands.length === 0)
                out.push(
                  `${key} ${e.bend.rest} bands ${e.bands.length} bad ${bad} depth ${e.image.depth} ${e.bands[0]?.depth} alpha ${e.image.alpha}`,
                );
            }
            return `split ${[...f.touch.entries.values()].filter((e) => e.bend).length}, bad: ${out.slice(0, 6).join("; ")}`;
          }),
        );
        await sleepMs(700);
      }
    const zoom = await farm((f) => [
      f.cameras.main.zoom,
      f.children.list.length,
    ]);
    log(
      `${name} ${spot}: frame ${ms.median.toFixed(2)} ms (p95 ${ms.p95.toFixed(2)}, ${ms.frames} frames), zoom ${zoom[0]}, ${zoom[1]} objects`,
    );
  }
  if (errs.length) log(`errors: ${errs.slice(0, 5).join(" | ")}`);
} finally {
  await b.close();
}
