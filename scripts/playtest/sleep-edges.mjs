// The edges of a night in bed (note 134): the clock striking 2:00 while the light goes, Action pressed in the
// fade, the morning the house is finished, the menu pressed while the farmer is still in bed, and a wedding on
// the morning the house is finished. Each case starts a new game; state is set with the hooks, the bed is
// walked into and the screens are answered with keys. CASES=1,3 runs some of them. About two minutes.
import {
  launch,
  Bot,
  waitHooks,
  log,
  sleepMs,
  finding,
  findings,
} from "./lib.mjs";

const CASES = (process.env.CASES || "1,2,3,4,5").split(",").map(Number);
let p, bot;

const state = () =>
  p.evaluate(() => {
    const g = window.__game.registry.get("state");
    const s = window.__game.scene.getScene("farm");
    return {
      day: g.day.clock.day,
      scenes: window.__game.scene.getScenes(true).map((x) => x.scene.key),
      tier: g.houseTier,
      drawn: s.tier,
      lying: !!s.lying,
      stage: g.marriage.stage,
    };
  });
const onlyFarm = (s) => s.scenes.length === 1 && s.scenes[0] === "farm";

/** Press Enter until only the farm is left; returns how many mornings were reported on the way. */
async function toFarm(wait = 350) {
  let reports = 0;
  let was = false;
  for (let i = 0; i < 40; i++) {
    const s = await state();
    const up = s.scenes.includes("report");
    if (up && !was) reports++;
    was = up;
    if (onlyFarm(s)) return reports;
    await bot.key("Enter", wait);
  }
  finding(`screens did not clear: ${(await state()).scenes}`);
  return reports;
}

/** Walk into the start bed from below, so that "Go to sleep?" is up. */
async function toBed() {
  const bed = await p.evaluate(() => {
    const f = window.__game.registry.get("state").furniture;
    const x = [...f.each("house")].find((q) => q.id.includes("bed"));
    return { x: x.x, y: x.y };
  });
  await bot.walkTo(bed.x, bed.y + 2);
  if (!(await bot.stepInto(bed.x, bed.y + 1, "bed")))
    finding("stepping into the bed did not ask");
}

async function canWalk(what) {
  const pos = async () => (await bot.dbg()).pos;
  for (const k of ["ArrowDown", "ArrowLeft", "ArrowRight", "ArrowUp"]) {
    const a = await pos();
    await p.keyboard.down(k);
    await sleepMs(500);
    await p.keyboard.up(k);
    const c = await pos();
    if (Math.hypot(c.x - a.x, c.y - a.y) > 4) return;
  }
  finding(`${what}: the player cannot walk`);
}

const home = async (patch = {}) => {
  await p.evaluate(
    (x) => window.farmState({ map: "house", entry: "door", ...x }),
    { minutes: 720, weather: "sunny", ...patch },
  );
  await sleepMs(1500);
};

/** The carpenter has one day left on the first upgrade. */
const lastBuildDay = () =>
  p.evaluate(() => {
    const g = window.__game.registry.get("state");
    g.houseBuild = { tier: 1, daysLeft: 1 };
    g.tomorrow = "sunny";
  });

