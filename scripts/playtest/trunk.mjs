// Oriel's trunk (note 148): it stands in the new farmhouse, offers to open from beside, gives the seeds once by a right
// click, and is a piece of furniture after that.
//   BASE_URL=http://localhost:5173/ node scripts/playtest/trunk.mjs
import { Bot, OUT, finding, findings, launch, log, sleepMs } from "./lib.mjs";

const { b, p, errs } = await launch({
  fresh: true,
  context: { viewport: { width: 1120, height: 630 } },
});
try {
  const bot = new Bot(p, errs);
  bot.skipScenes = true;
  await bot.dismissModals();
  const check = (name, ok, more = "") => {
    log(`${name}: ${ok ? "ok" : "WRONG"} ${more}`);
    if (!ok) finding(name);
  };
  const shot = (n) => p.screenshot({ path: `${OUT}/shots/trunk-${n}.png` });
  const at = await p.evaluate(() => {
    const g = window.__game.registry.get("state");
    const t = g.furniture.save().placed.find((q) => q.id === "oriel-trunk");
    if (t)
      window.__game.scene
        .getScene("farm")
        .scene.restart({ map: "house", entry: "door", x: t.x, y: t.y + 1 });
    return t && { x: t.x, y: t.y };
  });
  check("the trunk stands in the farmhouse", !!at, JSON.stringify(at));
  await sleepMs(2000);
  const face = () =>
    p.evaluate(() => {
      const f = window.__game.scene.getScene("farm");
      f.keyAim();
      f.facing = "up";
      return f.actionPrompt()?.words;
    });
  const seeds = () =>
    p.evaluate(() =>
      window.__game.registry.get("state").inventory.count("mixed-seed"),
    );
  const offer = await face();
  check("it offers to open", offer === "Open Oriel's trunk", offer);
  await sleepMs(500);
  await shot("shut");
  await p.keyboard.press("KeyX");
  await sleepMs(1500);
  check(
    "it says what is in it",
    (await bot.snap()).scenes.includes("dialogue"),
  );
  check("ten odd seeds", (await seeds()) === 10, String(await seeds()));
  await shot("open");
  await p.keyboard.press("Enter");
  await sleepMs(500);
  await bot.dismissModals();
  const after = await face();
  check(
    "only once",
    !/Open/.test(after ?? "") && (await seeds()) === 10,
    after,
  );
} finally {
  await b.close();
}
for (const e of errs) finding(`page error: ${e}`);
log(findings.length ? `${findings.length} findings` : "no findings");
process.exit(findings.length ? 1 : 0);
