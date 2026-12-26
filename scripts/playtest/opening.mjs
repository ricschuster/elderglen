// The opening (note 148): new game, letter, cart, Cuthbert's welcome, then control, on both farms; and one press
// that skips it all. Times the way from OK to control. Pictures go to playtest-out/shots/opening-*.png.
//   BASE_URL=http://localhost:5173/ node scripts/playtest/opening.mjs
import {
  launch,
  OUT,
  clickText,
  finding,
  log,
  sleepMs,
  waitTitle,
  GAME_URL,
} from "./lib.mjs";

const { p, errs } = await launch({
  context: { viewport: { width: 1120, height: 630 } },
});
const shot = (name) =>
  p.screenshot({ path: `${OUT}/shots/opening-${name}.png` });
const active = () =>
  p.evaluate(() => window.__game.scene.getScenes(true).map((s) => s.scene.key));
const until = (key) =>
  p.waitForFunction((k) => window.__game.scene.isActive(k), key, {
    timeout: 90000,
  });
const begin = async (farm) => {
  await p.evaluate(() =>
    Object.keys(localStorage).forEach(
      (k) => k !== "elderglen-settings" && localStorage.removeItem(k),
    ),
  );
  await p.goto(GAME_URL);
  await waitTitle(p);
  await clickText(p, "New game");
  await until("creator");
  await sleepMs(400);
  await p.keyboard.type("Wren");
  await p.keyboard.press("ArrowDown");
  await p.keyboard.type("Alderbrook");
  await clickText(p, farm);
  await sleepMs(200);
  await clickText(p, "OK");
  await until("intro");
};
const state = () =>
  p.evaluate(() => {
    const g = window.__game;
    const s = g.registry.get("state");
    const f = g.scene.getScene("farm");
    return {
      owed: s.story.arrival === true,
      map: f.mapId,
      x: Math.floor(f.pos.x / 16),
      y: Math.floor(f.pos.y / 16),
      minutes: s.day.clock.minutes,
    };
  });
try {
  for (const farm of ["Standard", "Woodland"]) {
    await begin(farm);
    const from = Date.now();
    await sleepMs(900);
    await shot(`${farm}-letter`);
    await p.keyboard.press("Enter");
    await sleepMs(2200);
    await shot(`${farm}-cart`);
    // Read at an easy pace: a press every two seconds.
    let n = 0;
    let seen = "";
    while (Date.now() - from < 120000) {
      const now = await active();
      if (now.includes("farm") && !now.includes("heart-event") && seen) break;
      if (now.includes("heart-event")) seen = "welcome";
      await p.keyboard.press("Enter");
      await sleepMs(1000);
      if (seen && n < 12) await shot(`${farm}-welcome-${n++}`);
      await p.keyboard.press("Enter");
      await sleepMs(1000);
    }
    await sleepMs(500);
    await shot(`${farm}-control`);
    const s = await state();
    log(
      farm,
      "control after",
      Math.round((Date.now() - from) / 1000),
      "s",
      JSON.stringify(s),
    );
    if (s.owed || !seen)
      finding(`${farm}: the welcome did not play to its end`);
    if (s.minutes > 370)
      finding(
        `${farm}: the opening used up ${s.minutes - 360} minutes of the day`,
      );
  }
  await begin("Standard");
  await sleepMs(700);
  const from = Date.now();
  await p.keyboard.press("Escape");
  await until("farm");
  await sleepMs(1500);
  const now = await active();
  if (now.includes("heart-event") || (await state()).owed)
    finding(`one press did not skip it all: ${now}`);
  log("skipped in", Date.now() - from, "ms");
  log("errors", JSON.stringify(errs));
} finally {
  await p.context().browser().close();
}
