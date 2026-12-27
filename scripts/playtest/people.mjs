// People by touch (note 148): a tap on someone walking, from afar, ends in talking to them.
//   BASE_URL=http://localhost:5173/ node scripts/playtest/people.mjs
import { Bot, finding, findings, launch, log, OUT, sleepMs } from "./lib.mjs";

const { b, p, errs } = await launch({
  fresh: true,
  profile: "touch",
  scheme: "tap",
  context: { viewport: { width: 1200, height: 700 }, hasTouch: true },
});
try {
  const bot = new Bot(p, errs);
  bot.skipScenes = true;
  await bot.dismissModals();
  await p.evaluate(() => {
    window.__game.registry.get("state").pet.arrived = true;
    window.farmState({ day: 2, minutes: 480, weather: "sunny" });
  });
  await sleepMs(500);
  let talked = 0;
  const tried = new Set();
  for (let turn = 0; turn < 24 && tried.size < 6; turn++) {
    if (turn % 4 === 0) {
      await p.evaluate(
        (minutes) => {
          window.farmState({ minutes });
          window.__game.scene
            .getScene("farm")
            .scene.restart({ map: "hearthwell", entry: "door", x: 60, y: 40 });
        },
        480 + turn * 20,
      );
      await sleepMs(1500);
      await bot.dismissModals();
    }
    // Escape after a talk can open the pause menu: the farm must run before the next tap.
    for (let i = 0; i < 5 && (await bot.snap()).scenes.includes("menu"); i++) {
      await p.keyboard.press("Escape");
      await sleepMs(300);
    }
    const who = await p.evaluate(
      (seen) => {
        const f = window.__game.scene.getScene("farm");
        const c = f.cameras.main;
        const k = window.__game.scale.displayScale;
        for (const v of f.villagers) {
          const s = f.villagerSprites.get(v.id);
          if (!v.ahead || seen.includes(v.id) || !s?.box.visible) continue;
          // Two people drawn over each other: the tap may rightly go to the other one.
          if (
            [...f.villagerSprites].some(
              ([id, o]) =>
                id !== v.id &&
                o.box.visible &&
                Math.abs(o.box.x - s.box.x) < 12 &&
                Math.abs(o.box.y - s.box.y) < 32,
            )
          )
            continue;
          const r = s.box.getBounds();
          const x = ((r.centerX - c.worldView.x) * c.zoom + c.x) / k.x;
          const y = ((r.centerY - c.worldView.y) * c.zoom + c.y) / k.y;
          if (x < 120 || x > 700 || y < 140 || y > 620) continue;
          return { id: v.id, x, y, from: [v.x, v.y] };
        }
      },
      [...tried],
    );
    if (!who) {
      // Nobody walking in view: go and stand where someone walks.
      await p.evaluate(
        (seen) => {
          const f = window.__game.scene.getScene("farm");
          const v = f.villagers.find((v) => v.ahead && !seen.includes(v.id));
          if (v)
            for (const [dx, dy] of [
              [5, 0],
              [-5, 0],
              [0, 4],
              [0, -4],
            ])
              if (!f.walkBlocked(v.x + dx, v.y + dy)) {
                f.placeAt(v.x + dx, v.y + dy);
                break;
              }
        },
        [...tried],
      );
      await sleepMs(500);
      continue;
    }
    tried.add(who.id);
    await p.touchscreen.tap(who.x, who.y);
    let ok = false;
    for (let i = 0; i < 40 && !ok; i++) {
      await sleepMs(200);
      ok = await p.evaluate((id) => {
        const f = window.__game.scene.getScene("farm");
        return (
          f.lastTalkedId === id && window.__game.scene.isActive("dialogue")
        );
      }, who.id);
    }
    if (ok) {
      talked++;
      log(`${who.id}: ok`);
      await p.screenshot({ path: `${OUT}/shots/people-${who.id}.png` });
    } else {
      const now = await p.evaluate((id) => {
        const f = window.__game.scene.getScene("farm");
        const v = f.villagers.find((v) => v.id === id);
        return {
          me: window.farmDebug().tile,
          them: v && [v.x, v.y],
          left: f.tapPath.length,
          scenes: window.__game.scene.getScenes(true).map((s) => s.scene.key),
          message: f.message,
          talkedTo: f.lastTalkedId,
        };
      }, who.id);
      if (now.scenes.includes("heart-event")) {
        // A story scene began on the way: try this one again after it.
        log(`${who.id}: a scene came between`);
        tried.delete(who.id);
        await bot.dismissModals();
        continue;
      }
      finding(
        `${who.id}: tapped at ${who.from} while walking, never talked ${JSON.stringify(now)}`,
      );
      await p.screenshot({ path: `${OUT}/shots/people-${who.id}-missed.png` });
    }
    await bot.dismissModals();
  }
  if (tried.size < 3) finding(`only ${tried.size} people walking were found`);
  log(`${talked} of ${tried.size} walkers talked to`);
  // A keeper who sold the player something counts as greeted, though the counter opens only the shop.
  await p.evaluate(() => {
    window.farmState({ day: 2, minutes: 660, weather: "sunny" });
    window.__game.scene
      .getScene("farm")
      .scene.restart({ map: "general-store", entry: "door" });
  });
  await sleepMs(1500);
  await bot.dismissModals();
  const served = await p.evaluate(async () => {
    const f = window.__game.scene.getScene("farm");
    const at = f.map.services.find((s) => s.kind === "shop");
    if (!at) return "no counter";
    f.placeAt(at.x, at.y + 1);
    f.facing = "up";
    await new Promise((r) => setTimeout(r, 300));
    f.actionChoice({ x: at.x, y: at.y }).run();
    await new Promise((r) => setTimeout(r, 500));
    return JSON.stringify([
      window.__game.registry.get("state").flags ?? [],
      window.__game.scene.getScenes(true).map((s) => s.scene.key),
      f.villagers.map((v) => v.id),
    ]);
  });
  if (/served:/.test(served) && served.includes('"shop"'))
    log("the keeper counts as greeted: ok");
  else finding(`the keeper did not count: ${served}`);
  if (errs.length) finding(errs.slice(0, 3).join(" ; "));
} catch (e) {
  finding(e.message);
} finally {
  await b.close();
}
log(findings.length ? `${findings.length} findings` : "no findings");
process.exit(findings.length ? 1 : 0);
