// Look shots of the clock panel and the bars (note 146 G8): the top right corner and the bottom
// right corner at two window sizes. Needs `npm run dev`. Output: playtest-out/clock/<TAG>-*.png
import { launch, OUT, sleepMs, TABLET, waitHooks } from "./lib.mjs";
import fs from "node:fs";

const tag = process.env.TAG ?? "now";
const dir = `${OUT}/clock`;
fs.mkdirSync(dir, { recursive: true });
const cases = [
  { name: "day", day: 17, minutes: 700, weather: "sunny", money: 500 },
  { name: "rain", day: 73, minutes: 1240, weather: "rainy", money: 123456 },
  { name: "rich", day: 45, minutes: 900, weather: "stormy", money: 9999999 },
  { name: "late", day: 90, minutes: 1490, weather: "snowy", money: 48210 },
  // Festival and birthday icons, with the health bar showing and low energy.
  { name: "fest", day: 10, minutes: 600, weather: "sunny", money: 99999999 },
];
const only = process.env.SIZES?.split(",");
for (const [size, context] of [
  ["1280", { viewport: { width: 1280, height: 720 } }],
  ["960", { viewport: { width: 960, height: 540 } }],
  ["tablet", TABLET],
]) {
  if (only && !only.includes(size)) continue;
  const { b, p } = await launch({
    fresh: true,
    profile: size === "tablet" ? "touch" : "desktop",
    context,
  });
  await waitHooks(p);
  for (const c of cases) {
    const { name, ...state } = c;
    await p.evaluate((s) => window.farmState(s), state);
    // The scene restarts, and a new day can open a notice window over the panel.
    // A window pauses the farm scene, so this waits by the clock, not for the scene.
    await sleepMs(2500);
    for (let i = 0; i < 8; i++) {
      const open = await p.evaluate(() =>
        window.__game.scene
          .getScenes(true)
          .some((s) => !["farm", "hud"].includes(s.scene.key)),
      );
      if (open) await p.keyboard.press("Escape");
      await sleepMs(400);
    }
    await p.evaluate((low) => {
      const g = window.__game.scene.getScene("farm").state;
      g.day.energy.current = g.day.energy.max * (low ? 0.2 : 0.8);
      g.combat.health.current = g.combat.health.max * (low ? 0.6 : 1);
    }, name === "fest");
    await sleepMs(900);
    await p.screenshot({ path: `${dir}/${tag}-${size}-${name}.png` });
  }
  await b.close();
}
