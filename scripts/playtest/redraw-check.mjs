// A redraw that keeps sprites (note 150, `sprite-keep.ts`) must end as a redraw from
// nothing does. After each change the display list is read both ways and compared.
// BASE_URL=http://localhost:5181/ node scripts/playtest/redraw-check.mjs
import { Bot, launch, sleepMs } from "./lib.mjs";

const { b, p, errs } = await launch({ fresh: true, gpu: true });
try {
  const bot = new Bot(p, errs);
  bot.skipScenes = true;
  await bot.dismissModals();
  const stages = await p.evaluate(() => window.farmStages());
  const stage = process.env.STAGE || stages.at(-1);
  await p.evaluate((s) => window.farmStage(s), stage);
  await sleepMs(3000);
  await bot.dismissModals();
  let bad = 0;
  for (const [map, entry] of [
    ["farm", "from_house"],
    ["house", "door"],
    ["hearthwell", "door"],
  ]) {
    await p.evaluate(
      ([map, entry]) => {
        window.farmState({ day: 2, minutes: 840, weather: "sunny" });
        window.__game.scene.getScene("farm").scene.restart({ map, entry });
      },
      [map, entry],
    );
    await sleepMs(3000);
    await bot.dismissModals();
    const out = await p.evaluate(() => {
      const f = window.__game.scene.getScene("farm");
      const g = f.state;
      const snap = () => {
        f.children.depthSort();
        return f.children.list.map((o) =>
          [
            o.type,
            o.texture?.key,
            o.frame?.name,
            o.x,
            o.y,
            o.originX,
            o.originY,
            o.depth,
            o.alpha,
            o.visible,
            o.tintTopLeft,
            o.flipX,
            o.isCropped,
            o.scaleX,
            o.angle,
            o.blendMode,
            o.cameraFilter,
          ].join(" "),
        );
      };
      const soil = f.map.hasSoil ? f.map.tillableTiles() : [];
      const [a, c] = [soil[5], soil[6]];
      const machines = () => [...g.indoorMachines.each()];
      const steps = {
        nothing: () => {},
        tick: () => (g.day.clock.minutes += 10),
        till: () => a && (g.farm.till(a.x, a.y), g.farm.till(c.x, c.y)),
        water: () => a && g.farm.water(a.x, a.y),
        plant: () => a && g.farm.plant(a.x, a.y, "turnip", "spring"),
        chop: () => {
          const t = [...g.trees.each()].slice(0, 3);
          if (t[0]) g.trees.remove?.(t[0].x, t[0].y);
          if (t[1]) t[1].stage = 0;
          const r = [...(f.rocks()?.each() ?? [])][0];
          if (r) f.rocks().remove?.(r.x, r.y);
        },
        light: () => {
          for (const x of g.placed.each())
            if (/hearth|lamp|torch/.test(x.id)) x.lit = true;
          for (const x of g.placed.each(map()))
            if (/hearth|lamp|torch/.test(x.id)) x.lit = true;
        },
        machine: () => {
          const spot = soil[9] ?? { x: 5, y: 5 };
          g.indoorMachines.add({ id: "keg", ...spot, map: f.mapId });
          const m = machines().at(-1);
          if (m) m.job = { output: "wine", readyDay: 99, readyAt: 9e9 };
        },
        // A job that ends on a clock tick (note 150): the tick itself must see it.
        jobEnds: () => {
          const m = machines().at(-1);
          if (!m?.job) return;
          f.render();
          m.job.doneAt = 0;
          m.job.readyAt = 0;
        },
        shopsOpen: () => (g.day.clock.minutes = 540),
        shopsShut: () => (g.day.clock.minutes = 1080),
        dusk: () => (g.day.clock.minutes = 1200),
        morning: () => ((g.day.clock.day += 1), (g.day.clock.minutes = 360)),
        season: () => (g.day.clock.day += 28),
      };
      function map() {
        return f.mapId;
      }
      const ticks = new Set([
        "nothing",
        "tick",
        "jobEnds",
        "shopsOpen",
        "shopsShut",
        "dusk",
        "morning",
        "season",
      ]);
      const full = () => {
        for (let i = f.sprites.length - 1; i >= 0; i--) f.sprites[i].destroy();
        f.sprites = [];
        f.render();
      };
      full();
      const report = [];
      for (const [name, step] of Object.entries(steps)) {
        const before = new Set(f.sprites);
        step();
        // The clock's own way first, which skips the redraw when nothing it knows of changed.
        if (ticks.has(name)) {
          f.updateGateDoors(16);
          f.afterAction(true);
        } else f.render();
        const kept = f.sprites.filter((s) => before.has(s)).length;
        const one = snap();
        full();
        const two = snap();
        const count = (l) =>
          l.reduce((m, k) => m.set(k, (m.get(k) ?? 0) + 1), new Map());
        const [m1, m2] = [count(one), count(two)];
        const only = [
          ...one.filter((k) => (m2.get(k) ?? 0) !== m1.get(k)),
          ...two.filter((k) => (m1.get(k) ?? 0) !== m2.get(k)),
        ];
        const order = one.filter((k, i) => k !== two[i]).length;
        report.push({
          name,
          sprites: f.sprites.length,
          list: one.length,
          kept,
          differ: only.length,
          order,
          some: only.slice(0, 4),
        });
      }
      return report;
    });
    console.log(map, stage);
    for (const r of out) {
      if (r.differ || r.order) bad++;
      console.log(
        ` ${r.name}: sprites ${r.sprites} kept ${r.kept} list ${r.list} differ ${r.differ} order ${r.order}`,
      );
      if (r.differ) console.log(r.some);
    }
  }
  console.log(bad ? `${bad} steps differ` : "all steps the same");
  if (errs.length) console.log(errs.slice(0, 5));
} finally {
  await b.close();
}
