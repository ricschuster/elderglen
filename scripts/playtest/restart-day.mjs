// Restart this day puts the player beside the bed they slept in (note 128 comments 1 and 2).
// Needs `npm run dev`. About 30 seconds.
import { launch, Bot, log, sleepMs, finding, findings } from "./lib.mjs";

const { b, p, errs } = await launch({ fresh: true });
const bot = new Bot(p, errs);

// Sleep in the farmhouse bed (the bed service is the tile above the bed's spot), close the report.
await p.evaluate(() => {
  window.__game.scene
    .getScenes(true)[0]
    .scene.restart({ map: "house", entry: "door" });
});
await sleepMs(2000);
await bot.walkTo(40, 31);
await bot.face("up");
await bot.key("KeyX", 600);
await bot.key("Enter", 600);
await bot.key("Enter", 400);
await bot.key("Enter", 400);
await bot.key("Enter", 400);
await bot.key("Enter", 400);
const morning = await bot.dbg();
log("morning", morning.map, JSON.stringify(morning.tile));

// Walk off to Hearthwell and let the resume record write.
await p.evaluate(() => {
  window.__game.scene
    .getScenes(true)[0]
    .scene.restart({ map: "hearthwell", entry: "from_farm" });
});
await sleepMs(2500);
const away = await bot.dbg();
log("away", away.map, JSON.stringify(away.tile));
if (away.map === morning.map) finding("never left the morning map");

// Back to the title and restart the day (two presses: it asks twice).
await p.reload();
await sleepMs(2000);
await p.mouse.click(745, 142);
await sleepMs(300);
await p.mouse.click(745, 142);
await sleepMs(2000);
const rest = await bot.dbg();
log("restart", rest.map, JSON.stringify(rest.tile));
if (rest.map !== morning.map)
  finding(`restart landed on ${rest.map}, the morning was on ${morning.map}`);
if (morning.map !== "house")
  finding(`slept but the morning is on ${morning.map}`);
const dx = Math.abs(rest.tile.x - morning.tile.x);
const dy = Math.abs(rest.tile.y - morning.tile.y);
if (dx > 1 || dy > 1)
  finding(
    `restart tile ${JSON.stringify(rest.tile)} is not beside the morning tile ${JSON.stringify(morning.tile)}`,
  );
await b.close();
if (errs.length) finding(`page errors: ${errs.slice(0, 3).join(" | ")}`);
log(findings.length ? `FINDINGS ${findings.length}` : "PASS");
process.exit(findings.length ? 1 : 0);
