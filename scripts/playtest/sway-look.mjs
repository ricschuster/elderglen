// Look shots for the ripple down a swaying crown (note 163): a big tree, a fruit tree and a
// gust over the forest as GIFs at real speed, stills of one lean, and the sway's cost in a
// storm on the home farm. The sway's clock is frozen and stepped, so every frame is exact.
// Needs `npm run dev` and ffmpeg. PERF=1 measures the cost only.
// Output: art-source/build/review/sway2-* (REVIEW_DIR overrides the folder).
//   node scripts/playtest/sway-look.mjs
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import { launch, log, sleepMs, OUT } from "./lib.mjs";

const REVIEW = process.env.REVIEW_DIR ?? "art-source/build/review";
const PERF = process.env.PERF === "1";
const FPS = 20;
fs.mkdirSync(REVIEW, { recursive: true });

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
  const enter = async (map, weather) => {
    await farm(
      (f, s, a) => {
        s.day.clock.minutes = 600;
        s.weather = a.weather;
        f.scene.restart({ map: a.map });
      },
      { map, weather },
    );
    await sleepMs(2500);
  };
  const stand = async (x, y) => {
    await farm(
      (f, s, a) => {
        f.pos.x = a.x;
        f.pos.y = a.y;
      },
      { x, y },
    );
    await sleepMs(900);
  };
  // The grown trees of the map by their foot, the ones with most trees round them first.
  const trees = () =>
    farm((f) =>
      [...f.touch.entries]
        .filter(([k, e]) => k.startsWith("t:") && e.kind === "tree")
        .map(([key, e]) => ({
          key,
          x: e.image.x,
          y: e.image.y,
          w: e.image.width,
          h: e.image.height,
          tex: e.image.texture.key,
        })),
    );
  const near = (list, t) =>
    list.filter((o) => Math.abs(o.x - t.x) < 130 && Math.abs(o.y - t.y) < 80)
      .length;

  if (PERF) {
    await enter("farm", "stormy");
    const list = await trees();
    const mid = list.sort((a, c) => near(list, c) - near(list, a))[0];
    await stand(mid.x, mid.y + 24);
    const got = await p.evaluate(async () => {
      const f = window.__game.scene.getScene("farm");
      const update = f.touch.update.bind(f.touch);
      const times = [];
      let pieces = 0;
      let moved = 0;
      f.touch.update = (...a) => {
        const from = performance.now();
        const out = update(...a);
        times.push(performance.now() - from);
        moved += out.length;
        for (const e of f.touch.entries.values())
          pieces = Math.max(pieces, e.bands.length ? e.bands.length + 1 : 0);
        return out;
      };
      const frames = [];
      let last = performance.now();
      await new Promise((done) => {
        const end = last + 20000;
        const tick = (now) => {
          frames.push(now - last);
          last = now;
          if (now < end) requestAnimationFrame(tick);
          else done();
        };
        requestAnimationFrame(tick);
      });
      const mean = (a) => a.reduce((n, v) => n + v, 0) / a.length;
      const p95 = (a) =>
        [...a].sort((x, y) => x - y)[Math.floor(a.length * 0.95)];
      return {
        frameMean: +mean(frames).toFixed(2),
        frameP95: +p95(frames).toFixed(2),
        swayMean: +mean(times).toFixed(3),
        swayP95: +p95(times).toFixed(3),
        relayoutsPerFrame: +(moved / times.length).toFixed(3),
        mostPieces: pieces,
      };
    });
    log(`perf farm storm ${JSON.stringify(got)}`);
  } else {
    const dir = `${OUT}/shots/sway2`;
    fs.rmSync(dir, { recursive: true, force: true });
    fs.mkdirSync(dir, { recursive: true });
    // The world rectangle `r` as it is on screen at sway clock `t`.
    const frame = async (r, t, path) => {
      const clip = await farm(
        (f, s, a) => {
          f.touch.frozenAt = a.t;
          f.ambient.frozenAt = a.t;
          const c = f.cameras.main;
          return {
            x: Math.round(
              c.x + c.width / 2 + (a.r.x - c.worldView.centerX) * c.zoom,
            ),
            y: Math.round(
              c.y + c.height / 2 + (a.r.y - c.worldView.centerY) * c.zoom,
            ),
            width: Math.round(a.r.w * c.zoom),
            height: Math.round(a.r.h * c.zoom),
          };
        },
        { r, t },
      );
      // Read the canvas itself after the next frame: far quicker than a page screenshot.
      const url = await p.evaluate(
        (c) =>
          new Promise((ok) =>
            window.__game.renderer.snapshotArea(
              c.x,
              c.y,
              c.width,
              c.height,
              (img) => ok(img.src),
            ),
          ),
        clip,
      );
      fs.writeFileSync(path, Buffer.from(url.split(",")[1], "base64"));
    };
    // Down to one pixel a world pixel first, so the enlargement stays whole.
    const scaled = (r, k) =>
      `scale=${r.w}:${r.h}:flags=neighbor,scale=${r.w * k}:${r.h * k}:flags=neighbor`;
    const gif = async (name, r, from, to, k) => {
      const d = `${dir}/${name}`;
      fs.mkdirSync(d, { recursive: true });
      let n = 0;
      for (let t = from; t <= to; t += 1000 / FPS)
        await frame(r, t, `${d}/f${String(n++).padStart(4, "0")}.png`);
      execFileSync("ffmpeg", [
        "-y",
        "-loglevel",
        "error",
        "-framerate",
        String(FPS),
        "-i",
        `${d}/f%04d.png`,
        "-vf",
        `${scaled(r, k)},split[a][b];[a]palettegen=stats_mode=full[p];[b][p]paletteuse=dither=none`,
        `${REVIEW}/${name}.gif`,
      ]);
      log(`${REVIEW}/${name}.gif ${n} frames`);
    };
    // The first full lean of the tree at (x, y) in the calm, long enough to show a hold.
    const lean = (at) =>
      farm((f, s, { x, y }) => {
        const wind = f.ambient.windField();
        for (let t = 0; t < 900000; t += 50) {
          const l = wind.crown(t, x, y, "sunny");
          if (l?.full && l.ms > 3200 && l.dir === 1) return l;
        }
      }, at);
    const around = (t) => ({
      x: t.x - t.w / 2 - 4,
      y: t.y - t.h - 2,
      w: t.w + 8,
      h: t.h + 6,
    });

    await enter("farm", "sunny");
    const list = await trees();
    const big = list
      .filter((t) => !/pine|yew/.test(t.tex))
      .sort(
        (a, c) => c.h * c.w - a.h * a.w || near(list, a) - near(list, c),
      )[0];
    await stand(big.x + 56, big.y + 20);
    const l = await lean(big);
    log(`tree ${big.tex} ${big.w}x${big.h}, lean ${Math.round(l.ms)} ms`);
    await gif("sway2-tree-3x", around(big), l.start - 300, l.start + l.ms, 3);
    // Stills of the same lean, at steps of its ripple.
    await frame(around(big), l.start + 10, `${dir}/warm.png`);
    const times = await farm((f, s, key) => {
      const steps = f.touch.entries.get(key).ripple.steps;
      const rows = (st) =>
        st.bands.reduce((n, x) => n + (x.dx ? x.to - x.from : 0), 0);
      const most = Math.max(...steps.map(rows));
      const full = steps.findIndex((st) => rows(st) === most);
      const pick = (a, b, share) =>
        steps[Math.round(a + (b - a) * share)].at + 1;
      const end = steps.length - 1;
      return [
        -200,
        1,
        pick(0, full, 0.35),
        pick(0, full, 0.7),
        steps[full].at + 1,
        pick(full + 1, end, 0.25),
        pick(full + 1, end, 0.65),
        steps[end].at + 1,
      ];
    }, big.key);
    for (const [i, u] of times.entries())
      await frame(around(big), l.start + u, `${dir}/s${i}.png`);
    execFileSync("ffmpeg", [
      "-y",
      "-loglevel",
      "error",
      "-framerate",
      "1",
      "-i",
      `${dir}/s%d.png`,
      "-vf",
      `${scaled(around(big), 3)},pad=iw+12:ih:6:0:white,tile=${times.length}x1`,
      "-frames:v",
      "1",
      `${REVIEW}/sway2-frames.png`,
    ]);
    log(`${REVIEW}/sway2-frames.png at ${times.join(", ")} ms`);

    // A gust: the moment most trees near one lean at once.
    const mid = list.sort((a, c) => near(list, c) - near(list, a))[0];
    await stand(mid.x, mid.y + 40);
    const view = { x: mid.x - 160, y: mid.y - 110, w: 320, h: 170 };
    const best = await farm(
      (f, s, a) => {
        const wind = f.ambient.windField();
        const at = a.list.filter(
          (t) => Math.abs(t.x - a.mid.x) < 150 && Math.abs(t.y - a.mid.y) < 70,
        );
        let best = { n: 0, t: 0 };
        for (let n = 0; n < 40; n++) {
          const g = wind.gust(n);
          for (let t = g.start; t < g.start + g.travel; t += 200) {
            const c = at.filter((o) => wind.crown(t, o.x, o.y, "sunny")).length;
            if (c > best.n) best = { n: c, t };
          }
        }
        return best;
      },
      { list, mid },
    );
    log(`gust: ${best.n} trees leaning at once`);
    await gif("sway2-forest", view, best.t - 2000, best.t + 2800, 2);

    // A fruit tree with its fruit, on the farm.
    await enter("farm", "sunny");
    const spot = await farm((f) => {
      // No wild tree and no building may overlap the tree: it would hide it.
      const rects = [
        ...[...f.canopies.byTile.values()].flat().map((c) => c.rect),
        ...f.children.list
          .filter(
            (i) =>
              i.type === "Image" &&
              i.width >= 48 &&
              i.width < 300 &&
              i.height >= 48 &&
              i.height < 300,
          )
          .map((i) => i.getBounds()),
      ];
      const clear = (x, y) =>
        !rects.some(
          (r) =>
            r.left < (x + 4) * 16 &&
            r.right > (x - 3) * 16 &&
            r.top < (y + 3) * 16 &&
            r.bottom > (y - 4) * 16,
        );
      for (let y = 10; y < f.map.height - 6; y++)
        for (let x = 10; x < f.map.width - 8; x++)
          if (clear(x, y)) {
            f.store.fruitTrees.add(x, y, "cherry", 60);
            for (const t of f.store.fruitTrees.each())
              if (t.x === x && t.y === y) t.fruit = 3;
            return { x, y };
          }
    });
    await enter("farm", "sunny");
    const fruit = await farm((f, s, { x, y }) => {
      const e = f.touch.entries.get(
        [...f.touch.entries.keys()].find(
          (k) =>
            k.startsWith("f:") &&
            f.touch.entries.get(k).image.x === (x + 0.5) * 16 &&
            f.touch.entries.get(k).image.y === (y + 1) * 16,
        ),
      );
      const i = e.image;
      return {
        x: i.x,
        y: i.y,
        w: i.width,
        h: i.height,
        fruit: e.opts.hung?.length ?? 0,
      };
    }, spot);
    await stand(fruit.x + 48, fruit.y + 20);
    const fl = await lean(fruit);
    log(`fruit tree with ${fruit.fruit} fruit`);
    await gif(
      "sway2-fruit-3x",
      around(fruit),
      fl.start - 300,
      fl.start + fl.ms,
      3,
    );
  }
} finally {
  log(
    errs.length
      ? `console errors:\n  ${errs.join("\n  ")}`
      : "console errors: 0",
  );
  await b.close();
}
