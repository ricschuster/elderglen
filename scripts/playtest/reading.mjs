// Rows 7 and 9 of note 148 as pictures, desktop and tablet: the tip over plants, and the hall mark and seed facts in
// the pack and the shop. Pictures go to playtest-out/shots/reading-*.png.
//   BASE_URL=http://localhost:5173/ node scripts/playtest/reading.mjs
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

for (const device of ["desktop", "tablet"]) {
  const touch = device === "tablet";
  const { b, p, errs } = await launch({
    fresh: true,
    context: touch ? TABLET : { viewport: { width: 1120, height: 630 } },
    profile: touch ? "touch" : "desktop",
  });
  try {
    const bot = new Bot(p, errs);
    bot.skipScenes = true;
    await bot.dismissModals();
    const shot = async (n) => {
      await sleepMs(500);
      await p.screenshot({ path: `${OUT}/shots/reading-${device}-${n}.png` });
    };
    const spots = await p.evaluate(() => {
      const s = window.__game.registry.get("state");
      const f = window.__game.scene.getScene("farm");
      const blocked = new Set(window.farmBlocked());
      const { x, y } = window.farmDebug().tile;
      s.guide.visit("hall");
      for (const i of s.hall.openBundles.flatMap((h) => h.items).slice(0, 4))
        window.farmGive(i.id, 1);
      window.farmGive("parsnip-seed", 5);
      const crops = [
        { id: "parsnip", daysGrown: 1, harvests: 0 },
        { id: "potato", daysGrown: 90, harvests: 0 },
      ];
      const out = [];
      for (let dy = 2; dy < 6 && out.length < 2; dy++)
        for (let dx = -3; dx < 4 && out.length < 2; dx++) {
          if (blocked.has(`${x + dx},${y + dy}`)) continue;
          s.farm.plots.set(`${x + dx},${y + dy}`, {
            tilled: true,
            wateredToday: false,
            crop: crops[out.length],
          });
          out.push([x + dx, y + dy]);
        }
      f.scene.restart({ map: "farm", entry: "door" });
      return out;
    });
    await sleepMs(2500);
    await bot.dismissModals();
    for (const [i, [x, y]] of spots.entries()) {
      const at = await p.evaluate(
        ([x, y]) => {
          const c = window.__game.scene.getScene("farm").cameras.main;
          const k = window.__game.scale.displayScale;
          return {
            x: ((x * 16 + 8 - c.worldView.x) * c.zoom + c.x) / k.x,
            y: ((y * 16 + 8 - c.worldView.y) * c.zoom + c.y) / k.y,
          };
        },
        [x, y],
      );
      await p.mouse.move(at.x, at.y);
      if (touch) await p.mouse.down();
      await sleepMs(1200);
      await shot(`plant-${i}`);
      if (touch) await p.mouse.up();
    }
    await p.mouse.move(5, 5);
    await p.keyboard.press("Escape");
    await sleepMs(800);
    log(device, "menu scenes", (await bot.snap()).scenes);
    await shot("pack");
    await p.keyboard.press("Escape");
    await sleepMs(500);
    await p.evaluate(() =>
      window.__game.scene
        .getScene("farm")
        .scene.restart({ map: "general-store", entry: "door" }),
    );
    await sleepMs(2500);
    await p.evaluate(() => {
      window.__game.registry.get("state").day.clock.minutes = 600;
    });
    await sleepMs(500);
    const map = (await import("node:fs")).readFileSync(
      "src/content/maps/general-store.json",
      "utf8",
    );
    const c = JSON.parse(map)
      .layers.find((l) => l.name === "markers")
      .objects.find(
        (o) => o.class === "service" || o.name.startsWith("counter"),
      );
    await bot.walkTo(Math.floor(c.x / 16), Math.floor(c.y / 16) + 1);
    await bot.face("up");
    await bot.key("KeyX", 800);
    if (!(await bot.snap()).scenes.includes("shop"))
      finding(`${device}: the shop did not open`);
    await shot("shop");
    if (errs.length) finding(`${device}: ${errs.slice(0, 3).join(" ; ")}`);
  } catch (e) {
    finding(`${device}: ${e.message}`);
  } finally {
    await b.close();
  }
}
log("FINDINGS:", findings.length ? findings : "none");
process.exit(findings.length ? 1 : 0);
