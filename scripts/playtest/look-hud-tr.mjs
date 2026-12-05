// Look shots of the HUD's top right (note 124 P1): day and night, 2x crop.
// Needs `npm run dev`. Output: art-source/build/review/hud-tr-game.png
import { launch, sleepMs } from "./lib.mjs";
import fs from "node:fs";

const { b, p } = await launch({
  fresh: true,
  context: { viewport: { width: 1280, height: 720 } },
});
const farm = (fn, arg) =>
  p.evaluate(
    ([src, arg]) => {
      const g = window.__game;
      const f = g.scene.getScene("farm");
      return new Function("g", "f", "s", "arg", src)(
        g,
        f,
        g.registry.get("state"),
        arg,
      );
    },
    [`return (${fn.toString()})(g, f, s, arg)`, arg],
  );
for (let i = 0; i < 40; i++) {
  const ok = await p.evaluate(() =>
    window.__game?.scene.getScenes(true).some((s) => s.scene.key === "farm"),
  );
  if (ok) break;
  await p.keyboard.press("Enter");
  await sleepMs(300);
}
const dir = "art-source/build/review";
const clip = { x: 1280 - 360, y: 0, width: 360, height: 360 };
const shots = [];
const cases = [
  { day: 17, minutes: 700, weather: "sunny", money: 12345 },
  { day: 45, minutes: 1260, weather: "rainy", money: 500 },
  { day: 70, minutes: 1500, weather: "stormy", money: 50 },
  { day: 100, minutes: 900, weather: "snowy", money: 9 },
];
let n = 0;
for (const c of cases) {
  await p.evaluate((c) => window.farmState(c), c);
  await sleepMs(700);
  const file = `/tmp/claude-1000/-home-richard-Projects-elderglen/af681075-65c1-47ff-82a8-dbf4db174713/scratchpad/hudtr-${n++}.png`;
  await p.screenshot({ path: file, clip });
  shots.push(file);
}
await b.close();
fs.writeFileSync(
  "/tmp/claude-1000/-home-richard-Projects-elderglen/af681075-65c1-47ff-82a8-dbf4db174713/scratchpad/hudtr-list.txt",
  shots.join("\n"),
);
