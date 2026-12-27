// A tap does what it looks like (note 148, the touch player): the hall's door by its arch and by its name, a shelf by its
// bubble and by its sign, a keeper behind a counter, and the way out at the map's edge by its name. Default touch controls.
//   BASE_URL=http://localhost:5173/ node scripts/playtest/touch-meant.mjs
import {
  Bot,
  OUT,
  TABLET,
  finding,
  findings,
  launch,
  log,
  sleepMs,
} from "./lib.mjs";

const { b, p, errs } = await launch({
  fresh: true,
  context: TABLET,
  profile: "touch",
  scheme: "tapAuto",
});
try {
  const bot = new Bot(p, errs);
  bot.skipScenes = true;
  await bot.dismissModals();
  const go = async (map, x, y) => {
    await p.evaluate(
      ([map, x, y]) => {
        window.__game.registry.get("state").day.clock.minutes = 660;
        window.__game.scene
          .getScene("farm")
          .scene.restart({ map, entry: "door", x, y });
      },
      [map, x, y],
    );
    await sleepMs(2500);
  };
  /** Where a world point, a tag or the bubble is on the page. */
  const at = (what) =>
    p.evaluate((w) => {
      const f = window.__game.scene.getScene("farm");
      const k = window.__game.scale.displayScale;
      const c = f.cameras.main;
      const world = (x, y) => ({
        x: ((x - c.worldView.x) * c.zoom + c.x) / k.x,
        y: ((y - c.worldView.y) * c.zoom + c.y) / k.y,
      });
      if (w.bubble) {
        const o = f.hud.promptBox;
        if (!o.visible) return undefined;
        const r = o.getBounds();
        return {
          x: (r.centerX * f.hud.scale) / k.x,
          y: (r.centerY * f.hud.scale) / k.y,
        };
      }
      if (w.tag) {
        const t = f.labelTags.find(
          (t) => t.o.text === w.tag && t.o.alpha > 0.2,
        );
        if (!t) return undefined;
        const r = t.o.getBounds();
        return world(r.centerX, r.centerY);
      }
      return world(w.x * 16 + 8, w.y * 16 + 8);
    }, what);
  const tap = async (what, name) => {
    const q = await at(what);
    if (!q) return finding(`${name}: nothing to tap`);
    await p.touchscreen.tap(q.x, q.y);
  };
  const until = async (test, name) => {
    for (let i = 0; i < 24; i++) {
      await sleepMs(250);
      const d = await bot.dbg();
      const { scenes } = await bot.snap();
      if (test(d, scenes)) return log(`${name}: ok`);
    }
    finding(`${name}: nothing happened (${(await bot.dbg()).map})`);
    await p.screenshot({
      path: `${OUT}/shots/touch-meant-${findings.length}.png`,
    });
  };
  const inHall = (d) => d.map === "hall";
  await go("hearthwell", 88, 18);
  await tap({ x: 88, y: 13 }, "the hall's arch");
  await until(inHall, "the hall by its arch");
  await go("hearthwell", 88, 18);
  await sleepMs(600);
  await tap({ tag: "Village Hall" }, "the hall's name");
  await until(inHall, "the hall by its name");
  const shelf = await p.evaluate(() => {
    const s = window.__game.scene
      .getScene("farm")
      .map.services.find((s) => s.id === "foragers-shelf");
    return s && { x: s.x, y: s.y };
  });
  const open = (_, s) => s.includes("hall");
  for (const by of ["bubble", "sign"]) {
    await bot.walkTo(shelf.x, shelf.y + 1);
    await bot.face("up");
    await sleepMs(900);
    await tap(
      by === "bubble" ? { bubble: true } : { tag: "Foragers' Shelf" },
      `the shelf's ${by}`,
    );
    await until(open, `the shelf by its ${by}`);
    await p.keyboard.press("Escape");
    await sleepMs(500);
  }
  // The scroll hangs over the floor tile in front of the shelf, and the farmer who stands there hides it.
  for (const [by, y] of [
    ["scroll", 5],
    ["scroll, standing at it", 1],
  ]) {
    await bot.walkTo(shelf.x, shelf.y + y);
    await sleepMs(900);
    await tap({ x: shelf.x, y: shelf.y + 1 }, `the shelf's ${by}`);
    await until(open, `the shelf by its ${by}`);
    await p.keyboard.press("Escape");
    await sleepMs(500);
  }
  await go("general-store", 7, 36);
  await bot.walkTo(7, 34);
  const who = await p.evaluate(() => {
    const v = window.__game.scene.getScene("farm").villagers[0];
    return v && { x: v.x, y: v.y };
  });
  if (!who) log("nobody behind the counter now");
  else {
    await tap(who, "the keeper");
    await until((_, s) => s.includes("shop"), "the shop by its keeper");
    await p.keyboard.press("Escape");
  }
  await go("farm", 62, 12);
  await bot.walkTo(77, 14);
  await sleepMs(900);
  await tap({ tag: "Hearthwell" }, "the way out");
  await until((d) => d.map === "hearthwell", "the way out by its name");
  // The ground beside a way out means leaving too: the trees at the farm's edge, the dark below a room's doorway.
  await go("farm", 62, 12);
  await bot.walkTo(77, 14);
  await sleepMs(600);
  const beside = await p.evaluate(() => {
    const f = window.__game.scene.getScene("farm");
    const e = f.map.exits.find((e) => e.map === "hearthwell");
    for (const y of [e.y + e.h + 1, e.y + e.h, e.y - 1])
      for (const x of [e.x - 1, e.x])
        if (f.map.isBlocked(x, y)) return { x, y };
  });
  await tap(beside, "the trees beside the way out");
  await until((d) => d.map === "hearthwell", "the way out by its trees");
  await go("hall", 27, 30);
  const below = await p.evaluate(() => {
    const e = window.__game.scene
      .getScene("farm")
      .map.exits.find((e) => e.id === "door");
    return { x: e.x, y: e.y + e.h };
  });
  await tap(below, "the dark below the hall's doorway");
  await until((d) => d.map === "hearthwell", "out of the hall from below");
  // The seeds' count lies over their picture.
  const order = await p.evaluate(() => {
    const h = window.__game.scene.getScene("farm").hud;
    const all = h.captions[5].displayList?.list ?? [];
    return all.indexOf(h.captions[5]) > all.indexOf(h.icons[5]);
  });
  if (!order) finding("a slot's count lies under its picture");
  await p.screenshot({ path: `${OUT}/shots/touch-meant-bar.png` });
  if (errs.length) finding(errs.slice(0, 3).join(" ; "));
} catch (e) {
  finding(e.message);
} finally {
  await b.close();
}
log("FINDINGS:", findings.length ? findings : "none");
process.exit(findings.length ? 1 : 0);
