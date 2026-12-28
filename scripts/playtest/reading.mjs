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

// One device a run when named: node scripts/playtest/reading.mjs tablet
const only = process.argv[2];
for (const device of only ? [only] : ["desktop", "tablet", "stick"]) {
  const touch = device !== "desktop"; // "tablet" has the default tap controls, "stick" the walking stick
  const { b, p, errs } = await launch({
    fresh: true,
    context: touch ? TABLET : { viewport: { width: 1120, height: 630 } },
    profile: touch ? "touch" : "desktop",
    scheme: device === "stick" ? "stick" : "tapAuto",
  });
  try {
    p.on("framenavigated", (f) => log(device, "the page went to", f.url()));
    // The tip needs a real finger: the game ignores a held mouse here.
    const cdp = touch ? await p.context().newCDPSession(p) : undefined;
    const finger = (type, points) =>
      cdp.send("Input.dispatchTouchEvent", { type, touchPoints: points });
    const bot = new Bot(p, errs);
    bot.skipScenes = true;
    await bot.dismissModals();
    const shot = async (n) => {
      await sleepMs(500);
      await p.screenshot({ path: `${OUT}/shots/reading-${device}-${n}.png` });
    };
    // By touch no words on the screen name a key (row 8).
    const noKeys = async (where) => {
      const bad = await p.evaluate(() =>
        window.__game.scene
          .getScenes(true)
          .flatMap((sc) => sc.children.list)
          .filter((o) => o.type === "Text" && o.visible)
          .map((o) => o.text)
          .filter((t) => /\b(Esc|Enter|Arrows|Space)\b/.test(t)),
      );
      if (bad.length) finding(`${device} ${where} names keys: ${bad[0]}`);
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
    // The box keeps away from a farmer at work with the hoe, the can or seeds: hold the axe.
    if (!touch) await p.keyboard.press("3");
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
      if (touch) await finger("touchStart", [at]);
      else await p.mouse.move(at.x, at.y);
      await sleepMs(1200);
      const tip = await p.evaluate(() =>
        window.__game.scene
          .getScene("farm")
          .children.list.some(
            (o) =>
              o.type === "Text" && o.visible && /Ready (in|to)/.test(o.text),
          ),
      );
      if (!tip) finding(`${device}: no tip over plant ${i}`);
      await shot(`plant-${i}`);
      if (touch) await finger("touchEnd", []);
    }
    await p.mouse.move(5, 5);
    await p.keyboard.press("Escape");
    await sleepMs(800);
    log(device, "menu scenes", (await bot.snap()).scenes);
    await shot("pack");
    if (touch) await noKeys("pack");
    await p.keyboard.press("Escape");
    await sleepMs(500);
    await p.evaluate(() => {
      window.__game.registry.get("state").day.clock.minutes = 600;
      window.__game.scene
        .getScene("farm")
        .scene.restart({ map: "general-store", entry: "door" });
    });
    await sleepMs(3000);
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
    if (touch) {
      // The default controls tap the counter itself; the stick has an Action button.
      const at = await p.evaluate((stick) => {
        const f = window.__game.scene.getScene("farm");
        const k = window.__game.scale.displayScale;
        if (stick) {
          const o = f.children.list.find(
            (o) => o.type === "Text" && o.visible && o.text === "Action",
          );
          const c = f.cameras.cameras.at(-1);
          const m = o.getCenter();
          return { x: (m.x * c.zoom) / k.x, y: (m.y * c.zoom) / k.y };
        }
        const c = f.cameras.main;
        const { x, y } = window.farmDebug().tile;
        return {
          x: ((x * 16 + 8 - c.worldView.x) * c.zoom + c.x) / k.x,
          y: (((y - 1) * 16 + 8 - c.worldView.y) * c.zoom + c.y) / k.y,
        };
      }, device === "stick");
      await p.touchscreen.tap(at.x, at.y);
    } else await bot.key("KeyX");
    await sleepMs(800);
    if (!(await bot.snap()).scenes.includes("shop"))
      finding(`${device}: the shop did not open`);
    await shot("shop");
    if (touch) await noKeys("shop");
    if (errs.length) finding(`${device}: ${errs.slice(0, 3).join(" ; ")}`);
  } catch (e) {
    finding(`${device}: ${e.message}`);
  } finally {
    await b.close();
  }
}
log("FINDINGS:", findings.length ? findings : "none");
process.exit(findings.length ? 1 : 0);
