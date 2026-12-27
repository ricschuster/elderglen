// Asking Maren for a weapon (note 148, player 7): the first talk is a greeting, the next shows the free weapons, and
// taking one ticks the goal. The rack's prompt and the planting messages say what they mean.
//   BASE_URL=http://localhost:5213/ node scripts/playtest/weapon.mjs
import { Bot, launch, finding, findings, log, sleepMs, OUT } from "./lib.mjs";
const { b, p, errs } = await launch({ fresh: true });
const check = (name, ok, got = "") =>
  ok ? log(name, "ok", got) : finding(`${name}: ${got}`);
const scenes = () =>
  p.evaluate(() => window.__game.scene.getScenes(true).map((s) => s.scene.key));
try {
  const bot = new Bot(p, errs);
  bot.skipScenes = true;
  await bot.dismissModals();
  await p.evaluate(() => {
    const g = window.__game.registry.get("state");
    window.farmState({ day: 6, minutes: 660, weather: "sunny" });
    g.story.played.push("guide-maren");
    window.__game.scene
      .getScene("farm")
      .scene.restart({ map: "mine", entry: "door" });
  });
  await sleepMs(2500);
  const talk = async () => {
    await p.evaluate(() => {
      const s = window.__game.scene.getScene("farm");
      const m = s.villagers.find((v) => v.id === "maren");
      if (m) s.meetVillager({ x: m.x, y: m.y });
    });
    await sleepMs(700);
    return scenes();
  };
  const first = await talk();
  check(
    "the first talk is a greeting",
    first.includes("dialogue"),
    first.join(),
  );
  for (let i = 0; i < 4 && (await scenes()).includes("dialogue"); i++) {
    await p.keyboard.press("Enter");
    await sleepMs(500);
  }
  // Her list opens by itself once she has said who she is.
  await sleepMs(700);
  const second = await scenes();
  check(
    "after the greeting she shows the weapons",
    second.includes("trainer"),
    second.join(),
  );
  await p.screenshot({ path: `${OUT}/shots/weapon-ask.png` });
  await p.keyboard.press("Enter");
  await sleepMs(600);
  const got = await p.evaluate(() => {
    const g = window.__game.registry.get("state");
    return {
      met: g.combat.trainerMet,
      switch: g.inventory.count("hazel-switch"),
    };
  });
  check("taking one works", got.met === true, JSON.stringify(got));
  await p.keyboard.press("Escape");
  await sleepMs(500);
  await p.screenshot({ path: `${OUT}/shots/weapon-bar.png` });
  const rack = await p.evaluate(() => {
    const s = window.__game.scene.getScene("farm");
    const t = s.map.services.find((q) => q.kind === "trainer");
    return t && s.actionChoice({ x: t.x, y: t.y }).words;
  });
  check("the rack says what it is", rack === "Look at the weapons", rack);
  if (errs.length) finding(`page errors: ${errs.join("; ")}`);
} finally {
  await b.close();
}
log(findings.length ? `${findings.length} findings` : "no findings");
process.exit(findings.length ? 1 : 0);
