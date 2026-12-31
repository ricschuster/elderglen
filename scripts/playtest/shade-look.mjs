// Look shots and checks for note 164, tree shade goes when the tree goes: on the farm in
// spring and in the Forest in spring and winter, a group of trees as it stands, with one
// felled to a stump and with all felled and cleared, side by side at 2x. Prints a hash of
// every painted map canvas (farm, forest, mountain, spring and winter) on a new game, to
// compare against another build, and the milliseconds of each repaint.
//   BASE_URL=http://localhost:5188/ node scripts/playtest/shade-look.mjs [hashes]
import fs from "node:fs";
import { GAME_URL, launch, log, sleepMs, OUT } from "./lib.mjs";

const hashOnly = process.argv.includes("hashes");
const shots = process.env.SHOT_DIR ?? `${OUT}/shots`;
const SPRING = 1;
const WINTER = 85;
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
        return new Function("f", "s", "arg", src)(f, s, arg);
      },
      [`return (${fn.toString()})(f, s, arg)`, arg],
    );
  for (let i = 0; i < 40; i++) {
    const ok = await p.evaluate(() =>
      window.__game?.scene.getScenes(true).some((s) => s.scene.key === "farm"),
    );
    if (ok) break;
    await p.keyboard.press("Enter");
    await sleepMs(300);
  }
  const enter = async (map, day) => {
    await farm(
      (f, s, a) => {
        s.day.clock.day = a.day;
        // No Errand Board scene over the winter pictures.
        s.orders.opened = true;
        s.day.clock.minutes = 600;
        s.weather = "sunny";
        f.scene.restart({ map: a.map });
      },
      { map, day },
    );
    await sleepMs(2500);
  };
  const hashes = () =>
    farm((f) => {
      const out = [];
      for (const o of f.children.list) {
        const key = o.texture?.key;
        if (!key?.startsWith("mapart-")) continue;
        // The small ones are animation frames; the ground and the strips are big.
        if (o.width * o.height < 20000) continue;
        const c = f.textures.get(key).getSourceImage();
        const d = c.getContext("2d").getImageData(0, 0, c.width, c.height).data;
        let h = 2166136261;
        for (let i = 0; i < d.length; i++)
          h = Math.imul(h ^ d[i], 16777619) >>> 0;
        out.push(`${c.width}x${c.height}@${o.x},${o.y}:${h.toString(16)}`);
      }
      return out.sort().join(" ");
    });
  for (const map of ["farm", "forest", "mountain"])
    for (const [season, day] of [
      ["spring", SPRING],
      ["winter", WINTER],
    ]) {
      await enter(map, day);
      log(`hash ${map} ${season} ${await hashes()}`);
    }

  // The biggest group of map trees well inside the map, or the one with the most close by.
  const group = () =>
    farm((f) => {
      const all = f.map.trees.filter((t) => {
        const live = f.state.trees.at(t.x, t.y);
        return live && live.stage >= 5 && !live.stump && !live.large;
      });
      const near = (a, b) =>
        Math.max(Math.abs(a.x - b.x), Math.abs(a.y - b.y)) <= 2;
      const seen = new Set();
      const groups = [];
      for (const t of all) {
        if (seen.has(t)) continue;
        const g = [t];
        seen.add(t);
        for (let k = 0; k < g.length; k++)
          for (const u of all)
            if (!seen.has(u) && near(g[k], u)) {
              seen.add(u);
              g.push(u);
            }
        groups.push(g);
      }
      const inside = (g) =>
        g.every(
          (t) =>
            t.x > 8 &&
            t.y > 8 &&
            t.x < f.map.width - 9 &&
            t.y < f.map.height - 7,
        );
      return groups
        .filter((g) => g.length >= 2 && g.length <= 6 && inside(g))
        .sort((a, b) => b.length - a.length)[0]
        ?.map(({ x, y }) => ({ x, y }));
    });

  const W = 176;
  const H = 128;
  const look = async (name, map, day) => {
    await enter(map, day);
    const g = await group();
    if (!g) return log(`FAIL ${name}: no group`);
    const mid = {
      x: (g.reduce((n, t) => n + t.x + 0.5, 0) / g.length) * 16,
      y: (g.reduce((n, t) => n + t.y + 1, 0) / g.length) * 16,
    };
    await farm((f, s, a) => {
      // Just out of the picture's frame, so the trees are not faded.
      f.pos.x = a.x + 100;
      f.pos.y = a.y + 30;
    }, mid);
    await sleepMs(1500);
    const shot = async () => {
      const clip = await farm(
        (f, s, a) => {
          const c = f.cameras.main;
          const r = f.game.canvas.getBoundingClientRect();
          const k = r.width / f.game.canvas.width;
          const sx = (wx) =>
            r.x + k * (c.x + c.width / 2 + (wx - c.worldView.centerX) * c.zoom);
          const sy = (wy) =>
            r.y +
            k * (c.y + c.height / 2 + (wy - c.worldView.centerY) * c.zoom);
          return {
            x: sx(a.x - a.w / 2),
            y: sy(a.y - a.h * 0.7),
            width: a.w * c.zoom * k,
            height: a.h * c.zoom * k,
          };
        },
        { ...mid, w: W, h: H },
      );
      return (await p.screenshot({ clip })).toString("base64");
    };
    const fell = (list, clear) =>
      p.evaluate(
        async ([list, clear]) => {
          const f = window.__game.scene.getScene("farm");
          const shade = await import("/src/scenes/tree-shade.ts");
          for (const { x, y } of list) {
            const t = f.state.trees.at(x, y);
            if (clear) f.state.trees.remove(x, y);
            else t.stump = true;
          }
          const from = performance.now();
          shade.syncTreeShade(f, f.state.trees);
          const ms = performance.now() - from;
          f.render();
          return ms;
        },
        [list, clear],
      );
    const pictures = [await shot()];
    const one = await fell(g.slice(0, 1), false);
    await sleepMs(900);
    pictures.push(await shot());
    const rest = await fell(g, true);
    await sleepMs(900);
    pictures.push(await shot());
    log(
      `${name}: group of ${g.length} at ${g[0].x},${g[0].y}, repaint ${one.toFixed(1)} ms (first), ${rest.toFixed(1)} ms`,
    );
    const url = await p.evaluate(
      async ([pictures, w, h]) => {
        const c = document.createElement("canvas");
        c.width = w * 2 * 3 + 16;
        c.height = h * 2;
        const ctx = c.getContext("2d");
        ctx.imageSmoothingEnabled = false;
        for (const [i, data] of pictures.entries()) {
          const img = new Image();
          img.src = `data:image/png;base64,${data}`;
          await img.decode();
          ctx.drawImage(img, i * (w * 2 + 8), 0, w * 2, h * 2);
        }
        return c.toDataURL().split(",")[1];
      },
      [pictures, W, H],
    );
    fs.mkdirSync(shots, { recursive: true });
    fs.writeFileSync(`${shots}/shade2-${name}.png`, Buffer.from(url, "base64"));
  };

  if (!hashOnly) {
    await look("forest", "forest", SPRING);
    await look("winter", "forest", WINTER);
    await look("farm", "farm", SPRING);
  }
} finally {
  log(
    errs.length
      ? `console errors:\n  ${errs.join("\n  ")}`
      : `console errors: 0 (${GAME_URL})`,
  );
  await b.close();
}
