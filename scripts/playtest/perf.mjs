// Frame times while walking, and how even the steps are (note 150, play comment 18).
// BASE_URL=http://localhost:5181/ node scripts/playtest/perf.mjs
// Draws on the graphics card: the renderer line it prints says which.
// SECONDS (default 40) walked on each map, starting as soon as the map shows.
import { Bot, launch, sleepMs } from "./lib.mjs";

const SECONDS = Number(process.env.SECONDS) || 40;
const { b, p, errs } = await launch({ fresh: true, gpu: true });
try {
  const bot = new Bot(p, errs);
  bot.skipScenes = true;
  await bot.dismissModals();
  console.log(
    await p.evaluate(() => {
      const gl = window.__game.renderer.gl;
      const e = gl?.getExtension("WEBGL_debug_renderer_info");
      return e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : "canvas";
    }),
  );
  for (const [map, x, y] of [
    ["hearthwell", 60, 40],
    ["farm", 0, 0],
  ]) {
    await p.evaluate(
      ([map, x, y]) => {
        window.__game.registry.get("state").pet.arrived = true;
        window.farmState({ day: 2, minutes: 840, weather: "sunny" });
        window.__game.scene
          .getScene("farm")
          .scene.restart(
            map === "farm"
              ? { map, entry: "from_house" }
              : { map, entry: "door", x, y },
          );
      },
      [map, x, y],
    );
    await sleepMs(500);
    await bot.dismissModals();
    await p.evaluate(() => {
      const game = window.__game;
      const farm = game.scene.getScene("farm");
      const R = (window.__R = { frames: [], on: true });
      let parts = {};
      const wrap = (o, k, name = k) => {
        const g = o[k];
        if (typeof g !== "function") return;
        o[k] = function (...a) {
          const t = performance.now();
          try {
            return g.apply(this, a);
          } finally {
            parts[name] = (parts[name] ?? 0) + performance.now() - t;
          }
        };
      };
      const proto = Object.getPrototypeOf(farm);
      for (const k of Object.getOwnPropertyNames(proto))
        if (
          k !== "constructor" &&
          k !== "update" &&
          Object.getOwnPropertyDescriptor(proto, k).value
        )
          wrap(farm, k);
      wrap(farm.bakeAhead, "step", "bakeAhead");
      wrap(farm.scene.systems, "render", "sceneDraw");
      // Pictures sent to the graphics card: a big one holds its frame up.
      wrap(game.renderer.gl, "texImage2D", "upload");
      let from = 0;
      let last = 0;
      game.events.on("prestep", () => {
        from = performance.now();
        parts = {};
      });
      game.events.on("postrender", () => {
        if (!R.on) return;
        const now = performance.now();
        const cam = farm.cameras.main;
        R.frames.push({
          gap: last ? now - last : 16.7,
          script: now - from,
          delta: game.loop.delta,
          x: farm.pos.x,
          y: farm.pos.y,
          sx: cam.scrollX * cam.zoom,
          sy: cam.scrollY * cam.zoom,
          px: (farm.player.x - cam.scrollX) * cam.zoom,
          zoom: cam.zoom,
          list: farm.children.length,
          heap: performance.memory?.usedJSHeapSize ?? 0,
          parts,
        });
        last = now;
      });
    });
    const until = Date.now() + SECONDS * 1000;
    while (Date.now() < until)
      for (const k of ["KeyD", "KeyA", "KeyS", "KeyW"]) {
        await p.keyboard.down(k);
        await sleepMs(2500);
        await p.keyboard.up(k);
      }
    const r = await p.evaluate(() => {
      const R = window.__R;
      R.on = false;
      const F = R.frames;
      let t = 0;
      const late = F.filter((f) => (t += f.gap) > 3000);
      const stats = (v) => {
        const s = [...v].sort((a, b) => a - b);
        const q = (n) => +s[Math.floor((s.length - 1) * n)].toFixed(1);
        return [q(0.5), q(0.95), q(0.99), q(1)].join(" / ");
      };
      // Screen pixels the world moved in each frame of a steady walk.
      const steps = {};
      let drops = 0;
      for (let i = 2; i < F.length; i++) {
        if (F[i - 1].heap - F[i].heap > 2e6) drops++;
        for (const [a, s] of [
          ["x", "sx"],
          ["y", "sy"],
        ]) {
          const d = (j) => F[j][a] - F[j - 1][a];
          if (!d(i) || !d(i - 1)) continue;
          const n = Math.abs(F[i][s] - F[i - 1][s]).toFixed(1);
          steps[n] = (steps[n] ?? 0) + 1;
        }
      }
      const slow = F.filter((f) => f.script > 14 || f.gap > 25);
      const top = (f) =>
        Object.entries(f.parts)
          .sort((a, b) => b[1] - a[1])
          .slice(0, 4)
          .map(([k, v]) => `${k} ${v.toFixed(1)}`)
          .join(", ");
      const names = new Set(F.flatMap((f) => Object.keys(f.parts)));
      return {
        frames: F.length,
        "gap p50/p95/p99/max": stats(F.map((f) => f.gap)),
        "script p50/p95/p99/max": stats(F.map((f) => f.script)),
        "delta p50/p95/p99/max": stats(F.map((f) => f.delta)),
        missed: F.filter((f) => f.gap > 25).length,
        missedAfter3s: late.filter((f) => f.gap > 25).length,
        heapDrops: drops,
        zoom: F.at(-1).zoom,
        playerOnScreen: stats(F.map((f) => f.px)),
        steps: Object.entries(steps)
          .sort((a, b) => b[1] - a[1])
          .slice(0, 8)
          .map(([k, v]) => `${k}px:${v}`)
          .join(" "),
        methods: [...names]
          .map((k) => [k, stats(F.map((f) => f.parts[k] ?? 0))])
          .sort((a, b) => +b[1].split(" / ")[2] - +a[1].split(" / ")[2])
          .slice(0, 5)
          .map(([k, s]) => `${k} ${s}`),
        slow: slow.length,
        worst: slow
          .sort((a, b) => b.gap - a.gap)
          .slice(0, 6)
          .map(
            (f) =>
              `#${F.indexOf(f)} list ${f.list} heapMB ${((F[F.indexOf(f) - 1]?.heap - f.heap) / 1e6 || 0).toFixed(0)} gap ${f.gap.toFixed(0)} script ${f.script.toFixed(1)}: ${top(f)}`,
          ),
      };
    });
    console.log(map, JSON.stringify(r, null, 1));
  }
  if (errs.length) console.log(errs.slice(0, 5));
} finally {
  await b.close();
}
