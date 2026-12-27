// What the fifteenth fresh player met (note 148), by touch: watering a few plants each morning took a command a plant and
// more. Quick taps on several beds now line up, and a finger drawn along a row waters the row.
//   BASE_URL=http://localhost:5213/ node scripts/playtest/watering.mjs
import { Bot, launch, finding, findings, log, sleepMs, OUT } from "./lib.mjs";
const { b, p, errs } = await launch({
  fresh: true,
  profile: "touch",
  scheme: "tap",
  context: { viewport: { width: 1120, height: 630 }, hasTouch: true },
});
const check = (name, ok, got = "") =>
  ok ? log(name, "ok", got) : finding(`${name}: ${got}`);
try {
  const bot = new Bot(p, errs);
  bot.skipScenes = true;
  await bot.dismissModals();
  const cdp = await p.context().newCDPSession(p);
  const finger = (type, at) =>
    cdp.send("Input.dispatchTouchEvent", {
      type,
      touchPoints: at ? [at] : [],
    });
  /** Two rows of five dry parsnips by the player, and the can in hand. */
  const plant = () =>
    p.evaluate(() => {
      const g = window.__game.registry.get("state");
      const s = window.__game.scene.getScene("farm");
      g.pet.arrived = true;
      window.farmState({ day: 2, minutes: 480, weather: "sunny" });
      const at = window.farmDebug().tile;
      // Rows of open ground: a branch or a stone on a bed would be in the way.
      const rows = [];
      for (let dy = 2; dy < 9 && rows.length < 2; dy++)
        for (const left of [-2, -3, -1, -4, 0]) {
          const row = [0, 1, 2, 3, 4].map((dx) => ({
            x: at.x + left + dx,
            y: at.y + dy,
          }));
          if (
            row.some((t) => s.tileBlocked(t.x, t.y) || s.map.isWater(t.x, t.y))
          )
            continue;
          rows.push(row);
          break;
        }
      for (const t of rows.flat()) {
        g.weeds.remove(t.x, t.y);
        if (!g.farm.plotAt(t.x, t.y)) g.farm.till(t.x, t.y);
        g.farm.plant(t.x, t.y, "parsnip", "spring");
      }
      s.select(1);
      s.render();
      return rows;
    });
  const screen = (tile) =>
    p.evaluate(({ x, y }) => {
      const s = window.__game.scene.getScene("farm");
      const c = s.cameras.main;
      const k = window.__game.scale.displayScale;
      return {
        x: ((x * 16 + 8 - c.worldView.x) * c.zoom + c.x) / k.x,
        y: ((y * 16 + 8 - c.worldView.y) * c.zoom + c.y) / k.y,
      };
    }, tile);
  const wet = (tiles) =>
    p.evaluate(
      (ts) =>
        ts.map(({ x, y }) => {
          const g = window.__game.registry.get("state");
          return g.farm.plotAt(x, y)?.wateredToday ? 1 : 0;
        }),
      tiles,
    );
  const settled = async () => {
    await sleepMs(400);
    for (let i = 0; i < 40; i++) {
      const busy = await p.evaluate(() => {
        const s = window.__game.scene.getScene("farm");
        return s.tapPath.length > 0 || !!s.tapAct || s.toolSwing.swinging;
      });
      if (!busy) {
        await sleepMs(250);
        const still = await p.evaluate(
          () => window.__game.scene.getScene("farm").tapPath.length === 0,
        );
        if (still) return;
      }
      await sleepMs(150);
    }
  };
  const rows = await plant();
  await sleepMs(400);

  // Five quick taps, as fast as a person does.
  for (const t of rows[0]) {
    const at = await screen(t);
    await p.touchscreen.tap(at.x, at.y);
    await sleepMs(180);
  }
  await p.screenshot({ path: `${OUT}/shots/watering-taps.png` });
  await settled();
  const tapped = await wet(rows[0]);
  check("quick taps water every plant", !tapped.includes(0), tapped.join(""));

  // One finger along the other row.
  const a = await screen(rows[1][0]);
  const z = await screen(rows[1][4]);
  await finger("touchStart", a);
  for (let i = 1; i <= 8; i++) {
    await finger("touchMove", {
      x: a.x + ((z.x - a.x) * i) / 8,
      y: a.y + ((z.y - a.y) * i) / 8,
    });
    await sleepMs(40);
  }
  await finger("touchEnd");
  await p.screenshot({ path: `${OUT}/shots/watering-drag.png` });
  await settled();
  const drawn = await wet(rows[1]);
  check("a drawn finger waters the row", !drawn.includes(0), drawn.join(""));

  // A finger that begins on a bed that is wet already does the rest of the row, and the farmer stays by it.
  await p.evaluate((ts) => {
    const g = window.__game.registry.get("state");
    for (const { x, y } of ts.slice(1))
      g.farm.plotAt(x, y).wateredToday = false;
  }, rows[1]);
  const from = await screen(rows[1][0]);
  const to = await screen(rows[1][4]);
  await finger("touchStart", from);
  for (let i = 1; i <= 12; i++)
    await finger("touchMove", {
      x: from.x + ((to.x - from.x) * i) / 12,
      y: from.y,
    });
  await finger("touchEnd");
  await settled();
  const again = await wet(rows[1]);
  check("drawn from a wet plant too", !again.includes(0), again.join(""));

  // One wild flower beside the beds: it glints, and the goal line shows the picture of what it asks for.
  await p.evaluate(
    ({ row, x, y }) => {
      const g = window.__game.registry.get("state");
      const s = window.__game.scene.getScene("farm");
      for (const t of row.slice(2))
        g.farm.plotAt(t.x, t.y).wateredToday = false;
      g.goals.beginner = false;
      g.forage.load([
        { x, y, id: "daffodil" },
        { x: x + 2, y, id: "dandelion" },
      ]);
      s.render();
    },
    { row: rows[1], x: rows[1][0].x, y: rows[1][0].y + 1 },
  );
  for (let i = 0; i < 4; i++) {
    await sleepMs(600);
    await p.screenshot({ path: `${OUT}/shots/watering-look${i}.png` });
  }
  const shown = await p.evaluate(
    () => window.__game.scene.getScene("farm").goalItem,
  );
  check("the goal has a picture", !!shown, shown);
  await p.evaluate(() => {
    window.__game.registry.get("state").goals.beginner = true;
  });

  // A tap on open ground in the middle of it leaves the rest alone.
  await p.evaluate((ts) => {
    const g = window.__game.registry.get("state");
    for (const { x, y } of ts) g.farm.plotAt(x, y).wateredToday = false;
  }, rows[0]);
  for (const t of rows[0]) {
    const at = await screen(t);
    await p.touchscreen.tap(at.x, at.y);
    await sleepMs(60);
  }
  const away = await screen({ x: rows[0][2].x, y: rows[0][2].y - 3 });
  await p.touchscreen.tap(away.x, away.y);
  await settled();
  const left = await wet(rows[0]);
  check("a tap elsewhere ends it", left.includes(0), left.join(""));
  // The rubble beside the hall's doorway is drawn as part of its opening: a tap there goes in.
  await p.evaluate(() => {
    window.__game.scene
      .getScene("farm")
      .scene.restart({ map: "hearthwell", entry: "from_hall" });
  });
  await sleepMs(2000);
  const beside = await screen({ x: 86, y: 15 });
  await p.touchscreen.tap(beside.x, beside.y);
  await sleepMs(3000);
  const map = await p.evaluate(
    () => window.__game.scene.getScene("farm").mapId,
  );
  check("a tap beside the hall's door goes in", map === "hall", map);
  if (errs.length) finding(`page errors: ${errs.join("; ")}`);
} finally {
  await b.close();
}
log(findings.length ? `${findings.length} findings` : "no findings");
process.exit(findings.length ? 1 : 0);
