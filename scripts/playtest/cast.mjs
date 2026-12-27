// Fishing by touch, as the twenty-third fresh player met it (note 148): holding a finger on the panel fills the cast.
//   BASE_URL=http://localhost:5213/ node scripts/playtest/cast.mjs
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
    cdp.send("Input.dispatchTouchEvent", { type, touchPoints: at ? [at] : [] });
  await p.evaluate(() => {
    const s = window.__game.scene.getScene("farm");
    window.__game.registry.get("state").pet.arrived = true;
    void s.scene.pause();
    void s.scene.launch("fishing", {
      rod: "hazel-rod",
      water: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
      at: window.farmDebug().tile,
      kind: "pond",
    });
  });
  await sleepMs(1500);
  const now = () =>
    p.evaluate(() => {
      const f = window.__game.scene.getScene("fishing");
      return { phase: f.phase, charge: f.charge, held: f.held };
    });
  for (const at of [
    { x: 560, y: 240 },
    { x: 278, y: 414 },
    { x: 760, y: 250 },
  ]) {
    await p.evaluate(() => {
      const f = window.__game.scene.getScene("fishing");
      f.phase = "aim";
      f.charge = 0;
    });
    await finger("touchStart", at);
    await sleepMs(900);
    const mid = await now();
    await p.screenshot({ path: `${OUT}/shots/cast.png` });
    await finger("touchEnd");
    await sleepMs(300);
    const end = await now();
    check(
      `a finger held at ${at.x},${at.y} fills the cast and throws it`,
      mid.charge > 0.2 && end.phase !== "aim",
      JSON.stringify({ mid, end }),
    );
  }
} catch (e) {
  finding(`crashed: ${e.message}`);
} finally {
  await b.close();
}
if (errs.length) finding(`page errors: ${errs.join(" | ")}`);
log(findings.length ? `FINDINGS: ${findings.length}` : "FINDINGS: none");
process.exit(findings.length ? 1 : 0);
