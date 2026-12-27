// Everything that lights up in a building answers (note 148): a screen, a talk or a line of words.
//   BASE_URL=http://localhost:5173/ node scripts/playtest/answers.mjs
import fs from "node:fs";
import { Bot, finding, findings, launch, log, sleepMs } from "./lib.mjs";

const maps = fs
  .readdirSync("src/content/maps")
  .filter((f) => f.endsWith(".json"))
  .map((f) => f.replace(".json", ""));
const { b, p, errs } = await launch({ fresh: true });
try {
  const bot = new Bot(p, errs);
  bot.skipScenes = true;
  await bot.dismissModals();
  await p.evaluate(() => {
    window.__game.registry.get("state").pet.arrived = true;
    window.farmState({ day: 2, minutes: 660, weather: "sunny" });
  });
  let tried = 0;
  for (const map of maps) {
    const indoors = await p.evaluate((map) => {
      try {
        window.__game.registry.get("state").day.clock.minutes = 660;
        window.__game.scene
          .getScene("farm")
          .scene.restart({ map, entry: "door" });
        return true;
      } catch {
        return false;
      }
    }, map);
    if (!indoors) continue;
    await sleepMs(450);
    const list = await p.evaluate((map) => {
      const f = window.__game.scene.getScene("farm");
      if (f.mapId !== map || f.openAir) return [];
      return f.map.services.map((s) => ({
        kind: s.kind,
        id: s.id,
        x: s.x,
        y: s.y,
      }));
    }, map);
    const seen = new Set();
    for (const s of list) {
      // The stairs answer by leading away.
      if (s.kind === "stairs") continue;
      const key = s.kind + s.id.replace(/-\d+$/, "");
      if (seen.has(key)) continue;
      seen.add(key);
      tried++;
      const got = await p.evaluate(async (s) => {
        const game = window.__game;
        const f = game.scene.getScene("farm");
        f.message = "";
        const c = f.actionChoice({ x: s.x, y: s.y });
        c.run();
        await new Promise((r) => setTimeout(r, 120));
        const open = game.scene
          .getScenes(true)
          .map((q) => q.scene.key)
          .filter((k) => k !== "farm" && k !== "hud");
        const out = { words: c.words, message: f.message, open };
        for (const k of open) game.scene.stop(k);
        if (f.scene.isPaused()) f.scene.resume();
        return out;
      }, s);
      if (!got.message && got.open.length === 0 && got.words)
        finding(
          `${map} ${s.kind} at ${s.x},${s.y} says nothing (prompt: ${got.words})`,
        );
      else if (!got.words)
        log(`${map} ${s.kind}: answers, no prompt: ${got.message || got.open}`);
    }
  }
  log(`${tried} things tried in ${maps.length} maps`);
  if (tried < 20) finding("too few things were found");
  if (errs.length) finding(errs.slice(0, 3).join(" ; "));
} catch (e) {
  finding(e.message);
} finally {
  await b.close();
}
log(findings.length ? `${findings.length} findings` : "no findings");
process.exit(findings.length ? 1 : 0);