const cases = {
  async 1() {
    await home({ minutes: 1550 });
    await toBed();
    const before = (await state()).day;
    // The clock's own timer strikes 200 ms after the screen closes, inside the fade.
    await p.evaluate(() => {
      const s = window.__game.scene.getScene("farm");
      const tick = [...s.time._active, ...s.time._pendingInsertion].find(
        (e) => e.loop && e.delay > 1000,
      );
      tick.elapsed = tick.delay - 200;
    });
    await bot.key("Enter", 1500);
    let reports = await toFarm();
    await sleepMs(2500);
    reports += await toFarm();
    const after = (await state()).day;
    log("case 1: days passed", after - before, "reports", reports);
    if (after !== before + 1 || reports !== 1)
      finding(
        `1:50 in bed: ${after - before} days passed, ${reports} reports, wanted one`,
      );
  },

  async 2() {
    await home();
    await toBed();
    const before = (await state()).day;
    await p.keyboard.press("Enter");
    await sleepMs(60);
    await p.keyboard.press("x");
    await sleepMs(60);
    await p.keyboard.press("x");
    await sleepMs(1500);
    const s = await state();
    log("case 2: screens after the fade", s.scenes.join(","));
    if (s.scenes.includes("bed"))
      finding("Action in the fade asked about sleeping again");
    let reports = await toFarm();
    await sleepMs(2500);
    reports += await toFarm();
    const after = (await state()).day;
    if (after !== before + 1 || reports !== 1)
      finding(
        `Action in the fade: ${after - before} days, ${reports} reports, wanted one`,
      );
  },

  async 3() {
    await home();
    await lastBuildDay();
    await toBed();
    await bot.key("Enter", 1500);
    await toFarm();
    await sleepMs(3000);
    const s = await state();
    log("case 3: tier", s.tier, "drawn", s.drawn);
    if (s.tier !== 1) finding(`the house is tier ${s.tier}, not finished`);
    if (s.drawn !== s.tier)
      finding(`the finished house is not drawn: ${s.drawn} for tier ${s.tier}`);
    await canWalk("the morning the house is finished");
    await bot.shot("edges-house");
  },

  async 4() {
    await home();
    await toBed();
    await bot.key("Enter", 1500);
    await toFarm(60);
    // While the farmer is still in bed, past the quarter second a resumed farm ignores the menu.
    await sleepMs(300);
    await bot.key("Escape", 300);
    if (!(await state()).scenes.includes("menu")) {
      await sleepMs(1500);
      await bot.key("Escape", 500);
    }
    await p.evaluate(() => window.__game.scene.getScene("menu").show("exit"));
    await sleepMs(500);
    for (let i = 0; i < 2; i++) {
      await p.evaluate(() => window.__game.scene.getScene("exit").press());
      await sleepMs(300);
    }
    await p.waitForFunction(() => window.__game.scene.isActive("title"), null, {
      timeout: 30000,
    });
    await sleepMs(800);
    await p.keyboard.press("Enter");
    await waitHooks(p);
    await canWalk("loaded after the menu on waking");
    // The same when the farm is started again with the farmer still in bed.
    await home();
    await toBed();
    await bot.key("Enter", 1500);
    await toFarm(60);
    await p.evaluate(() => window.farmState({}));
    await sleepMs(2000);
    await canWalk("farm started again on waking");
  },

  async 5() {
    await home();
    await lastBuildDay();
    await p.evaluate(async () => {
      const v = await import("/src/core/villagers.ts");
      const g = window.__game.registry.get("state");
      g.marriage.stage = "engaged";
      g.marriage.spouse = v.VILLAGERS.find((x) => x.candidate).id;
      g.marriage.weddingDay = g.day.clock.day + 1;
    });
    await toBed();
    await bot.key("Enter", 1500);
    let wedding = false;
    for (let i = 0; i < 60; i++) {
      const s = await state();
      if (s.scenes.includes("heart-event")) wedding = true;
      if (wedding && onlyFarm(s)) break;
      await bot.key("Enter", 500);
    }
    await sleepMs(2500);
    await toFarm();
    const s = await state();
    log("case 5: wedding seen", wedding, s.stage, "tier", s.tier, s.drawn);
    if (!wedding) finding("no wedding scene on the morning");
    if (s.stage !== "married")
      finding(`after the wedding the stage is ${s.stage}`);
    if (s.drawn !== 1)
      finding(`on the wedding morning the house drawn is tier ${s.drawn}`);
    await canWalk("the wedding morning");
    await bot.shot("edges-wedding");
  },
};

for (const n of CASES) {
  const l = await launch({ fresh: true });
  p = l.p;
  bot = new Bot(p, l.errs);
  await waitHooks(p);
  try {
    await cases[n]();
  } catch (e) {
    finding(`case ${n} stopped: ${e.message.split("\n")[0]}`);
  }
  if (l.errs.length)
    finding(`case ${n} errors: ${l.errs.slice(0, 3).join(" | ")}`);
  await l.b.close();
}
log(findings.length ? `FINDINGS:\n${findings.join("\n")}` : "PASS");
process.exit(findings.length ? 1 : 0);
